"""Mine OSS Python repositories for candidate bug-fix commits.

Scans each repo's history for commits passing the six mechanical filters
(non-merge, date window, subject regex, single source file, size limits,
file-existence check) and emits one Candidate record per surviving commit.

Usage
-----
    python corpus/mine.py --repos corpus/repos.txt \\
                          --out corpus/candidates.jsonl \\
                          --cache cache/repos \\
                          [--since 2026-01-01] [--until 2026-06-01] \\
                          [--max-lines 15] [--max-hunks 3]

Exit codes
----------
    0  success (even if 0 candidates)
    1  one or more repos failed to clone/fetch (partial output still written)
    2  repos file missing / empty
"""

import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

# ── Subject regex (filter 3) ─────────────────────────────────────────────────
_SUBJECT_INCLUDE = re.compile(
    r"(?i)\b(fix(es|ed)?|bug|crash|regression|incorrect|wrong|broken|off[- ]by[- ]one)\b"
)
# "revert" alone excludes; "typo" near "doc/comment/readme" excludes
_SUBJECT_EXCLUDE = re.compile(
    r"(?i)(\brevert\b|\btypo\b.*\b(doc|comment|readme)\b)"
)

# ── Source / test file classification ────────────────────────────────────────
_TEST_PATH = re.compile(
    r"(^|/)tests?/|_test\.py$|^test_|conftest\.py$|setup\.py$"
)


def _is_python(path: str) -> bool:
    return path.endswith(".py")


def _is_test(path: str) -> bool:
    return _TEST_PATH.search(path) is not None


def _is_source(path: str) -> bool:
    return _is_python(path) and not _is_test(path)


# ── Git helpers ───────────────────────────────────────────────────────────────

def _git(args, cwd, check=True, text=True):
    """Run git in cwd; return CompletedProcess."""
    # errors="replace": real repo histories contain non-UTF-8 commit
    # metadata (e.g. latin-1 author names); subjects are only regex-matched
    # and displayed, so replacement characters are acceptable.
    result = subprocess.run(
        ["git"] + args,
        cwd=str(cwd),
        capture_output=True,
        text=text,
        errors="replace" if text else None,
    )
    if check and result.returncode != 0:
        raise subprocess.CalledProcessError(
            result.returncode, ["git"] + args,
            result.stdout, result.stderr,
        )
    return result


def _get_or_update_clone(repo_url: str, cache_dir: Path) -> Path:
    """Clone repo if not present, else fetch. Return clone path."""
    # Derive a safe directory name from the URL
    safe_name = re.sub(r"[^a-zA-Z0-9_.-]", "_", repo_url.split("://")[-1])
    # Resolve to an absolute path: the clone target is passed as a string to
    # git running with cwd=cache_dir, so a relative cache dir (e.g.
    # "cache/repos") would otherwise resolve relative to itself and double.
    cache_dir = cache_dir.resolve()
    cache_dir.mkdir(parents=True, exist_ok=True)
    clone_path = cache_dir / safe_name
    if clone_path.exists():
        _git(["fetch", "--all", "--quiet"], cwd=clone_path)
    else:
        # Use partial clone to avoid fetching all blobs upfront
        _git(
            ["clone", "--filter=blob:none", "--quiet", repo_url, str(clone_path)],
            cwd=cache_dir,
        )
    return clone_path


def _repo_basename(repo_url: str) -> str:
    """Return the repo's basename (last path segment, no .git)."""
    base = repo_url.rstrip("/").split("/")[-1]
    if base.endswith(".git"):
        base = base[:-4]
    return base


