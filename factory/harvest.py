"""Extract (bug, fix) pairs and bias probes from qualifying run trajectories.

Usage
-----
    python factory/harvest.py --runs factory/pilot/runs \\
                              --out factory/pilot/harvest.jsonl

Exit codes
----------
    0  success
    1  non-fatal error (some runs skipped)
    2  data integrity failure
"""

import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

_HERE = Path(__file__).parent
_ROOT = _HERE.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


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


def _get_file_at(run_dir: Path, sha: str, path: str) -> str:
    """Return text content of file at sha."""
    result = subprocess.run(
        ["git", "show", f"{sha}:{path}"],
        cwd=str(run_dir),
        capture_output=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"git show {sha}:{path} failed: {result.stderr.decode(errors='replace')}"
        )
    return result.stdout.decode(errors="replace")


def _get_diff(run_dir: Path, from_sha: str, to_sha: str) -> str:
    """Return unified diff from from_sha to to_sha for solution.py."""
    result = _git(
        ["diff", f"{from_sha}..{to_sha}", "--", "solution.py"],
        cwd=run_dir,
    )
    return result.stdout


def _apply_diff_check(buggy_content: str, diff_text: str) -> bool:
    """Return True iff diff applies cleanly to buggy_content and produces non-empty output."""
    if not diff_text.strip():
        return False
    work_dir = Path(tempfile.mkdtemp(prefix="harvest_verify_"))
    try:
        # Init minimal git repo
        subprocess.run(["git", "init", "--quiet"], cwd=str(work_dir), capture_output=True)
        subprocess.run(["git", "config", "user.email", "harvest@test"], cwd=str(work_dir), capture_output=True)
        subprocess.run(["git", "config", "user.name", "harvest"], cwd=str(work_dir), capture_output=True)
        sol = work_dir / "solution.py"
        sol.write_text(buggy_content)
        subprocess.run(["git", "add", "-A"], cwd=str(work_dir), capture_output=True)
        subprocess.run(["git", "commit", "-m", "buggy"], cwd=str(work_dir), capture_output=True)
        # Apply diff
        result = subprocess.run(
            ["git", "apply", "-"],
            cwd=str(work_dir),
            input=diff_text.encode(),
            capture_output=True,
        )
        return result.returncode == 0
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


# ── Meta reading ──────────────────────────────────────────────────────────────

def _read_meta(run_dir: Path) -> tuple[list[dict], str]:
    """Read meta.jsonl; return (iteration_records, outcome)."""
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


# ── Bug ID generation ─────────────────────────────────────────────────────────

def _make_bug_id(run_dir: Path) -> str:
    """Derive bug_id from run directory name."""
    return run_dir.name


# ── Run parsing ───────────────────────────────────────────────────────────────

def _parse_task_and_model(run_name: str) -> tuple[str, str]:
    """Parse run_id like 't3-model__implmodel__ts' into (task_id, impl_model)."""
    parts = run_name.split("__")
    task_id = parts[0] if parts else run_name
    impl_model = parts[1] if len(parts) > 1 else "unknown"
    return task_id, impl_model


