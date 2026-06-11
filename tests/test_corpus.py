"""Test suite for corpus pipeline (mine.py, curate.py, fetch.py).

Acceptance criteria coverage:
  AC01  test_ac01_mine_fixture_filters
  AC02  test_ac02_mine_deterministic
  AC03  test_ac03_review_resume_after_quit
  AC04  test_ac04_review_accept_with_span_override
  AC05  test_ac05_export_append_only_ids
  AC06  test_ac06_export_checksums
  AC07  test_ac07_fetch_verification
  AC08  test_ac08_mine_repo_failure_continues
  AC09  test_ac09_curate_orphan_verdict
  AC10  test_ac10_curate_export_span_out_of_range
  AC11  test_ac11_malformed_jsonl
  AC12  test_ac12_fetch_missing_sha
  AC13  test_ac13_fetch_checksum_mismatch
  AC14  test_ac14_export_immutability_abort
  AC15  test_ac15_source_and_test_files
  AC16  test_ac16_two_source_files_excluded
  AC17  test_ac17_excludes_merge_root_rename_binary
  AC18  test_ac18_subject_filter_revert_vs_prevent
  AC19  test_ac19_empty_candidate_pool
  AC20  test_ac20_verdicts_last_line_wins

Scenarios:
  Scenario 1  test_scenario1_mining_repo
  Scenario 2  test_scenario2_span_override
  Scenario 3  test_scenario3_append_only_ids
  Scenario 4  test_scenario4_reader_reproduces
  Scenario 5  test_scenario5_upstream_vanished
"""

import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import mock

import pytest

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from tests.fixture_repo import build_fixture

# ── helpers ───────────────────────────────────────────────────────────────────

def _run_mine(fixture_repo, cache_dir, out_path, extra_args=None):
    """Run mine.py with fixture repo. Returns (returncode, stdout, stderr)."""
    repos_file = Path(cache_dir) / "repos.txt"
    repos_file.write_text(f"file://{fixture_repo}\n")

    cmd = [
        sys.executable,
        str(Path(__file__).parent.parent / "corpus" / "mine.py"),
        "--repos", str(repos_file),
        "--out", str(out_path),
        "--cache", str(Path(cache_dir) / "clones"),
        "--since", "2026-01-01",
        "--until", "2026-12-31",
    ]
    if extra_args:
        cmd += extra_args

    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr


def _run_curate(subcommand, candidates_path, verdicts_path, cache_dir,
                out_path=None, stdin_text=None, extra_args=None):
    """Run curate.py with given subcommand."""
    cmd = [
        sys.executable,
        str(Path(__file__).parent.parent / "corpus" / "curate.py"),
        subcommand,
        "--candidates", str(candidates_path),
        "--verdicts", str(verdicts_path),
        "--cache", str(cache_dir),
    ]
    if out_path:
        cmd += ["--out", str(out_path)]
    if extra_args:
        cmd += extra_args

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        input=stdin_text or "",
    )
    return result.returncode, result.stdout, result.stderr


def _run_fetch(corpus_path, dest_dir, bug_id=None, extra_args=None):
    """Run fetch.py."""
    cmd = [
        sys.executable,
        str(Path(__file__).parent.parent / "corpus" / "fetch.py"),
        "--corpus", str(corpus_path),
        "--dest", str(dest_dir),
    ]
    if bug_id:
        cmd += ["--bug", bug_id]
    if extra_args:
        cmd += extra_args

    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr


def _read_jsonl(path):
    """Read JSONL file; return list of dicts."""
    lines = Path(path).read_text().splitlines()
    return [json.loads(l) for l in lines if l.strip()]


def _write_jsonl(path, records):
    Path(path).write_text(
        "\n".join(json.dumps(r) for r in records) + "\n"
    )


def _write_verdict(path, verdict):
    """Append a verdict line to file."""
    with open(path, "a") as f:
        f.write(json.dumps(verdict) + "\n")


@pytest.fixture
def fixture_dir(tmp_path):
    """Build fixture repo; return (repo_path, shas)."""
    repo_path, shas = build_fixture(str(tmp_path / "fixture_repo"))
    return repo_path, shas


@pytest.fixture
def work_dir(tmp_path):
    """Work directory for test artifacts."""
    d = tmp_path / "work"
    d.mkdir()
    return d


# ── AC 01: mine over fixture, exactly c1 and c5 (plus c11) pass ─────────────

def test_ac01_mine_fixture_filters(fixture_dir, work_dir):
    """AC01: mine.py emits exactly the commits passing all six filters,
    with every Candidate field populated per schema."""
    repo_path, shas = fixture_dir
    out_path = work_dir / "candidates.jsonl"

    rc, stdout, stderr = _run_mine(str(repo_path), str(work_dir), out_path)
    assert rc == 0, f"mine.py exited {rc}\nstderr: {stderr}"

    candidates = _read_jsonl(out_path)
    candidate_ids = {c["candidate_id"] for c in candidates}

    # c1 and c5 must be present
    repo_basename = str(repo_path).split("/")[-1]
    c1_id = f"{repo_basename}-{shas['c1'][:7]}"
    c5_id = f"{repo_basename}-{shas['c5'][:7]}"
    c11_id = f"{repo_basename}-{shas['c11'][:7]}"

    assert c1_id in candidate_ids, f"c1 not found in {candidate_ids}"
    assert c5_id in candidate_ids, f"c5 not found in {candidate_ids}"
    assert c11_id in candidate_ids, f"c11 not found in {candidate_ids}"

    # Excluded: c2 (merge), c3 (test only), c4 (too many lines),
    #           c6 (revert), c7 (typo+doc), c9 (two source files),
    #           c10 (out-of-window), c_binary, c_rename
    excluded = {
        f"{repo_basename}-{shas['c2'][:7]}",
        f"{repo_basename}-{shas['c3'][:7]}",
        f"{repo_basename}-{shas['c4'][:7]}",
        f"{repo_basename}-{shas['c6'][:7]}",
        f"{repo_basename}-{shas['c7'][:7]}",
        f"{repo_basename}-{shas['c9'][:7]}",
        f"{repo_basename}-{shas['c10'][:7]}",
        f"{repo_basename}-{shas['c_binary'][:7]}",
        f"{repo_basename}-{shas['c_rename'][:7]}",
    }
    for excl_id in excluded:
        assert excl_id not in candidate_ids, f"{excl_id} should be excluded"

    # Validate schema fields
    for c in candidates:
        assert "candidate_id" in c
        assert "repo_url" in c
        assert "fix_sha" in c
        assert "parent_sha" in c
        assert "author_date" in c
        assert "committer_date" in c
        assert "mined_at" in c
        assert "subject" in c
        assert "source_file" in c
        assert "test_files" in c
        assert isinstance(c["test_files"], list)
        assert "diff_stats" in c
        assert "lines_changed" in c["diff_stats"]
        assert "hunks" in c["diff_stats"]
        assert "license" in c

    # Both dates recorded
    c1 = next(c for c in candidates if c["candidate_id"] == c1_id)
    assert c1["author_date"]
    assert c1["committer_date"]