def _log_commits(clone_path: Path) -> list[dict]:
    """Return commit records (sha, parents, author_date, committer_date, subject).

    Enumerates ALL commits with no date pruning: git log --after/--before
    prunes traversal on committer date, and non-monotonic committer dates
    (rebases, imports) can hide in-window commits behind out-of-window ones.
    The date window is applied in Python (_mine_repo, filter 2).
    """
    # NUL-separated fields; %aI/%cI are strict-ISO author/committer dates
    fmt = "%H%x00%P%x00%aI%x00%cI%x00%s"
    result = _git(
        ["log", "--all", "--format=" + fmt],
        cwd=clone_path,
    )
    commits = []
    for line in result.stdout.splitlines():
        if not line.strip():
            continue
        parts = line.split("\x00")
        if len(parts) != 5:
            continue
        sha, parents_str, author_date_raw, committer_date_raw, subject = parts
        commits.append(
            {
                "sha": sha.strip(),
                "parents": parents_str.strip().split() if parents_str.strip() else [],
                "author_date_raw": author_date_raw.strip(),
                "committer_date_raw": committer_date_raw.strip(),
                "subject": subject.strip(),
            }
        )
    return commits


def _utc_date(iso_datetime: str) -> str | None:
    """Convert a strict-ISO datetime (with offset) to its UTC calendar date.

    Returns None for unparseable dates. Git tolerates corrupt timezone
    offsets in old commits (observed in the wild: "+518:00" in a 2011
    psf/requests commit); such commits are skipped by the caller rather
    than failing the whole repo.
    """
    try:
        dt = datetime.datetime.fromisoformat(iso_datetime)
    except ValueError:
        return None
    return dt.astimezone(datetime.timezone.utc).date().isoformat()


_HUNK_HEADER = re.compile(r"^@@ -\d+(?:,(\d+))? \+\d+(?:,(\d+))? @@")


def _parse_diff_for_file(clone_path: Path, sha: str, file_path: str):
    """Return (lines_changed, hunks, is_new_file, is_pure_rename, is_binary)
    for a specific file in a commit diff vs its first parent.

    Hunks are parsed statefully: '+++'/'---' are treated as file headers only
    outside hunk bodies; inside a hunk, body lines are consumed according to
    the hunk header's old/new line counts, so real code lines starting with
    '++' or '--' (e.g. a removed line whose content begins with '--') are
    counted correctly.
    """
    result = _git(
        ["diff", "-p", "--no-color", f"{sha}^..{sha}", "--", file_path],
        cwd=clone_path,
    )
    diff_text = result.stdout

    # Binary detection
    if re.search(r"^Binary files", diff_text, re.MULTILINE):
        return None, None, False, False, True

    # New file detection (no parent)
    is_new_file = bool(re.search(r"^new file mode", diff_text, re.MULTILINE))

    # Pure rename: diff header shows rename with no content changes
    is_pure_rename = bool(
        re.search(r"^similarity index 100%", diff_text, re.MULTILINE)
    )

    if is_new_file or is_pure_rename:
        return None, None, is_new_file, is_pure_rename, False

    # Stateful hunk walk: consume exactly the line counts each header declares
    lines = diff_text.splitlines()
    hunks = 0
    added = 0
    removed = 0
    i = 0
    n = len(lines)
    while i < n:
        m = _HUNK_HEADER.match(lines[i])
        if not m:
            i += 1
            continue
        hunks += 1
        old_left = int(m.group(1)) if m.group(1) is not None else 1
        new_left = int(m.group(2)) if m.group(2) is not None else 1
        i += 1
        while i < n and (old_left > 0 or new_left > 0):
            body = lines[i]
            if body.startswith("+"):
                added += 1
                new_left -= 1
            elif body.startswith("-"):
                removed += 1
                old_left -= 1
            elif body.startswith("\\"):
                pass  # "\ No newline at end of file" marker
            else:
                # context line (leading space, or empty for blank context)
                old_left -= 1
                new_left -= 1
            i += 1

    return added + removed, hunks, False, False, False


def _get_all_changed_files(clone_path: Path, sha: str):
    """Return list of (path, status) for all files changed in commit."""
    result = _git(
        ["diff-tree", "--no-commit-id", "-r", "--name-status", sha],
        cwd=clone_path,
    )
    files = []
    for line in result.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        # Handle rename: "R100\told\tnew"
        parts = line.split("\t")
        if parts[0].startswith("R"):
            # Renamed file: record new name with status R
            files.append((parts[-1], "R"))
        else:
            status, path = parts[0], parts[1]
            files.append((path, status))
    return files


