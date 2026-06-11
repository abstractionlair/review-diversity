"""Two-stage blinded human screening of harvested bugs.

Usage
-----
    python factory/screen.py --harvest factory/pilot/harvest.jsonl \\
                             --out factory/pilot/screen.jsonl

Exit codes
----------
    0  success (including partial — sessions are resumable)
    1  non-fatal warning
    2  data integrity / validation failure
"""

import argparse
import datetime
import json
import re
import sys
from pathlib import Path

_HERE = Path(__file__).parent
_ROOT = _HERE.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

# Bug-type taxonomy (shared with mined arm)
BUG_TYPES = {
    "logic", "boundary", "none-handling", "api-misuse",
    "state", "resource", "other",
}

STRUCTURAL_VALUES = {"local", "structural"}
SINGLE_BUG_VALUES = {"yes", "no", "unclear"}
INTEREST_VALUES = {"trivial", "moderate", "subtle"}
MATCH_VALUES = {"yes", "partial", "no"}
NL_VISIBLE_VALUES = {"y", "n"}
CONTRACT_VALUES = {"entailed", "implied", "absent"}


# ── Span parsing (reused from corpus/curate.py) ────────────────────────────────

def _parse_span(token: str, default_file: str = "solution.py") -> dict | None:
    token = token.strip()
    if not token:
        return None
    file_part = default_file
    range_part = token
    if ":" in token:
        colon_idx = token.rfind(":")
        potential_file = token[:colon_idx]
        potential_range = token[colon_idx + 1:]
        if re.match(r"^\d+(-\d+)?$", potential_range):
            file_part = potential_file
            range_part = potential_range
    if "-" in range_part:
        parts = range_part.split("-", 1)
        try:
            start, end = int(parts[0]), int(parts[1])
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


def _parse_spans(text: str, default_file: str = "solution.py") -> list[dict] | None:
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


# ── Diff span extraction ──────────────────────────────────────────────────────

def _extract_fix_spans(diff_text: str) -> list[dict]:
    """Extract old-file (buggy-state) line ranges from diff hunk headers."""
    spans = []
    for m in re.finditer(r"^@@ -(\d+)(?:,(\d+))? \+", diff_text, re.MULTILINE):
        start = int(m.group(1))
        count = int(m.group(2)) if m.group(2) is not None else 1
        end = start + count - 1 if count > 0 else start
        spans.append({"file": "solution.py", "start": start, "end": end})
    return spans


# ── JSONL helpers ──────────────────────────────────────────────────────────────

def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    lines = path.read_text().splitlines()
    records = []
    for i, line in enumerate(lines, 1):
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as exc:
            print(f"error: malformed JSON in {path} at line {i}: {exc}", file=sys.stderr)
            sys.exit(2)
    return records


def _load_screen_verdicts(out_path: Path) -> dict[str, dict]:
    """Load screen.jsonl; last-line-wins per bug_id."""
    records = _read_jsonl(out_path)
    result = {}
    for rec in records:
        if "bug_id" in rec:
            result[rec["bug_id"]] = rec
    return result


def _now_utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ── Prompt helpers ─────────────────────────────────────────────────────────────

def _prompt(label: str, valid: set[str] | None = None, allow_empty: bool = False) -> str:
    """Prompt for input. Re-prompt until valid."""
    while True:
        try:
            raw = input(f"  {label}: ").strip()
        except EOFError:
            raw = ""
        if not raw and not allow_empty:
            if valid:
                print(f"  Required. Choose one of: {', '.join(sorted(valid))}")
            else:
                print("  Required.")
            continue
        if valid and raw not in valid:
            print(f"  Invalid. Choose one of: {', '.join(sorted(valid))}")
            continue
        return raw


def _prompt_spans(label: str) -> list[dict] | str:
    """Prompt for spans or 'none-found'. Returns list of dicts or 'none-found'."""
    while True:
        try:
            raw = input(f"  {label} (e.g. 14 or 14-20 or solution.py:14-20; or 'none-found'): ").strip()
        except EOFError:
            raw = ""
        if raw == "none-found":
            return "none-found"
        if not raw:
            print("  Required. Enter line ranges or 'none-found'.")
            continue
        spans = _parse_spans(raw)
        if spans is not None:
            return spans
        print("  Invalid span syntax. Try: 14  or  14-20  or  solution.py:14-20")


# ── Bug content retrieval ─────────────────────────────────────────────────────

