"""Reference-reject harvesting pipeline (mini-pilot A, 2026-07-14).

Context: the 2026-06-12 micro-pilot (factory/pilot/SUMMARY.md) rejected 4 of
12 generated task bundles because the generator's own "reference" solution
failed its own test suite (generate.py gate 2). Inspection showed these
rejects are not uniform: t1 is oracle-corrupt (the test file self-
contradicts), t2/t4 are plausibly real local reference bugs, t3 is a
task/test ambiguity. This module makes "reference-reject harvesting" real:
for each gate2_fail reject, decide whether the failure is a genuine,
repairable reference bug or an unusable oracle-corrupt bundle, repair the
former to a verified fix, and run a blinded model detectability screen
against the repair-derived answer key.

Three stages, each a resumable/append-only JSONL pass over the SAME kind of
input (a directory of generate.py's `_rejected/<task_id>/` bundles):

  gate    -- task/test consistency screen. Filters to gate2_fail rejects
             only; runs a structural self-contradiction check plus a judge
             model call; PASS bundles proceed to repair, REJECT bundles do
             not (oracle-corrupt, unrepairable by construction: no correct
             implementation could pass a wrong or self-contradictory test).
  repair  -- seeded scripted code-test-debug loop (same discipline as
             implement.py) starting from the buggy reference.py itself
             (not empty). The buggy state is always the ORIGINAL seed
             (iteration 0); intermediate repair iterations are the
             repairer's scratch work, not additional bugs. Fix diff is
             re-verified by re-running the suite against both pinned
             states, same as harvest.py.
  screen  -- blinded model detectability: a reviewer model sees ONLY
             task.md + the buggy (seed) reference.py -- never the tests --
             under both the point-only and explanatory prompt variants
             (reused byte-identical from smoke_review.py), scored against
             the repair diff's fix spans.

Usage
-----
    python factory/refreject.py gate   --rejected-dir DIR --judge-model M \\
                                       --out FILE.jsonl [--limit N]
    python factory/refreject.py repair --rejected-dir DIR --gate FILE.jsonl \\
                                       --model M --out-runs DIR --out FILE.jsonl \\
                                       [--max-iters 5] [--limit N]
    python factory/refreject.py screen --rejected-dir DIR --repair FILE.jsonl \\
                                       --models M[,M...] --out FILE.jsonl \\
                                       [--limit N]

Exit codes
----------
    0  success (partial results are data, not errors)
    1  API error after retries
    2  missing OPENROUTER_API_KEY, bad arguments, or namespace isolation
       unavailable without --allow-unisolated
"""

import argparse
import ast
import datetime
import json
import os
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

_HERE = Path(__file__).parent
_ROOT = _HERE.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from factory import _sandbox
from factory._api import APIError, _call
from factory._sandbox import run_suite
from factory.harvest import (
    _get_diff,
    _get_file_at,
    _apply_diff_roundtrip,
    _diff_stats,
    _reverify_state,
)
from factory.implement import (
    _git,
    _get_sha,
    _tests_byte_identical,
    _restore_tests,
    _parse_solution,
    _FORMAT_REMINDER,
)
from factory.screen import _extract_fix_spans
from factory.smoke_review import (
    _number_lines,
    _parse_point_only_output,
    _parse_explanatory_output,
    _score_locations,
)


def _now_utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _load_prompt(name: str) -> str:
    return (_HERE / "prompts" / name).read_text()