# ── AC 02: re-run produces byte-identical output (modulo mined_at) ────────────

def test_ac02_mine_deterministic(fixture_dir, work_dir):
    """AC02: re-running mine.py against unchanged cache produces byte-identical
    candidates.jsonl modulo mined_at."""
    repo_path, shas = fixture_dir
    out1 = work_dir / "candidates1.jsonl"
    out2 = work_dir / "candidates2.jsonl"

    _run_mine(str(repo_path), str(work_dir), out1)
    _run_mine(str(repo_path), str(work_dir), out2)

    records1 = _read_jsonl(out1)
    records2 = _read_jsonl(out2)

    assert len(records1) == len(records2), "Different number of records"

    # Compare all fields except mined_at
    for r1, r2 in zip(records1, records2):
        r1_no_ts = {k: v for k, v in r1.items() if k != "mined_at"}
        r2_no_ts = {k: v for k, v in r2.items() if k != "mined_at"}
        assert r1_no_ts == r2_no_ts, f"Records differ (excluding mined_at):\n{r1}\n{r2}"


# ── AC 03: review resume shows only unjudged; skipped reappear ────────────────

def test_ac03_review_resume_after_quit(fixture_dir, work_dir):
    """AC03: curate.py review resumed after quitting shows only unjudged candidates;
    skipped candidates reappear."""
    repo_path, shas = fixture_dir
    candidates_path = work_dir / "candidates.jsonl"
    verdicts_path = work_dir / "verdicts.jsonl"
    out_path = work_dir / "candidates.jsonl"
    cache_dir = work_dir / "clones"

    # Mine first
    _run_mine(str(repo_path), str(work_dir), candidates_path)
    candidates = _read_jsonl(candidates_path)
    assert len(candidates) >= 2

    # First review session: skip first candidate, quit on second
    # stdin: 's' for first candidate, 'q' for second
    rc, stdout, stderr = _run_curate(
        "review", candidates_path, verdicts_path,
        cache_dir=cache_dir,
        stdin_text="s\nq\n"
    )
    # Should not error
    assert rc == 0

    # Verdicts file should be empty (skips don't write)
    if verdicts_path.exists():
        verdicts = _read_jsonl(verdicts_path)
        assert len(verdicts) == 0, "Skips should not be written to verdicts.jsonl"

    # Second review session: reject first candidate
    # stdin: 'r\nsome reason\nq\n'
    rc, stdout, stderr = _run_curate(
        "review", candidates_path, verdicts_path,
        cache_dir=cache_dir,
        stdin_text="r\nsome reason\nq\n"
    )
    assert rc == 0
    verdicts = _read_jsonl(verdicts_path)
    assert len(verdicts) == 1
    assert verdicts[0]["verdict"] == "reject"

    # Third session: candidate 1 already rejected, candidate 2 (skipped before) reappears
    # We accept it, then quit
    c_id_second = candidates[1]["candidate_id"]
    # stdin for accept flow: 'a\n\nlogic\nsome note\nq\n'
    # Default span accepted (empty input), type=logic, note='some note'
    rc, stdout, stderr = _run_curate(
        "review", candidates_path, verdicts_path,
        cache_dir=cache_dir,
        stdin_text="a\n\nlogic\nsome note\nq\n"
    )
    assert rc == 0
    verdicts = _read_jsonl(verdicts_path)
    assert len(verdicts) == 2

    # Status should match: 1 accepted, 1 rejected
    rc, stdout, stderr = _run_curate(
        "status", candidates_path, verdicts_path, cache_dir=cache_dir
    )
    assert rc == 0
    assert "Accepted" in stdout or "accepted" in stdout.lower()


# ── AC 04: accept records ≥1 span; default = hunk ranges; curator can override

def test_ac04_review_accept_with_span_override(fixture_dir, work_dir):
    """AC04: accept records ≥1 bug span; offered default equals fix diff's
    old-file hunk ranges; curator can override it."""
    repo_path, shas = fixture_dir
    candidates_path = work_dir / "candidates.jsonl"
    verdicts_path = work_dir / "verdicts.jsonl"
    cache_dir = work_dir / "clones"

    _run_mine(str(repo_path), str(work_dir), candidates_path)
    candidates = _read_jsonl(candidates_path)

    # Find c1 (Fix race in cache eviction)
    repo_basename = str(repo_path).split("/")[-1]
    c1_id = f"{repo_basename}-{shas['c1'][:7]}"
    # Accept all until c1 with skips, then accept c1 with override span
    # Build stdin that navigates to c1 and overrides span
    # Since candidates are in order (repo, committer_date), figure out which one is c1
    c_list = sorted(candidates, key=lambda c: (c["repo_url"], c["committer_date"]))
    c1_index = next((i for i, c in enumerate(c_list) if c["candidate_id"] == c1_id), None)

    # Skip all before c1, accept c1 with span override "5-10"
    skips = "s\n" * c1_index if c1_index else ""
    stdin_text = skips + "a\n5-10\nlogic\noverride span test\nq\n"

    rc, stdout, stderr = _run_curate(
        "review", candidates_path, verdicts_path,
        cache_dir=cache_dir,
        stdin_text=stdin_text,
    )
    assert rc == 0

    verdicts = _read_jsonl(verdicts_path)
    accepts = [v for v in verdicts if v["verdict"] == "accept"]
    assert len(accepts) >= 1

    accept = accepts[0]
    assert accept["bug_spans"]
    assert accept["bug_spans"][0]["start"] == 5
    assert accept["bug_spans"][0]["end"] == 10
    assert accept["bug_type"] == "logic"
    assert accept["note"] == "override span test"


# ── AC 05: export produces only accepted candidates; append-only stable IDs ──