def _harvest_run(run_dir: Path) -> list[dict]:
    """Harvest (bug, fix) records from a single run directory.

    Returns list of record dicts (primary + probe if applicable).
    Returns empty list if run does not qualify.
    """
    try:
        iters, outcome = _read_meta(run_dir)
    except Exception as exc:
        print(f"  warning: skipping {run_dir.name}: {exc}", file=sys.stderr)
        return []

    # Must be successful with >=2 solution commits
    if outcome != "success":
        return []
    # Filter to iteration records (those with 'sha' key)
    sol_iters = [r for r in iters if "sha" in r]
    if len(sol_iters) < 2:
        # One-shot success: first iteration passed
        return []

    # Identify last failing commit and first passing commit
    # "First passing" is where outcome=success, so the last sol_iter with returncode=0
    # We need: last failing iteration (before the first all-pass)
    failing_iters = [r for r in sol_iters if r.get("failed_count", 0) > 0 or r.get("returncode", 1) != 0]
    passing_iters = [r for r in sol_iters if r.get("failed_count", 0) == 0 and not r.get("timed_out")]

    # More robust: find the first iteration where all tests pass
    first_passing_iter = None
    for r in sol_iters:
        if r.get("failed_count", 1) == 0 and not r.get("timed_out"):
            first_passing_iter = r
            break

    if first_passing_iter is None:
        return []  # No passing iteration found

    # Last failing iteration = last before first_passing
    first_pass_idx = sol_iters.index(first_passing_iter)
    pre_pass_iters = sol_iters[:first_pass_idx]
    if not pre_pass_iters:
        return []  # No failing iterations before first pass

    # All failing iterations (with non-empty test failures)
    failing_before_pass = [
        r for r in pre_pass_iters
        if r.get("failed_count", 0) > 0 or r.get("failed", [])
    ]
    if not failing_before_pass:
        return []

    last_failing_iter = failing_before_pass[-1]

    # Read SHAs
    buggy_sha = last_failing_iter["sha"]
    fix_sha = first_passing_iter["sha"]

    # Failing test names
    failing_tests = last_failing_iter.get("failed", [])
    failing_test_count = len(failing_tests)
    prior_failing_iterations = len(failing_before_pass) - 1  # excluding the primary itself

    # Compute fix diff and stats
    try:
        fix_diff = _get_diff(run_dir, buggy_sha, fix_sha)
    except Exception as exc:
        print(f"  warning: could not compute diff for {run_dir.name}: {exc}", file=sys.stderr)
        return []

    fix_diff_lines, fix_hunk_count = _diff_stats(fix_diff)

    # Diff round-trip check
    try:
        buggy_content = _get_file_at(run_dir, buggy_sha, "solution.py")
        if not _apply_diff_check(buggy_content, fix_diff):
            print(
                f"  error: diff round-trip FAILED for {run_dir.name} buggy={buggy_sha[:7]} fix={fix_sha[:7]}",
                file=sys.stderr,
            )
            return []
    except Exception as exc:
        print(f"  warning: round-trip check error for {run_dir.name}: {exc}", file=sys.stderr)
        return []

    # Parse task_id and model from run_dir name
    task_id, impl_model = _parse_task_and_model(run_dir.name)

    # Try to get generator model from task meta
    generator_model = "unknown"
    # Reconstruct task_dir path: runs are in pilot/runs, tasks in pilot/tasks
    runs_parent = run_dir.parent.parent  # pilot/
    task_dir_path = runs_parent / "tasks" / task_id
    if task_dir_path.exists():
        task_meta_path = task_dir_path / "meta.json"
        if task_meta_path.exists():
            try:
                tm = json.loads(task_meta_path.read_text())
                generator_model = tm.get("generator_model", "unknown")
            except Exception:
                pass

    bug_id = f"{task_id}__{impl_model}"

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
        "harvested_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    records = [primary]

    # Bias probe: earliest failing commit with strictly different failing-test set
    primary_failing_set = frozenset(failing_tests)
    probe_iter = None
    for r in failing_before_pass[:-1]:  # all except the primary (last_failing)
        probe_failing_set = frozenset(r.get("failed", []))
        if probe_failing_set != primary_failing_set:
            probe_iter = r
            break

    if probe_iter is not None:
        probe_sha = probe_iter["sha"]
        # Find a passing state immediately after this probe to get fix diff
        # The "fix" for a probe is the primary's fix_sha (same task resolution)
        try:
            probe_diff = _get_diff(run_dir, probe_sha, fix_sha)
        except Exception:
            probe_diff = ""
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
            "harvested_at": primary["harvested_at"],
        }
        records.append(probe)

    return records


# ── Main ──────────────────────────────────────────────────────────────────────

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Extract (bug, fix) pairs from run trajectories.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument("--runs", default="factory/pilot/runs", help="Runs directory")
    ap.add_argument("--out", default="factory/pilot/harvest.jsonl", help="Output JSONL file")

    args = ap.parse_args(argv)

    runs_dir = Path(args.runs)
    if not runs_dir.exists():
        print(f"error: runs directory not found: {runs_dir}", file=sys.stderr)
        sys.exit(2)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    all_records: list[dict] = []
    errors = 0

    run_dirs = sorted(
        [d for d in runs_dir.iterdir() if d.is_dir() and not d.name.startswith("_")],
        key=lambda d: d.name,
    )

    if not run_dirs:
        print("warning: no run directories found", file=sys.stderr)
        out_path.write_text("")
        sys.exit(0)

    for run_dir in run_dirs:
        print(f"Processing {run_dir.name}...", file=sys.stderr)
        try:
            records = _harvest_run(run_dir)
        except Exception as exc:
            print(f"  error: {exc}", file=sys.stderr)
            errors += 1
            continue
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

    if errors:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
