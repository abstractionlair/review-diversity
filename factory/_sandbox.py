"""Sandbox helper for running pytest suites safely.

All suite executions (coherence gate and implement loop) go through
run_suite() here. Guarantees:

  - Fresh temp working directory per invocation.
  - Subprocess environment stripped to allowlist: PATH and HOME only
    (HOME is set to the temp dir). OPENROUTER_API_KEY is never present.
  - Per-suite timeout (default 60 s).
  - Best-effort network denial via `unshare -n` when available; falls
    back to plain subprocess with a note in the result if unavailable.

The sandbox does NOT provide container-grade isolation. Container-grade
isolation is a named prerequisite for the production factory (per spec).
"""

import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

# Check once at import time whether unshare is usable.
def _check_unshare() -> bool:
    """Return True if `unshare -n true` succeeds."""
    try:
        result = subprocess.run(
            ["unshare", "-n", "true"],
            capture_output=True,
            timeout=5,
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired, PermissionError):
        return False


UNSHARE_AVAILABLE: bool = _check_unshare()


@dataclass
class SuiteResult:
    """Result of a sandboxed suite run."""
    returncode: int               # pytest exit code (0 = all pass, non-0 = fail/error)
    passed: list[str]             # test node IDs that passed
    failed: list[str]             # test node IDs that failed
    stdout: str
    stderr: str
    timed_out: bool = False
    network_denied: bool = False  # True iff unshare -n was used
    error: str | None = None      # non-None if setup or subprocess error


def _build_env() -> dict[str, str]:
    """Build stripped environment for subprocess.

    Keeps PATH, and PYTHONPATH (so the installed pytest is findable even when
    HOME is redirected to the temp dir). Explicitly drops OPENROUTER_API_KEY
    and all other inherited secrets. HOME is overridden per-call.
    """
    stripped = {}
    if "PATH" in os.environ:
        stripped["PATH"] = os.environ["PATH"]
    else:
        stripped["PATH"] = "/usr/local/bin:/usr/bin:/bin"
    # HOME will be overridden per-call; set a safe default
    stripped["HOME"] = "/tmp"
    # Keep PYTHONPATH so that user-installed packages (e.g. pytest installed
    # in ~/.local/lib/python3.x/site-packages) remain importable when HOME is
    # redirected. Alternatively, include Python's sys.path entries that contain
    # installed packages.
    if "PYTHONPATH" in os.environ:
        stripped["PYTHONPATH"] = os.environ["PYTHONPATH"]
    # Include Python's user site-packages path explicitly so pytest is found
    # even after HOME redirection.  We derive the real user site dir from the
    # running interpreter rather than the redirected HOME.
    import site as _site
    user_site = _site.getusersitepackages()  # uses real HOME at import time
    if user_site:
        existing = stripped.get("PYTHONPATH", "")
        stripped["PYTHONPATH"] = f"{user_site}:{existing}" if existing else user_site
    # Explicitly absent: OPENROUTER_API_KEY and all other inherited vars.
    # Assertion helper: the caller may assert "OPENROUTER_API_KEY" not in env.
    return stripped


def run_suite(
    *,
    task_dir: Path,
    suite_file: str = "tests/test_task.py",
    timeout: int = 60,
    extra_files: dict[str, str] | None = None,
) -> SuiteResult:
    """Run pytest on suite_file in a sandboxed temp directory.

    Parameters
    ----------
    task_dir : Path
        Source directory containing the suite (and any files needed).
        Copied into a fresh temp dir.
    suite_file : str
        Path to the test file relative to task_dir.
    timeout : int
        Per-suite wall-clock timeout in seconds.
    extra_files : dict[str, str] | None
        Additional {relative_path: content_str} to write into the temp
        dir before running (e.g., solution.py for the implement loop, or
        a stub for the gate).
    """
    work_dir = Path(tempfile.mkdtemp(prefix="factory_sandbox_"))
    try:
        return _run_in(
            work_dir=work_dir,
            task_dir=task_dir,
            suite_file=suite_file,
            timeout=timeout,
            extra_files=extra_files or {},
        )
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


