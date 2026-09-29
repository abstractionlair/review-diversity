"""Scripted code-test-debug loop for implementing tasks.

Usage
-----
    python factory/implement.py --task factory/pilot/tasks/t3-gen/ \\
                                --model <openrouter-model-id> \\
                                --out factory/pilot/runs [--max-iters 8] [--temp 0.7]

Exit codes
----------
    0  success (success, exhausted, or aborted — all are data)
    1  API error after retries
    2  missing OPENROUTER_API_KEY or bad arguments; namespace isolation
       unavailable without --allow-unisolated (fail closed)
"""

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import tempfile
from pathlib import Path

_HERE = Path(__file__).parent
_ROOT = _HERE.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from factory import _sandbox
from factory._api import APIError, _call
from factory._sandbox import run_suite


# ── Git helpers ───────────────────────────────────────────────────────────────

def _git(args: list[str], cwd: Path, check: bool = True) -> subprocess.CompletedProcess:
    env = {**os.environ}
    # Preserve a minimal env for git
    result = subprocess.run(
        ["git"] + args,
        cwd=str(cwd),
        capture_output=True,
        text=True,
        env=env,
    )
    if check and result.returncode != 0:
        raise subprocess.CalledProcessError(
            result.returncode, ["git"] + args, result.stdout, result.stderr
        )
    return result


def _init_run_repo(run_dir: Path, task_dir: Path, seed_content: str | None = None) -> str:
    """Init git repo in run_dir, commit initial state (task.md + tests/ [+ seed]).

    seed_content, if given, is written as the initial solution.py instead of
    an empty file (mini-pilot B hard-task variant: implementer starts from a
    partial/buggy seed rather than a blank file). Returns initial commit SHA.
    """
    run_dir.mkdir(parents=True, exist_ok=True)
    _git(["init", "--initial-branch=main"], cwd=run_dir, check=False)
    _git(["init"], cwd=run_dir, check=False)  # fallback for older git
    _git(["config", "user.email", "factory@review-diversity"], cwd=run_dir)
    _git(["config", "user.name", "Bug Factory"], cwd=run_dir)

    # Copy task.md and tests/
    task_md_src = task_dir / "task.md"
    if task_md_src.exists():
        shutil.copy(task_md_src, run_dir / "task.md")

    tests_src = task_dir / "tests"
    tests_dst = run_dir / "tests"
    if tests_src.exists():
        if tests_dst.exists():
            shutil.rmtree(tests_dst)
        shutil.copytree(str(tests_src), str(tests_dst))

    # solution.py starts empty, or from the seed if provided.
    (run_dir / "solution.py").write_text(seed_content if seed_content is not None else "")

    _git(["add", "-A"], cwd=run_dir)
    commit_msg = (
        "Initial commit: task.md + tests + seed.py"
        if seed_content is not None
        else "Initial commit: task.md + tests"
    )
    _git(["commit", "-m", commit_msg], cwd=run_dir)

    result = _git(["rev-parse", "HEAD"], cwd=run_dir)
    return result.stdout.strip()


def _get_sha(run_dir: Path) -> str:
    return _git(["rev-parse", "HEAD"], cwd=run_dir).stdout.strip()


def _tests_byte_identical(run_dir: Path, task_dir: Path) -> bool:
    """Check that tests/ in run_dir matches tests/ from task_dir byte-for-byte."""
    tests_dst = run_dir / "tests"
    tests_src = task_dir / "tests"
    if not tests_src.exists():
        return True
    for src_file in tests_src.rglob("*"):
        if src_file.is_file():
            rel = src_file.relative_to(tests_src)
            dst_file = tests_dst / rel
            if not dst_file.exists():
                return False
            if src_file.read_bytes() != dst_file.read_bytes():
                return False
    return True


def _restore_tests(run_dir: Path, task_dir: Path):
    """Restore tests/ in run_dir from task_dir (overwrite)."""
    tests_src = task_dir / "tests"
    tests_dst = run_dir / "tests"
    if not tests_src.exists():
        return
    if tests_dst.exists():
        shutil.rmtree(tests_dst)
    shutil.copytree(str(tests_src), str(tests_dst))


# ── Prompt loading ────────────────────────────────────────────────────────────

def _load_prompt(prompt_path: Path | None = None) -> str:
    if prompt_path is not None:
        return Path(prompt_path).read_text()
    return (_HERE / "prompts" / "implementer.txt").read_text()