def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    records = []
    for i, line in enumerate(path.read_text().splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as exc:
            print(f"error: malformed JSON in {path} at line {i}: {exc}", file=sys.stderr)
            sys.exit(2)
    return records


def _load_done_ids(out_path: Path) -> set[str]:
    """bug_ids already present in an append-only output file (resumability)."""
    return {r["bug_id"] for r in _read_jsonl(out_path) if "bug_id" in r}


# ── Bundle discovery ──────────────────────────────────────────────────────────

def _discover_rejects(rejected_dir: Path) -> list[Path]:
    """Every subdirectory of rejected_dir containing task.md + reference.py +
    tests/test_task.py + gate.json, sorted for determinism."""
    if not rejected_dir.exists():
        return []
    out = []
    for d in sorted(rejected_dir.iterdir(), key=lambda p: p.name):
        if not d.is_dir():
            continue
        if (d / "task.md").exists() and (d / "reference.py").exists() \
                and (d / "tests" / "test_task.py").exists() and (d / "gate.json").exists():
            out.append(d)
    return out


def _safe_filename(bug_id: str) -> str:
    """bug_id -> filesystem-safe basename for per-bundle transcript files."""
    return re.sub(r"[^A-Za-z0-9._-]", "_", bug_id)


def _bundle_id(rejected_dir: Path, task_dir: Path) -> str:
    """Stable ID disambiguating which _rejected root a task_id came from
    (the 2026-06-12 pilot's rejects vs. a fresh generation run share IDs
    like t1-... / t2-... by construction of generate.py's task-id scheme)."""
    root_tag = rejected_dir.parent.parent.name  # .../<run>/tasks/_rejected -> <run>
    return f"{root_tag}::{task_dir.name}"


# ── Stage 1: task/test consistency gate ───────────────────────────────────────

_ASSERT_EQ_RE = None  # unused placeholder; AST-based check below


def _structural_self_contradiction(test_src: str) -> tuple[bool, str]:
    """Cheap, deterministic tripwire (no model call): does any single test
    function contain two `assert <expr> == <literal>` statements with the
    identical left-hand expression source but different right-hand literal
    values? This is exactly the t1 pattern (two contradictory asserts on
    result[2] left in by the generator model). A narrow heuristic by
    design -- it catches flagrant self-contradiction cheaply; the judge
    model call below covers everything else (including cross-test and
    task-vs-test inconsistency).
    """
    try:
        tree = ast.parse(test_src)
    except SyntaxError as exc:
        return True, f"test file does not parse: {exc}"

    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef):
            continue
        seen: dict[str, str] = {}
        for stmt in ast.walk(node):
            if not isinstance(stmt, ast.Assert):
                continue
            test = stmt.test
            if not (isinstance(test, ast.Compare) and len(test.ops) == 1
                    and isinstance(test.ops[0], ast.Eq)):
                continue
            lhs, rhs = test.left, test.comparators[0]
            # Only trust literal RHS (constants / lists / tuples of constants) --
            # this is deliberately conservative to avoid false positives on
            # dynamic expressions.
            try:
                rhs_src = ast.dump(rhs)
                lhs_src = ast.dump(lhs)
            except Exception:  # noqa: BLE001
                continue
            if not _is_literalish(rhs):
                continue
            if lhs_src in seen and seen[lhs_src] != rhs_src:
                return True, (
                    f"function {node.name!r} asserts the same expression "
                    f"equals two different literal values "
                    f"({ast.unparse(lhs)} == ... twice with different RHS)"
                )
            seen[lhs_src] = rhs_src

    return False, ""


def _is_literalish(node: ast.AST) -> bool:
    if isinstance(node, ast.Constant):
        return True
    if isinstance(node, (ast.List, ast.Tuple)):
        return all(_is_literalish(e) for e in node.elts)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        return _is_literalish(node.operand)
    return False


def _extract_json_block(text: str) -> dict | None:
    m = re.search(r"```(?:json)?\s*\n(.*?)```", text, re.DOTALL)
    candidate = m.group(1) if m else text
    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        return None


def _rerun_reference(task_dir: Path, *, timeout: int, allow_unisolated: bool):
    """Fresh, authoritative suite run of reference.py against its own tests
    (do not trust gate.json's free-text reason string)."""
    tests_content = (task_dir / "tests" / "test_task.py").read_text()
    reference_content = (task_dir / "reference.py").read_text()
    return run_suite(
        task_dir=task_dir,
        suite_file="tests/test_task.py",
        timeout=timeout,
        allow_unisolated=allow_unisolated,
        extra_files={
            "tests/test_task.py": tests_content,
            "solution.py": reference_content,
        },
    )


