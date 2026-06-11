"""Smoke review: run models over screened bugs and score against curated spans.

Usage
-----
    python factory/smoke_review.py --screen factory/pilot/screen.jsonl \\
                                   --models <id,id[,id]> \\
                                   --out factory/pilot/smoke.jsonl

Exit codes
----------
    0  success
    1  API error after retries
    2  missing OPENROUTER_API_KEY or missing --models
"""

import argparse
import datetime
import json
import os
import re
import sys
from pathlib import Path

_HERE = Path(__file__).parent
_ROOT = _HERE.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from factory._api import APIError, _call


# ── Prompt loading ────────────────────────────────────────────────────────────

def _load_prompt(name: str) -> str:
    return (_HERE / "prompts" / name).read_text()


# ── Span parsing (same as curate.py / screen.py) ─────────────────────────────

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


# ── Location parsing from model output ───────────────────────────────────────

def _parse_point_only_output(text: str) -> tuple[list[dict], bool]:
    """Parse point-only prompt output.

    Expected format: one location per line: solution.py:<line> or solution.py:<start>-<end>
    or 'none'.

    Returns (locations, malformed).
    Malformed = True if output has no recognizable locations and isn't 'none'.
    """
    text = text.strip()
    if text.lower() == "none":
        return [], False

    locations = []
    found_any = False
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        # Match: solution.py:N or solution.py:N-M or bare N or N-M
        m = re.match(r"(?:solution\.py:)?(\d+(?:-\d+)?)\s*$", line)
        if m:
            found_any = True
            span = _parse_span(m.group(1))
            if span:
                locations.append(span)

    malformed = not found_any and bool(text)
    return locations, malformed


def _parse_explanatory_output(text: str) -> tuple[list[dict], bool]:
    """Parse explanatory prompt output.

    Expected format:
        LOCATION: solution.py:<line>
        RATIONALE: <one sentence>

    Returns (locations, malformed).
    """
    text = text.strip()
    if text.lower() == "none":
        return [], False

    locations = []
    found_any = False
    for line in text.splitlines():
        line = line.strip()
        if line.upper().startswith("LOCATION:"):
            rest = line[len("LOCATION:"):].strip()
            found_any = True
            # Extract the span part
            m = re.match(r"(?:solution\.py:)?(\d+(?:-\d+)?)\s*$", rest)
            if m:
                span = _parse_span(m.group(1))
                if span:
                    locations.append(span)

    malformed = not found_any and bool(text)
    return locations, malformed


# ── Scoring ───────────────────────────────────────────────────────────────────

def _spans_overlap(span_a: dict, span_b: dict, tolerance: int = 3) -> bool:
    """Return True if span_a overlaps span_b within ±tolerance lines."""
    a_start, a_end = span_a["start"], span_a["end"]
    b_start, b_end = span_b["start"], span_b["end"]
    # Expand b by tolerance
    b_start_exp = b_start - tolerance
    b_end_exp = b_end + tolerance
    # Overlap check
    return a_start <= b_end_exp and a_end >= b_start_exp


def _score_locations(
    claimed_locations: list[dict],
    answer_spans: list[dict],
    tolerance: int = 3,
) -> bool:
    """Return True (hit) iff at least one claimed location overlaps any answer span.

    Per spec: "overlap or within ±3 lines".
    """
    for loc in claimed_locations:
        for ans in answer_spans:
            if _spans_overlap(loc, ans, tolerance):
                return True
    return False


# ── Content retrieval ─────────────────────────────────────────────────────────

def _get_buggy_code(screen_rec: dict, runs_dir: Path | None) -> str | None:
    """Retrieve buggy solution.py from run dir."""
    if runs_dir is None:
        return None
    run_id = screen_rec.get("run_id") or screen_rec.get("bug_id", "").split("__probe")[0]
    # Try to find the run_id from a harvest file? For now look it up by bug_id
    # The bug_id is constructed as task_id__model_short or task_id__model_short__probe
    # We need to find the run_dir
    bug_id = screen_rec.get("bug_id", "")
    # Try direct lookup
    if not runs_dir.exists():
        return None
    # scan run dirs for matching bug_id prefix
    for run_dir in sorted(runs_dir.iterdir()):
        if not run_dir.is_dir():
            continue
        # The run_id in meta.jsonl should match
        meta_path = run_dir / "meta.jsonl"
        if not meta_path.exists():
            continue
        # Check if this run produced this bug
        # Use the harvest logic: task_id and impl_model from run dir name
        if _run_matches_bug(run_dir.name, bug_id):
            buggy_sha = _get_buggy_sha_for_bug(run_dir, bug_id)
            if buggy_sha:
                import subprocess
                result = subprocess.run(
                    ["git", "show", f"{buggy_sha}:solution.py"],
                    cwd=str(run_dir),
                    capture_output=True,
                )
                if result.returncode == 0:
                    return result.stdout.decode(errors="replace")
    return None