def _get_buggy_content(harvest_rec: dict, runs_dir: Path | None) -> str | None:
    """Try to retrieve buggy solution.py from run directory."""
    if runs_dir is None:
        return None
    run_id = harvest_rec.get("run_id") or harvest_rec.get("bug_id", "").split("__probe")[0]
    buggy_sha = harvest_rec.get("buggy_sha")
    if not run_id or not buggy_sha:
        return None
    run_dir = runs_dir / run_id
    if not run_dir.exists():
        return None
    import subprocess
    result = subprocess.run(
        ["git", "show", f"{buggy_sha}:solution.py"],
        cwd=str(run_dir),
        capture_output=True,
    )
    if result.returncode != 0:
        return None
    return result.stdout.decode(errors="replace")


def _get_fix_diff(harvest_rec: dict, runs_dir: Path | None) -> str | None:
    """Try to retrieve fix diff from run directory."""
    if runs_dir is None:
        return None
    run_id = harvest_rec.get("run_id") or harvest_rec.get("bug_id", "").split("__probe")[0]
    buggy_sha = harvest_rec.get("buggy_sha")
    fix_sha = harvest_rec.get("fix_sha")
    if not run_id or not buggy_sha or not fix_sha:
        return None
    run_dir = runs_dir / run_id
    if not run_dir.exists():
        return None
    import subprocess
    result = subprocess.run(
        ["git", "diff", f"{buggy_sha}..{fix_sha}", "--", "solution.py"],
        cwd=str(run_dir),
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return None
    return result.stdout


# ── Display helpers ───────────────────────────────────────────────────────────

def _display_stage1(harvest_rec: dict, task_md: str | None, buggy_code: str | None):
    """Show ONLY task.md and buggy solution.py. No oracle info."""
    print("=" * 72)
    print(f"  Bug ID:  {harvest_rec['bug_id']}")
    print(f"  Probe:   {harvest_rec.get('probe', False)}")
    print()
    if task_md:
        print("── task.md ──────────────────────────────────────────────────────────")
        print(task_md)
        print()
    if buggy_code:
        print("── buggy solution.py ────────────────────────────────────────────────")
        # Number lines for easier span entry
        for i, line in enumerate(buggy_code.splitlines(), 1):
            print(f"  {i:4d}: {line}")
        print()
    else:
        print("  [buggy solution.py not available — check runs directory]")
        print()


def _display_stage2(harvest_rec: dict, fix_diff: str | None):
    """Show oracle information: failing tests and fix diff."""
    print("── Stage 2 reveal ───────────────────────────────────────────────────")
    print(f"  Failing tests: {harvest_rec.get('failing_tests', [])}")
    if fix_diff:
        print()
        print("── Fix diff ─────────────────────────────────────────────────────────")
        print(fix_diff)
    else:
        print("  [fix diff not available]")
    print()


# ── Screening loop ─────────────────────────────────────────────────────────────

def cmd_screen(args):
    harvest_path = Path(args.harvest)
    out_path = Path(args.out)
    runs_dir = Path(args.runs) if args.runs else None
    tasks_dir = Path(args.tasks) if args.tasks else None

    if not harvest_path.exists():
        print(f"error: harvest file not found: {harvest_path}", file=sys.stderr)
        sys.exit(2)

    harvest_records = _read_jsonl(harvest_path)
    if not harvest_records:
        print("No harvest records found.", file=sys.stderr)
        sys.exit(0)

    # Only screen primaries (probes are also screened per spec, but labeled)
    # Actually spec says "Probes go through the same screening"
    to_screen = harvest_records

    # Load existing verdicts (last-line-wins, resumable)
    existing = _load_screen_verdicts(out_path)

    pending = [r for r in to_screen if r["bug_id"] not in existing]
    if not pending:
        print("All records already screened.")
        return

    out_path.parent.mkdir(parents=True, exist_ok=True)
    verdict_file = open(out_path, "a")

    try:
        for harvest_rec in pending:
            bug_id = harvest_rec["bug_id"]

            # Get content from run dirs
            task_md = None
            buggy_code = None
            fix_diff = None

            if runs_dir:
                buggy_code = _get_buggy_content(harvest_rec, runs_dir)
                fix_diff = _get_fix_diff(harvest_rec, runs_dir)

            if tasks_dir:
                task_id = harvest_rec.get("task_id", "")
                task_dir = tasks_dir / task_id
                task_md_path = task_dir / "task.md"
                if task_md_path.exists():
                    task_md = task_md_path.read_text()

            # ── STAGE 1: BLIND ────────────────────────────────────────────────
            _display_stage1(harvest_rec, task_md, buggy_code)

            # Prompt for stage-1 fields
            suspected_spans_raw = _prompt_spans("suspected_spans")
            expected_behavior_note = _prompt(
                "expected_behavior_note (one line: what should the code do that it doesn't)",
            )

            # ── RECORD STAGE-1 BEFORE REVEALING ORACLE ────────────────────────
            # Stage-2 info MUST NOT be displayed before stage-1 fields are recorded.
            # We record stage-1 to a partial record here; stage-2 fields added after reveal.
            stage1_record = {
                "bug_id": bug_id,
                "suspected_spans": suspected_spans_raw if isinstance(suspected_spans_raw, str) else suspected_spans_raw,
                "expected_behavior_note": expected_behavior_note,
            }
            # Write stage-1 partial record (append-only; stage-2 will overwrite with full record)
            verdict_file.write(json.dumps({**stage1_record, "_stage": 1}) + "\n")
            verdict_file.flush()

            # ── STAGE 2: REVEAL ───────────────────────────────────────────────
            _display_stage2(harvest_rec, fix_diff)

            # Fix spans from diff
            fix_spans = _extract_fix_spans(fix_diff) if fix_diff else []

            # Prompt for stage-2 fields
            matched_oracle = _prompt("matched_oracle", valid=MATCH_VALUES)
            nl_visible = _prompt("nl_visible (y/n) — is the bug detectable from task + code alone?", valid=NL_VISIBLE_VALUES)
            contract_completeness = _prompt(
                "contract_completeness (entailed/implied/absent)",
                valid=CONTRACT_VALUES,
            )
            bug_type = _prompt(
                f"bug_type ({'/'.join(sorted(BUG_TYPES))})",
                valid=BUG_TYPES,
            )
            task_domain = _prompt("task_domain (short tag, e.g. parsing/caching/date-handling)")
            structural = _prompt("structural (local/structural)", valid=STRUCTURAL_VALUES)
            single_bug_likely = _prompt("single_bug_likely (yes/no/unclear)", valid=SINGLE_BUG_VALUES)
            interest = _prompt("interest (trivial/moderate/subtle)", valid=INTEREST_VALUES)
            note = _prompt("note (free text, optional)", allow_empty=True)

            # Reconcile spans if stage-1 suspect matches oracle
            acceptable_spans = None
            if matched_oracle != "no" and isinstance(suspected_spans_raw, list):
                raw2 = input(
                    "  acceptable_spans (reconciled answer-key spans, or Enter to use suspected_spans): "
                ).strip()
                if raw2:
                    acceptable_spans = _parse_spans(raw2)
                if not acceptable_spans:
                    acceptable_spans = suspected_spans_raw

            # Build full screen record
            screen_record = {
                "bug_id": bug_id,
                "screener_spans": suspected_spans_raw,
                "expected_behavior_note": expected_behavior_note,
                "matched_oracle": matched_oracle,
                "nl_visible": nl_visible,
                "contract_completeness": contract_completeness,
                "bug_type": bug_type,
                "task_domain": task_domain,
                "structural": structural,
                "single_bug_likely": single_bug_likely,
                "interest": interest,
                "note": note,
                "fix_spans": fix_spans,
                "acceptable_spans": acceptable_spans,
                "decided_at": _now_utc(),
            }

            verdict_file.write(json.dumps(screen_record) + "\n")
            verdict_file.flush()
            print(f"  Recorded: {bug_id}")

    except KeyboardInterrupt:
        print("\nInterrupted — progress saved.", file=sys.stderr)
    finally:
        verdict_file.close()


# ── Main ──────────────────────────────────────────────────────────────────────

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Two-stage blinded human screening of harvested bugs.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument("--harvest", default="factory/pilot/harvest.jsonl", help="Harvest JSONL")
    ap.add_argument("--out", default="factory/pilot/screen.jsonl", help="Output screen JSONL (append-only)")
    ap.add_argument("--runs", default=None, help="Runs directory (for fetching buggy code and diffs)")
    ap.add_argument("--tasks", default=None, help="Tasks directory (for task.md)")

    args = ap.parse_args(argv)
    cmd_screen(args)
    sys.exit(0)


if __name__ == "__main__":
    main()