def _gate_one(
    rejected_dir: Path,
    task_dir: Path,
    *,
    judge_model: str,
    judge_temp: float,
    timeout: int,
    allow_unisolated: bool,
    transport,
    transcript_path: Path,
) -> dict | None:
    """Returns a gate record, or None if this bundle is out of scope
    (reject reason is not gate2_fail -- a different failure mode, e.g. a
    vacuous or flaky suite, which this pipeline does not attempt to repair)."""
    gate_info = json.loads((task_dir / "gate.json").read_text())
    reason = gate_info.get("reason", "")
    if not reason.startswith("gate2_fail"):
        return None

    bug_id = _bundle_id(rejected_dir, task_dir)
    task_md = (task_dir / "task.md").read_text()
    test_src = (task_dir / "tests" / "test_task.py").read_text()

    result = _rerun_reference(task_dir, timeout=timeout, allow_unisolated=allow_unisolated)
    if result.timed_out or result.tampered or result.error:
        return {
            "bug_id": bug_id, "task_id": task_dir.name, "verdict": "reject",
            "reason": f"rerun_integrity_failure (timed_out={result.timed_out} "
                      f"tampered={result.tampered} error={result.error})",
            "failing_tests": [], "decided_at": _now_utc(),
        }
    if result.returncode == 0 and not result.failed and not result.errored:
        # Not actually failing on rerun -- generator/environment nondeterminism.
        return {
            "bug_id": bug_id, "task_id": task_dir.name, "verdict": "reject",
            "reason": "rerun_passes: reference now passes on rerun (nondeterministic "
                      "or was misclassified at generation time)",
            "failing_tests": [], "decided_at": _now_utc(),
        }
    failing_tests = sorted(set(result.failed) | set(result.errored))
    if result.collection_errors:
        return {
            "bug_id": bug_id, "task_id": task_dir.name, "verdict": "reject",
            "reason": f"collection_errors on rerun: {result.collection_errors}",
            "failing_tests": failing_tests, "decided_at": _now_utc(),
        }
    if not failing_tests:
        return {
            "bug_id": bug_id, "task_id": task_dir.name, "verdict": "reject",
            "reason": "no_failed_nodes: non-zero exit but no parsed failing test nodes",
            "failing_tests": [], "decided_at": _now_utc(),
        }

    structural_bad, structural_detail = _structural_self_contradiction(test_src)

    template = _load_prompt("consistency_judge.txt")
    prompt = (
        template
        .replace("{task_md}", task_md)
        .replace("{test_file}", test_src)
        .replace("{failing_test_names}", "\n".join(f"- {t}" for t in failing_tests))
    )
    try:
        raw = _call(
            model=judge_model, messages=[{"role": "user", "content": prompt}],
            temperature=judge_temp, call_site=f"refreject/gate/{bug_id}",
            transport=transport, transcript_path=transcript_path,
        )
    except APIError as exc:
        return {
            "bug_id": bug_id, "task_id": task_dir.name, "verdict": "reject",
            "reason": f"judge_api_failure: {exc}",
            "failing_tests": failing_tests, "structural_self_contradiction": structural_bad,
            "decided_at": _now_utc(),
        }

    parsed = _extract_json_block(raw)
    if parsed is None or "tests" not in parsed or "overall" not in parsed:
        # Fail closed: an unparseable judge response cannot certify coherence.
        return {
            "bug_id": bug_id, "task_id": task_dir.name, "verdict": "reject",
            "reason": "judge_output_unparseable",
            "failing_tests": failing_tests, "structural_self_contradiction": structural_bad,
            "structural_detail": structural_detail, "judge_raw": raw,
            "judge_model": judge_model, "decided_at": _now_utc(),
        }

    judge_tests = {t.get("name"): t for t in parsed.get("tests", []) if isinstance(t, dict)}
    contradicts = [n for n, t in judge_tests.items() if t.get("verdict") == "contradicts"]
    missing = [n for n in failing_tests if n not in judge_tests]
    judge_incoherent = parsed.get("overall") == "incoherent"
    judge_self_contra = bool(parsed.get("self_contradiction_found"))

    is_coherent = (
        not structural_bad
        and not judge_incoherent
        and not judge_self_contra
        and not contradicts
    )

    record = {
        "bug_id": bug_id,
        "task_id": task_dir.name,
        "rejected_dir": str(rejected_dir),
        "generator_model_guess": _guess_generator(task_dir.name),
        "verdict": "pass" if is_coherent else "reject",
        "reason": "coherent" if is_coherent else (
            "structural_self_contradiction" if structural_bad else
            "judge_self_contradiction" if judge_self_contra else
            "judge_incoherent" if judge_incoherent else
            f"judge_contradicts: {contradicts}"
        ),
        "failing_tests": failing_tests,
        "structural_self_contradiction": structural_bad,
        "structural_detail": structural_detail,
        "judge_model": judge_model,
        "judge_verdicts": judge_tests,
        "judge_missing_tests": missing,
        "judge_self_contradiction_found": judge_self_contra,
        "judge_self_contradiction_detail": parsed.get("self_contradiction_detail", ""),
        "judge_overall": parsed.get("overall"),
        "decided_at": _now_utc(),
    }
    return record