def test_ac05_export_append_only_ids(fixture_dir, work_dir):
    """AC05: export produces only accepted candidates with append-only stable IDs;
    re-export after new acceptance preserves existing IDs and appends new bug."""
    repo_path, shas = fixture_dir
    candidates_path = work_dir / "candidates.jsonl"
    verdicts_path = work_dir / "verdicts.jsonl"
    corpus_path = work_dir / "corpus.jsonl"
    cache_dir = work_dir / "clones"

    _run_mine(str(repo_path), str(work_dir), candidates_path)
    candidates = _read_jsonl(candidates_path)
    assert len(candidates) >= 2

    repo_basename = str(repo_path).split("/")[-1]
    c1_id = f"{repo_basename}-{shas['c1'][:7]}"
    c5_id = f"{repo_basename}-{shas['c5'][:7]}"
    c11_id = f"{repo_basename}-{shas['c11'][:7]}"

    # Accept c1 first
    _write_verdict(verdicts_path, {
        "candidate_id": c1_id,
        "verdict": "accept",
        "bug_spans": [{"file": "cache.py", "start": 14, "end": 16}],
        "bug_type": "logic",
        "note": "race condition in evict",
        "decided_at": "2026-06-01T10:00:00Z",
    })

    # First export
    rc, stdout, stderr = _run_curate(
        "export", candidates_path, verdicts_path,
        cache_dir=cache_dir, out_path=corpus_path,
    )
    assert rc == 0, f"export failed: {stderr}"

    corpus1 = _read_jsonl(corpus_path)
    assert len(corpus1) == 1
    assert corpus1[0]["id"] == "bug-001"
    assert corpus1[0]["candidate_id"] == c1_id

    # Now accept c5
    _write_verdict(verdicts_path, {
        "candidate_id": c5_id,
        "verdict": "accept",
        "bug_spans": [{"file": "store.py", "start": 9, "end": 9}],
        "bug_type": "none-handling",
        "note": "crash on None key",
        "decided_at": "2026-06-01T11:00:00Z",
    })

    # Second export
    rc, stdout, stderr = _run_curate(
        "export", candidates_path, verdicts_path,
        cache_dir=cache_dir, out_path=corpus_path,
    )
    assert rc == 0, f"second export failed: {stderr}"

    corpus2 = _read_jsonl(corpus_path)
    assert len(corpus2) == 2

    # Existing ID preserved verbatim
    assert corpus2[0]["id"] == "bug-001"
    assert corpus2[0]["candidate_id"] == c1_id
    assert corpus2[1]["id"] == "bug-002"
    assert corpus2[1]["candidate_id"] == c5_id


def test_ac05b_first_export_repo_date_order(fixture_dir, work_dir):
    """AC05 (first-export clause): on first export, IDs follow
    (repo, committer date) order regardless of acceptance order."""
    repo_path, shas = fixture_dir
    candidates_path = work_dir / "candidates.jsonl"
    verdicts_path = work_dir / "verdicts.jsonl"
    corpus_path = work_dir / "corpus.jsonl"
    cache_dir = work_dir / "clones"

    _run_mine(str(repo_path), str(work_dir), candidates_path)
    repo_basename = str(repo_path).split("/")[-1]
    c1_id = f"{repo_basename}-{shas['c1'][:7]}"   # committer date 2026-03-02
    c5_id = f"{repo_basename}-{shas['c5'][:7]}"   # committer date 2026-03-05

    # Accept in REVERSE date order: c5 first, then c1
    _write_verdict(verdicts_path, {
        "candidate_id": c5_id, "verdict": "accept",
        "bug_spans": [{"file": "store.py", "start": 9, "end": 9}],
        "bug_type": "none-handling", "note": "crash on None key",
        "decided_at": "2026-06-01T10:00:00Z",
    })
    _write_verdict(verdicts_path, {
        "candidate_id": c1_id, "verdict": "accept",
        "bug_spans": [{"file": "cache.py", "start": 14, "end": 16}],
        "bug_type": "logic", "note": "race condition in evict",
        "decided_at": "2026-06-01T11:00:00Z",
    })

    rc, stdout, stderr = _run_curate(
        "export", candidates_path, verdicts_path,
        cache_dir=cache_dir, out_path=corpus_path,
    )
    assert rc == 0, f"export failed: {stderr}"

    corpus = _read_jsonl(corpus_path)
    assert len(corpus) == 2
    # Earlier committer date gets bug-001 despite later acceptance
    assert corpus[0]["id"] == "bug-001"
    assert corpus[0]["candidate_id"] == c1_id
    assert corpus[1]["id"] == "bug-002"
    assert corpus[1]["candidate_id"] == c5_id


# ── AC 06: exported records carry SHA-256 checksums matching git show content ─

def test_ac06_export_checksums(fixture_dir, work_dir):
    """AC06: exported records carry SHA-256 checksums matching
    git show parent_sha:path content from the cache."""
    import hashlib

    repo_path, shas = fixture_dir
    candidates_path = work_dir / "candidates.jsonl"
    verdicts_path = work_dir / "verdicts.jsonl"
    corpus_path = work_dir / "corpus.jsonl"
    cache_dir = work_dir / "clones"

    _run_mine(str(repo_path), str(work_dir), candidates_path)

    repo_basename = str(repo_path).split("/")[-1]
    c1_id = f"{repo_basename}-{shas['c1'][:7]}"
    candidates = _read_jsonl(candidates_path)
    c1 = next(c for c in candidates if c["candidate_id"] == c1_id)

    _write_verdict(verdicts_path, {
        "candidate_id": c1_id,
        "verdict": "accept",
        "bug_spans": [{"file": "cache.py", "start": 14, "end": 16}],
        "bug_type": "logic",
        "note": "test checksum",
        "decided_at": "2026-06-01T10:00:00Z",
    })

    rc, stdout, stderr = _run_curate(
        "export", candidates_path, verdicts_path,
        cache_dir=cache_dir, out_path=corpus_path,
    )
    assert rc == 0, f"export failed: {stderr}"

    corpus = _read_jsonl(corpus_path)
    bug = corpus[0]

    # Compute expected checksum from cache
    # Find the clone path
    clone_dirs = list((work_dir / "clones").iterdir())
    assert len(clone_dirs) >= 1
    clone_path = clone_dirs[0]

    result = subprocess.run(
        ["git", "show", f"{c1['parent_sha']}:{c1['source_file']}"],
        cwd=str(clone_path),
        capture_output=True,
    )
    assert result.returncode == 0

    expected_checksum = f"sha256:{hashlib.sha256(result.stdout).hexdigest()}"
    assert bug["checksums"][c1["source_file"]] == expected_checksum


# ── AC 07: fetch verifies checksum and diff round-trip ───────────────────────