def _run_matches_bug(run_name: str, bug_id: str) -> bool:
    """Check if run_name could have produced bug_id."""
    # bug_id is "task__model" or "task__model__probe"
    bug_base = bug_id.replace("__probe", "")
    parts = run_name.split("__")
    if len(parts) >= 2:
        candidate = parts[0] + "__" + parts[1]
        return candidate == bug_base
    return False


def _get_buggy_sha_for_bug(run_dir: Path, bug_id: str) -> str | None:
    """Get buggy_sha by reading meta.jsonl and finding last failing iteration."""
    meta_path = run_dir / "meta.jsonl"
    if not meta_path.exists():
        return None
    lines = meta_path.read_text().splitlines()
    iters = []
    outcome = "unknown"
    for line in lines:
        line = line.strip()
        if not line:
            continue
        rec = json.loads(line)
        if "outcome" in rec and len(rec) == 1:
            outcome = rec["outcome"]
        else:
            iters.append(rec)
    if outcome != "success":
        return None
    sol_iters = [r for r in iters if "sha" in r]
    first_passing = None
    for r in sol_iters:
        if r.get("failed_count", 1) == 0 and not r.get("timed_out"):
            first_passing = r
            break
    if first_passing is None:
        return None
    first_pass_idx = sol_iters.index(first_passing)
    pre_pass = sol_iters[:first_pass_idx]
    failing = [r for r in pre_pass if r.get("failed_count", 0) > 0]
    if not failing:
        return None
    if "probe" in bug_id:
        # probe: earliest with different failing set than primary
        primary_failing = frozenset(failing[-1].get("failed", []))
        for r in failing[:-1]:
            if frozenset(r.get("failed", [])) != primary_failing:
                return r["sha"]
        return None
    else:
        return failing[-1]["sha"]


def _get_answer_spans(screen_rec: dict) -> list[dict]:
    """Get curated answer-key spans from screen record."""
    # Prefer acceptable_spans if available and matched_oracle != no
    acceptable = screen_rec.get("acceptable_spans")
    if acceptable and isinstance(acceptable, list):
        return acceptable
    screener = screen_rec.get("screener_spans")
    if screener and isinstance(screener, list):
        return screener
    fix_spans = screen_rec.get("fix_spans")
    if fix_spans and isinstance(fix_spans, list):
        return fix_spans
    return []


def _get_task_md(screen_rec: dict, tasks_dir: Path | None) -> str | None:
    if tasks_dir is None:
        return None
    task_id = screen_rec.get("task_id", "")
    task_md_path = tasks_dir / task_id / "task.md"
    if task_md_path.exists():
        return task_md_path.read_text()
    return None


# ── Main ──────────────────────────────────────────────────────────────────────