def _guess_generator(task_id: str) -> str:
    """generate.py's task IDs are t<idx>-<model_short>; recover the short
    model tag (informational only, not used for any scoring decision)."""
    m = re.match(r"t\d+-(.+)$", task_id)
    return m.group(1) if m else "unknown"


def cmd_gate(args):
    if not os.environ.get("OPENROUTER_API_KEY") and args.transport is None:
        print("error: OPENROUTER_API_KEY not set", file=sys.stderr)
        sys.exit(2)
    if not _sandbox.ISOLATION_AVAILABLE and not args.allow_unisolated:
        print("error: namespace isolation unavailable; pass --allow-unisolated", file=sys.stderr)
        sys.exit(2)

    rejected_dir = Path(args.rejected_dir)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done = _load_done_ids(out_path)

    bundles = _discover_rejects(rejected_dir)
    transcript_dir = out_path.parent / "gate_transcripts"

    todo = []
    for task_dir in bundles:
        bug_id = _bundle_id(rejected_dir, task_dir)
        if bug_id in done:
            continue
        gate_info = json.loads((task_dir / "gate.json").read_text())
        if not gate_info.get("reason", "").startswith("gate2_fail"):
            continue  # out of scope for this pipeline
        todo.append((bug_id, task_dir))
    if args.limit:
        todo = todo[:args.limit]

    write_lock = threading.Lock()
    out_file = open(out_path, "a")

    def _work(item):
        bug_id, task_dir = item
        print(f"gate: {bug_id}...", file=sys.stderr)
        rec = _gate_one(
            rejected_dir, task_dir,
            judge_model=args.judge_model, judge_temp=args.judge_temp,
            timeout=args.timeout, allow_unisolated=args.allow_unisolated,
            transport=args.transport,
            transcript_path=transcript_dir / f"{_safe_filename(bug_id)}.jsonl",
        )
        return bug_id, rec

    try:
        with ThreadPoolExecutor(max_workers=max(1, args.concurrency)) as pool:
            futures = [pool.submit(_work, item) for item in todo]
            for fut in as_completed(futures):
                bug_id, rec = fut.result()
                if rec is None:
                    continue
                with write_lock:
                    out_file.write(json.dumps(rec) + "\n")
                    out_file.flush()
                print(f"  {bug_id}: {rec['verdict']} ({rec['reason']})", file=sys.stderr)
    finally:
        out_file.close()
    sys.exit(0)


# ── Stage 2: seeded repair loop ───────────────────────────────────────────────