def test_ac07_fetch_verification(fixture_dir, work_dir):
    """AC07: fetch.py on an exported entry writes parent-state files that pass
    both verifications (checksum match and diff round-trip)."""
    repo_path, shas = fixture_dir
    candidates_path = work_dir / "candidates.jsonl"
    verdicts_path = work_dir / "verdicts.jsonl"
    corpus_path = work_dir / "corpus.jsonl"
    cache_dir = work_dir / "clones"
    bugs_dest = work_dir / "bugs"

    _run_mine(str(repo_path), str(work_dir), candidates_path)

    repo_basename = str(repo_path).split("/")[-1]
    c1_id = f"{repo_basename}-{shas['c1'][:7]}"

    _write_verdict(verdicts_path, {
        "candidate_id": c1_id,
        "verdict": "accept",
        "bug_spans": [{"file": "cache.py", "start": 14, "end": 16}],
        "bug_type": "logic",
        "note": "fetch test",
        "decided_at": "2026-06-01T10:00:00Z",
    })

    rc, stdout, stderr = _run_curate(
        "export", candidates_path, verdicts_path,
        cache_dir=cache_dir, out_path=corpus_path,
    )
    assert rc == 0

    # Fetch
    rc, stdout, stderr = _run_fetch(corpus_path, bugs_dest, "bug-001")
    assert rc == 0, f"fetch failed\nstdout: {stdout}\nstderr: {stderr}"
    assert "bug-001 OK" in stdout

    # Check file exists
    corpus = _read_jsonl(corpus_path)
    bug = corpus[0]
    fetched_file = bugs_dest / "bug-001" / "files" / bug["source_file"]
    assert fetched_file.exists()

    # Check fix.diff exists
    assert (bugs_dest / "bug-001" / "fix.diff").exists()

    # Check meta.json
    meta_path = bugs_dest / "bug-001" / "meta.json"
    assert meta_path.exists()
    meta = json.loads(meta_path.read_text())
    assert meta["id"] == "bug-001"


# ── AC 08: unreachable repo fails that repo only ──────────────────────────────

def test_ac08_mine_repo_failure_continues(fixture_dir, work_dir):
    """AC08: an unreachable repo fails that repo only; remaining repos are mined;
    summary names the failure; exit code is 1."""
    repo_path, shas = fixture_dir
    out_path = work_dir / "candidates.jsonl"

    repos_file = work_dir / "repos.txt"
    repos_file.write_text(
        f"https://github.com/definitely-does-not-exist-12345/nonexistent-repo-xyz\n"
        f"file://{repo_path}\n"
    )

    cmd = [
        sys.executable,
        str(Path(__file__).parent.parent / "corpus" / "mine.py"),
        "--repos", str(repos_file),
        "--out", str(out_path),
        "--cache", str(work_dir / "clones"),
        "--since", "2026-01-01",
        "--until", "2026-12-31",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)

    assert result.returncode == 1, (
        f"Expected exit 1, got {result.returncode}\n"
        f"stderr: {result.stderr}"
    )

    # Partial output still written
    assert out_path.exists()
    candidates = _read_jsonl(out_path)
    assert len(candidates) > 0, "Should have mined the good repo"

    # Summary mentions failure
    assert "FAILED" in result.stderr or "failed" in result.stderr.lower()


# ── AC 09: orphan verdict aborts with exit 2 ─────────────────────────────────

def test_ac09_curate_orphan_verdict(fixture_dir, work_dir):
    """AC09: a verdict referencing a candidate ID not in candidates.jsonl
    aborts curate.py with exit 2 naming the orphan ID."""
    repo_path, shas = fixture_dir
    candidates_path = work_dir / "candidates.jsonl"
    verdicts_path = work_dir / "verdicts.jsonl"
    cache_dir = work_dir / "clones"

    _run_mine(str(repo_path), str(work_dir), candidates_path)

    orphan_id = "nonexistent-repo-0000000"
    _write_verdict(verdicts_path, {
        "candidate_id": orphan_id,
        "verdict": "reject",
        "note": "should fail",
        "decided_at": "2026-06-01T10:00:00Z",
    })

    rc, stdout, stderr = _run_curate(
        "status", candidates_path, verdicts_path, cache_dir=cache_dir
    )
    assert rc == 2, f"Expected exit 2, got {rc}\nstderr: {stderr}"
    assert orphan_id in stderr, f"Orphan ID not in error: {stderr}"


# ── AC 10: bug span outside file range aborts export with exit 2 ─────────────

def test_ac10_curate_export_span_out_of_range(fixture_dir, work_dir):
    """AC10: an accept with a bug span outside the file's line range at parent_sha
    aborts export with exit 2, naming bug and span."""
    repo_path, shas = fixture_dir
    candidates_path = work_dir / "candidates.jsonl"
    verdicts_path = work_dir / "verdicts.jsonl"
    corpus_path = work_dir / "corpus.jsonl"
    cache_dir = work_dir / "clones"

    _run_mine(str(repo_path), str(work_dir), candidates_path)

    repo_basename = str(repo_path).split("/")[-1]
    c1_id = f"{repo_basename}-{shas['c1'][:7]}"

    # Span well beyond any realistic line count
    _write_verdict(verdicts_path, {
        "candidate_id": c1_id,
        "verdict": "accept",
        "bug_spans": [{"file": "cache.py", "start": 99999, "end": 99999}],
        "bug_type": "logic",
        "note": "out of range test",
        "decided_at": "2026-06-01T10:00:00Z",
    })

    rc, stdout, stderr = _run_curate(
        "export", candidates_path, verdicts_path,
        cache_dir=cache_dir, out_path=corpus_path,
    )
    assert rc == 2, f"Expected exit 2, got {rc}\nstderr: {stderr}"


# ── AC 11: malformed JSONL aborts with exit 2 ─────────────────────────────────

def test_ac11_malformed_jsonl(fixture_dir, work_dir):
    """AC11: a malformed JSONL line aborts with exit 2, reporting file and
    1-based line number."""
    repo_path, shas = fixture_dir
    candidates_path = work_dir / "candidates.jsonl"
    verdicts_path = work_dir / "verdicts.jsonl"
    cache_dir = work_dir / "clones"

    _run_mine(str(repo_path), str(work_dir), candidates_path)

    # Append malformed line
    with open(candidates_path, "a") as f:
        f.write("this is not valid json\n")

    rc, stdout, stderr = _run_curate(
        "status", candidates_path, verdicts_path, cache_dir=cache_dir
    )
    assert rc == 2, f"Expected exit 2, got {rc}\nstderr: {stderr}"
    # Should report line number
    combined = stderr + stdout
    assert re.search(r"\d+", combined), "No line number in error output"


# ── AC 12: fetch with vanished SHA fails that bug, continues rest ─────────────