def _build_prompt(task_md: str, test_file: str, current_solution: str, pytest_output: str,
                  prompt_path: Path | None = None) -> str:
    template = _load_prompt(prompt_path)
    return (
        template
        .replace("{task_md}", task_md)
        .replace("{test_file}", test_file)
        .replace("{current_solution}", current_solution)
        .replace("{pytest_output}", pytest_output)
    )


# ── Test feedback formatting ──────────────────────────────────────────────────

def _feedback_text(suite_result, mode: str) -> str:
    """Format suite feedback for the implementer prompt.

    'full'  — raw pytest stdout+stderr (legacy behavior).
    'names' — pass/fail counts and failing test node NAMES only. No
              assertion output, no tracebacks, no expected values: the
              constrained-context variant restores specification
              incompleteness by keeping the oracle's content hidden.
    """
    if mode == "full":
        return suite_result.stdout + suite_result.stderr
    parts = [
        f"{len(suite_result.passed)} passed, {len(suite_result.failed)} failed"
    ]
    if suite_result.failed:
        parts.append("Failing tests:")
        parts.extend(f"  - {name}" for name in suite_result.failed)
    if suite_result.errored:
        parts.append("Errored tests:")
        parts.extend(f"  - {name}" for name in suite_result.errored)
    if suite_result.collection_errors:
        parts.append(
            "Collection errors (your file failed to import cleanly): "
            + ", ".join(suite_result.collection_errors)
        )
    if suite_result.timed_out:
        parts.append("The test suite timed out.")
    return "\n".join(parts)


# ── Output parsing ────────────────────────────────────────────────────────────

_FORMAT_REMINDER = (
    "Your previous response could not be parsed as Python source. "
    "Return ONLY the raw Python source code for solution.py — no markdown, no backticks, no explanations."
)


def _parse_solution(text: str) -> str | None:
    """Extract Python code from model output. Return None if unparseable."""
    text = text.strip()
    # Strip common markdown fences
    if text.startswith("```"):
        lines = text.splitlines()
        # Remove opening fence (possibly ```python)
        start = 1
        end = len(lines)
        for i in range(len(lines) - 1, 0, -1):
            if lines[i].strip() == "```":
                end = i
                break
        text = "\n".join(lines[start:end])
    # Validate it's parseable Python
    try:
        compile(text, "<solution>", "exec")
        return text
    except SyntaxError:
        return None


# ── Main loop ─────────────────────────────────────────────────────────────────