def _init_repair_repo(run_dir: Path, task_dir: Path, seed_content: str) -> str:
    """Same discipline as implement.py's _init_run_repo, but the initial
    commit contains the SEED (buggy reference) as solution.py, not empty."""
    import shutil
    run_dir.mkdir(parents=True, exist_ok=True)
    _git(["init", "--initial-branch=main"], cwd=run_dir, check=False)
    _git(["init"], cwd=run_dir, check=False)
    _git(["config", "user.email", "factory@review-diversity"], cwd=run_dir)
    _git(["config", "user.name", "Bug Factory (refreject)"], cwd=run_dir)

    task_md_src = task_dir / "task.md"
    if task_md_src.exists():
        shutil.copy(task_md_src, run_dir / "task.md")
    tests_src = task_dir / "tests"
    tests_dst = run_dir / "tests"
    if tests_src.exists():
        if tests_dst.exists():
            shutil.rmtree(tests_dst)
        shutil.copytree(str(tests_src), str(tests_dst))

    (run_dir / "solution.py").write_text(seed_content)

    _git(["add", "-A"], cwd=run_dir)
    _git(["commit", "-m", "Initial commit: task.md + tests + SEED (buggy reference.py)"], cwd=run_dir)
    return _git(["rev-parse", "HEAD"], cwd=run_dir).stdout.strip()


def _repair_one(
    rejected_dir: Path,
    task_dir: Path,
    *,
    model: str,
    temp: float,
    max_iters: int,
    out_runs: Path,
    timeout: int,
    allow_unisolated: bool,
    transport,
) -> dict:
    bug_id = _bundle_id(rejected_dir, task_dir)
    task_md = (task_dir / "task.md").read_text()
    test_file_src = (task_dir / "tests" / "test_task.py").read_text()
    seed_content = (task_dir / "reference.py").read_text()

    model_short = model.split("/")[-1][:20]
    run_id = f"{task_dir.name}__repair-{model_short}"
    run_dir = out_runs / run_id
    transcript_path = run_dir / "transcript.jsonl"

    seed_sha = _init_repair_repo(run_dir, task_dir, seed_content)

    # Establish the real starting pytest output (the seed IS failing --
    # that's why it's a reject -- show the repairer real signal on iter 1,
    # rather than the misleading "(no previous run)" implement.py uses for
    # a from-scratch start).
    seed_result = run_suite(
        task_dir=run_dir, suite_file="tests/test_task.py",
        timeout=timeout, allow_unisolated=allow_unisolated,
    )
    current_solution = seed_content
    pytest_output = seed_result.stdout + seed_result.stderr
    outcome = "exhausted"
    fix_sha = None
    iterations_used = 0

    template = _load_prompt("repairer.txt")

    for iteration in range(1, max_iters + 1):
        iterations_used = iteration
        _restore_tests(run_dir, task_dir)
        if not _tests_byte_identical(run_dir, task_dir):
            outcome = "aborted"
            break

        prompt = (
            template
            .replace("{task_md}", task_md)
            .replace("{test_file}", test_file_src)
            .replace("{current_solution}", current_solution)
            .replace("{pytest_output}", pytest_output)
        )
        try:
            raw = _call(
                model=model, messages=[{"role": "user", "content": prompt}],
                temperature=temp, call_site=f"refreject/repair/{bug_id}/iter{iteration}",
                transport=transport, transcript_path=transcript_path,
            )
        except APIError as exc:
            print(f"  repair API failure: {exc}", file=sys.stderr)
            outcome = "aborted"
            break

        solution_code = _parse_solution(raw)
        if solution_code is None:
            try:
                raw2 = _call(
                    model=model,
                    messages=[
                        {"role": "user", "content": prompt},
                        {"role": "assistant", "content": raw},
                        {"role": "user", "content": _FORMAT_REMINDER},
                    ],
                    temperature=temp, call_site=f"refreject/repair/{bug_id}/iter{iteration}_retry",
                    transport=transport, transcript_path=transcript_path,
                )
                solution_code = _parse_solution(raw2)
            except APIError:
                solution_code = None
            if solution_code is None:
                outcome = "aborted"
                break

        (run_dir / "solution.py").write_text(solution_code)
        current_solution = solution_code
        _restore_tests(run_dir, task_dir)
        if not _tests_byte_identical(run_dir, task_dir):
            outcome = "aborted"
            break

        suite_result = run_suite(
            task_dir=run_dir, suite_file="tests/test_task.py",
            timeout=timeout, allow_unisolated=allow_unisolated,
        )
        _git(["add", "-A"], cwd=run_dir)
        status_str = "PASS" if suite_result.returncode == 0 else f"FAIL({len(suite_result.failed)})"
        _git(["commit", "-m", f"repair iter {iteration}: {status_str}"], cwd=run_dir)
        sha = _get_sha(run_dir)
        pytest_output = suite_result.stdout + suite_result.stderr

        if suite_result.tampered:
            outcome = "aborted"
            break
        if suite_result.timed_out:
            continue
        if suite_result.returncode == 0 and not suite_result.failed \
                and not suite_result.errored and not suite_result.collection_errors:
            outcome = "success"
            fix_sha = sha
            break

    record = {
        "bug_id": bug_id,
        "source": "reference-reject",
        "task_id": task_dir.name,
        "rejected_dir": str(rejected_dir),
        "run_id": run_id,
        "generator_model_guess": _guess_generator(task_dir.name),
        "repairer_model": model,
        "repairer_temp": temp,
        "seed_sha": seed_sha,
        "outcome": outcome,
        "repair_iterations": iterations_used,
        "harvested_at": _now_utc(),
    }

    if outcome != "success" or fix_sha is None:
        record["fix_sha"] = None
        return record

    # ── Re-verify both pinned states, same discipline as harvest.py ─────────
    ok_fix, detail_fix = _reverify_state(
        run_dir, fix_sha, expect_pass=True, timeout=timeout, allow_unisolated=allow_unisolated,
    )
    ok_bug, detail_bug = _reverify_state(
        run_dir, seed_sha, expect_pass=False, timeout=timeout, allow_unisolated=allow_unisolated,
    )
    if not ok_fix or not ok_bug:
        record["outcome"] = "reverify_failed"
        record["fix_sha"] = None
        record["reverify_detail"] = f"fix: {detail_fix} | seed: {detail_bug}"
        return record

    fix_diff = _get_diff(run_dir, seed_sha, fix_sha)
    buggy_content = _get_file_at(run_dir, seed_sha, "solution.py")
    fix_content = _get_file_at(run_dir, fix_sha, "solution.py")
    if not _apply_diff_roundtrip(buggy_content, fix_diff, fix_content):
        record["outcome"] = "roundtrip_failed"
        record["fix_sha"] = None
        return record

    fix_diff_lines, fix_hunk_count = _diff_stats(fix_diff)
    fix_spans = _extract_fix_spans(fix_diff)

    record.update({
        "fix_sha": fix_sha,
        "fix_diff_lines": fix_diff_lines,
        "fix_hunk_count": fix_hunk_count,
        "fix_spans": fix_spans,
        "structural": "local" if (fix_diff_lines <= 10 and fix_hunk_count <= 2) else "structural",
        "roundtrip_verified": True,
    })
    return record