def _get_license(clone_path: Path) -> str:
    """Best-effort license detection from common license files."""
    for name in ["LICENSE", "LICENSE.txt", "LICENSE.md", "COPYING"]:
        p = clone_path / name
        if p.exists():
            try:
                text = p.read_text(errors="replace").upper()
                if "MIT" in text:
                    return "MIT"
                if "APACHE" in text:
                    return "Apache-2.0"
                if "BSD" in text:
                    return "BSD"
                if "GPL" in text:
                    return "GPL"
                return "Unknown"
            except OSError:
                pass
    return "Unknown"


def _file_exists_at(clone_path: Path, sha: str, file_path: str) -> bool:
    """Return True if file_path exists in the tree at sha."""
    result = _git(
        ["ls-tree", "--name-only", sha, file_path],
        cwd=clone_path,
        check=False,
    )
    return bool(result.stdout.strip())


def _near_miss_subjects(subjects: list[str]) -> dict[str, int]:
    """Count subjects that almost matched filter 3 (include minus exclude)."""
    # These are subjects that contain no filter words but have common near-miss patterns
    near_miss_patterns = [
        ("handle", re.compile(r"(?i)\bhandle\b")),
        ("prevent", re.compile(r"(?i)\bprevent\b")),
        ("avoid", re.compile(r"(?i)\bavoid\b")),
        ("patch", re.compile(r"(?i)\bpatch\b")),
        ("resolve", re.compile(r"(?i)\bresolve\b")),
    ]
    counts = {}
    for label, pat in near_miss_patterns:
        count = sum(
            1 for s in subjects
            if pat.search(s) and not _SUBJECT_INCLUDE.search(s)
        )
        if count:
            counts[label] = count
    return counts


def _mine_repo(
    repo_url: str,
    clone_path: Path,
    since: str,
    until: str,
    max_lines: int,
    max_hunks: int,
    mined_at: str,
) -> tuple[list[dict], dict]:
    """Mine one repo. Return (candidates, stats)."""
    license_str = _get_license(clone_path)
    repo_basename = _repo_basename(repo_url)

    commits = _log_commits(clone_path)

    candidates = []
    total_scanned = 0
    all_subjects = []

    for commit in commits:
        total_scanned += 1
        sha = commit["sha"]
        parents = commit["parents"]
        subject = commit["subject"]
        author_date = _utc_date(commit["author_date_raw"])
        committer_date = _utc_date(commit["committer_date_raw"])
        all_subjects.append(subject)

        # Unparseable dates (corrupt timezone offsets in old commits): skip.
        if author_date is None or committer_date is None:
            continue

        # Filter 1: non-merge (exactly one parent)
        if len(parents) != 1:
            continue

        parent_sha = parents[0]

        # Filter 2: committer-date window, inclusive, compared as UTC dates.
        # Applied here rather than via git log --after/--before because
        # date-based traversal pruning can hide in-window commits behind
        # non-monotonic (e.g. rebased) out-of-window neighbours.
        if not (since <= committer_date <= until):
            continue

        # Filter 3: subject regex
        if not _SUBJECT_INCLUDE.search(subject):
            continue
        if _SUBJECT_EXCLUDE.search(subject):
            continue

        # Get all changed files
        changed_files = _get_all_changed_files(clone_path, sha)
        if not changed_files:
            continue

        # Separate source files, test files, and other files
        source_files = []
        test_files = []
        other_files = []
        for path, status in changed_files:
            if _is_source(path):
                source_files.append((path, status))
            elif _is_test(path):
                test_files.append((path, status))
            else:
                other_files.append((path, status))

        # Filter 4: exactly one non-test source file; no other non-test/non-source files
        if len(source_files) != 1 or other_files:
            continue

        source_path, source_status = source_files[0]

        # Filter 6 (part): exclude source-file deletions outright
        if source_status == "D":
            continue

        # Filter 4 continued: check binary
        lines_changed, hunks, is_new_file, is_pure_rename, is_binary = (
            _parse_diff_for_file(clone_path, sha, source_path)
        )

        if is_binary:
            continue

        # Filter 6: not a pure rename; file exists at BOTH parent and fix SHAs
        # (excludes deletions and renames-with-edits whose recorded path is
        # absent on one side)
        if is_pure_rename:
            continue

        if is_new_file:
            continue

        if not _file_exists_at(clone_path, parent_sha, source_path):
            continue
        if not _file_exists_at(clone_path, sha, source_path):
            continue

        # Filter 5: size limits; degenerate changes (mode-only, empty diff)
        # have 0 changed lines / 0 hunks and are excluded
        if lines_changed is None or hunks is None:
            continue
        if lines_changed <= 0 or hunks <= 0:
            continue
        if lines_changed > max_lines or hunks > max_hunks:
            continue

        # All filters passed — emit candidate
        candidate_id = f"{repo_basename}-{sha[:7]}"
        test_file_paths = [p for p, _ in test_files]

        candidate = {
            "candidate_id": candidate_id,
            "repo_url": repo_url,
            "fix_sha": sha,
            "parent_sha": parent_sha,
            "author_date": author_date,
            "committer_date": committer_date,
            "mined_at": mined_at,
            "subject": subject,
            "source_file": source_path,
            "test_files": test_file_paths,
            "diff_stats": {"lines_changed": lines_changed, "hunks": hunks},
            "license": license_str,
        }
        candidates.append(candidate)

    near_miss = _near_miss_subjects(all_subjects)
    stats = {
        "scanned": total_scanned,
        "emitted": len(candidates),
        "near_miss": near_miss,
    }
    return candidates, stats


