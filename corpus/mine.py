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
    result = subprocess.run(
        ["git"] + args,
        cwd=str(cwd),
        capture_output=True,
        text=text,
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


def _log_commits(clone_path: Path, since: str, until: str) -> list[dict]:
    """Return commit records (sha, parents, author_date, committer_date, subject)."""
    # Use NUL-separated fields to avoid issues with newlines in subjects
    fmt = "%H%x00%P%x00%ai%x00%ci%x00%s"
    result = _git(
        [
            "log",
            "--all",
            "--format=" + fmt,
            f"--after={since}T00:00:00+00:00",
            f"--before={until}T23:59:59+00:00",
            "--date=iso-strict",
        ],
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


def _iso_date(date_str: str) -> str:
    """Extract YYYY-MM-DD from an ISO date string."""
    return date_str[:10]


def _parse_diff_for_file(clone_path: Path, sha: str, file_path: str):
    """Return (lines_changed, hunks, is_new_file, is_pure_rename, is_binary)
    for a specific file in a commit diff vs its first parent.
    """
    result = _git(
        ["diff", "--diff-filter=ACDMRTUXB", "-p", "--no-color",
         f"{sha}^..{sha}", "--", file_path],
        cwd=clone_path,
    )
    diff_text = result.stdout

    # Binary detection
    if re.search(r"^Binary files", diff_text, re.MULTILINE):
        return None, None, False, False, True

    # New file detection (no parent)
    is_new_file = bool(re.search(r"^new file mode", diff_text, re.MULTILINE))

    # Pure rename: diff header shows rename but no content changes
    is_pure_rename = bool(
        re.search(r"^similarity index 100%", diff_text, re.MULTILINE)
    )

    if is_new_file or is_pure_rename:
        return None, None, is_new_file, is_pure_rename, False

    # Count hunks and lines
    hunks = len(re.findall(r"^@@", diff_text, re.MULTILINE))
    added = len(re.findall(r"^\+(?!\+\+)", diff_text, re.MULTILINE))
    removed = len(re.findall(r"^-(?!--)", diff_text, re.MULTILINE))
    lines_changed = added + removed

    return lines_changed, hunks, False, False, False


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


def _file_exists_at_parent(clone_path: Path, parent_sha: str, file_path: str) -> bool:
    """Return True if file_path exists in parent_sha."""
    result = _git(
        ["ls-tree", "--name-only", parent_sha, file_path],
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

    commits = _log_commits(clone_path, since, until)

    candidates = []
    total_scanned = 0
    all_subjects = []

    for commit in commits:
        total_scanned += 1
        sha = commit["sha"]
        parents = commit["parents"]
        subject = commit["subject"]
        author_date = _iso_date(commit["author_date_raw"])
        committer_date = _iso_date(commit["committer_date_raw"])
        all_subjects.append(subject)

        # Filter 1: non-merge (exactly one parent)
        if len(parents) != 1:
            continue

        parent_sha = parents[0]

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

        # Filter 4 continued: check binary
        lines_changed, hunks, is_new_file, is_pure_rename, is_binary = (
            _parse_diff_for_file(clone_path, sha, source_path)
        )

        if is_binary:
            continue

        # Filter 6: not a pure rename; file exists in parent
        if is_pure_rename:
            continue

        if is_new_file:
            continue

        if not _file_exists_at_parent(clone_path, parent_sha, source_path):
            continue

        # Filter 5: size limits
        if lines_changed is None or lines_changed > max_lines:
            continue
        if hunks is None or hunks > max_hunks:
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

    # Sort candidates by (repo_url, committer_date)
    all_candidates.sort(key=lambda c: (c["repo_url"], c["committer_date"]))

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