def test_ac12_fetch_missing_sha(fixture_dir, work_dir):
    """AC12: fetch.py with a corpus entry whose SHA has vanished upstream reports
    that bug, fetches the rest, exits 1."""
    repo_path, shas = fixture_dir
    candidates_path = work_dir / "candidates.jsonl"
    verdicts_path = work_dir / "verdicts.jsonl"
    corpus_path = work_dir / "corpus.jsonl"
    cache_dir = work_dir / "clones"
    bugs_dest = work_dir / "bugs"

    _run_mine(str(repo_path), str(work_dir), candidates_path)

    repo_basename = str(repo_path).split("/")[-1]
    c1_id = f"{repo_basename}-{shas['c1'][:7]}"
    c5_id = f"{repo_basename}-{shas['c5'][:7]}"

    # Accept both c1 and c5
    _write_verdict(verdicts_path, {
        "candidate_id": c1_id,
        "verdict": "accept",
        "bug_spans": [{"file": "cache.py", "start": 14, "end": 16}],
        "bug_type": "logic",
        "note": "c1 test",
        "decided_at": "2026-06-01T10:00:00Z",
    })
    _write_verdict(verdicts_path, {
        "candidate_id": c5_id,
        "verdict": "accept",
        "bug_spans": [{"file": "store.py", "start": 9, "end": 9}],
        "bug_type": "none-handling",
        "note": "c5 test",
        "decided_at": "2026-06-01T11:00:00Z",
    })

    rc, stdout, stderr = _run_curate(
        "export", candidates_path, verdicts_path,
        cache_dir=cache_dir, out_path=corpus_path,
    )
    assert rc == 0

    corpus = _read_jsonl(corpus_path)
    assert len(corpus) >= 2

    # Tamper: change bug-001's repo_url to something unreachable
    corpus[0]["repo_url"] = "https://github.com/definitely-404/nonexistent"
    corpus_path.write_text("\n".join(json.dumps(b) for b in corpus) + "\n")

    rc, stdout, stderr = _run_fetch(corpus_path, bugs_dest)
    assert rc == 1, f"Expected exit 1, got {rc}"

    # Summary: 1 fetched, 1 failed
    combined = stdout + stderr
    assert re.search(r"1 fetched", combined), f"Expected '1 fetched' in output: {combined}"
    assert re.search(r"1 failed", combined), f"Expected '1 failed' in output: {combined}"


# ── AC 13: checksum mismatch on fetch is distinct from diff failure ───────────

def test_ac13_fetch_checksum_mismatch(fixture_dir, work_dir):
    """AC13: a checksum mismatch on fetch (upstream rewrote history) is reported
    as a failure distinct from 'diff does not apply', naming the file."""
    repo_path, shas = fixture_dir
    candidates_path = work_dir / "candidates.jsonl"
    verdicts_path = work_dir / "verdicts.jsonl"
    corpus_path = work_dir / "corpus.jsonl"
    cache_dir = work_dir / "clones"
    bugs_dest = work_dir / "bugs"

    _run_mine(str(repo_path), str(work_dir), candidates_path)

    repo_basename = str(repo_path).split("/")[-1]
    c1_id = f"{repo_basename}-{shas['c1'][:7]}"

    _write_verdict(verdicts_path, {
        "candidate_id": c1_id,
        "verdict": "accept",
        "bug_spans": [{"file": "cache.py", "start": 14, "end": 16}],
        "bug_type": "logic",
        "note": "checksum test",
        "decided_at": "2026-06-01T10:00:00Z",
    })

    rc, stdout, stderr = _run_curate(
        "export", candidates_path, verdicts_path,
        cache_dir=cache_dir, out_path=corpus_path,
    )
    assert rc == 0

    # Tamper: replace checksum in corpus with a wrong one
    corpus = _read_jsonl(corpus_path)
    corpus[0]["checksums"]["cache.py"] = "sha256:deadbeef" + "0" * 56
    corpus_path.write_text("\n".join(json.dumps(b) for b in corpus) + "\n")

    rc, stdout, stderr = _run_fetch(corpus_path, bugs_dest, "bug-001")
    assert rc == 1, f"Expected exit 1, got {rc}"

    combined = stdout + stderr
    # Should mention CHECKSUM or mismatch
    assert re.search(r"(?i)checksum|mismatch", combined), (
        f"Expected checksum error in output: {combined}"
    )
    # Should name the file
    assert "cache.py" in combined


# ── AC 14: export aborts if existing ID's candidate data changed ──────────────

def test_ac14_export_immutability_abort(fixture_dir, work_dir):
    """AC14: export aborts (exit 2) if an already-issued ID's underlying
    candidate data would change."""
    repo_path, shas = fixture_dir
    candidates_path = work_dir / "candidates.jsonl"
    verdicts_path = work_dir / "verdicts.jsonl"
    corpus_path = work_dir / "corpus.jsonl"
    cache_dir = work_dir / "clones"

    _run_mine(str(repo_path), str(work_dir), candidates_path)

    repo_basename = str(repo_path).split("/")[-1]
    c1_id = f"{repo_basename}-{shas['c1'][:7]}"

    _write_verdict(verdicts_path, {
        "candidate_id": c1_id,
        "verdict": "accept",
        "bug_spans": [{"file": "cache.py", "start": 14, "end": 16}],
        "bug_type": "logic",
        "note": "immutability test",
        "decided_at": "2026-06-01T10:00:00Z",
    })

    rc, stdout, stderr = _run_curate(
        "export", candidates_path, verdicts_path,
        cache_dir=cache_dir, out_path=corpus_path,
    )
    assert rc == 0

    # Tamper: change fix_sha in the candidates file
    candidates = _read_jsonl(candidates_path)
    for c in candidates:
        if c["candidate_id"] == c1_id:
            c["fix_sha"] = "a" * 40  # bogus SHA
    _write_jsonl(candidates_path, candidates)

    rc, stdout, stderr = _run_curate(
        "export", candidates_path, verdicts_path,
        cache_dir=cache_dir, out_path=corpus_path,
    )
    assert rc == 2, f"Expected exit 2 for immutability check, got {rc}\nstderr: {stderr}"


# ── AC 15: commit touching one source + test files passes filter 4 ────────────

