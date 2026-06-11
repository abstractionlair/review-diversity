"""Generate and coherence-gate task bundles via a generator model.

Usage
-----
    python factory/generate.py --model <openrouter-model-id> --n 6 \\
                               --out factory/pilot/tasks [--temp 0.8]

Exit codes
----------
    0  success (including partial — rejected bundles are data)
    1  API error after retries
    2  missing OPENROUTER_API_KEY; namespace isolation unavailable without
       --allow-unisolated (fail closed)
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

from factory import _sandbox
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

def _make_stub(reference_src: str) -> str | None:
    """Build an importable, interface-preserving stub from reference.py.

    Every function/method body is replaced with `raise NotImplementedError`;
    module-level constants, class definitions, imports and docstrings are
    preserved so the stub imports cleanly and tests fail by *calling* stubbed
    functions, never by failing to import names.

    Returns None for shapes that cannot be stubbed safely (the caller must
    reject the bundle with reason stub_unsupported):
      - reference.py does not parse;
      - reference.py defines no functions/methods at all;
      - the produced stub does not compile.
    """
    try:
        tree = ast.parse(reference_src)
    except SyntaxError:
        return None

    stubbed_count = 0

    class _StubTransformer(ast.NodeTransformer):
        def _stub_body(self, node):
            nonlocal stubbed_count
            stubbed_count += 1
            node.body = [
                ast.Raise(
                    exc=ast.Name(id="NotImplementedError", ctx=ast.Load()),
                    cause=None,
                )
            ]
            return node

        def visit_FunctionDef(self, node):  # noqa: N802
            return self._stub_body(node)

        def visit_AsyncFunctionDef(self, node):  # noqa: N802
            return self._stub_body(node)

        # ClassDef: generic_visit recurses into methods.

    new_tree = _StubTransformer().visit(tree)
    ast.fix_missing_locations(new_tree)

    if stubbed_count == 0:
        # No functions to stub: a "reference" of bare expressions/constants
        # cannot produce a meaningful failing stub.
        return None

    try:
        stub_src = ast.unparse(new_tree) + "\n"
        compile(stub_src, "<stub>", "exec")
    except (SyntaxError, ValueError):
        return None
    return stub_src


# ── Coherence gate ────────────────────────────────────────────────────────────

def _gate_integrity_reason(gate: str, result) -> str | None:
    """Integrity preconditions every gate run must satisfy (residual A).

    The junit file lives in the untrusted workdir, so parsed nodes are
    never trusted alone: any tampered / error-status / timed-out
    SuiteResult rejects the bundle with that reason.
    """
    if result.tampered:
        return f"{gate}_tampered: test files changed during the gate run"
    if result.error:
        return f"{gate}_error: suite run error ({result.error})"
    if result.timed_out:
        return f"{gate}_timeout: suite timed out"
    return None


def _run_gate(
    bundle: dict[str, str],
    task_dir: Path,
    timeout: int = 60,
    allow_unisolated: bool = False,
) -> tuple[bool, str]:
    """Apply three-gate coherence check. Returns (passed, reason_if_failed).

    Gate 1 (stub run) requires: returncode != 0 AND >=1 parsed failed node
    AND zero collection errors — pytest's exit status cross-checks the
    parsed junit nodes, since the junit file lives in the untrusted
    workdir. Gates 2-3 (reference runs) require returncode == 0 AND zero
    failed/errored nodes. Any tampered/error/timeout SuiteResult anywhere
    in the gate rejects with that reason.
    """
    # Use module-level run_suite binding so tests can patch factory.generate.run_suite
    import factory.generate as _self_mod
    _run_suite = _self_mod.run_suite

    suite_file = "tests/test_task.py"
    tests_content = bundle["tests/test_task.py"]
    reference_content = bundle["reference.py"]

    # Gate 1: suite must genuinely FAIL against an importable stub
    stub_content = _make_stub(reference_content)
    if stub_content is None:
        return False, (
            "stub_unsupported: reference.py shape cannot be stubbed "
            "(unparseable, no functions, or stub does not compile)"
        )
    result1 = _run_suite(
        task_dir=task_dir,
        suite_file=suite_file,
        timeout=timeout,
        allow_unisolated=allow_unisolated,
        extra_files={
            "tests/test_task.py": tests_content,
            "solution.py": stub_content,
        },
    )
    reason = _gate_integrity_reason("gate1", result1)
    if reason:
        return False, reason
    if result1.collection_errors:
        return False, (
            "gate1_collection_error: suite has collection/import errors "
            f"against the stub ({result1.collection_errors}); a collection "
            "error does not count as non-vacuous"
        )
    if result1.returncode == 0:
        return False, (
            "gate1_vacuous: suite exited 0 against stub (vacuous suite)"
        )
    if not result1.failed:
        return False, (
            "gate1_vacuous: no parsed failing test nodes against stub "
            "despite non-zero exit (vacuous or inconsistent suite)"
        )

    # Gates 2-3: suite passes against reference.py, twice (gate 3 is the
    # nondeterminism check). Exit status AND parsed nodes must agree.
    for gate_name in ("gate2", "gate3"):
        result = _run_suite(
            task_dir=task_dir,
            suite_file=suite_file,
            timeout=timeout,
            allow_unisolated=allow_unisolated,
            extra_files={
                "tests/test_task.py": tests_content,
                "solution.py": reference_content,
            },
        )
        reason = _gate_integrity_reason(gate_name, result)
        if reason:
            return False, reason
        if result.returncode != 0:
            if gate_name == "gate3":
                return False, (
                    "gate3_flaky: suite passed once but failed second time "
                    "(nondeterministic)"
                )
            return False, (
                f"gate2_fail: suite failed against reference "
                f"({result.stdout[-300:]})"
            )
        if result.failed or result.errored:
            return False, (
                f"{gate_name}_inconsistent: suite exited 0 against reference "
                f"but junit reports failed={result.failed} "
                f"errored={result.errored} (untrusted junit disagrees with "
                f"exit status)"
            )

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
    ap.add_argument(
        "--allow-unisolated", action="store_true",
        help="Run suites without namespace isolation if unavailable "
             "(default: fail closed)",
    )

    args = ap.parse_args(argv)

    # Check for API key (if using real transport)
    if transport is None and not os.environ.get("OPENROUTER_API_KEY"):
        print("error: OPENROUTER_API_KEY not set", file=sys.stderr)
        sys.exit(2)

    # Fail closed: refuse to run suites without namespace isolation unless
    # explicitly waived.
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
                "isolated": isolated_state,
                "allow_unisolated": args.allow_unisolated,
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

        passed, reason = _run_gate(
            bundle, task_work_dir, timeout=args.timeout,
            allow_unisolated=args.allow_unisolated,
        )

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
                "task_id": task_id,
                "rejected_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "reason": reason,
                "isolated": isolated_state,
                "allow_unisolated": args.allow_unisolated,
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
