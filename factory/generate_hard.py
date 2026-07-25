"""Generate and coherence-gate HARD task bundles (mini-pilot B).

Variant over factory/generate.py: requires FOUR files instead of three
(adds seed.py, a partial/buggy starting implementation the implementer
must extend) and steers the generator prompt toward larger, multi-behavior
tasks. Reuses factory.generate's gate-1..3 logic (stub/reference/flaky
checks against reference.py) unchanged, and adds a gate 4 for seed.py:
must run cleanly (no collection errors) and be genuinely partial — at
least one failing test AND at least one passing test.

Usage
-----
    python factory/generate_hard.py --model <openrouter-model-id> --n 6 \\
                                    --out factory/pilot_hard/tasks [--temp 0.8]

Exit codes
----------
    0  success (including partial — rejected bundles are data)
    1  API error after retries
    2  missing OPENROUTER_API_KEY; namespace isolation unavailable without
       --allow-unisolated (fail closed)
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

from factory import _sandbox
from factory._api import APIError, _call
from factory._sandbox import run_suite
import factory.generate as _gen  # reuse _run_gate, _make_stub, gate machinery


# ── Prompt loading ────────────────────────────────────────────────────────────

def _load_prompt() -> str:
    return (_HERE / "prompts" / "generator_hard.txt").read_text()


# ── Bundle parsing (4 files) ──────────────────────────────────────────────────

_REQUIRED_HARD = {"task.md", "tests/test_task.py", "reference.py", "seed.py"}


def _parse_bundle_hard(text: str) -> dict[str, str] | None:
    pattern = r"<<<FILE:\s*([^>]+)>>>\n(.*?)<<<END FILE>>>"
    matches = re.findall(pattern, text, re.DOTALL)
    if not matches:
        return None
    result = {}
    for fname, content in matches:
        result[fname.strip()] = content
    if not _REQUIRED_HARD.issubset(result.keys()):
        return None
    return result


def _tests_import_reference(tests_content: str) -> bool:
    """True if the test file imports from `reference` (a prompt-compliance
    violation: tests must import from `solution` only, or the coherence
    gate can't distinguish a stub from a working solution — the gate copies
    reference.py into the same directory it stubs solution.py in).
    """
    return bool(re.search(r"^\s*(from|import)\s+reference\b", tests_content, re.MULTILINE))


# ── Seed self-labeling leak check ─────────────────────────────────────────────

# Strong markers that a seed is announcing its own gap. Case-insensitive,
# scanned over the whole seed source. Deliberately conservative: generic
# words like "missing" or "wrong" are excluded (they legitimately appear in
# error-handling code and docstrings describing task behavior).
_LEAK_MARKERS = [
    "incomplete", "todo", "fixme", "unfinished", "not implemented",
    "not yet", "placeholder", "known bug", "intentionally", "on purpose",
    "deliberately", "partial implementation",
]


def _seed_leak_markers(seed_src: str) -> list[str]:
    """Return gap-announcing markers found in seed.py source.

    A seed that documents its own defect ("tie-breaking is INCOMPLETE")
    hands the implementer the answer and re-creates the one-shot failure
    mode this pilot exists to escape. Observed in prompt-dev: sonnet's
    first accepted bundle self-labeled its seed gap in the docstring.
    """
    low = seed_src.lower()
    return [m for m in _LEAK_MARKERS if m in low]


# ── Gate 4: seed partiality ───────────────────────────────────────────────────

def _run_seed_gate(
    bundle: dict[str, str],
    task_dir: Path,
    timeout: int = 60,
    allow_unisolated: bool = False,
) -> tuple[bool, str]:
    """seed.py must run cleanly and be genuinely partial: >=1 failing test
    AND >=1 passing test, zero collection errors, no tamper/timeout/error.
    """
    leaks = _seed_leak_markers(bundle["seed.py"])
    if leaks:
        return False, (
            f"gate4_seed_leak: seed.py announces its own gap "
            f"(markers: {leaks}); the implementer would be handed the answer"
        )
    result = run_suite(
        task_dir=task_dir,
        suite_file="tests/test_task.py",
        timeout=timeout,
        allow_unisolated=allow_unisolated,
        extra_files={
            "tests/test_task.py": bundle["tests/test_task.py"],
            "solution.py": bundle["seed.py"],
        },
    )
    reason = _gen._gate_integrity_reason("gate4_seed", result)
    if reason:
        return False, reason
    if result.collection_errors:
        return False, (
            f"gate4_seed_collection_error: seed.py has collection/import "
            f"errors ({result.collection_errors})"
        )
    if result.returncode == 0:
        return False, (
            "gate4_seed_complete: seed.py already passes the full suite "
            "(not a partial implementation)"
        )
    if not result.failed:
        return False, (
            "gate4_seed_vacuous: seed.py has no parsed failing test nodes "
            "despite non-zero exit"
        )
    if not result.passed:
        return False, (
            "gate4_seed_broken: seed.py passes zero tests (not partial "
            "credit — indistinguishable from a blank stub)"
        )
    return True, ""


# ── Task ID generation ────────────────────────────────────────────────────────

def _make_task_id(index: int, model: str) -> str:
    model_short = model.split("/")[-1].split(":")[0][:20]
    return f"h{index + 1}-{model_short}"


# ── Main ──────────────────────────────────────────────────────────────────────

def main(argv=None, transport=None):
    ap = argparse.ArgumentParser(
        description="Generate and coherence-gate HARD task bundles (with seed.py).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument("--model", required=True, help="OpenRouter model ID")
    ap.add_argument("--n", type=int, default=6, help="Number of bundles to attempt")
    ap.add_argument("--out", default="factory/pilot_hard/tasks", help="Output directory")
    ap.add_argument("--temp", type=float, default=0.8, help="Sampling temperature")
    ap.add_argument("--timeout", type=int, default=60, help="Per-suite timeout (seconds)")
    ap.add_argument(
        "--allow-unisolated", action="store_true",
        help="Run suites without namespace isolation if unavailable "
             "(default: fail closed)",
    )

    args = ap.parse_args(argv)

    if transport is None and not os.environ.get("OPENROUTER_API_KEY"):
        print("error: OPENROUTER_API_KEY not set", file=sys.stderr)
        sys.exit(2)

    isolated_state = _sandbox.ISOLATION_AVAILABLE
    if not isolated_state and not args.allow_unisolated:
        print(
            "error: namespace isolation (unshare -U -p -n --mount-proc --fork) "
            "is unavailable; refusing to run suites. Pass --allow-unisolated "
            "to explicitly accept unisolated execution.",
            file=sys.stderr,
        )
        sys.exit(2)

    out_dir = Path(args.out)
    rejected_dir = out_dir / "_rejected"

    prompt_text = _load_prompt()

    coherent = 0
    rejected = 0
    reject_reasons: dict[str, int] = {}

    for i in range(args.n):
        task_id = _make_task_id(i, args.model)
        print(f"Generating {task_id} ({i + 1}/{args.n})...", file=sys.stderr)

        transcript_path = out_dir / "_transcripts" / f"{task_id}.jsonl"

        try:
            raw_output = _call(
                model=args.model,
                messages=[{"role": "user", "content": prompt_text}],
                temperature=args.temp,
                call_site=f"generate_hard/{task_id}",
                transport=transport,
                transcript_path=transcript_path,
            )
        except APIError as exc:
            print(
                f"error: API failure for {task_id}: {exc} (model={exc.model}, site={exc.call_site})",
                file=sys.stderr,
            )
            sys.exit(1)

        bundle = _parse_bundle_hard(raw_output)

        if bundle is None:
            reason = "parse_error: could not extract required 4 files (task.md, tests/test_task.py, reference.py, seed.py) from model output"
            reject_reasons[reason] = reject_reasons.get(reason, 0) + 1
            task_reject_dir = rejected_dir / task_id
            task_reject_dir.mkdir(parents=True, exist_ok=True)
            (task_reject_dir / "raw_output.txt").write_text(raw_output)
            gate_info = {
                "task_id": task_id, "rejected_at": _now(), "reason": reason,
                "isolated": isolated_state, "allow_unisolated": args.allow_unisolated,
            }
            (task_reject_dir / "gate.json").write_text(json.dumps(gate_info, indent=2))
            rejected += 1
            print(f"  {task_id}: REJECT ({reason})", file=sys.stderr)
            continue

        if _tests_import_reference(bundle["tests/test_task.py"]):
            reason = (
                "tests_import_reference: tests/test_task.py imports from "
                "`reference` instead of `solution` (prompt-compliance "
                "violation; the gate cannot distinguish a stub from a "
                "working solution in this case)"
            )
            reject_reasons[reason] = reject_reasons.get(reason, 0) + 1
            task_reject_dir = rejected_dir / task_id
            task_reject_dir.mkdir(parents=True, exist_ok=True)
            for fname, content in bundle.items():
                fpath = task_reject_dir / fname
                fpath.parent.mkdir(parents=True, exist_ok=True)
                fpath.write_text(content)
            (task_reject_dir / "raw_output.txt").write_text(raw_output)
            gate_info = {
                "task_id": task_id, "rejected_at": _now(), "reason": reason,
                "isolated": isolated_state, "allow_unisolated": args.allow_unisolated,
            }
            (task_reject_dir / "gate.json").write_text(json.dumps(gate_info, indent=2))
            rejected += 1
            print(f"  {task_id}: REJECT ({reason})", file=sys.stderr)
            continue

        task_work_dir = out_dir / "_gate_work" / task_id
        task_work_dir.mkdir(parents=True, exist_ok=True)
        for fname, content in bundle.items():
            fpath = task_work_dir / fname
            fpath.parent.mkdir(parents=True, exist_ok=True)
            fpath.write_text(content)

        # Gates 1-3: reused unchanged from factory.generate, against reference.py.
        passed, reason = _gen._run_gate(
            bundle, task_work_dir, timeout=args.timeout,
            allow_unisolated=args.allow_unisolated,
        )

        if passed:
            # Gate 4: seed.py must be genuinely partial.
            passed, reason = _run_seed_gate(
                bundle, task_work_dir, timeout=args.timeout,
                allow_unisolated=args.allow_unisolated,
            )

        if passed:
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
                "generated_at": _now(),
                "gate": "pass",
                "variant": "hard-seed-v0",
                "isolated": isolated_state,
                "allow_unisolated": args.allow_unisolated,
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
                "task_id": task_id, "rejected_at": _now(), "reason": reason,
                "isolated": isolated_state, "allow_unisolated": args.allow_unisolated,
            }
            (task_reject_dir / "gate.json").write_text(json.dumps(gate_info, indent=2))
            rejected += 1
            print(f"  {task_id}: REJECT ({reason})", file=sys.stderr)

    print(f"\nSummary: {args.n} requested, {coherent} coherent, {rejected} rejected")
    if reject_reasons:
        print("Reject reasons:")
        for reason, count in sorted(reject_reasons.items(), key=lambda x: -x[1]):
            print(f"  {count}x {reason}")


def _now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


if __name__ == "__main__":
    main()
