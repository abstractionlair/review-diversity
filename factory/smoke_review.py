"""Smoke review: run models over screened bugs and score against curated spans.

Eligibility: complete screen records only, probes excluded, and the bug
must carry a curated answer-key span set (acceptable_spans — captured at
stage 2 when the screener's suspicion matched the oracle, or explicitly
confirmed fix spans). Raw screener_spans are never used as an answer key.

Code under review is rendered WITH line numbers ("NNN| " format) in both
prompt variants; scoring reports exact-overlap and ±3-line overlap as
separate columns (±3 is the pre-registered primary).

Both parsers enforce a strict response grammar: any extra/unparseable
line, missing RATIONALE, mixed none+locations, or invalid location marks
the output malformed (no hit credit); valid parsed locations are still
recorded for diagnostics.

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
import subprocess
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


def _number_lines(code: str) -> str:
    """Render code with 'NNN| ' line-number prefixes (1-based)."""
    return "\n".join(
        f"{i:3d}| {line}" for i, line in enumerate(code.splitlines(), 1)
    )


def _render_prompt(template: str, task_md: str, code: str) -> str:
    return (
        template
        .replace("{task_md}", task_md)
        .replace("{solution_code}", _number_lines(code))
    )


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


# ── Location parsing from model output (strict grammar, finding 13) ──────────

_LOCATION_RE = re.compile(r"^(?:(?P<file>[\w./-]+):)?(?P<range>\d+(?:-\d+)?)$")


def _parse_location_token(token: str) -> dict | None:
    """Parse a single 'file:N', 'file:N-M', 'N', or 'N-M' token strictly."""
    m = _LOCATION_RE.match(token.strip())
    if not m:
        return None
    file_part = m.group("file") or "solution.py"
    return _parse_span(f"{file_part}:{m.group('range')}")


def _parse_point_only_output(text: str) -> tuple[list[dict], bool]:
    """Parse point-only output under a strict grammar.

    Valid outputs are EITHER the single token 'none' OR one location per
    line ('solution.py:N' / 'solution.py:N-M'; bare 'N'/'N-M' tolerated).
    Any extra/unparseable line, a 'none' mixed with locations, or an
    invalid location (e.g. 0, reversed range) marks the output malformed.
    Valid parsed locations are still returned for diagnostics.

    Returns (locations, malformed).
    """
    lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
    if not lines:
        return [], True

    none_lines = [l for l in lines if l.lower() == "none"]
    if none_lines:
        if len(lines) == 1:
            return [], False
        # mixed none + other content -> malformed; still parse what we can
        locations = []
        for line in lines:
            if line.lower() == "none":
                continue
            span = _parse_location_token(line)
            if span:
                locations.append(span)
        return locations, True

    locations: list[dict] = []
    malformed = False
    for line in lines:
        span = _parse_location_token(line)
        if span is None:
            malformed = True
        else:
            locations.append(span)
    return locations, malformed


def _parse_explanatory_output(text: str) -> tuple[list[dict], bool]:
    """Parse explanatory output under a strict grammar.

    Valid outputs are EITHER the single token 'none' OR a sequence of
    blocks, each exactly:

        LOCATION: solution.py:<N or N-M>
        RATIONALE: <non-empty single sentence>

    Violations (extra lines, LOCATION without RATIONALE, RATIONALE without
    LOCATION, invalid location, none mixed with blocks) mark the output
    malformed. Valid parsed locations are still returned for diagnostics.

    Returns (locations, malformed).
    """
    lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
    if not lines:
        return [], True

    none_lines = [l for l in lines if l.lower() == "none"]
    if none_lines:
        if len(lines) == 1:
            return [], False
        malformed = True
        locations = []
        for line in lines:
            if line.upper().startswith("LOCATION:"):
                span = _parse_location_token(line[len("LOCATION:"):].strip())
                if span:
                    locations.append(span)
        return locations, malformed

    locations: list[dict] = []
    malformed = False
    expecting = "location"  # alternates location -> rationale
    for line in lines:
        upper = line.upper()
        if upper.startswith("LOCATION:"):
            if expecting != "location":
                malformed = True  # previous LOCATION missing its RATIONALE
            span = _parse_location_token(line[len("LOCATION:"):].strip())
            if span is None:
                malformed = True
            else:
                locations.append(span)
            expecting = "rationale"
        elif upper.startswith("RATIONALE:"):
            if expecting != "rationale":
                malformed = True  # RATIONALE without preceding LOCATION
            rationale_text = line[len("RATIONALE:"):].strip()
            if not rationale_text:
                malformed = True
            expecting = "location"
        else:
            malformed = True  # extra/unparseable line
    if expecting == "rationale":
        malformed = True  # trailing LOCATION without RATIONALE

    return locations, malformed


# ── Scoring ───────────────────────────────────────────────────────────────────

def _norm_file(path: str) -> str:
    """Normalize a file path for comparison (finding 14)."""
    normed = os.path.normpath(path or "")
    if normed.startswith("./"):
        normed = normed[2:]
    return normed


def _spans_overlap(span_a: dict, span_b: dict, tolerance: int = 3) -> bool:
    """True iff spans reference the same (normalized) file and the line
    ranges overlap within ±tolerance lines."""
    if _norm_file(span_a.get("file", "")) != _norm_file(span_b.get("file", "")):
        return False
    a_start, a_end = span_a["start"], span_a["end"]
    b_start, b_end = span_b["start"], span_b["end"]
    return a_start <= b_end + tolerance and a_end >= b_start - tolerance


def _score_locations(
    claimed_locations: list[dict],
    answer_spans: list[dict],
    tolerance: int = 3,
) -> bool:
    """Return True (hit) iff at least one claimed location overlaps any
    answer span within ±tolerance lines."""
    for loc in claimed_locations:
        for ans in answer_spans:
            if _spans_overlap(loc, ans, tolerance):
                return True
    return False


# ── Content retrieval (exact run_id + buggy_sha, finding 5) ──────────────────

def _get_buggy_code(screen_rec: dict, runs_dir: Path | None) -> str | None:
    """Retrieve buggy solution.py via the exact run_id + buggy_sha carried
    in the screen record."""
    if runs_dir is None:
        return None
    run_id = screen_rec.get("run_id")
    buggy_sha = screen_rec.get("buggy_sha")
    if not run_id or not buggy_sha:
        return None
    run_dir = runs_dir / run_id
    if not run_dir.exists():
        return None
    result = subprocess.run(
        ["git", "show", f"{buggy_sha}:solution.py"],
        cwd=str(run_dir),
        capture_output=True,
    )
    if result.returncode != 0:
        return None
    return result.stdout.decode(errors="replace")


def _get_answer_spans(screen_rec: dict) -> list[dict] | None:
    """Answer key = curated acceptable_spans ONLY (finding 12).

    acceptable_spans is captured at stage 2 either as the screener's
    reconciled spans or as explicitly confirmed fix spans. Raw
    screener_spans are never used (a matched_oracle == 'no' record has no
    curated key and is ineligible).
    """
    spans = screen_rec.get("acceptable_spans")
    if isinstance(spans, list) and spans:
        return spans
    return None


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

    # Eligibility (findings 5, 12): complete records only; probes excluded;
    # must have a curated answer-key span set; matched_oracle != 'no' or
    # nl_visible per spec (matched 'no' already lacks curated spans).
    eligible = []
    for r in screen_records:
        if r.get("_stage"):
            continue  # partial stage-1 record
        if r.get("probe", False):
            continue  # probes are pilot measurement only, never smoke targets
        if r.get("matched_oracle") == "no" and r.get("nl_visible") != "y":
            continue
        if _get_answer_spans(r) is None:
            continue  # no curated span set -> ineligible
        eligible.append(r)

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
            "n_point": 0, "n_expl": 0,
            "hits_point": 0, "hits_expl": 0,
            "hits_exact_point": 0, "hits_exact_expl": 0,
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

                    template = point_template if variant == "point_only" else expl_template
                    prompt_text = _render_prompt(template, task_md, buggy_code)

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

                    if variant == "point_only":
                        locations, malformed = _parse_point_only_output(raw_output)
                    else:
                        locations, malformed = _parse_explanatory_output(raw_output)

                    # Malformed output gets NO hit credit (finding 13);
                    # parsed valid locations remain recorded for diagnostics.
                    hit = False
                    hit_exact = False
                    if not malformed and locations and answer_spans:
                        hit = _score_locations(locations, answer_spans, args.tolerance)
                        hit_exact = _score_locations(locations, answer_spans, 0)

                    record = {
                        "bug_id": bug_id,
                        "model": model,
                        "variant": variant,
                        "hit": hit,                # ±tolerance (pre-registered primary)
                        "hit_exact": hit_exact,    # exact overlap
                        "claimed_locations": locations,
                        "malformed": malformed,
                        "raw_output": raw_output,
                        "answer_spans": answer_spans,
                        "scored_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    }
                    out_file.write(json.dumps(record) + "\n")
                    out_file.flush()

                    key = "point" if variant == "point_only" else "expl"
                    stats[f"n_{key}"] += 1
                    if hit:
                        stats[f"hits_{key}"] += 1
                    if hit_exact:
                        stats[f"hits_exact_{key}"] += 1
                    if malformed:
                        stats[f"malformed_{key}"] += 1

        # Summary: exact-overlap and ±tolerance reported as separate columns
        print(f"\nSmoke review complete: {len(eligible)} bugs × {len(models)} models × 2 variants",
              file=sys.stderr)
        for key, label in (("point", "Point-only"), ("expl", "Explanatory")):
            n = stats[f"n_{key}"]
            if n > 0:
                print(
                    f"  {label}: recall(±{args.tolerance})="
                    f"{stats[f'hits_{key}']}/{n} = {stats[f'hits_{key}']/n:.0%}  "
                    f"recall(exact)={stats[f'hits_exact_{key}']}/{n} = "
                    f"{stats[f'hits_exact_{key}']/n:.0%}  "
                    f"malformed={stats[f'malformed_{key}']}",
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
