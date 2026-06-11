"""Generate and coherence-gate task bundles via a generator model.

Usage
-----
    python factory/generate.py --model <openrouter-model-id> --n 6 \\
                               --out factory/pilot/tasks [--temp 0.8]

Exit codes
----------
    0  success (including partial — rejected bundles are data)
    1  API error after retries
    2  missing OPENROUTER_API_KEY
"""

import argparse
import ast
import datetime
import json
import os
import re
import sys
import textwrap
from pathlib import Path

# Allow running as a script or module from the project root
_HERE = Path(__file__).parent
_ROOT = _HERE.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from factory._api import APIError, _call
from factory._sandbox import run_suite


# ── Prompt loading ────────────────────────────────────────────────────────────

def _load_prompt() -> str:
    prompt_path = _HERE / "prompts" / "generator.txt"
    return prompt_path.read_text()


# ── Bundle parsing ────────────────────────────────────────────────────────────

def _parse_bundle(text: str) -> dict[str, str] | None:
    """Parse delimited files from model output.

    Expected format:
        <<<FILE: task.md>>>
        ...content...
        <<<END FILE>>>

    Returns dict {filename: content} or None if parsing fails.
    """
    pattern = r"<<<FILE:\s*([^>]+)>>>\n(.*?)<<<END FILE>>>"
    matches = re.findall(pattern, text, re.DOTALL)
    if not matches:
        return None
    result = {}
    for fname, content in matches:
        fname = fname.strip()
        result[fname] = content
    # Validate required files present
    required = {"task.md", "tests/test_task.py", "reference.py"}
    if not required.issubset(result.keys()):
        return None
    return result


# ── Stub generation ───────────────────────────────────────────────────────────

def _make_stub(reference_src: str) -> str:
    """Replace every function/class body in reference.py with raise NotImplementedError.

    Handles module-level functions and methods inside classes.
    """
    try:
        tree = ast.parse(reference_src)
    except SyntaxError:
        # If reference.py doesn't parse, return a trivially failing stub
        return "raise NotImplementedError\n"

    lines = reference_src.splitlines(keepends=True)

    # Collect (start_line, end_line) for function/method bodies to replace
    # ast node lineno is 1-based
    replacements: list[tuple[int, int, int]] = []  # (body_start, body_end, indent)

    def _collect(node):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if body:
                # body[0] is the first statement; we want to replace from
                # body[0].lineno to the end of the last statement
                body_start = body[0].lineno
                body_end = body[-1].end_lineno
                # Indentation: col_offset of the function + 4
                indent = node.col_offset + 4
                replacements.append((body_start, body_end, indent))
            # Don't recurse into nested functions (rare in stubs)
        elif isinstance(node, ast.ClassDef):
            for child in ast.walk(node):
                if child is not node and isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    _collect(child)

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            # Only top-level and class methods; skip nested (already handled)
            _collect(node)
        elif isinstance(node, ast.ClassDef):
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    _collect(child)

    if not replacements:
        return "raise NotImplementedError\n"

    # Sort by start line, deduplicate
    replacements = sorted(set(replacements), key=lambda x: x[0])

    # Build output by replacing body lines
    out_lines = list(lines)
    # Work from bottom to top so line numbers stay valid
    for body_start, body_end, indent in reversed(replacements):
        # Replace lines [body_start-1 .. body_end-1] (0-indexed) with stub
        stub_line = " " * indent + "raise NotImplementedError\n"
        out_lines[body_start - 1 : body_end] = [stub_line]

    return "".join(out_lines)


# ── Coherence gate ────────────────────────────────────────────────────────────

def _run_gate(bundle: dict[str, str], task_dir: Path, timeout: int = 60) -> tuple[bool, str]:
    """Apply three-gate coherence check. Returns (passed, reason_if_failed)."""
    # Use module-level run_suite binding so tests can patch factory.generate.run_suite
    import factory.generate as _self_mod
    _run_suite = _self_mod.run_suite

    suite_file = "tests/test_task.py"
    tests_content = bundle["tests/test_task.py"]
    reference_content = bundle["reference.py"]

    # Gate 1: suite fails against stub
    stub_content = _make_stub(reference_content)
    result1 = _run_suite(
        task_dir=task_dir,
        suite_file=suite_file,
        timeout=timeout,
        extra_files={
            "tests/test_task.py": tests_content,
            "solution.py": stub_content,
        },
    )
    # Fail = non-zero exit (tests fail) OR collection error counts as failure
    if result1.returncode == 0:
        return False, "gate1_vacuous: suite passed against stub (vacuous suite)"
    if result1.timed_out:
        return False, "gate1_timeout: suite timed out against stub"

    # Gate 2: suite passes against reference.py
    result2 = _run_suite(
        task_dir=task_dir,
        suite_file=suite_file,
        timeout=timeout,
        extra_files={
            "tests/test_task.py": tests_content,
            "solution.py": reference_content,
        },
    )
    if result2.timed_out:
        return False, "gate2_timeout: suite timed out against reference"
    if result2.returncode != 0:
        return False, f"gate2_fail: suite failed against reference ({result2.stdout[-300:]})"

    # Gate 3: suite passes against reference.py a second time (nondeterminism check)
    result3 = _run_suite(
        task_dir=task_dir,
        suite_file=suite_file,
        timeout=timeout,
        extra_files={
            "tests/test_task.py": tests_content,
            "solution.py": reference_content,
        },
    )
    if result3.timed_out:
        return False, "gate3_timeout: suite timed out on second pass"
    if result3.returncode != 0:
        return False, "gate3_flaky: suite passed once but failed second time (nondeterministic)"

    return True, ""