def cmd_repair(args):
    if not os.environ.get("OPENROUTER_API_KEY") and args.transport is None:
        print("error: OPENROUTER_API_KEY not set", file=sys.stderr)
        sys.exit(2)
    if not _sandbox.ISOLATION_AVAILABLE and not args.allow_unisolated:
        print("error: namespace isolation unavailable; pass --allow-unisolated", file=sys.stderr)
        sys.exit(2)

    rejected_dir = Path(args.rejected_dir)
    gate_records = {r["bug_id"]: r for r in _read_jsonl(Path(args.gate))}
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_runs = Path(args.out_runs)
    out_runs.mkdir(parents=True, exist_ok=True)
    done = _load_done_ids(out_path)

    bundles = _discover_rejects(rejected_dir)
    todo = []
    for task_dir in bundles:
        bug_id = _bundle_id(rejected_dir, task_dir)
        gate_rec = gate_records.get(bug_id)
        if gate_rec is None or gate_rec.get("verdict") != "pass":
            continue
        if bug_id in done:
            continue
        todo.append((bug_id, task_dir))
    if args.limit:
        todo = todo[:args.limit]

    write_lock = threading.Lock()
    out_file = open(out_path, "a")

    def _work(item):
        bug_id, task_dir = item
        print(f"repair: {bug_id}...", file=sys.stderr)
        rec = _repair_one(
            rejected_dir, task_dir,
            model=args.model, temp=args.temp, max_iters=args.max_iters,
            out_runs=out_runs, timeout=args.timeout,
            allow_unisolated=args.allow_unisolated, transport=args.transport,
        )
        return bug_id, rec

    try:
        with ThreadPoolExecutor(max_workers=max(1, args.concurrency)) as pool:
            futures = [pool.submit(_work, item) for item in todo]
            for fut in as_completed(futures):
                bug_id, rec = fut.result()
                with write_lock:
                    out_file.write(json.dumps(rec) + "\n")
                    out_file.flush()
                print(f"  {bug_id}: {rec['outcome']} (iters={rec['repair_iterations']})", file=sys.stderr)
    finally:
        out_file.close()
    sys.exit(0)