def main(argv=None, transport=None):
    ap = argparse.ArgumentParser(
        description="Smoke review: model reviews over screened bugs.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument("--screen", default="factory/pilot/screen.jsonl", help="Screen JSONL")
    ap.add_argument("--models", required=True, help="Comma-separated model IDs")
    ap.add_argument("--out", default="factory/pilot/smoke.jsonl", help="Output JSONL")
    ap.add_argument("--temp", type=float, default=0.0, help="Sampling temperature")
    ap.add_argument("--runs", default=None, help="Runs directory")
    ap.add_argument("--tasks", default=None, help="Tasks directory")
    ap.add_argument("--tolerance", type=int, default=3, help="Span overlap tolerance (lines)")

    args = ap.parse_args(argv)

    if transport is None and not os.environ.get("OPENROUTER_API_KEY"):
        print("error: OPENROUTER_API_KEY not set", file=sys.stderr)
        sys.exit(2)

    models = [m.strip() for m in args.models.split(",") if m.strip()]
    if not models:
        print("error: --models is required", file=sys.stderr)
        sys.exit(2)

    screen_path = Path(args.screen)
    out_path = Path(args.out)
    runs_dir = Path(args.runs) if args.runs else None
    tasks_dir = Path(args.tasks) if args.tasks else None

    if not screen_path.exists():
        print(f"error: screen file not found: {screen_path}", file=sys.stderr)
        sys.exit(2)

    screen_records = _read_jsonl_simple(screen_path)
    # Filter: only primaries with matched_oracle != no OR nl_visible = y
    # Also skip partial records (stage:1 only)
    eligible = [
        r for r in screen_records
        if not r.get("_stage")  # skip partial stage-1 records
        and not r.get("probe", False)
        and (r.get("matched_oracle") != "no" or r.get("nl_visible") == "y")
    ]

    if not eligible:
        print("No eligible bugs to review.", file=sys.stderr)
        sys.exit(0)

    point_template = _load_prompt("smoke_point_only.txt")
    expl_template = _load_prompt("smoke_explanatory.txt")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_file = open(out_path, "w")

    transcript_path = out_path.parent / "smoke_transcript.jsonl"

    try:
        stats = {
            "total": 0, "hits_point": 0, "hits_expl": 0,
            "malformed_point": 0, "malformed_expl": 0,
        }

        for screen_rec in eligible:
            bug_id = screen_rec["bug_id"]
            answer_spans = _get_answer_spans(screen_rec)
            buggy_code = _get_buggy_code(screen_rec, runs_dir)
            task_md = _get_task_md(screen_rec, tasks_dir)

            if not buggy_code:
                print(f"  {bug_id}: skipping (no buggy code available)", file=sys.stderr)
                continue
            if not task_md:
                task_md = screen_rec.get("expected_behavior_note", "(no task description available)")

            for model in models:
                for variant in ("point_only", "explanatory"):
                    print(f"  {bug_id} / {model} / {variant}...", file=sys.stderr)

                    if variant == "point_only":
                        prompt_text = (
                            point_template
                            .replace("{task_md}", task_md)
                            .replace("{solution_code}", buggy_code)
                        )
                    else:
                        prompt_text = (
                            expl_template
                            .replace("{task_md}", task_md)
                            .replace("{solution_code}", buggy_code)
                        )

                    try:
                        raw_output = _call(
                            model=model,
                            messages=[{"role": "user", "content": prompt_text}],
                            temperature=args.temp,
                            call_site=f"smoke/{bug_id}/{model}/{variant}",
                            transport=transport,
                            transcript_path=transcript_path,
                        )
                    except APIError as exc:
                        print(
                            f"error: API failure for {bug_id}/{model}: {exc}",
                            file=sys.stderr,
                        )
                        sys.exit(1)

                    # Parse output
                    if variant == "point_only":
                        locations, malformed = _parse_point_only_output(raw_output)
                    else:
                        locations, malformed = _parse_explanatory_output(raw_output)

                    # Score
                    hit = False
                    if not malformed and locations and answer_spans:
                        hit = _score_locations(locations, answer_spans, args.tolerance)

                    record = {
                        "bug_id": bug_id,
                        "model": model,
                        "variant": variant,
                        "hit": hit,
                        "claimed_locations": locations,
                        "malformed": malformed,
                        "raw_output": raw_output,
                        "answer_spans": answer_spans,
                        "scored_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    }
                    out_file.write(json.dumps(record) + "\n")
                    out_file.flush()

                    stats["total"] += 1
                    if hit and variant == "point_only":
                        stats["hits_point"] += 1
                    if hit and variant == "explanatory":
                        stats["hits_expl"] += 1
                    if malformed and variant == "point_only":
                        stats["malformed_point"] += 1
                    if malformed and variant == "explanatory":
                        stats["malformed_expl"] += 1

        # Summary
        print(f"\nSmoke review complete: {len(eligible)} bugs × {len(models)} models × 2 variants",
              file=sys.stderr)
        print(f"  Total records: {stats['total']}", file=sys.stderr)
        if stats["total"] > 0:
            n_point = stats["total"] // 2
            n_expl = stats["total"] // 2
            if n_point > 0:
                print(
                    f"  Point-only recall: {stats['hits_point']}/{n_point} = "
                    f"{stats['hits_point']/n_point:.0%}",
                    file=sys.stderr,
                )
            if n_expl > 0:
                print(
                    f"  Explanatory recall: {stats['hits_expl']}/{n_expl} = "
                    f"{stats['hits_expl']/n_expl:.0%}",
                    file=sys.stderr,
                )
            if stats["malformed_point"] + stats["malformed_expl"] > 0:
                print(
                    f"  Malformed: point={stats['malformed_point']}, expl={stats['malformed_expl']}",
                    file=sys.stderr,
                )

    finally:
        out_file.close()

    sys.exit(0)


def _read_jsonl_simple(path: Path) -> list[dict]:
    if not path.exists():
        return []
    records = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if line:
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return records


if __name__ == "__main__":
    main()