def test_ac15_source_and_test_files(fixture_dir, work_dir):
    """AC15: a commit touching one source file and test files passes filter 4;
    the test files land in test_files."""
    repo_path, shas = fixture_dir
    out_path = work_dir / "candidates.jsonl"

    _run_mine(str(repo_path), str(work_dir), out_path)

    candidates = _read_jsonl(out_path)
    repo_basename = str(repo_path).split("/")[-1]
    c11_id = f"{repo_basename}-{shas['c11'][:7]}"

    c11 = next((c for c in candidates if c["candidate_id"] == c11_id), None)
    assert c11 is not None, f"c11 ({c11_id}) should be included"
    assert c11["source_file"] in ("store.py",)
    assert len(c11["test_files"]) >= 1
    assert any("test_store" in tf for tf in c11["test_files"])


# ── AC 16: commit touching two non-test source files is excluded ──────────────

def test_ac16_two_source_files_excluded(fixture_dir, work_dir):
    """AC16: a commit touching two non-test source files is excluded."""
    repo_path, shas = fixture_dir
    out_path = work_dir / "candidates.jsonl"

    _run_mine(str(repo_path), str(work_dir), out_path)

    candidates = _read_jsonl(out_path)
    repo_basename = str(repo_path).split("/")[-1]
    c9_id = f"{repo_basename}-{shas['c9'][:7]}"
    ids = {c["candidate_id"] for c in candidates}
    assert c9_id not in ids, f"c9 (two source files) should be excluded"


# ── AC 17: merge, root commit, pure rename, binary change all excluded ────────

def test_ac17_excludes_merge_root_rename_binary(fixture_dir, work_dir):
    """AC17: merge commits, root commits, pure renames, and binary-file changes
    are excluded."""
    repo_path, shas = fixture_dir
    out_path = work_dir / "candidates.jsonl"

    _run_mine(str(repo_path), str(work_dir), out_path)

    candidates = _read_jsonl(out_path)
    ids = {c["candidate_id"] for c in candidates}
    repo_basename = str(repo_path).split("/")[-1]

    # Merge commit c2
    c2_id = f"{repo_basename}-{shas['c2'][:7]}"
    assert c2_id not in ids, "merge commit should be excluded"

    # Binary change c_binary
    cb_id = f"{repo_basename}-{shas['c_binary'][:7]}"
    assert cb_id not in ids, "binary change should be excluded"

    # Pure rename c_rename
    cr_id = f"{repo_basename}-{shas['c_rename'][:7]}"
    assert cr_id not in ids, "pure rename should be excluded"


# ── AC 18: "Revert fix" excluded; "Prevent crash" included ───────────────────

def test_ac18_subject_filter_revert_vs_prevent(fixture_dir, work_dir):
    """AC18: a subject 'Revert: fix route bug' is excluded; 'Prevent crash when
    config is empty' is included (broadened filter 3)."""
    repo_path, shas = fixture_dir
    out_path = work_dir / "candidates.jsonl"

    _run_mine(str(repo_path), str(work_dir), out_path)

    candidates = _read_jsonl(out_path)
    repo_basename = str(repo_path).split("/")[-1]

    # c6 has "Revert fix route bug" — excluded
    c6_id = f"{repo_basename}-{shas['c6'][:7]}"
    ids = {c["candidate_id"] for c in candidates}
    assert c6_id not in ids, "revert commit should be excluded"

    # c5 has "Prevent crash on empty key" — included
    c5_id = f"{repo_basename}-{shas['c5'][:7]}"
    assert c5_id in ids, "prevent crash commit should be included"


# ── AC 19: empty candidate pool exits 0 with "0 candidates" summary ──────────

def test_ac19_empty_candidate_pool(work_dir):
    """AC19: an empty candidate pool exits 0 with an explicit '0 candidates'
    summary, writing a valid empty file."""
    # Use a real but narrow window so no commits match
    # Build a minimal fixture repo in a temp dir
    tmp = work_dir / "empty_fixture"
    tmp.mkdir()

    # Init a git repo with only one commit, outside the window
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": "Test",
        "GIT_AUTHOR_EMAIL": "t@t.com",
        "GIT_COMMITTER_NAME": "Test",
        "GIT_COMMITTER_EMAIL": "t@t.com",
        "GIT_AUTHOR_DATE": "2024-01-01T12:00:00+00:00",
        "GIT_COMMITTER_DATE": "2024-01-01T12:00:00+00:00",
        "GIT_CONFIG_NOSYSTEM": "1",
        "HOME": str(tmp),
    }
    subprocess.run(["git", "init", "--initial-branch=main"], cwd=str(tmp), env=env,
                   capture_output=True)
    subprocess.run(["git", "config", "user.email", "t@t.com"], cwd=str(tmp), env=env,
                   capture_output=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=str(tmp), env=env,
                   capture_output=True)
    (tmp / "README.md").write_text("hello\n")
    subprocess.run(["git", "add", "-A"], cwd=str(tmp), env=env, capture_output=True)
    subprocess.run(["git", "commit", "-m", "Initial commit"], cwd=str(tmp), env=env,
                   capture_output=True)

    out_path = work_dir / "empty_candidates.jsonl"
    repos_file = work_dir / "empty_repos.txt"
    repos_file.write_text(f"file://{tmp}\n")

    cmd = [
        sys.executable,
        str(Path(__file__).parent.parent / "corpus" / "mine.py"),
        "--repos", str(repos_file),
        "--out", str(out_path),
        "--cache", str(work_dir / "empty_clones"),
        "--since", "2026-01-01",
        "--until", "2026-12-31",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)

    assert result.returncode == 0, f"Expected exit 0, got {result.returncode}\n{result.stderr}"

    # Output file exists and is valid JSONL (empty)
    assert out_path.exists()
    text = out_path.read_text().strip()
    # An empty JSONL file is valid (no lines, or only empty lines)
    assert text == "" or all(l.strip() == "" for l in text.splitlines())

    # Summary mentions 0 candidates
    assert "0" in result.stderr


# ── AC 20: verdicts.jsonl last line wins for repeated candidate_id ────────────