# ── Stage 3: blinded detectability screen ─────────────────────────────────────

def _render_screen_prompt(template: str, task_md: str, code: str) -> str:
    return (
        template
        .replace("{task_md}", task_md)
        .replace("{solution_code}", _number_lines(code))
    )


def _screen_one(
    rejected_dir: Path,
    task_dir: Path,
    repair_rec: dict,
    *,
    models: list[str],
    temp: float,
    tolerance: int,
    transport,
    transcript_dir: Path,
) -> list[dict]:
    bug_id = repair_rec["bug_id"]
    task_md = (task_dir / "task.md").read_text()
    buggy_code = (task_dir / "reference.py").read_text()  # the SEED, never the tests
    answer_spans = repair_rec.get("fix_spans") or []

    point_template = _load_prompt("smoke_point_only.txt")
    expl_template = _load_prompt("smoke_explanatory.txt")

    def _one_call(model: str, variant: str) -> dict:
        template = point_template if variant == "point_only" else expl_template
        prompt = _render_screen_prompt(template, task_md, buggy_code)
        # Each (model, variant) call gets its own transcript file -- these
        # run concurrently (see below) and _call()'s transcript write is
        # not guaranteed atomic across threads sharing one file.
        call_transcript = transcript_dir / f"{_safe_filename(bug_id)}__{_safe_filename(model)}__{variant}.jsonl"
        try:
            raw = _call(
                model=model, messages=[{"role": "user", "content": prompt}],
                temperature=temp,
                call_site=f"refreject/screen/{bug_id}/{model}/{variant}",
                transport=transport, transcript_path=call_transcript,
            )
        except APIError as exc:
            return {
                "bug_id": bug_id, "model": model, "variant": variant,
                "error": str(exc), "scored_at": _now_utc(),
            }

        if variant == "point_only":
            locations, malformed = _parse_point_only_output(raw)
        else:
            locations, malformed = _parse_explanatory_output(raw)

        hit = False
        hit_exact = False
        if not malformed and locations and answer_spans:
            hit = _score_locations(locations, answer_spans, tolerance)
            hit_exact = _score_locations(locations, answer_spans, 0)

        return {
            "bug_id": bug_id, "model": model, "variant": variant,
            "hit": hit, "hit_exact": hit_exact,
            "claimed_locations": locations, "malformed": malformed,
            "raw_output": raw, "answer_spans": answer_spans,
            "scored_at": _now_utc(),
        }

    # The (model, variant) calls for a single bug are independent -- run them
    # concurrently too (not just across bugs) since reasoning-heavy reviewer
    # models can each take tens of seconds to minutes and this was the
    # dominant wall-clock cost observed empirically in this pilot.
    jobs = [(m, v) for m in models for v in ("point_only", "explanatory")]
    if len(jobs) == 1:
        return [_one_call(*jobs[0])]
    with ThreadPoolExecutor(max_workers=len(jobs)) as pool:
        records = list(pool.map(lambda mv: _one_call(*mv), jobs))
    return records


