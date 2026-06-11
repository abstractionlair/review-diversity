"""Materialize buggy-state files and fix diff for each corpus entry.

For each bug (or just --bug), shallow-fetches the two pinned SHAs from the
upstream repo, writes files to cache/bugs/<id>/, and verifies both that
the SHA-256 checksum matches the committed value and that applying the fix
diff reproduces the fixed-state files.

Usage
-----
    python corpus/fetch.py --corpus corpus/corpus.jsonl --dest cache/bugs
    python corpus/fetch.py --corpus corpus/corpus.jsonl --dest cache/bugs \\
                           --bug bug-007

Exit codes
----------
    0  all requested bugs fetched and verified
    1  one or more bugs failed (unreachable, checksum mismatch, diff failed)
    2  --bug ID not in corpus; malformed corpus
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from datetime import datetime, timezone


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


def _fetch_sha(repo_dir: Path, repo_url: str, sha: str):
    """Fetch a specific SHA from repo_url into repo_dir."""
    _git(
        ["fetch", "--depth=2", repo_url, sha],
        cwd=repo_dir,
        check=True,
    )


def _get_or_init_bare(repo_dir: Path) -> None:
    """Ensure a bare git repo exists at repo_dir."""
    if not (repo_dir / "HEAD").exists():
        repo_dir.mkdir(parents=True, exist_ok=True)
        _git(["init", "--bare"], cwd=repo_dir)


def _get_file_at(repo_dir: Path, sha: str, file_path: str) -> bytes:
    """Return raw file content at sha:file_path."""
    result = subprocess.run(
        ["git", "show", f"{sha}:{file_path}"],
        cwd=str(repo_dir),
        capture_output=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"git show {sha}:{file_path} failed: "
            f"{result.stderr.decode(errors='replace')}"
        )
    return result.stdout


def _get_diff(repo_dir: Path, parent_sha: str, fix_sha: str, files: list[str]) -> str:
    """Return diff between parent_sha and fix_sha restricted to files."""
    result = _git(
        ["diff", f"{parent_sha}..{fix_sha}", "--"] + files,
        cwd=repo_dir,
    )
    return result.stdout


def _sha256(content: bytes) -> str:
    """Return sha256:<hex>."""
    return f"sha256:{hashlib.sha256(content).hexdigest()}"


def _apply_diff(work_dir: Path, diff_text: str) -> bool:
    """Apply diff_text to files in work_dir. Return True on success."""
    diff_bytes = diff_text.encode()
    result = subprocess.run(
        ["git", "apply", "--check", "-"],
        cwd=str(work_dir),
        input=diff_bytes,
        capture_output=True,
    )
    if result.returncode != 0:
        return False
    # Actually apply
    result2 = subprocess.run(
        ["git", "apply", "-"],
        cwd=str(work_dir),
        input=diff_bytes,
        capture_output=True,
    )
    return result2.returncode == 0


# ── JSONL reading ─────────────────────────────────────────────────────────────

def _read_corpus(corpus_path: Path) -> list[dict]:
    """Read corpus.jsonl; exit 2 on malformed line."""
    lines = corpus_path.read_text().splitlines()
    bugs = []
    for i, line in enumerate(lines, 1):
        line = line.strip()
        if not line:
            continue
        try:
            bugs.append(json.loads(line))
        except json.JSONDecodeError as exc:
            print(
                f"error: malformed JSON in {corpus_path} at line {i}: {exc}",
                file=sys.stderr,
            )
            sys.exit(2)
    return bugs


# ── Fetch and verify one bug ──────────────────────────────────────────────────

def _fetch_bug(bug: dict, dest_dir: Path) -> tuple[bool, list[str]]:
    """Fetch and verify a single bug. Return (success, [error messages])."""
    bug_id = bug["id"]
    repo_url = bug["repo_url"]
    fix_sha = bug["fix_sha"]
    parent_sha = bug["parent_sha"]
    source_file = bug["source_file"]
    checksums = bug["checksums"]

    errors = []

    # Schema checks: file_paths drives everything below. It must be present,
    # must (for the single-file v1.1 corpus) equal [source_file], and must
    # agree exactly with the committed checksum keys.
    file_paths = bug.get("file_paths")
    if file_paths != [source_file]:
        errors.append(
            f"  file_paths {file_paths!r} != [source_file] "
            f"{[source_file]!r} (single-file corpus v1.1)"
        )
        return False, errors
    if set(checksums.keys()) != set(file_paths):
        errors.append(
            f"  checksums keys {sorted(checksums.keys())} != file_paths "
            f"{sorted(file_paths)}"
        )
        return False, errors

    bug_dest = dest_dir / bug_id
    files_dest = bug_dest / "files"

    # Use a temp bare repo for fetching (safe to delete / regenerate)
    # We'll work in a subdirectory of dest
    repo_cache = dest_dir / ".repo_cache" / re.sub(
        r"[^a-zA-Z0-9_.-]", "_", repo_url.split("://")[-1]
    )

    try:
        _get_or_init_bare(repo_cache)
        # Fetch both SHAs
        _fetch_sha(repo_cache, repo_url, parent_sha)
        _fetch_sha(repo_cache, repo_url, fix_sha)
    except subprocess.CalledProcessError as exc:
        errors.append(
            f"  repo unreachable or SHA not found: {repo_url} "
            f"parent={parent_sha[:12]} fix={fix_sha[:12]}\n"
            f"  {exc.stderr}"
        )
        return False, errors

    # Verify the pinned parent relationship: parent_sha must be the SOLE
    # parent of fix_sha (a corpus row pinning a grandparent or a merge would
    # otherwise "verify" against the wrong buggy state).
    parents_result = _git(
        ["rev-list", "--parents", "-n1", fix_sha],
        cwd=repo_cache,
        check=False,
    )
    parent_list = parents_result.stdout.split()[1:]  # first token is fix_sha
    if parents_result.returncode != 0 or parent_list != [parent_sha]:
        errors.append(
            f"  parent check FAILED: fix_sha {fix_sha[:12]} has parents "
            f"{[p[:12] for p in parent_list] or 'unknown'}, expected sole "
            f"parent {parent_sha[:12]}"
        )
        return False, errors

    # Write files/ directory
    files_dest.mkdir(parents=True, exist_ok=True)
    parent_contents = {}

    for fp in file_paths:
        try:
            content = _get_file_at(repo_cache, parent_sha, fp)
        except RuntimeError as exc:
            errors.append(f"  could not fetch {fp} at parent: {exc}")
            return False, errors

        # Write file preserving directory structure
        out_file = files_dest / fp
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_bytes(content)
        parent_contents[fp] = content

    # Write fix.diff
    try:
        diff_text = _get_diff(repo_cache, parent_sha, fix_sha, file_paths)
    except subprocess.CalledProcessError as exc:
        errors.append(f"  could not compute diff: {exc.stderr}")
        return False, errors
    (bug_dest / "fix.diff").write_text(diff_text)

    # Write meta.json
    meta = dict(bug)
    meta["fetched_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    (bug_dest / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")

    # Verification 1: checksum
    checksum_ok = True
    for fp in file_paths:
        content = parent_contents[fp]
        computed = _sha256(content)
        committed = checksums.get(fp, "")
        if computed != committed:
            errors.append(
                f"  CHECKSUM MISMATCH for {fp}: "
                f"computed={computed} committed={committed}"
            )
            checksum_ok = False

    # Verification 2: diff round-trip.
    # An empty diff restricted to file_paths means the pinned commit did not
    # change the answer-key files at all — that is a verification failure,
    # never a skip. The fixed-state byte comparison runs unconditionally.
    diff_ok = True
    if not diff_text.strip():
        errors.append(
            f"  fix.diff is EMPTY: {parent_sha[:12]}..{fix_sha[:12]} does "
            f"not change any of {file_paths}"
        )
        diff_ok = False
    work_dir = Path(tempfile.mkdtemp(prefix="fetch_verify_"))
    try:
        # Initialize minimal git repo for git apply
        subprocess.run(
            ["git", "init", "--quiet"],
            cwd=str(work_dir),
            capture_output=True,
            check=True,
        )
        subprocess.run(
            ["git", "config", "user.email", "verify@test"],
            cwd=str(work_dir),
            capture_output=True,
        )
        subprocess.run(
            ["git", "config", "user.name", "verify"],
            cwd=str(work_dir),
            capture_output=True,
        )

        # Copy parent files to work dir
        for fp in file_paths:
            out = work_dir / fp
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(parent_contents[fp])

        # Stage them
        subprocess.run(
            ["git", "add", "-A"],
            cwd=str(work_dir),
            capture_output=True,
        )
        subprocess.run(
            ["git", "commit", "-m", "parent state", "--allow-empty"],
            cwd=str(work_dir),
            capture_output=True,
        )

        # Apply the diff (a no-op for an empty diff, already a failure above)
        if diff_text.strip():
            applied = _apply_diff(work_dir, diff_text)
            if not applied:
                errors.append(
                    "  diff does not apply cleanly to parent-state files"
                )
                diff_ok = False
        else:
            applied = True  # nothing to apply; comparison below still runs

        # Fixed-state byte comparison, run UNCONDITIONALLY: the applied
        # (or unchanged, for an empty diff) content must equal the file
        # content at fix_sha.
        if applied:
            for fp in file_paths:
                applied_content = (work_dir / fp).read_bytes()
                try:
                    expected = _get_file_at(repo_cache, fix_sha, fp)
                except RuntimeError as exc:
                    errors.append(
                        f"  could not fetch {fp} at fix_sha for round-trip: {exc}"
                    )
                    diff_ok = False
                    continue
                if applied_content != expected:
                    errors.append(
                        f"  diff round-trip FAILED for {fp}: "
                        f"applied content does not match fix_sha content"
                    )
                    diff_ok = False
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)

    success = checksum_ok and diff_ok
    return success, errors


# ── Main ──────────────────────────────────────────────────────────────────────

def main(argv=None):
    """Entry point."""
    ap = argparse.ArgumentParser(
        description="Materialize buggy-state files for corpus entries and verify them.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument(
        "--corpus", default="corpus/corpus.jsonl", metavar="PATH",
        help="corpus.jsonl from curate.py export",
    )
    ap.add_argument(
        "--dest", default="cache/bugs", metavar="PATH",
        help="Destination directory for fetched bug files.",
    )
    ap.add_argument(
        "--bug", default=None, metavar="ID",
        help="Fetch only this bug ID (e.g. bug-007).",
    )

    args = ap.parse_args(argv)

    corpus_path = Path(args.corpus)
    if not corpus_path.exists():
        print(f"error: corpus file not found: {corpus_path}", file=sys.stderr)
        sys.exit(2)

    bugs = _read_corpus(corpus_path)
    bugs_by_id = {b["id"]: b for b in bugs}

    if args.bug is not None:
        if args.bug not in bugs_by_id:
            print(f"error: bug ID not in corpus: {args.bug}", file=sys.stderr)
            sys.exit(2)
        to_fetch = [bugs_by_id[args.bug]]
    else:
        to_fetch = bugs

    dest_dir = Path(args.dest)
    dest_dir.mkdir(parents=True, exist_ok=True)

    fetched = 0
    failed = 0

    for bug in to_fetch:
        bug_id = bug["id"]
        success, errors = _fetch_bug(bug, dest_dir)
        if success:
            print(f"{bug_id} OK")
            fetched += 1
        else:
            print(f"{bug_id} FAILED")
            for err in errors:
                print(err)
            failed += 1

    print(f"\n{fetched} fetched, {failed} failed")

    if failed > 0:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