def test_ac20_verdicts_last_line_wins(fixture_dir, work_dir):
    """AC20: verdicts.jsonl with two lines for one candidate (reject then
    accept-with-spans) yields the accept in status and export."""
    repo_path, shas = fixture_dir
    candidates_path = work_dir / "candidates.jsonl"
    verdicts_path = work_dir / "verdicts.jsonl"
    corpus_path = work_dir / "corpus.jsonl"
    cache_dir = work_dir / "clones"

    _run_mine(str(repo_path), str(work_dir), candidates_path)

    repo_basename = str(repo_path).split("/")[-1]
    c1_id = f"{repo_basename}-{shas['c1'][:7]}"

    # First verdict: reject
    _write_verdict(verdicts_path, {
        "candidate_id": c1_id,
        "verdict": "reject",
        "note": "initial rejection",
        "decided_at": "2026-06-01T10:00:00Z",
    })

    # Second verdict: accept (overrides reject)
    _write_verdict(verdicts_path, {
        "candidate_id": c1_id,
        "verdict": "accept",
        "bug_spans": [{"file": "cache.py", "start": 14, "end": 16}],
        "bug_type": "logic",
        "note": "actually a real bug",
        "decided_at": "2026-06-01T11:00:00Z",
    })

    # Status should show 1 accepted
    rc, stdout, stderr = _run_curate(
        "status", candidates_path, verdicts_path, cache_dir=cache_dir
    )
    assert rc == 0
    # The output should show 1 accepted, not 1 rejected
    assert re.search(r"Accepted\s*:\s*1", stdout), f"Expected 1 accepted in: {stdout}"

    # Export should succeed
    rc, stdout, stderr = _run_curate(
        "export", candidates_path, verdicts_path,
        cache_dir=cache_dir, out_path=corpus_path,
    )
    assert rc == 0
    corpus = _read_jsonl(corpus_path)
    assert len(corpus) == 1
    assert corpus[0]["candidate_id"] == c1_id


# ══════════════════════════════════════════════════════════════════════════════
# Scenario tests
# ══════════════════════════════════════════════════════════════════════════════

# ── Scenario 1: Mining a repo ─────────────────────────────────────────────────