def cmd_screen(args):
    if not os.environ.get("OPENROUTER_API_KEY") and args.transport is None:
        print("error: OPENROUTER_API_KEY not set", file=sys.stderr)
        sys.exit(2)

    rejected_dir = Path(args.rejected_dir)
    repair_records = [r for r in _read_jsonl(Path(args.repair))
                       if r.get("fix_sha") and r.get("fix_spans")]
    models = [m.strip() for m in args.models.split(",") if m.strip()]
    if not models:
        print("error: --models is required", file=sys.stderr)
        sys.exit(2)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    already = {(r["bug_id"], r["model"], r["variant"])
               for r in _read_jsonl(out_path) if "bug_id" in r}
    transcript_dir = out_path.parent / "screen_transcripts"

    bundles = {task_dir.name: task_dir for task_dir in _discover_rejects(rejected_dir)}

    todo = []
    for rec in repair_records:
        task_dir = bundles.get(rec["task_id"])
        if task_dir is None:
            continue
        pending_models = [
            m for m in models
            if (rec["bug_id"], m, "point_only") not in already
            or (rec["bug_id"], m, "explanatory") not in already
        ]
        if not pending_models:
            continue
        todo.append((rec, task_dir, pending_models))
    if args.limit:
        todo = todo[:args.limit]

    write_lock = threading.Lock()
    out_file = open(out_path, "a")

    def _work(item):
        rec, task_dir, pending_models = item
        print(f"screen: {rec['bug_id']}...", file=sys.stderr)
        new_recs = _screen_one(
            rejected_dir, task_dir, rec,
            models=pending_models, temp=args.temp, tolerance=args.tolerance,
            transport=args.transport,
            transcript_dir=transcript_dir,
        )
        return new_recs

    try:
        with ThreadPoolExecutor(max_workers=max(1, args.concurrency)) as pool:
            futures = [pool.submit(_work, item) for item in todo]
            for fut in as_completed(futures):
                new_recs = fut.result()
                with write_lock:
                    for nr in new_recs:
                        out_file.write(json.dumps(nr) + "\n")
                    out_file.flush()
                for nr in new_recs:
                    if "hit" in nr:
                        print(f"  {nr['bug_id']}/{nr['model']}/{nr['variant']}: hit={nr['hit']}", file=sys.stderr)
    finally:
        out_file.close()
    sys.exit(0)


# ── Main ──────────────────────────────────────────────────────────────────────

def main(argv=None, transport=None):
    ap = argparse.ArgumentParser(description="Reference-reject harvesting pipeline.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("gate", help="Task/test consistency gate over rejected bundles.")
    g.add_argument("--rejected-dir", required=True)
    g.add_argument("--judge-model", required=True)
    g.add_argument("--judge-temp", type=float, default=0.0)
    g.add_argument("--out", required=True)
    g.add_argument("--timeout", type=int, default=60)
    g.add_argument("--allow-unisolated", action="store_true")
    g.add_argument("--limit", type=int, default=0)
    g.add_argument("--concurrency", type=int, default=8,
                    help="Concurrent bundles in flight (thread pool; API calls are I/O-bound).")

    r = sub.add_parser("repair", help="Seeded repair loop over gate-passed bundles.")
    r.add_argument("--rejected-dir", required=True)
    r.add_argument("--gate", required=True)
    r.add_argument("--model", required=True)
    r.add_argument("--temp", type=float, default=0.7)
    r.add_argument("--max-iters", type=int, default=5)
    r.add_argument("--out-runs", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--timeout", type=int, default=60)
    r.add_argument("--allow-unisolated", action="store_true")
    r.add_argument("--limit", type=int, default=0)
    r.add_argument("--concurrency", type=int, default=6,
                    help="Concurrent bundles in flight (thread pool; API calls are I/O-bound).")

    s = sub.add_parser("screen", help="Blinded detectability screen over repaired bugs.")
    s.add_argument("--rejected-dir", required=True)
    s.add_argument("--repair", required=True)
    s.add_argument("--models", required=True)
    s.add_argument("--temp", type=float, default=0.0)
    s.add_argument("--tolerance", type=int, default=3)
    s.add_argument("--out", required=True)
    s.add_argument("--limit", type=int, default=0)
    s.add_argument("--concurrency", type=int, default=8,
                    help="Concurrent bundles in flight (thread pool; API calls are I/O-bound).")

    args = ap.parse_args(argv)
    args.transport = transport

    if args.cmd == "gate":
        cmd_gate(args)
    elif args.cmd == "repair":
        cmd_repair(args)
    elif args.cmd == "screen":
        cmd_screen(args)


if __name__ == "__main__":
    main()
