"""Extract (bug, fix) pairs and bias probes from qualifying run trajectories.

Every emitted record is re-verified by actually re-running the suite
(sandboxed) against both pinned states: the buggy SHA must FAIL
(returncode != 0) and the fix SHA must PASS (returncode == 0). Fix diffs
must round-trip byte-identically (buggy + diff == content at fix SHA).

Usage
-----
    python factory/harvest.py --runs factory/pilot/runs \\
                              --out factory/pilot/harvest.jsonl

Exit codes
----------
    0  success
    1  non-fatal error (some runs skipped)
    2  data integrity failure (bug_id collision with a distinct existing
       record); namespace isolation unavailable without --allow-unisolated
"""

import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

_HERE = Path(__file__).parent
_ROOT = _HERE.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from factory import _sandbox
from factory._sandbox import run_suite


# ── Git helpers ───────────────────────────────────────────────────────────────

def _git(args: list[str], cwd: Path, check: bool = True, text: bool = True) -> subprocess.CompletedProcess:
    result = subprocess.run(
        ["git"] + args,
        cwd=str(cwd),
        capture_output=True,
        text=text,
    )
    if check and result.returncode != 0:
        raise subprocess.CalledProcessError(
            result.returncode, ["git"] + args, result.stdout, result.stderr
        )
    return result


def _get_file_at(run_dir: Path, sha: str, path: str) -> bytes:
    """Return raw byte content of file at sha."""
    result = subprocess.run(
        ["git", "show", f"{sha}:{path}"],
        cwd=str(run_dir),
        capture_output=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"git show {sha}:{path} failed: {result.stderr.decode(errors='replace')}"
        )
    return result.stdout


def _get_diff(run_dir: Path, from_sha: str, to_sha: str) -> str:
    """Return unified diff from from_sha to to_sha for solution.py."""
    result = _git(
        ["diff", f"{from_sha}..{to_sha}", "--", "solution.py"],
        cwd=run_dir,
    )
    return result.stdout


def _apply_diff_roundtrip(buggy_content: bytes, diff_text: str,
                          expected_content: bytes) -> bool:
    """Apply diff_text to buggy_content; byte-compare result to expected.

    Returns True iff the diff applies cleanly AND the applied solution.py is
    byte-identical to the content at the target commit.
    """
    if not diff_text.strip():
        return False
    work_dir = Path(tempfile.mkdtemp(prefix="harvest_verify_"))
    try:
        subprocess.run(["git", "init", "--quiet"], cwd=str(work_dir), capture_output=True)
        subprocess.run(["git", "config", "user.email", "harvest@test"], cwd=str(work_dir), capture_output=True)
        subprocess.run(["git", "config", "user.name", "harvest"], cwd=str(work_dir), capture_output=True)
        sol = work_dir / "solution.py"
        sol.write_bytes(buggy_content)
        subprocess.run(["git", "add", "-A"], cwd=str(work_dir), capture_output=True)
        subprocess.run(["git", "commit", "-m", "buggy"], cwd=str(work_dir), capture_output=True)
        result = subprocess.run(
            ["git", "apply", "-"],
            cwd=str(work_dir),
            input=diff_text.encode(),
            capture_output=True,
        )
        if result.returncode != 0:
            return False
        applied = sol.read_bytes()
        return applied == expected_content
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


# ── Suite re-verification ─────────────────────────────────────────────────────