def _read_repos(repos_path: Path) -> list[str]:
    """Parse repos.txt; return list of clone URLs."""
    lines = repos_path.read_text().splitlines()
    urls = []
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        # Strip inline comment
        url = line.split("#")[0].strip()
        if url:
            urls.append(url)
    return urls


def main(argv=None):
    """Entry point."""
    ap = argparse.ArgumentParser(
        description="Mine OSS Python repos for bug-fix commit candidates.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument(
        "--repos", required=True, metavar="PATH",
        help="Path to repos.txt (one clone URL per line).",
    )
    ap.add_argument(
        "--out", required=True, metavar="PATH",
        help="Output JSONL file (written atomically on success).",
    )
    ap.add_argument(
        "--cache", required=True, metavar="PATH",
        help="Directory for git clones (created if absent).",
    )
    ap.add_argument(
        "--since", default="2026-01-01", metavar="DATE",
        help="Committer-date window start (ISO date, inclusive).",
    )
    ap.add_argument(
        "--until",
        default=datetime.date.today().isoformat(),
        metavar="DATE",
        help="Committer-date window end (ISO date, inclusive).",
    )
    ap.add_argument(
        "--max-lines", type=int, default=15, metavar="N",
        help="Max changed lines (insertions + deletions) in the source file.",
    )
    ap.add_argument(
        "--max-hunks", type=int, default=3, metavar="N",
        help="Max hunks in the source-file diff.",
    )

    args = ap.parse_args(argv)

    repos_path = Path(args.repos)
    if not repos_path.exists():
        print(f"error: repos file not found: {repos_path}", file=sys.stderr)
        sys.exit(2)

    urls = _read_repos(repos_path)
    if not urls:
        print(f"error: repos file is empty: {repos_path}", file=sys.stderr)
        sys.exit(2)

    cache_dir = Path(args.cache)
    cache_dir.mkdir(parents=True, exist_ok=True)

    out_path = Path(args.out)

    mined_at = datetime.datetime.now(datetime.timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )

    # Determinism: preserve prior mined_at per candidate when re-mining over
    # an existing output file, so an unchanged cache yields a byte-identical
    # file. Only genuinely new candidates get the current timestamp.
    prior_mined_at: dict[str, str] = {}
    if out_path.exists():
        try:
            for line in out_path.read_text().splitlines():
                if line.strip():
                    rec = json.loads(line)
                    prior_mined_at[rec["candidate_id"]] = rec["mined_at"]
        except (json.JSONDecodeError, KeyError, OSError):
            prior_mined_at = {}  # unreadable prior output: stamp everything fresh

    all_candidates = []
    failed_repos = []
    summary_rows = []

    for repo_url in urls:
        print(f"[mine] {repo_url}", file=sys.stderr)
        try:
            clone_path = _get_or_update_clone(repo_url, cache_dir)
            candidates, stats = _mine_repo(
                repo_url=repo_url,
                clone_path=clone_path,
                since=args.since,
                until=args.until,
                max_lines=args.max_lines,
                max_hunks=args.max_hunks,
                mined_at=mined_at,
            )
            all_candidates.extend(candidates)
            near_miss_str = ", ".join(
                f"{k}:{v}" for k, v in stats["near_miss"].items()
            ) or "-"
            summary_rows.append(
                (repo_url, stats["scanned"], stats["emitted"], near_miss_str, "OK")
            )
        except Exception as exc:  # noqa: BLE001
            print(
                f"[mine] FAILED {repo_url}: {exc}", file=sys.stderr
            )
            failed_repos.append(repo_url)
            summary_rows.append((repo_url, "?", "?", "-", "FAILED"))

    # Preserve prior mined_at for candidates already in the output file
    for c in all_candidates:
        if c["candidate_id"] in prior_mined_at:
            c["mined_at"] = prior_mined_at[c["candidate_id"]]

    # Stable total order: (repo_url, committer_date, fix_sha)
    all_candidates.sort(
        key=lambda c: (c["repo_url"], c["committer_date"], c["fix_sha"])
    )

    # Integrity: candidate_id must be unique within the output file
    seen_ids: set[str] = set()
    for c in all_candidates:
        if c["candidate_id"] in seen_ids:
            print(
                f"error: duplicate candidate_id {c['candidate_id']!r} "
                f"(two mined commits map to the same id; check repos.txt for "
                f"repos sharing a basename)",
                file=sys.stderr,
            )
            sys.exit(2)
        seen_ids.add(c["candidate_id"])

    # Print summary table to stderr
    print("\n[mine] Summary", file=sys.stderr)
    print(
        f"{'repo':<60} {'scanned':>8} {'emitted':>8} {'near-miss':>20} {'status':>8}",
        file=sys.stderr,
    )
    print("-" * 110, file=sys.stderr)
    for row in summary_rows:
        repo_url, scanned, emitted, near_miss_str, status = row
        short_url = repo_url[-57:] if len(repo_url) > 57 else repo_url
        print(
            f"{short_url:<60} {str(scanned):>8} {str(emitted):>8} {near_miss_str:>20} {status:>8}",
            file=sys.stderr,
        )
    total_emitted = sum(
        row[2] for row in summary_rows if isinstance(row[2], int)
    )
    print(
        f"\n[mine] Total: {len(urls)} repos, {total_emitted} candidates.",
        file=sys.stderr,
    )
    if total_emitted == 0:
        print("[mine] 0 candidates.", file=sys.stderr)

    # Write output atomically
    out_path.parent.mkdir(parents=True, exist_ok=True)
    jsonl_text = "\n".join(json.dumps(c) for c in all_candidates)
    if all_candidates:
        jsonl_text += "\n"

    # Atomic write via temp file + rename
    tmp_fd, tmp_path = tempfile.mkstemp(
        dir=out_path.parent, prefix=".mine_tmp_"
    )
    try:
        with os.fdopen(tmp_fd, "w") as f:
            f.write(jsonl_text)
        os.replace(tmp_path, out_path)
    except Exception:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise

    if failed_repos:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