def main(argv=None, transport=None):
    ap = argparse.ArgumentParser(
        description="Run the scripted code-test-debug loop.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument("--task", required=True, help="Task bundle directory")
    ap.add_argument("--model", required=True, help="OpenRouter model ID for implementer")
    ap.add_argument("--out", default="factory/pilot/runs", help="Output directory for runs")
    ap.add_argument("--max-iters", type=int, default=8, help="Max iterations")
    ap.add_argument("--temp", type=float, default=0.7, help="Sampling temperature")
    ap.add_argument("--timeout", type=int, default=60, help="Per-suite timeout (seconds)")
    ap.add_argument(
        "--allow-unisolated", action="store_true",
        help="Run suites without namespace isolation if unavailable "
             "(default: fail closed)",
    )
    ap.add_argument(
        "--seed", default=None,
        help="Path to a seed solution.py (mini-pilot B hard-task variant). "
             "If given, the implementer starts from this partial/buggy "
             "solution instead of an empty file; the first iteration's "
             "prompt shows the seed's own test-run output. Default: empty "
             "start (unchanged legacy behavior).",
    )
    ap.add_argument(
        "--prompt", default=None,
        help="Path to an implementer prompt template (default: "
             "factory/prompts/implementer.txt).",
    )
    ap.add_argument(
        "--feedback", choices=["full", "names"], default="full",
        help="Per-iteration test feedback shown to the model: 'full' = raw "
             "pytest stdout/stderr (legacy); 'names' = pass/fail counts and "
             "failing test NAMES only (constrained-context variant — no "
             "assertion details, no expected values).",
    )

    args = ap.parse_args(argv)

    if transport is None and not os.environ.get("OPENROUTER_API_KEY"):
        print("error: OPENROUTER_API_KEY not set", file=sys.stderr)
        sys.exit(2)

    # Fail closed: refuse to run suites without namespace isolation unless
    # explicitly waived (the isolation state is recorded in meta.jsonl).
    isolated_state = _sandbox.ISOLATION_AVAILABLE
    if not isolated_state and not args.allow_unisolated:
        print(
            "error: namespace isolation (unshare -U -p -n --mount-proc --fork) "
            "is unavailable; refusing to run suites. Pass --allow-unisolated "
            "to explicitly accept unisolated execution.",
            file=sys.stderr,
        )
        sys.exit(2)

    task_dir = Path(args.task)
    if not task_dir.exists():
        print(f"error: task directory not found: {task_dir}", file=sys.stderr)
        sys.exit(2)

    task_md_path = task_dir / "task.md"
    test_file_path = task_dir / "tests" / "test_task.py"
    if not task_md_path.exists() or not test_file_path.exists():
        print(f"error: task directory missing task.md or tests/test_task.py", file=sys.stderr)
        sys.exit(2)

    task_md = task_md_path.read_text()
    test_file_src = test_file_path.read_text()

    seed_content = None
    if args.seed is not None:
        seed_path = Path(args.seed)
        if not seed_path.exists():
            print(f"error: seed file not found: {seed_path}", file=sys.stderr)
            sys.exit(2)
        seed_content = seed_path.read_text()

    prompt_path = Path(args.prompt) if args.prompt is not None else None

    # Create run ID
    model_short = args.model.split("/")[-1][:20]
    task_id = task_dir.name
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S")
    run_id = f"{task_id}__{model_short}__{ts}"

    out_dir = Path(args.out)
    run_dir = out_dir / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    transcript_path = run_dir / "transcript.jsonl"

    # Init git repo (seeded with seed_content if a seed was given)
    initial_sha = _init_run_repo(run_dir, task_dir, seed_content=seed_content)

    meta_lines: list[dict] = []
    outcome = "exhausted"

    if seed_content is not None:
        # Show the implementer the seed's OWN test-run output from iteration
        # 1 onward, so it inherits a partial codebase with visible failures
        # rather than a blank slate with "(no previous run)".
        current_solution = seed_content
        seed_result = run_suite(
            task_dir=run_dir,
            suite_file="tests/test_task.py",
            timeout=args.timeout,
            allow_unisolated=args.allow_unisolated,
        )
        pytest_output = _feedback_text(seed_result, args.feedback)
        meta_lines.append({
            "event": "seed_baseline",
            "sha": initial_sha,
            "returncode": seed_result.returncode,
            "passed_count": len(seed_result.passed),
            "failed_count": len(seed_result.failed),
        })
    else:
        current_solution = ""
        pytest_output = "(no previous run)"

    for iteration in range(1, args.max_iters + 1):
        iter_start = time.time()
        print(f"  Iteration {iteration}/{args.max_iters}...", file=sys.stderr)

        # Restore tests before each run (AC3 postcondition)
        _restore_tests(run_dir, task_dir)

        # Verify tests are still byte-identical
        if not _tests_byte_identical(run_dir, task_dir):
            print(
                "error: test files were modified — aborting",
                file=sys.stderr,
            )
            outcome = "aborted"
            break

        # Build prompt
        prompt = _build_prompt(
            task_md=task_md,
            test_file=test_file_src,
            current_solution=current_solution,
            pytest_output=pytest_output,
            prompt_path=prompt_path,
        )

        # Call model
        try:
            raw_output = _call(
                model=args.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=args.temp,
                call_site=f"implement/{run_id}/iter{iteration}",
                transport=transport,
                transcript_path=transcript_path,
            )
        except APIError as exc:
            print(
                f"error: API failure at iteration {iteration}: {exc}",
                file=sys.stderr,
            )
            # Write partial meta and exit 1
            _write_meta(run_dir, meta_lines, outcome="aborted")
            sys.exit(1)

        # Parse solution
        solution_code = _parse_solution(raw_output)
        if solution_code is None:
            # One retry with format reminder
            print(f"  Iteration {iteration}: unparseable output, retrying...", file=sys.stderr)
            try:
                raw_output2 = _call(
                    model=args.model,
                    messages=[
                        {"role": "user", "content": prompt},
                        {"role": "assistant", "content": raw_output},
                        {"role": "user", "content": _FORMAT_REMINDER},
                    ],
                    temperature=args.temp,
                    call_site=f"implement/{run_id}/iter{iteration}_retry",
                    transport=transport,
                    transcript_path=transcript_path,
                )
                solution_code = _parse_solution(raw_output2)
            except APIError as exc:
                print(f"error: API failure on retry: {exc}", file=sys.stderr)
                outcome = "aborted"
                _write_meta(run_dir, meta_lines, outcome=outcome)
                sys.exit(0)

            if solution_code is None:
                print(f"  Iteration {iteration}: still unparseable after retry — aborted", file=sys.stderr)
                outcome = "aborted"
                break

        # Write solution.py to run_dir
        (run_dir / "solution.py").write_text(solution_code)
        current_solution = solution_code

        # Restore tests again (model may have written over them... check)
        _restore_tests(run_dir, task_dir)

        # Verify tests are byte-identical after writing solution (belt and suspenders)
        if not _tests_byte_identical(run_dir, task_dir):
            print("error: tests modified during iteration — aborting", file=sys.stderr)
            outcome = "aborted"
            break

        # Run test suite in sandbox
        suite_result = run_suite(
            task_dir=run_dir,
            suite_file="tests/test_task.py",
            timeout=args.timeout,
            allow_unisolated=args.allow_unisolated,
        )

        wall_time = time.time() - iter_start
        sha = None

        # Commit regardless of pass/fail
        _git(["add", "-A"], cwd=run_dir)
        passed_count = len(suite_result.passed)
        failed_count = len(suite_result.failed)
        status_str = "PASS" if suite_result.returncode == 0 else f"FAIL({failed_count})"
        if suite_result.timed_out:
            status_str = "TIMEOUT"
        if suite_result.tampered:
            status_str = "TAMPERED"
        commit_msg = f"iter {iteration}: {status_str} pass={passed_count} fail={failed_count}"
        _git(["commit", "-m", commit_msg], cwd=run_dir)
        sha = _get_sha(run_dir)

        pytest_output = _feedback_text(suite_result, args.feedback)

        iter_meta = {
            "iteration": iteration,
            "sha": sha,
            "returncode": suite_result.returncode,
            "passed": suite_result.passed,
            "failed": suite_result.failed,
            "errored": suite_result.errored,
            "skipped": suite_result.skipped,
            "collection_errors": suite_result.collection_errors,
            "passed_count": passed_count,
            "failed_count": failed_count,
            "timed_out": suite_result.timed_out,
            "tampered": suite_result.tampered,
            "isolated": suite_result.isolated,
            "allow_unisolated": args.allow_unisolated,
            "wall_time": round(wall_time, 2),
            "model": args.model,
            "temperature": args.temp,
            "feedback": args.feedback,
        }
        meta_lines.append(iter_meta)

        # Test-tamper: the suite execution modified test files inside the
        # sandbox. The iteration fails loudly, a test-tamper event is
        # recorded, and the run aborts.
        if suite_result.tampered:
            print(
                f"error: TEST TAMPER detected at iteration {iteration} — "
                "test files changed during suite execution; aborting run",
                file=sys.stderr,
            )
            meta_lines.append({
                "event": "test_tamper",
                "iteration": iteration,
                "sha": sha,
                "detail": "test files changed during sandboxed suite execution",
            })
            outcome = "aborted"
            break

        if suite_result.timed_out:
            print(f"  Iteration {iteration}: TIMEOUT", file=sys.stderr)
            continue

        # Passing = suite returncode == 0, full stop.
        if suite_result.returncode == 0:
            outcome = "success"
            print(f"  Iteration {iteration}: all pass — done", file=sys.stderr)
            break

        print(
            f"  Iteration {iteration}: {failed_count} failing, {passed_count} passing",
            file=sys.stderr,
        )

    _write_meta(run_dir, meta_lines, outcome=outcome)
    print(f"Run {run_id}: {outcome}", file=sys.stderr)


def _write_meta(run_dir: Path, meta_lines: list[dict], outcome: str):
    """Append meta.jsonl and final outcome line."""
    meta_path = run_dir / "meta.jsonl"
    with open(meta_path, "w") as f:
        for line in meta_lines:
            f.write(json.dumps(line) + "\n")
        f.write(json.dumps({"outcome": outcome}) + "\n")


if __name__ == "__main__":
    main()