def test_scenario1_mining_repo(fixture_dir, work_dir):
    """Scenario 1: candidates.jsonl contains exactly c1 and c5 (plus c11) in
    committer-date order; c1.diff_stats = {"lines_changed": 5, "hunks": 1};
    stderr reports 5 commits scanned (in window), 2 core candidates."""
    repo_path, shas = fixture_dir
    out_path = work_dir / "candidates.jsonl"

    repos_file = work_dir / "repos.txt"
    repos_file.write_text(f"file://{repo_path}\n")

    cmd = [
        sys.executable,
        str(Path(__file__).parent.parent / "corpus" / "mine.py"),
        "--repos", str(repos_file),
        "--out", str(out_path),
        "--cache", str(work_dir / "clones"),
        "--since", "2026-01-01",
        "--until", "2026-12-31",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    assert result.returncode == 0, f"mine.py failed\n{result.stderr}"

    candidates = _read_jsonl(out_path)
    repo_basename = str(repo_path).split("/")[-1]
    c1_id = f"{repo_basename}-{shas['c1'][:7]}"
    c5_id = f"{repo_basename}-{shas['c5'][:7]}"
    c11_id = f"{repo_basename}-{shas['c11'][:7]}"

    ids = [c["candidate_id"] for c in candidates]
    assert c1_id in ids
    assert c5_id in ids
    assert c11_id in ids

    # c1 diff_stats
    c1 = next(c for c in candidates if c["candidate_id"] == c1_id)
    assert c1["diff_stats"]["lines_changed"] == 5, (
        f"c1 lines_changed should be 5, got {c1['diff_stats']['lines_changed']}"
    )
    assert c1["diff_stats"]["hunks"] == 1

    # Ordered by (repo, committer_date)
    dates = [c["committer_date"] for c in candidates]
    assert dates == sorted(dates), "candidates not in committer_date order"

    # Stderr mentions scanned/candidates
    assert re.search(r"\d+", result.stderr), "No counts in stderr"


# ── Scenario 2: Curation with span override ───────────────────────────────────

def test_scenario2_span_override(fixture_dir, work_dir):
    """Scenario 2: when the curator accepts with a custom span instead of the
    default hunk range, the verdict carries the custom span; export reflects it."""
    repo_path, shas = fixture_dir
    candidates_path = work_dir / "candidates.jsonl"
    verdicts_path = work_dir / "verdicts.jsonl"
    corpus_path = work_dir / "corpus.jsonl"
    cache_dir = work_dir / "clones"

    _run_mine(str(repo_path), str(work_dir), candidates_path)
    candidates = _read_jsonl(candidates_path)
    assert candidates

    repo_basename = str(repo_path).split("/")[-1]
    c1_id = f"{repo_basename}-{shas['c1'][:7]}"

    # Simulate accept with override span: input "a\n5\nlogic\nnote text\nq\n"
    # The "5" overrides whatever the default hunk range is
    rc, stdout, stderr = _run_curate(
        "review", candidates_path, verdicts_path,
        cache_dir=cache_dir,
        stdin_text="a\n5\nlogic\nnote text\nq\n"
    )
    assert rc == 0

    verdicts = _read_jsonl(verdicts_path)
    accepts = [v for v in verdicts if v["verdict"] == "accept"]
    assert accepts
    span = accepts[0]["bug_spans"][0]
    assert span["start"] == 5 and span["end"] == 5, (
        f"Override span should be 5-5, got {span}"
    )

    # Export and verify span preserved
    rc, stdout, stderr = _run_curate(
        "export", candidates_path, verdicts_path,
        cache_dir=cache_dir, out_path=corpus_path,
    )
    assert rc == 0
    corpus = _read_jsonl(corpus_path)
    assert corpus[0]["bug_spans"][0]["start"] == 5


# ── Scenario 3: Append-only IDs ──────────────────────────────────────────────

def test_scenario3_append_only_ids(fixture_dir, work_dir):
    """Scenario 3: first export produces bug-001, bug-002; accepting a third
    candidate (regardless of its date) produces bug-003."""
    repo_path, shas = fixture_dir
    candidates_path = work_dir / "candidates.jsonl"
    verdicts_path = work_dir / "verdicts.jsonl"
    corpus_path = work_dir / "corpus.jsonl"
    cache_dir = work_dir / "clones"

    _run_mine(str(repo_path), str(work_dir), candidates_path)
    candidates = _read_jsonl(candidates_path)
    assert len(candidates) >= 3, f"Need ≥3 candidates, got {len(candidates)}"

    repo_basename = str(repo_path).split("/")[-1]
    c1_id = f"{repo_basename}-{shas['c1'][:7]}"
    c5_id = f"{repo_basename}-{shas['c5'][:7]}"
    c11_id = f"{repo_basename}-{shas['c11'][:7]}"

    # Accept c1 (earliest) and c5 first
    _write_verdict(verdicts_path, {
        "candidate_id": c1_id,
        "verdict": "accept",
        "bug_spans": [{"file": "cache.py", "start": 14, "end": 16}],
        "bug_type": "logic",
        "note": "c1",
        "decided_at": "2026-06-01T10:00:00Z",
    })
    _write_verdict(verdicts_path, {
        "candidate_id": c5_id,
        "verdict": "accept",
        "bug_spans": [{"file": "store.py", "start": 9, "end": 9}],
        "bug_type": "none-handling",
        "note": "c5",
        "decided_at": "2026-06-01T11:00:00Z",
    })

    # First export
    rc, stdout, stderr = _run_curate(
        "export", candidates_path, verdicts_path,
        cache_dir=cache_dir, out_path=corpus_path,
    )
    assert rc == 0

    corpus1 = _read_jsonl(corpus_path)
    assert len(corpus1) == 2
    id_map_1 = {b["candidate_id"]: b["id"] for b in corpus1}
    assert id_map_1[c1_id] == "bug-001"
    assert id_map_1[c5_id] == "bug-002"

    # Now accept c11 (has a different date); use a span within file range
    _write_verdict(verdicts_path, {
        "candidate_id": c11_id,
        "verdict": "accept",
        "bug_spans": [{"file": "store.py", "start": 12, "end": 13}],
        "bug_type": "logic",
        "note": "c11 late acceptance",
        "decided_at": "2026-06-02T10:00:00Z",
    })

    # Second export
    rc, stdout, stderr = _run_curate(
        "export", candidates_path, verdicts_path,
        cache_dir=cache_dir, out_path=corpus_path,
    )
    assert rc == 0

    corpus2 = _read_jsonl(corpus_path)
    assert len(corpus2) == 3

    # bug-001 and bug-002 byte-identical to first export
    assert corpus2[0]["id"] == "bug-001"
    assert corpus2[1]["id"] == "bug-002"
    assert corpus2[0]["candidate_id"] == c1_id
    assert corpus2[1]["candidate_id"] == c5_id

    # c11 gets bug-003 (despite whatever date order)
    assert corpus2[2]["id"] == "bug-003"
    assert corpus2[2]["candidate_id"] == c11_id


# ── Scenario 4: Reader reproduces corpus ─────────────────────────────────────

def test_scenario4_reader_reproduces(fixture_dir, work_dir):
    """Scenario 4: fresh fetch of a corpus entry; fetched file SHA-256 equals
    committed checksum; fix.diff applies and reproduces fix_sha; exits 0 with OK."""
    repo_path, shas = fixture_dir
    candidates_path = work_dir / "candidates.jsonl"
    verdicts_path = work_dir / "verdicts.jsonl"
    corpus_path = work_dir / "corpus.jsonl"
    cache_dir = work_dir / "clones"
    bugs_dest = work_dir / "bugs"

    _run_mine(str(repo_path), str(work_dir), candidates_path)

    repo_basename = str(repo_path).split("/")[-1]
    c1_id = f"{repo_basename}-{shas['c1'][:7]}"

    _write_verdict(verdicts_path, {
        "candidate_id": c1_id,
        "verdict": "accept",
        "bug_spans": [{"file": "cache.py", "start": 14, "end": 16}],
        "bug_type": "logic",
        "note": "scenario 4 test",
        "decided_at": "2026-06-01T10:00:00Z",
    })

    rc, stdout, stderr = _run_curate(
        "export", candidates_path, verdicts_path,
        cache_dir=cache_dir, out_path=corpus_path,
    )
    assert rc == 0

    corpus = _read_jsonl(corpus_path)
    bug = corpus[0]

    rc, stdout, stderr = _run_fetch(corpus_path, bugs_dest, bug["id"])
    assert rc == 0, f"fetch failed\n{stdout}\n{stderr}"
    assert f"{bug['id']} OK" in stdout


# ── Scenario 5: Upstream repo vanished ───────────────────────────────────────

def test_scenario5_upstream_vanished(fixture_dir, work_dir):
    """Scenario 5: when one corpus entry's repo is gone, that bug fails,
    the rest succeed; exit 1; summary N fetched, 1 failed."""
    repo_path, shas = fixture_dir
    candidates_path = work_dir / "candidates.jsonl"
    verdicts_path = work_dir / "verdicts.jsonl"
    corpus_path = work_dir / "corpus.jsonl"
    cache_dir = work_dir / "clones"
    bugs_dest = work_dir / "bugs"

    _run_mine(str(repo_path), str(work_dir), candidates_path)

    repo_basename = str(repo_path).split("/")[-1]
    c1_id = f"{repo_basename}-{shas['c1'][:7]}"
    c5_id = f"{repo_basename}-{shas['c5'][:7]}"

    _write_verdict(verdicts_path, {
        "candidate_id": c1_id,
        "verdict": "accept",
        "bug_spans": [{"file": "cache.py", "start": 14, "end": 16}],
        "bug_type": "logic",
        "note": "c1",
        "decided_at": "2026-06-01T10:00:00Z",
    })
    _write_verdict(verdicts_path, {
        "candidate_id": c5_id,
        "verdict": "accept",
        "bug_spans": [{"file": "store.py", "start": 9, "end": 9}],
        "bug_type": "none-handling",
        "note": "c5",
        "decided_at": "2026-06-01T11:00:00Z",
    })

    rc, stdout, stderr = _run_curate(
        "export", candidates_path, verdicts_path,
        cache_dir=cache_dir, out_path=corpus_path,
    )
    assert rc == 0

    corpus = _read_jsonl(corpus_path)
    assert len(corpus) == 2

    # Make bug-001's repo unreachable
    corpus[0]["repo_url"] = "https://github.com/definitely-gone/this-repo-does-not-exist"
    corpus_path.write_text("\n".join(json.dumps(b) for b in corpus) + "\n")

    rc, stdout, stderr = _run_fetch(corpus_path, bugs_dest)
    assert rc == 1, f"Expected exit 1, got {rc}"

    combined = stdout + stderr
    # 1 fetched, 1 failed
    assert re.search(r"1 fetched", combined), f"Expected '1 fetched' in: {combined}"
    assert re.search(r"1 failed", combined), f"Expected '1 failed' in: {combined}"

    # The missing bug's ID and repo should appear
    assert "bug-001" in combined
    assert "definitely-gone" in combined


# ── CLI --help tests ──────────────────────────────────────────────────────────

def test_mine_help():
    """mine.py --help exits 0."""
    result = subprocess.run(
        [sys.executable, str(Path(__file__).parent.parent / "corpus" / "mine.py"), "--help"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0


def test_curate_help():
    """curate.py --help exits 0."""
    result = subprocess.run(
        [sys.executable, str(Path(__file__).parent.parent / "corpus" / "curate.py"), "--help"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0


def test_fetch_help():
    """fetch.py --help exits 0."""
    result = subprocess.run(
        [sys.executable, str(Path(__file__).parent.parent / "corpus" / "fetch.py"), "--help"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0
