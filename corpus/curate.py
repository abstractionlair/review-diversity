"""Drive the human curation pass and assemble the final corpus.

Subcommands
-----------
    review  -- step through unjudged candidates, record verdicts
    status  -- print counts and breakdowns
    export  -- join candidates with accepted verdicts, write corpus.jsonl

Usage
-----
    python corpus/curate.py review --candidates corpus/candidates.jsonl \\
                                   --verdicts corpus/verdicts.jsonl \\
                                   --cache cache/repos
    python corpus/curate.py status  [same flags]
    python corpus/curate.py export --candidates corpus/candidates.jsonl \\
                                   --verdicts corpus/verdicts.jsonl \\
                                   --cache cache/repos \\
                                   --out corpus/corpus.jsonl

Exit codes
----------
    0  success
    1  non-fatal warning (e.g., nothing to export)
    2  data integrity / validation failure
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

# Bug-type taxonomy
BUG_TYPES = {
    "logic", "boundary", "none-handling", "api-misuse",
    "state", "resource", "other",
}


# ── Span parsing ─────────────────────────────────────────────────────────────

def _parse_span(token: str, default_file: str) -> dict | None:
    """Parse compact span syntax into {file, start, end}.

    Accepted forms:
        174               → {file: default_file, start: 174, end: 174}
        174-180           → {file: default_file, start: 174, end: 180}
        parser.py:174-180 → {file: parser.py, start: 174, end: 180}
        parser.py:174     → {file: parser.py, start: 174, end: 174}
    """
    token = token.strip()
    if not token:
        return None

    # Check for file: prefix
    file_part = default_file
    range_part = token
    if ":" in token:
        colon_idx = token.rfind(":")
        potential_file = token[:colon_idx]
        potential_range = token[colon_idx + 1:]
        # Only treat as file:range if range part looks numeric
        if re.match(r"^\d+(-\d+)?$", potential_range):
            file_part = potential_file
            range_part = potential_range

    # Parse range
    if "-" in range_part:
        parts = range_part.split("-", 1)
        try:
            start = int(parts[0])
            end = int(parts[1])
        except ValueError:
            return None
    else:
        try:
            start = end = int(range_part)
        except ValueError:
            return None

    if start <= 0 or end < start:
        return None

    return {"file": file_part, "start": start, "end": end}


def _parse_spans(text: str, default_file: str) -> list[dict] | None:
    """Parse comma-separated span tokens. Return None on error."""
    tokens = [t.strip() for t in text.split(",") if t.strip()]
    if not tokens:
        return None
    spans = []
    for tok in tokens:
        span = _parse_span(tok, default_file)
        if span is None:
            return None
        spans.append(span)
    return spans


# ── Git helpers ───────────────────────────────────────────────────────────────

def _git(args, cwd, check=True):
    """Run git in cwd; return CompletedProcess."""
    result = subprocess.run(
        ["git"] + args,
        cwd=str(cwd),
        capture_output=True,
        text=True,
    )
    if check and result.returncode != 0:
        raise subprocess.CalledProcessError(
            result.returncode, ["git"] + args,
            result.stdout, result.stderr,
        )
    return result


def _clone_path_for(repo_url: str, cache_dir: Path) -> Path:
    """Derive clone directory path from repo URL (same as mine.py)."""
    safe_name = re.sub(r"[^a-zA-Z0-9_.-]", "_", repo_url.split("://")[-1])
    return cache_dir / safe_name


def _get_file_at(clone_path: Path, sha: str, file_path: str) -> bytes:
    """Return file content at a given SHA."""
    result = subprocess.run(
        ["git", "show", f"{sha}:{file_path}"],
        cwd=str(clone_path),
        capture_output=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"git show {sha}:{file_path} failed: {result.stderr.decode()}"
        )
    return result.stdout


def _get_diff(clone_path: Path, parent_sha: str, fix_sha: str, files: list[str]) -> str:
    """Return diff between parent_sha and fix_sha restricted to files."""
    result = _git(
        ["diff", f"{parent_sha}..{fix_sha}", "--"] + files,
        cwd=clone_path,
    )
    return result.stdout


def _file_line_count(content: bytes) -> int:
    """Count lines in file content."""
    return len(content.decode(errors="replace").splitlines())


def _sha256(content: bytes) -> str:
    """Return sha256:<hex> checksum."""
    digest = hashlib.sha256(content).hexdigest()
    return f"sha256:{digest}"


def _hunk_ranges(diff_text: str) -> list[tuple[int, int]]:
    """Extract old-file (parent) line ranges from hunk headers."""
    # @@ -start,count +new_start,new_count @@
    ranges = []
    for m in re.finditer(r"^@@ -(\d+)(?:,(\d+))? \+", diff_text, re.MULTILINE):
        start = int(m.group(1))
        count = int(m.group(2)) if m.group(2) is not None else 1
        end = start + count - 1
        if count == 0:
            # Pure insertion: point at the line before insertion
            end = start
        ranges.append((start, end))
    return ranges


# ── JSONL reading ─────────────────────────────────────────────────────────────

def _read_jsonl(path: Path, label: str) -> list[dict]:
    """Read JSONL file; exit 2 on malformed line."""
    records = []
    if not path.exists():
        return records
    lines = path.read_text().splitlines()
    for i, line in enumerate(lines, 1):
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as exc:
            print(
                f"error: malformed JSON in {label} at line {i}: {exc}",
                file=sys.stderr,
            )
            sys.exit(2)
    return records


def _die(message: str):
    """Print an error to stderr and exit 2 (data-integrity failure)."""
    print(f"error: {message}", file=sys.stderr)
    sys.exit(2)


def _load_candidates(path: Path) -> dict[str, dict]:
    """Load candidates.jsonl → {candidate_id: record}. Exit 2 on problems,
    including duplicate candidate_ids (never silently overwrite)."""
    records = _read_jsonl(path, str(path))
    result = {}
    for rec in records:
        cid = rec["candidate_id"]
        if cid in result:
            _die(f"duplicate candidate_id {cid!r} in {path}")
        result[cid] = rec
    return result


def _load_verdicts(path: Path) -> dict[str, dict]:
    """Load verdicts.jsonl → {candidate_id: last verdict}. Exit 2 on malformed."""
    records = _read_jsonl(path, str(path))
    result = {}
    for rec in records:
        result[rec["candidate_id"]] = rec  # last-line-wins
    return result


def _validate_verdicts(verdicts: dict[str, dict], candidates: dict[str, dict]):
    """Check for orphan verdicts. Exit 2 if found."""
    for cid in verdicts:
        if cid not in candidates:
            print(
                f"error: verdict references unknown candidate_id: {cid}",
                file=sys.stderr,
            )
            sys.exit(2)


# ── review subcommand ─────────────────────────────────────────────────────────

def _show_candidate(candidate: dict, clone_path: Path):
    """Print candidate details to terminal."""
    print("=" * 72)
    print(f"  Repo:     {candidate['repo_url']}")
    print(f"  SHA:      {candidate['fix_sha'][:12]} (parent: {candidate['parent_sha'][:12]})")
    print(f"  Author:   {candidate['author_date']}  Committer: {candidate['committer_date']}")
    print(f"  Subject:  {candidate['subject']}")
    print(f"  File:     {candidate['source_file']}  "
          f"({candidate['diff_stats']['lines_changed']} lines, "
          f"{candidate['diff_stats']['hunks']} hunks)")
    if candidate.get("test_files"):
        print(f"  Tests:    {', '.join(candidate['test_files'])}")
    print()

    # Print fix diff
    try:
        diff = _get_diff(
            clone_path,
            candidate["parent_sha"],
            candidate["fix_sha"],
            [candidate["source_file"]],
        )
        print("── Fix diff ─────────────────────────────────────────────────────────")
        print(diff)
    except Exception as exc:  # noqa: BLE001
        print(f"  [could not fetch diff: {exc}]")

    # Print ±20 lines context around each hunk in parent state
    try:
        diff_text = _get_diff(
            clone_path,
            candidate["parent_sha"],
            candidate["fix_sha"],
            [candidate["source_file"]],
        )
        ranges = _hunk_ranges(diff_text)
        if ranges:
            try:
                file_content = _get_file_at(
                    clone_path, candidate["parent_sha"], candidate["source_file"]
                )
                file_lines = file_content.decode(errors="replace").splitlines()
                print("── Parent-state context (±20 lines) ────────────────────────────────")
                shown_lines = set()
                for start, end in ranges:
                    lo = max(1, start - 20)
                    hi = min(len(file_lines), end + 20)
                    for lineno in range(lo, hi + 1):
                        if lineno not in shown_lines:
                            shown_lines.add(lineno)
                            marker = ">" if start <= lineno <= end else " "
                            print(f"  {marker} {lineno:4d}: {file_lines[lineno - 1]}")
                print()
            except Exception as exc:  # noqa: BLE001
                print(f"  [could not fetch parent file: {exc}]")
    except Exception:  # noqa: BLE001
        pass


def _prompt_spans(
    diff_text: str, source_file: str
) -> list[dict]:
    """Interactively prompt for bug spans. Return list of span dicts."""
    default_ranges = _hunk_ranges(diff_text)

    # Format default
    if default_ranges:
        default_str = ", ".join(
            f"{source_file}:{s}-{e}" if s != e else f"{source_file}:{s}"
            for s, e in default_ranges
        )
    else:
        default_str = ""

    while True:
        if default_str:
            prompt = f"  Bug spans [{default_str}]: "
        else:
            prompt = "  Bug spans (e.g. 174 or 174-180 or file.py:174-180): "
        try:
            raw = input(prompt).strip()
        except EOFError:
            raw = ""

        if not raw and default_str:
            # Accept default
            spans = [
                {"file": source_file, "start": s, "end": e}
                for s, e in default_ranges
            ]
            return spans

        spans = _parse_spans(raw, source_file)
        if spans:
            return spans
        print("  Invalid span syntax. Try: 174  or  174-180  or  file.py:174-180")


def _prompt_bug_type() -> str:
    """Prompt for bug type until valid."""
    taxonomy = "/".join(sorted(BUG_TYPES))
    while True:
        try:
            raw = input(f"  Bug type ({taxonomy}): ").strip().lower()
        except EOFError:
            raw = ""
        if raw in BUG_TYPES:
            return raw
        print(f"  Invalid type. Choose one of: {taxonomy}")


def _prompt_note(label: str) -> str:
    """Prompt for a non-empty note."""
    while True:
        try:
            raw = input(f"  {label}: ").strip()
        except EOFError:
            raw = ""
        if raw:
            return raw
        print(f"  {label} is required.")


def _now_utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def cmd_review(args):
    """Review subcommand."""
    candidates_path = Path(args.candidates)
    verdicts_path = Path(args.verdicts)
    cache_dir = Path(args.cache)

    candidates = _load_candidates(candidates_path)
    if not candidates_path.exists():
        print("error: candidates file not found", file=sys.stderr)
        sys.exit(2)

    candidates = _load_candidates(candidates_path)
    verdicts = _load_verdicts(verdicts_path)
    _validate_verdicts(verdicts, candidates)

    # Build list of unjudged candidates in order
    # Skipped candidates reappear: anything not in verdicts is pending
    pending = [
        c for cid, c in candidates.items()
        if cid not in verdicts
    ]

    if not pending:
        print("All candidates have been judged.")
        return

    # Open verdicts file for appending
    verdicts_path.parent.mkdir(parents=True, exist_ok=True)
    verdict_file = open(verdicts_path, "a")

    try:
        for candidate in pending:
            cid = candidate["candidate_id"]
            repo_url = candidate["repo_url"]
            clone_path = _clone_path_for(repo_url, cache_dir)

            _show_candidate(candidate, clone_path)

            # Prompt for verdict
            while True:
                try:
                    choice = input("  Verdict [a=accept, r=reject, s=skip, q=quit]: ").strip().lower()
                except EOFError:
                    choice = "q"

                if choice == "q":
                    print("Quitting.")
                    return
                elif choice == "s":
                    # Skip: write nothing, continue
                    print("  (skipped)")
                    break
                elif choice == "r":
                    reason = _prompt_note("Reason for rejection")
                    verdict = {
                        "candidate_id": cid,
                        "verdict": "reject",
                        "note": reason,
                        "decided_at": _now_utc(),
                    }
                    verdict_file.write(json.dumps(verdict) + "\n")
                    verdict_file.flush()
                    print(f"  Rejected: {cid}")
                    break
                elif choice == "a":
                    # Get diff for default span
                    try:
                        diff_text = _get_diff(
                            clone_path,
                            candidate["parent_sha"],
                            candidate["fix_sha"],
                            [candidate["source_file"]],
                        )
                    except Exception:  # noqa: BLE001
                        diff_text = ""

                    spans = _prompt_spans(diff_text, candidate["source_file"])
                    bug_type = _prompt_bug_type()
                    note = _prompt_note("Note (one-line bug description)")

                    verdict = {
                        "candidate_id": cid,
                        "verdict": "accept",
                        "bug_spans": spans,
                        "bug_type": bug_type,
                        "note": note,
                        "decided_at": _now_utc(),
                    }
                    verdict_file.write(json.dumps(verdict) + "\n")
                    verdict_file.flush()
                    print(f"  Accepted: {cid}")
                    break
                else:
                    print("  Please enter a, r, s, or q.")
    finally:
        verdict_file.close()


# ── status subcommand ─────────────────────────────────────────────────────────

def cmd_status(args):
    """Status subcommand."""
    candidates_path = Path(args.candidates)
    verdicts_path = Path(args.verdicts)

    candidates = _load_candidates(candidates_path)
    verdicts = _load_verdicts(verdicts_path)
    _validate_verdicts(verdicts, candidates)

    total = len(candidates)
    accepted = {
        cid: v for cid, v in verdicts.items() if v["verdict"] == "accept"
    }
    rejected = {
        cid: v for cid, v in verdicts.items() if v["verdict"] == "reject"
    }
    pending_count = total - len(verdicts)

    print(f"Total candidates : {total}")
    print(f"Accepted         : {len(accepted)}")
    print(f"Rejected         : {len(rejected)}")
    print(f"Pending          : {pending_count}")
    print()

    # Per-repo breakdown
    repo_stats: dict[str, dict] = {}
    for cid, cand in candidates.items():
        url = cand["repo_url"]
        if url not in repo_stats:
            repo_stats[url] = {"total": 0, "accepted": 0, "rejected": 0, "pending": 0}
        repo_stats[url]["total"] += 1
        if cid in accepted:
            repo_stats[url]["accepted"] += 1
        elif cid in rejected:
            repo_stats[url]["rejected"] += 1
        else:
            repo_stats[url]["pending"] += 1

    print("Per-repo:")
    for url, stats in sorted(repo_stats.items()):
        short = url.split("/")[-2] + "/" + url.split("/")[-1]
        print(
            f"  {short:<40} total={stats['total']} "
            f"accept={stats['accepted']} reject={stats['rejected']} "
            f"pending={stats['pending']}"
        )
    print()

    # Per-bug-type breakdown
    type_counts: dict[str, int] = {}
    for v in accepted.values():
        bt = v.get("bug_type", "unknown")
        type_counts[bt] = type_counts.get(bt, 0) + 1

    if type_counts:
        print("Per-bug-type (accepted only):")
        for bt, count in sorted(type_counts.items()):
            print(f"  {bt:<20} {count}")


# ── export subcommand ─────────────────────────────────────────────────────────

def _validate_accept_verdict(label: str, verdict: dict, candidate: dict,
                             total_lines: int):
    """Fully validate an accepted verdict at export time. Exit 2 on violation.

    Checks: bug_spans non-empty; each span's file ∈ [source_file]; start/end
    integers with 1 <= start <= end <= line count at parent_sha; bug_type in
    the CURATION.md taxonomy; note non-empty.
    """
    source_file = candidate["source_file"]
    spans = verdict.get("bug_spans")
    if not isinstance(spans, list) or not spans:
        _die(f"{label}: bug_spans must be a non-empty list")
    for span in spans:
        if not isinstance(span, dict):
            _die(f"{label}: span is not an object: {span!r}")
        f = span.get("file")
        if f != source_file:
            _die(
                f"{label}: span file {f!r} not in file_paths "
                f"[{source_file!r}]"
            )
        start, end = span.get("start"), span.get("end")
        if (not isinstance(start, int) or not isinstance(end, int)
                or isinstance(start, bool) or isinstance(end, bool)):
            _die(f"{label}: span start/end must be integers: {span}")
        if not (1 <= start <= end <= total_lines):
            _die(
                f"{label}: span {span} out of range "
                f"(need 1 <= start <= end <= {total_lines} lines at "
                f"parent_sha {candidate['parent_sha'][:12]})"
            )
    bug_type = verdict.get("bug_type")
    if bug_type not in BUG_TYPES:
        _die(
            f"{label}: bug_type {bug_type!r} not in taxonomy "
            f"{sorted(BUG_TYPES)}"
        )
    note = verdict.get("note")
    if not isinstance(note, str) or not note.strip():
        _die(f"{label}: note must be a non-empty string")


def _build_bug_record(bug_id: str, candidate: dict, verdict: dict,
                      cache_dir: Path) -> dict:
    """Build (and fully validate) the corpus record for one accepted bug.

    Used both for newly exported bugs and to reconstruct existing entries
    for the immutability check, so the two paths cannot drift.
    """
    source_file = candidate["source_file"]
    clone_path = _clone_path_for(candidate["repo_url"], cache_dir)
    try:
        file_content = _get_file_at(
            clone_path, candidate["parent_sha"], source_file
        )
    except Exception as exc:  # noqa: BLE001
        _die(
            f"{bug_id}: could not fetch {source_file} at "
            f"{candidate['parent_sha'][:12]}: {exc}"
        )

    total_lines = _file_line_count(file_content)
    _validate_accept_verdict(bug_id, verdict, candidate, total_lines)

    return {
        "id": bug_id,
        **{k: candidate[k] for k in (
            "candidate_id", "repo_url", "fix_sha", "parent_sha",
            "author_date", "committer_date", "mined_at",
            "subject", "source_file", "test_files", "diff_stats", "license",
        )},
        "file_paths": [source_file],
        "bug_spans": verdict["bug_spans"],
        "bug_type": verdict["bug_type"],
        "curation_note": verdict["note"],
        "checksums": {source_file: _sha256(file_content)},
    }


def _canonical(record: dict) -> str:
    """Canonical JSON form for record equality comparison."""
    return json.dumps(record, sort_keys=True)


def cmd_export(args):
    """Export subcommand."""
    candidates_path = Path(args.candidates)
    verdicts_path = Path(args.verdicts)
    out_path = Path(args.out)
    cache_dir = Path(args.cache)

    candidates = _load_candidates(candidates_path)
    verdicts = _load_verdicts(verdicts_path)
    _validate_verdicts(verdicts, candidates)

    accepted_verdicts = {
        cid: v for cid, v in verdicts.items() if v["verdict"] == "accept"
    }

    # Load existing corpus for append-only ID assignment
    existing_corpus: list[dict] = []
    existing_by_id: dict[str, dict] = {}
    existing_by_cid: dict[str, dict] = {}

    if out_path.exists():
        existing_corpus = _read_jsonl(out_path, str(out_path))
        for bug in existing_corpus:
            existing_by_id[bug["id"]] = bug
            existing_by_cid[bug["candidate_id"]] = bug

    # "Nothing to export" only when there is also no existing corpus to
    # re-validate; an existing corpus with zero effective accepts is an
    # integrity violation caught by the immutability check below.
    if not accepted_verdicts and not existing_corpus:
        print("error: nothing to export (0 accepted candidates)", file=sys.stderr)
        sys.exit(1)

    # Immutability check: for every existing entry, reconstruct the would-be
    # exported record from current candidates + verdicts + cache (including
    # recomputed checksums and re-validated spans) and compare canonically.
    # ANY difference aborts — corpus entries are immutable once issued.
    for bug in existing_corpus:
        cid = bug["candidate_id"]
        bid = bug["id"]
        if cid not in candidates:
            _die(
                f"existing corpus entry {bid} references candidate {cid} "
                f"which is missing from the candidates file; corpus entries "
                f"are immutable"
            )
        effective = verdicts.get(cid)
        if effective is None or effective.get("verdict") != "accept":
            _die(
                f"existing corpus entry {bid}: effective verdict for {cid} "
                f"is no longer accept; corpus entries are immutable"
            )
        rebuilt = _build_bug_record(bid, candidates[cid], effective, cache_dir)
        if _canonical(rebuilt) != _canonical(bug):
            _die(
                f"candidate data changed for already-issued ID {bid} "
                f"(candidate {cid}); corpus entries are immutable"
            )

    # Determine next ID number
    max_id_num = 0
    for bug_id in existing_by_id:
        m = re.match(r"bug-(\d+)$", bug_id)
        if m:
            max_id_num = max(max_id_num, int(m.group(1)))

    # Build new entries: candidates accepted but not yet in corpus.
    new_cids = [cid for cid in accepted_verdicts if cid not in existing_by_cid]
    if not existing_corpus:
        # First export: IDs follow (repo, committer date) order per the spec.
        new_cids.sort(
            key=lambda cid: (
                candidates[cid]["repo_url"],
                candidates[cid]["committer_date"],
                cid,
            )
        )
    else:
        # Later exports: acceptance order = line number of the EFFECTIVE
        # accept line (the last line that set verdict=accept; a candidate
        # rejected then re-accepted sorts by its accept line, not the reject).
        verdict_records = _read_jsonl(verdicts_path, str(verdicts_path))
        last_accept_line: dict[str, int] = {}
        for idx, vr in enumerate(verdict_records):
            if vr.get("verdict") == "accept":
                last_accept_line[vr["candidate_id"]] = idx
        new_cids.sort(key=lambda cid: last_accept_line[cid])

    new_bugs = []
    for cid in new_cids:
        max_id_num += 1
        bug_id = f"bug-{max_id_num:03d}"
        new_bugs.append(
            _build_bug_record(bug_id, candidates[cid], accepted_verdicts[cid],
                              cache_dir)
        )

    # Final corpus = existing + new
    output_corpus = existing_corpus + new_bugs

    # Write atomically
    out_path.parent.mkdir(parents=True, exist_ok=True)
    jsonl_text = "\n".join(json.dumps(bug) for bug in output_corpus)
    if output_corpus:
        jsonl_text += "\n"

    tmp_fd, tmp_path = tempfile.mkstemp(
        dir=out_path.parent, prefix=".curate_export_tmp_"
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

    print(
        f"Exported {len(output_corpus)} bugs "
        f"({len(new_bugs)} new, {len(existing_corpus)} preserved)."
    )


# ── CLI ───────────────────────────────────────────────────────────────────────

def main(argv=None):
    """Entry point."""
    ap = argparse.ArgumentParser(
        description="Curate bug-fix candidates and assemble corpus.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    sub = ap.add_subparsers(dest="command", required=True)

    # Shared arguments
    def _add_common(p):
        p.add_argument(
            "--candidates", default="corpus/candidates.jsonl", metavar="PATH",
            help="candidates.jsonl from mine.py",
        )
        p.add_argument(
            "--verdicts", default="corpus/verdicts.jsonl", metavar="PATH",
            help="verdicts.jsonl (appended during review)",
        )
        p.add_argument(
            "--cache", default="cache/repos", metavar="PATH",
            help="Git clone cache directory",
        )

    review_p = sub.add_parser("review", help="Step through unjudged candidates.")
    _add_common(review_p)

    status_p = sub.add_parser("status", help="Print counts and breakdowns.")
    _add_common(status_p)

    export_p = sub.add_parser("export", help="Write corpus.jsonl from accepted verdicts.")
    _add_common(export_p)
    export_p.add_argument(
        "--out", default="corpus/corpus.jsonl", metavar="PATH",
        help="Output corpus.jsonl (written atomically).",
    )

    args = ap.parse_args(argv)

    if args.command == "review":
        cmd_review(args)
    elif args.command == "status":
        cmd_status(args)
    elif args.command == "export":
        cmd_export(args)


if __name__ == "__main__":
    main()