# ── Task ID generation ────────────────────────────────────────────────────────

def _make_task_id(n: int, model: str, index: int) -> str:
    """Generate a task ID like t3-claude-sonnet."""
    model_short = model.split("/")[-1].split(":")[0][:20]
    return f"t{index + 1}-{model_short}"


# ── Main ──────────────────────────────────────────────────────────────────────

def main(argv=None, transport=None):
    ap = argparse.ArgumentParser(
        description="Generate and coherence-gate task bundles.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument("--model", required=True, help="OpenRouter model ID")
    ap.add_argument("--n", type=int, default=6, help="Number of bundles to attempt")
    ap.add_argument("--out", default="factory/pilot/tasks", help="Output directory")
    ap.add_argument("--temp", type=float, default=0.8, help="Sampling temperature")
    ap.add_argument("--timeout", type=int, default=60, help="Per-suite timeout (seconds)")

    args = ap.parse_args(argv)

    # Check for API key (if using real transport)
    if transport is None and not os.environ.get("OPENROUTER_API_KEY"):
        print("error: OPENROUTER_API_KEY not set", file=sys.stderr)
        sys.exit(2)

    out_dir = Path(args.out)
    rejected_dir = out_dir / "_rejected"

    prompt_text = _load_prompt()

    coherent = 0
    rejected = 0
    reject_reasons: dict[str, int] = {}

    for i in range(args.n):
        task_id = _make_task_id(args.n, args.model, i)
        print(f"Generating {task_id} ({i + 1}/{args.n})...", file=sys.stderr)

        transcript_path = out_dir / "_transcripts" / f"{task_id}.jsonl"

        try:
            raw_output = _call(
                model=args.model,
                messages=[{"role": "user", "content": prompt_text}],
                temperature=args.temp,
                call_site=f"generate/{task_id}",
                transport=transport,
                transcript_path=transcript_path,
            )
        except APIError as exc:
            print(
                f"error: API failure for {task_id}: {exc} (model={exc.model}, site={exc.call_site})",
                file=sys.stderr,
            )
            sys.exit(1)

        # Save raw generation transcript alongside
        bundle = _parse_bundle(raw_output)

        if bundle is None:
            reason = "parse_error: could not extract required files from model output"
            reject_reasons[reason] = reject_reasons.get(reason, 0) + 1
            task_reject_dir = rejected_dir / task_id
            task_reject_dir.mkdir(parents=True, exist_ok=True)
            (task_reject_dir / "raw_output.txt").write_text(raw_output)
            gate_info = {
                "task_id": task_id,
                "rejected_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "reason": reason,
            }
            (task_reject_dir / "gate.json").write_text(json.dumps(gate_info, indent=2))
            rejected += 1
            continue

        # Save bundle files temporarily for gate
        task_work_dir = out_dir / "_gate_work" / task_id
        task_work_dir.mkdir(parents=True, exist_ok=True)
        for fname, content in bundle.items():
            fpath = task_work_dir / fname
            fpath.parent.mkdir(parents=True, exist_ok=True)
            fpath.write_text(content)

        passed, reason = _run_gate(bundle, task_work_dir, timeout=args.timeout)

        if passed:
            # Save to accepted location
            task_out_dir = out_dir / task_id
            task_out_dir.mkdir(parents=True, exist_ok=True)
            for fname, content in bundle.items():
                fpath = task_out_dir / fname
                fpath.parent.mkdir(parents=True, exist_ok=True)
                fpath.write_text(content)
            (task_out_dir / "raw_output.txt").write_text(raw_output)
            meta = {
                "task_id": task_id,
                "generator_model": args.model,
                "temperature": args.temp,
                "generated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "gate": "pass",
            }
            (task_out_dir / "meta.json").write_text(json.dumps(meta, indent=2))
            coherent += 1
            print(f"  {task_id}: PASS", file=sys.stderr)
        else:
            reject_reasons[reason] = reject_reasons.get(reason, 0) + 1
            task_reject_dir = rejected_dir / task_id
            task_reject_dir.mkdir(parents=True, exist_ok=True)
            for fname, content in bundle.items():
                fpath = task_reject_dir / fname
                fpath.parent.mkdir(parents=True, exist_ok=True)
                fpath.write_text(content)
            (task_reject_dir / "raw_output.txt").write_text(raw_output)
            gate_info = {
                "task_id": task_id,
                "rejected_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "reason": reason,
            }
            (task_reject_dir / "gate.json").write_text(json.dumps(gate_info, indent=2))
            rejected += 1
            print(f"  {task_id}: REJECT ({reason})", file=sys.stderr)

    # Summary
    print(f"\nSummary: {args.n} requested, {coherent} coherent, {rejected} rejected")
    if reject_reasons:
        print("Reject reasons:")
        for reason, count in sorted(reject_reasons.items(), key=lambda x: -x[1]):
            print(f"  {count}x {reason}")


if __name__ == "__main__":
    main()