def _reverify_state(run_dir: Path, sha: str, expect_pass: bool, *,
                    timeout: int, allow_unisolated: bool) -> tuple[bool, str]:
    """Re-run the suite (sandboxed) against solution.py at `sha`.

    Returns (ok, detail). ok is True iff the suite outcome matches the
    expectation (PASS for fix states, FAIL for buggy states). Tests are
    taken from the run directory's working tree (byte-identical to the
    bundle by the implement loop's postcondition).
    """
    try:
        solution_bytes = _get_file_at(run_dir, sha, "solution.py")
    except RuntimeError as exc:
        return False, f"could not extract solution.py at {sha[:7]}: {exc}"

    state_dir = Path(tempfile.mkdtemp(prefix="harvest_state_"))
    try:
        tests_src = run_dir / "tests"
        if not tests_src.exists():
            return False, f"run dir has no tests/ directory: {run_dir}"
        shutil.copytree(str(tests_src), str(state_dir / "tests"))
        task_md = run_dir / "task.md"
        if task_md.exists():
            shutil.copy(str(task_md), str(state_dir / "task.md"))
        (state_dir / "solution.py").write_bytes(solution_bytes)

        result = run_suite(
            task_dir=state_dir,
            suite_file="tests/test_task.py",
            timeout=timeout,
            allow_unisolated=allow_unisolated,
        )
    finally:
        shutil.rmtree(state_dir, ignore_errors=True)

    # Integrity preconditions (residual B): no timeout, no tamper, no
    # suite-run error status — for either expectation.
    if result.timed_out:
        return False, f"suite timed out re-verifying {sha[:7]}"
    if result.tampered:
        return False, f"test tamper detected re-verifying {sha[:7]}"
    if result.error:
        return False, f"suite run error re-verifying {sha[:7]}: {result.error}"

    if expect_pass:
        # Fix state: exit 0 AND zero failed/errored nodes (the junit file is
        # untrusted; exit status and parsed nodes must agree).
        if result.returncode != 0:
            return False, (
                f"re-verification FAILED: fix state {sha[:7]} does not pass "
                f"(returncode={result.returncode}, failed={result.failed})"
            )
        if result.failed or result.errored or result.collection_errors:
            return False, (
                f"re-verification FAILED: fix state {sha[:7]} exited 0 but "
                f"junit reports failed={result.failed} "
                f"errored={result.errored} "
                f"collection={result.collection_errors}"
            )
    else:
        # Buggy state: a harvestable failure needs >=1 real failed test node
        # and no collection errors — non-zero returncode alone is not enough.
        if result.returncode == 0:
            return False, (
                f"re-verification FAILED: buggy state {sha[:7]} passes the "
                "suite (meta.jsonl disagrees with reality)"
            )
        if result.collection_errors:
            return False, (
                f"re-verification FAILED: buggy state {sha[:7]} has "
                f"collection errors ({result.collection_errors}), not real "
                "test failures"
            )
        if not result.failed:
            return False, (
                f"re-verification FAILED: buggy state {sha[:7]} has no "
                "parsed failed test nodes despite non-zero exit"
            )
    return True, ""


# ── Meta reading ──────────────────────────────────────────────────────────────

def _read_meta(run_dir: Path) -> tuple[list[dict], str]:
    """Read meta.jsonl; return (iteration_records, outcome).

    Event records (e.g. test_tamper) are excluded from iteration records.
    """
    meta_path = run_dir / "meta.jsonl"
    if not meta_path.exists():
        raise RuntimeError(f"meta.jsonl not found in {run_dir}")
    lines = meta_path.read_text().splitlines()
    records = []
    outcome = "unknown"
    for line in lines:
        line = line.strip()
        if not line:
            continue
        rec = json.loads(line)
        if "outcome" in rec and len(rec) == 1:
            outcome = rec["outcome"]
        elif "event" in rec:
            continue  # event records (test_tamper etc.) are not iterations
        else:
            records.append(rec)
    return records, outcome


# ── Diff stat helpers ─────────────────────────────────────────────────────────

def _diff_stats(diff_text: str) -> tuple[int, int]:
    """Return (lines_changed, hunk_count) for a unified diff."""
    lines_changed = 0
    hunks = 0
    for line in diff_text.splitlines():
        if line.startswith("@@"):
            hunks += 1
        elif line.startswith("+") and not line.startswith("+++"):
            lines_changed += 1
        elif line.startswith("-") and not line.startswith("---"):
            lines_changed += 1
    return lines_changed, hunks


# ── Run parsing ───────────────────────────────────────────────────────────────

def _parse_task_and_model(run_name: str) -> tuple[str, str]:
    """Parse run_id like 't3-model__implmodel__ts' into (task_id, impl_model)."""
    parts = run_name.split("__")
    task_id = parts[0] if parts else run_name
    impl_model = parts[1] if len(parts) > 1 else "unknown"
    return task_id, impl_model


def _iteration_failed(rec: dict) -> bool:
    """An iteration is failing iff its recorded suite returncode is non-zero."""
    rc = rec.get("returncode")
    if rc is not None:
        return rc != 0
    # Legacy records without returncode: fall back to failure evidence
    return bool(rec.get("failed")) or rec.get("failed_count", 0) > 0 or bool(rec.get("timed_out"))