def _run_in(
    *,
    work_dir: Path,
    task_dir: Path,
    suite_file: str,
    timeout: int,
    extra_files: dict[str, str],
) -> SuiteResult:
    # Copy task_dir contents into work_dir (flat copy: preserve structure)
    if task_dir.exists():
        shutil.copytree(str(task_dir), str(work_dir), dirs_exist_ok=True)

    # Write/overwrite extra files
    for rel_path, content in extra_files.items():
        dest = work_dir / rel_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content)

    suite_path = work_dir / suite_file
    if not suite_path.exists():
        return SuiteResult(
            returncode=2,
            passed=[],
            failed=[],
            stdout="",
            stderr=f"Suite file not found: {suite_file}",
            error=f"Suite file not found: {suite_file}",
        )

    env = _build_env()
    env["HOME"] = str(work_dir)
    # Explicitly confirm OPENROUTER_API_KEY is absent (acceptance criterion 10)
    assert "OPENROUTER_API_KEY" not in env, (
        "BUG: OPENROUTER_API_KEY leaked into sandbox environment"
    )

    # Build pytest command with JSON report for structured pass/fail extraction
    # Use --tb=short and -q for compact output; --no-header for cleaner capture.
    cmd_pytest = [
        sys.executable, "-m", "pytest",
        str(suite_file),
        "--tb=short", "-q", "--no-header",
        "--color=no",
    ]

    if UNSHARE_AVAILABLE:
        cmd = ["unshare", "-n"] + cmd_pytest
        network_denied = True
    else:
        cmd = cmd_pytest
        network_denied = False

    try:
        result = subprocess.run(
            cmd,
            cwd=str(work_dir),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return SuiteResult(
            returncode=1,
            passed=[],
            failed=[],
            stdout="",
            stderr="Suite timed out",
            timed_out=True,
            network_denied=network_denied,
        )
    except Exception as exc:  # noqa: BLE001
        return SuiteResult(
            returncode=2,
            passed=[],
            failed=[],
            stdout="",
            stderr=str(exc),
            error=str(exc),
        )

    passed, failed = _parse_pytest_output(result.stdout + result.stderr)
    return SuiteResult(
        returncode=result.returncode,
        passed=passed,
        failed=failed,
        stdout=result.stdout,
        stderr=result.stderr,
        network_denied=network_denied,
    )


def _parse_pytest_output(output: str) -> tuple[list[str], list[str]]:
    """Parse pytest -q output for PASSED and FAILED test IDs.

    pytest -q emits lines like:
      tests/test_task.py::test_foo PASSED
      tests/test_task.py::test_bar FAILED

    Returns (passed_ids, failed_ids).
    """
    passed = []
    failed = []
    for line in output.splitlines():
        line = line.strip()
        if " PASSED" in line:
            node = line.split(" PASSED")[0].strip()
            if "::" in node:
                passed.append(node)
        elif " FAILED" in line:
            node = line.split(" FAILED")[0].strip()
            if "::" in node:
                failed.append(node)
        elif line.startswith("FAILED "):
            # short summary: "FAILED tests/test_task.py::test_bar - ..."
            rest = line[len("FAILED "):]
            node = rest.split(" - ")[0].strip()
            if "::" in node and node not in failed:
                failed.append(node)
        elif line.startswith("PASSED "):
            rest = line[len("PASSED "):]
            node = rest.split(" - ")[0].strip()
            if "::" in node and node not in passed:
                passed.append(node)

    # Deduplicate preserving order
    seen = set()
    deduped_passed = []
    for n in passed:
        if n not in seen:
            seen.add(n)
            deduped_passed.append(n)
    seen2 = set()
    deduped_failed = []
    for n in failed:
        if n not in seen2:
            seen2.add(n)
            deduped_failed.append(n)

    return deduped_passed, deduped_failed


def get_env_for_test() -> dict[str, str]:
    """Return the stripped env dict for assertion in tests (AC10)."""
    return _build_env()