def _buggy_state_eligible(rec: dict) -> tuple[bool, str]:
    """Recorded-meta eligibility of a buggy state (residual B).

    A harvestable buggy state needs >=1 real failed test node and NO
    timeout, NO collection errors, NO tamper, NO error status — a non-zero
    returncode alone is insufficient. Returns (eligible, reason_if_not).
    """
    if rec.get("timed_out"):
        return False, "iteration timed out (not a real test failure)"
    if rec.get("tampered"):
        return False, "iteration flagged as test-tampered"
    if rec.get("collection_errors"):
        return False, (
            f"iteration has collection errors "
            f"({rec.get('collection_errors')}), not real test failures"
        )
    if rec.get("error"):
        return False, f"iteration recorded a suite-run error ({rec.get('error')})"
    if not rec.get("failed"):
        return False, "iteration has no failed test nodes recorded"
    return True, ""


def _iteration_passed(rec: dict) -> bool:
    rc = rec.get("returncode")
    if rc is not None:
        return rc == 0 and not rec.get("timed_out")
    return rec.get("failed_count", 1) == 0 and not rec.get("timed_out")


def _harvest_run(run_dir: Path, *, timeout: int, allow_unisolated: bool,
                 skip_reasons: list[str]) -> list[dict]:
    """Harvest (bug, fix) records from a single run directory.

    Returns list of record dicts (primary + probe if applicable).
    Returns empty list if run does not qualify; skip reasons are appended
    to skip_reasons for the summary.
    """
    try:
        iters, outcome = _read_meta(run_dir)
    except Exception as exc:
        print(f"  warning: skipping {run_dir.name}: {exc}", file=sys.stderr)
        skip_reasons.append(f"{run_dir.name}: unreadable meta ({exc})")
        return []

    # Must be successful with >=2 solution commits
    if outcome != "success":
        return []
    sol_iters = [r for r in iters if "sha" in r]
    if len(sol_iters) < 2:
        # One-shot success: counted in one-shot rate, no harvest record
        return []

    # First iteration where the suite passed
    first_passing_iter = None
    for r in sol_iters:
        if _iteration_passed(r):
            first_passing_iter = r
            break
    if first_passing_iter is None:
        return []

    first_pass_idx = sol_iters.index(first_passing_iter)
    pre_pass_iters = sol_iters[:first_pass_idx]
    failing_before_pass = [r for r in pre_pass_iters if _iteration_failed(r)]
    if not failing_before_pass:
        return []

    last_failing_iter = failing_before_pass[-1]
    buggy_sha = last_failing_iter["sha"]
    fix_sha = first_passing_iter["sha"]

    # Recorded-meta eligibility of the primary buggy state (residual B):
    # the LAST failing iteration is the primary by definition; if it is not
    # a real test failure (timeout/collection/tamper/error/no failed nodes),
    # the run yields no primary — report the reason, do not fall back to an
    # earlier state (that would silently change the bug distribution).
    eligible, why = _buggy_state_eligible(last_failing_iter)
    if not eligible:
        detail = (
            f"primary buggy state (iteration "
            f"{last_failing_iter.get('iteration')}) ineligible: {why}"
        )
        print(f"  skip: {detail}", file=sys.stderr)
        skip_reasons.append(f"{run_dir.name}: {detail}")
        return []

    failing_tests = last_failing_iter.get("failed", [])
    failing_test_count = len(failing_tests)
    prior_failing_iterations = len(failing_before_pass) - 1

    # ── Re-verification: re-run the suite against both pinned states ────────
    ok, detail = _reverify_state(
        run_dir, fix_sha, expect_pass=True,
        timeout=timeout, allow_unisolated=allow_unisolated,
    )
    if not ok:
        print(f"  skip: {detail}", file=sys.stderr)
        skip_reasons.append(f"{run_dir.name}: {detail}")
        return []
    ok, detail = _reverify_state(
        run_dir, buggy_sha, expect_pass=False,
        timeout=timeout, allow_unisolated=allow_unisolated,
    )
    if not ok:
        print(f"  skip: {detail}", file=sys.stderr)
        skip_reasons.append(f"{run_dir.name}: {detail}")
        return []

    # ── Fix diff + byte-exact round-trip ─────────────────────────────────────
    try:
        fix_diff = _get_diff(run_dir, buggy_sha, fix_sha)
        buggy_content = _get_file_at(run_dir, buggy_sha, "solution.py")
        fix_content = _get_file_at(run_dir, fix_sha, "solution.py")
    except Exception as exc:
        print(f"  warning: could not extract diff/content for {run_dir.name}: {exc}", file=sys.stderr)
        skip_reasons.append(f"{run_dir.name}: diff extraction failed ({exc})")
        return []

    if not _apply_diff_roundtrip(buggy_content, fix_diff, fix_content):
        detail = (
            f"diff round-trip FAILED for {run_dir.name} "
            f"buggy={buggy_sha[:7]} fix={fix_sha[:7]} (applied content does "
            f"not byte-match fix state)"
        )
        print(f"  skip: {detail}", file=sys.stderr)
        skip_reasons.append(detail)
        return []

    fix_diff_lines, fix_hunk_count = _diff_stats(fix_diff)

    task_id, impl_model = _parse_task_and_model(run_dir.name)

    # Generator model from the task bundle meta if locatable
    generator_model = "unknown"
    runs_parent = run_dir.parent.parent
    task_dir_path = runs_parent / "tasks" / task_id
    if task_dir_path.exists():
        task_meta_path = task_dir_path / "meta.json"
        if task_meta_path.exists():
            try:
                tm = json.loads(task_meta_path.read_text())
                generator_model = tm.get("generator_model", "unknown")
            except Exception:  # noqa: BLE001
                pass

    # bug_id is exactly the run directory name (probes get a __probe suffix)
    bug_id = run_dir.name

    primary = {
        "bug_id": bug_id,
        "probe": False,
        "task_id": task_id,
        "run_id": run_dir.name,
        "generator_model": generator_model,
        "implementer_model": impl_model,
        "buggy_sha": buggy_sha,
        "fix_sha": fix_sha,
        "iterations_total": len(sol_iters),
        "buggy_iteration": last_failing_iter["iteration"],
        "failing_tests": failing_tests,
        "failing_test_count": failing_test_count,
        "prior_failing_iterations": prior_failing_iterations,
        "fix_diff_lines": fix_diff_lines,
        "fix_hunk_count": fix_hunk_count,
        "isolated": _sandbox.ISOLATION_AVAILABLE,
        "harvested_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    records = [primary]

    # Bias probe: earliest failing commit with strictly different failing-test set
    primary_failing_set = frozenset(failing_tests)
    probe_iter = None
    for r in failing_before_pass[:-1]:
        if frozenset(r.get("failed", [])) != primary_failing_set:
            probe_iter = r
            break

    if probe_iter is not None:
        probe_sha = probe_iter["sha"]

        # Recorded-meta eligibility (residual B): same constraints as the
        # primary buggy state apply to the probe state.
        eligible, why = _buggy_state_eligible(probe_iter)
        if not eligible:
            detail = (
                f"probe state (iteration {probe_iter.get('iteration')}) "
                f"ineligible: {why}"
            )
            print(f"  skip probe: {detail}", file=sys.stderr)
            skip_reasons.append(f"{run_dir.name} (probe): {detail}")
            return records

        # Probe state must also genuinely FAIL on re-verification
        ok, detail = _reverify_state(
            run_dir, probe_sha, expect_pass=False,
            timeout=timeout, allow_unisolated=allow_unisolated,
        )
        if not ok:
            print(f"  skip probe: {detail}", file=sys.stderr)
            skip_reasons.append(f"{run_dir.name} (probe): {detail}")
            return records

        # Probe diff (probe state -> fix state) must round-trip byte-exactly
        try:
            probe_diff = _get_diff(run_dir, probe_sha, fix_sha)
            probe_content = _get_file_at(run_dir, probe_sha, "solution.py")
        except Exception as exc:
            skip_reasons.append(f"{run_dir.name} (probe): diff extraction failed ({exc})")
            return records
        if not _apply_diff_roundtrip(probe_content, probe_diff, fix_content):
            detail = (
                f"probe diff round-trip FAILED for {run_dir.name} "
                f"probe={probe_sha[:7]} fix={fix_sha[:7]}"
            )
            print(f"  skip probe: {detail}", file=sys.stderr)
            skip_reasons.append(detail)
            return records

        probe_diff_lines, probe_hunk_count = _diff_stats(probe_diff)
        probe_failing = probe_iter.get("failed", [])

        probe = {
            "bug_id": f"{bug_id}__probe",
            "probe": True,
            "task_id": task_id,
            "run_id": run_dir.name,
            "generator_model": generator_model,
            "implementer_model": impl_model,
            "buggy_sha": probe_sha,
            "fix_sha": fix_sha,
            "iterations_total": len(sol_iters),
            "buggy_iteration": probe_iter["iteration"],
            "failing_tests": probe_failing,
            "failing_test_count": len(probe_failing),
            "prior_failing_iterations": 0,
            "fix_diff_lines": probe_diff_lines,
            "fix_hunk_count": probe_hunk_count,
            "isolated": _sandbox.ISOLATION_AVAILABLE,
            "harvested_at": primary["harvested_at"],
        }
        records.append(probe)

    return records


# ── Collision check ───────────────────────────────────────────────────────────

def _records_equivalent(a: dict, b: dict) -> bool:
    """Compare records ignoring volatile fields (harvested_at)."""
    def strip(r: dict) -> str:
        return json.dumps(
            {k: v for k, v in r.items() if k != "harvested_at"},
            sort_keys=True,
        )
    return strip(a) == strip(b)


# ── Main ──────────────────────────────────────────────────────────────────────

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Extract (bug, fix) pairs from run trajectories.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument("--runs", default="factory/pilot/runs", help="Runs directory")
    ap.add_argument("--out", default="factory/pilot/harvest.jsonl", help="Output JSONL file")
    ap.add_argument("--timeout", type=int, default=60, help="Per-suite timeout (seconds)")
    ap.add_argument(
        "--allow-unisolated", action="store_true",
        help="Run re-verification suites without namespace isolation if "
             "unavailable (default: fail closed)",
    )

    args = ap.parse_args(argv)

    # Fail closed on missing isolation (re-verification runs suites)
    if not _sandbox.ISOLATION_AVAILABLE and not args.allow_unisolated:
        print(
            "error: namespace isolation (unshare -U -p -n --mount-proc --fork) "
            "is unavailable; refusing to run re-verification suites. Pass "
            "--allow-unisolated to explicitly accept unisolated execution.",
            file=sys.stderr,
        )
        sys.exit(2)

    runs_dir = Path(args.runs)
    if not runs_dir.exists():
        print(f"error: runs directory not found: {runs_dir}", file=sys.stderr)
        sys.exit(2)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Existing records, for the collision check
    existing_by_id: dict[str, dict] = {}
    if out_path.exists():
        for i, line in enumerate(out_path.read_text().splitlines(), 1):
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError as exc:
                print(f"error: malformed JSON in {out_path} at line {i}: {exc}",
                      file=sys.stderr)
                sys.exit(2)
            existing_by_id[rec["bug_id"]] = rec

    all_records: list[dict] = []
    skip_reasons: list[str] = []
    errors = 0

    run_dirs = sorted(
        [d for d in runs_dir.iterdir() if d.is_dir() and not d.name.startswith("_")],
        key=lambda d: d.name,
    )

    if not run_dirs:
        print("warning: no run directories found", file=sys.stderr)
        out_path.write_text("")
        sys.exit(0)

    seen_ids: dict[str, dict] = {}
    for run_dir in run_dirs:
        print(f"Processing {run_dir.name}...", file=sys.stderr)
        try:
            records = _harvest_run(
                run_dir, timeout=args.timeout,
                allow_unisolated=args.allow_unisolated,
                skip_reasons=skip_reasons,
            )
        except Exception as exc:
            print(f"  error: {exc}", file=sys.stderr)
            errors += 1
            continue
        for rec in records:
            bid = rec["bug_id"]
            # In-batch collision (two distinct records, same ID) = exit 2
            if bid in seen_ids and not _records_equivalent(seen_ids[bid], rec):
                print(
                    f"error: bug_id collision: {bid!r} produced by two "
                    f"distinct records",
                    file=sys.stderr,
                )
                sys.exit(2)
            # Collision with an existing distinct record = exit 2
            if bid in existing_by_id and not _records_equivalent(existing_by_id[bid], rec):
                print(
                    f"error: bug_id collision: {bid!r} already exists in "
                    f"{out_path} with distinct content; refusing to overwrite",
                    file=sys.stderr,
                )
                sys.exit(2)
            seen_ids[bid] = rec
        if records:
            primaries = [r for r in records if not r.get("probe")]
            probes = [r for r in records if r.get("probe")]
            print(f"  {len(primaries)} primary, {len(probes)} probe", file=sys.stderr)
            all_records.extend(records)
        else:
            print(f"  (no qualifying records)", file=sys.stderr)

    # Write output
    with open(out_path, "w") as f:
        for rec in all_records:
            f.write(json.dumps(rec) + "\n")

    primaries = sum(1 for r in all_records if not r.get("probe"))
    probes = sum(1 for r in all_records if r.get("probe"))
    print(
        f"\nHarvested: {primaries} primaries, {probes} probes from {len(run_dirs)} runs",
        file=sys.stderr,
    )
    if skip_reasons:
        print("Skipped records:", file=sys.stderr)
        for reason in skip_reasons:
            print(f"  - {reason}", file=sys.stderr)

    if errors:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
