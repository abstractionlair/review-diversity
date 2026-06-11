"""Sandbox helper for running pytest suites safely.

All suite executions (coherence gate, implement loop, harvest
re-verification) go through run_suite() here. Guarantees:

  - Fresh temp working directory per invocation.
  - Subprocess environment stripped to allowlist: PATH, PYTHONPATH and HOME
    only (HOME is set to the temp dir). OPENROUTER_API_KEY is never present.
  - Namespace isolation via `unshare -U -p -n --mount-proc --fork`
    (user + PID + network namespaces with a private /proc). This blocks
    the /proc/*/environ exfiltration channel: suite code cannot see the
    harness process at all, so it cannot read its exec-time environment.
    Note that scrubbing os.environ in the harness does NOT mitigate that
    channel — /proc/<pid>/environ reflects the exec-time environment —
    namespaces are the actual fix.
  - FAIL CLOSED: if namespace isolation is unavailable, run_suite refuses
    to run unless the caller explicitly passes allow_unisolated=True
    (surfaced as --allow-unisolated on every CLI). The isolation state is
    recorded in SuiteResult.isolated so pilot artifacts can carry it.
  - Per-suite timeout (default 60 s); pytest runs in its own session /
    process group and the whole group is killed on timeout.
  - Test-tree immutability: test files are chmod'ed read-only before each
    run AND hashed before/after; any change is reported via
    SuiteResult.tampered (the caller must treat the iteration as failed
    and record a test-tamper event).
  - Structured results parsed from pytest's --junit-xml output via stdlib
    xml.etree (passed/failed/errored/skipped node IDs and collection
    errors), not stdout scraping.

The sandbox does NOT provide container-grade isolation. Container-grade
isolation is a named prerequisite for the production factory (per spec).
"""

import hashlib
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

ISOLATION_CMD = ["unshare", "-U", "-p", "-n", "--mount-proc", "--fork"]

# Junit reports from real pytest runs are tiny; anything near this cap is
# adversarial. Enforced before parsing (residual C).
JUNIT_MAX_BYTES = 10 * 1024 * 1024


class IsolationError(RuntimeError):
    """Raised when namespace isolation is unavailable and not explicitly waived."""


def _check_isolation() -> bool:
    """Return True if `unshare -U -p -n --mount-proc --fork true` succeeds."""
    try:
        result = subprocess.run(
            ISOLATION_CMD + ["true"],
            capture_output=True,
            timeout=10,
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired, PermissionError, OSError):
        return False


ISOLATION_AVAILABLE: bool = _check_isolation()


@dataclass
class SuiteResult:
    """Result of a sandboxed suite run."""
    returncode: int               # pytest exit code (0 = all pass)
    passed: list[str]             # test node IDs that passed
    failed: list[str]             # test node IDs that failed
    stdout: str
    stderr: str
    errored: list[str] = field(default_factory=list)    # node IDs with (fixture/runtime) errors
    skipped: list[str] = field(default_factory=list)    # node IDs skipped
    collection_errors: list[str] = field(default_factory=list)  # collection/import error labels
    timed_out: bool = False
    isolated: bool = False        # True iff run under unshare -U -p -n --mount-proc
    tampered: bool = False        # True iff test files changed during the run
    error: str | None = None      # non-None if setup or subprocess error


def _build_env() -> dict[str, str]:
    """Build stripped environment for subprocess.

    Keeps PATH and PYTHONPATH (so the installed pytest is findable even when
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
    if "PYTHONPATH" in os.environ:
        stripped["PYTHONPATH"] = os.environ["PYTHONPATH"]
    # Include Python's user site-packages path explicitly so pytest is found
    # even after HOME redirection.
    import site as _site
    try:
        user_site = _site.getusersitepackages()  # uses real HOME at import time
    except Exception:  # noqa: BLE001
        user_site = None
    if user_site:
        existing = stripped.get("PYTHONPATH", "")
        stripped["PYTHONPATH"] = f"{user_site}:{existing}" if existing else user_site
    # Explicitly absent: OPENROUTER_API_KEY and all other inherited vars.
    return stripped


# ── Test-tree immutability helpers ───────────────────────────────────────────

def _hash_tree(root: Path) -> dict[str, str]:
    """Return {relpath: sha256hex} for every file under root (skip caches)."""
    hashes: dict[str, str] = {}
    if root.is_file():
        hashes[root.name] = hashlib.sha256(root.read_bytes()).hexdigest()
        return hashes
    if not root.exists():
        return hashes
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = str(p.relative_to(root))
        if "__pycache__" in rel or rel.endswith(".pyc"):
            continue
        hashes[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return hashes


def _chmod_readonly(root: Path):
    """Make every file under root read-only and every dir non-writable."""
    if root.is_file():
        os.chmod(root, 0o444)
        return
    if not root.exists():
        return
    for p in root.rglob("*"):
        try:
            if p.is_dir():
                os.chmod(p, 0o555)
            else:
                os.chmod(p, 0o444)
        except OSError:
            pass
    try:
        os.chmod(root, 0o555)
    except OSError:
        pass


def _chmod_writable(root: Path):
    """Restore write permission so the tree can be inspected and removed."""
    if not root.exists():
        return
    try:
        os.chmod(root, 0o755)
    except OSError:
        pass
    if root.is_file():
        return
    for p in root.rglob("*"):
        try:
            if p.is_dir():
                os.chmod(p, 0o755)
            else:
                os.chmod(p, 0o644)
        except OSError:
            pass


def _force_rmtree(path: Path):
    """rmtree that first restores write permissions."""
    _chmod_writable(path)
    shutil.rmtree(path, ignore_errors=True)


# ── JUnit XML parsing ─────────────────────────────────────────────────────────

def _node_id(classname: str, name: str, suite_file: str) -> str:
    """Reconstruct a pytest node ID from junit classname/name attributes.

    For suite_file 'tests/test_task.py' the module classname is
    'tests.test_task'; a class-based test has classname
    'tests.test_task.TestFoo'.
    """
    module_dotted = suite_file[:-3].replace("/", ".") if suite_file.endswith(".py") else suite_file
    if classname == module_dotted:
        return f"{suite_file}::{name}"
    if classname.startswith(module_dotted + "."):
        cls_part = classname[len(module_dotted) + 1:].replace(".", "::")
        return f"{suite_file}::{cls_part}::{name}"
    # Fallback: keep raw attributes legible
    return f"{classname}::{name}" if classname else name


def _parse_junit(junit_path: Path, suite_file: str) -> tuple[
    list[str], list[str], list[str], list[str], list[str]
]:
    """Parse a pytest junit-xml report.

    Returns (passed, failed, errored, skipped, collection_errors) node ID
    lists. Collection errors are testcases carrying an
    <error message="collection failure"> child (pytest emits these with an
    empty classname).

    Defensive parsing: the junit file lives in the sandbox workdir, so a
    malicious suite could overwrite it with adversarial XML. Stdlib-only
    constraint forbids defusedxml; instead enforce, before ET sees the
    bytes: a size cap (10 MB), no NUL bytes, valid UTF-8, and no
    DOCTYPE/ENTITY declarations (pytest never emits any of these). This
    neutralizes XXE / entity-expansion / decoder-abuse attacks.
    """
    passed: list[str] = []
    failed: list[str] = []
    errored: list[str] = []
    skipped: list[str] = []
    collection_errors: list[str] = []

    size = junit_path.stat().st_size
    if size > JUNIT_MAX_BYTES:
        raise ET.ParseError(
            f"junit XML exceeds size cap ({size} > {JUNIT_MAX_BYTES} bytes); "
            "refusing to parse possibly-adversarial XML"
        )
    raw = junit_path.read_bytes()
    if b"\x00" in raw:
        raise ET.ParseError(
            "junit XML contains NUL bytes (pytest never emits these); "
            "refusing to parse possibly-adversarial XML"
        )
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ET.ParseError(
            f"junit XML is not valid UTF-8 ({exc}); refusing to parse "
            "possibly-adversarial XML"
        )
    lowered = raw.lower()
    if b"<!doctype" in lowered or b"<!entity" in lowered:
        raise ET.ParseError(
            "junit XML contains DOCTYPE/ENTITY declarations (pytest never "
            "emits these); refusing to parse possibly-adversarial XML"
        )

    root = ET.fromstring(raw)
    for testcase in root.iter("testcase"):
        classname = testcase.get("classname", "") or ""
        name = testcase.get("name", "") or ""
        node = _node_id(classname, name, suite_file)

        failure_el = testcase.find("failure")
        error_el = testcase.find("error")
        skipped_el = testcase.find("skipped")

        if error_el is not None:
            message = (error_el.get("message") or "").lower()
            if "collection" in message or not classname:
                collection_errors.append(node)
            else:
                errored.append(node)
        elif failure_el is not None:
            failed.append(node)
        elif skipped_el is not None:
            skipped.append(node)
        else:
            passed.append(node)

    return passed, failed, errored, skipped, collection_errors


# ── Suite execution ───────────────────────────────────────────────────────────

def run_suite(
    *,
    task_dir: Path,
    suite_file: str = "tests/test_task.py",
    timeout: int = 60,
    extra_files: dict[str, str] | None = None,
    allow_unisolated: bool = False,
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
        dir before running (e.g., solution.py).
    allow_unisolated : bool
        If False (default) and namespace isolation is unavailable, raise
        IsolationError (fail closed). If True, run without isolation and
        record isolated=False in the result.
    """
    if not ISOLATION_AVAILABLE and not allow_unisolated:
        raise IsolationError(
            "namespace isolation (unshare -U -p -n --mount-proc --fork) is "
            "unavailable; refusing to run suites. Pass --allow-unisolated to "
            "explicitly accept unisolated execution."
        )

    work_dir = Path(tempfile.mkdtemp(prefix="factory_sandbox_"))
    try:
        return _run_in(
            work_dir=work_dir,
            task_dir=task_dir,
            suite_file=suite_file,
            timeout=timeout,
            extra_files=extra_files or {},
            isolated=ISOLATION_AVAILABLE,
        )
    finally:
        _force_rmtree(work_dir)


def _run_in(
    *,
    work_dir: Path,
    task_dir: Path,
    suite_file: str,
    timeout: int,
    extra_files: dict[str, str],
    isolated: bool,
) -> SuiteResult:
    # Copy task_dir contents into work_dir (preserve structure)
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
            passed=[], failed=[],
            stdout="",
            stderr=f"Suite file not found: {suite_file}",
            isolated=isolated,
            error=f"Suite file not found: {suite_file}",
        )

    # Immutability: hash and chmod the test tree read-only before the run.
    test_root = (work_dir / suite_file).parent
    if test_root == work_dir:
        test_root = work_dir / suite_file  # suite at workdir root: protect the file
    pre_hashes = _hash_tree(test_root)
    _chmod_readonly(test_root)

    env = _build_env()
    env["HOME"] = str(work_dir)
    # Explicitly confirm OPENROUTER_API_KEY is absent (acceptance criterion 10)
    assert "OPENROUTER_API_KEY" not in env, (
        "BUG: OPENROUTER_API_KEY leaked into sandbox environment"
    )

    junit_name = "_junit.xml"
    cmd_pytest = [
        sys.executable, "-m", "pytest",
        str(suite_file),
        "--tb=short", "-q", "--no-header",
        "--color=no",
        f"--junit-xml={junit_name}",
        "-p", "no:cacheprovider",
    ]

    if isolated:
        cmd = ISOLATION_CMD + cmd_pytest
    else:
        cmd = cmd_pytest

    timed_out = False
    try:
        # Own session/process group so the whole group can be killed on timeout.
        proc = subprocess.Popen(
            cmd,
            cwd=str(work_dir),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            start_new_session=True,
        )
        try:
            stdout, stderr = proc.communicate(timeout=timeout)
            returncode = proc.returncode
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            except (ProcessLookupError, PermissionError, OSError):
                try:
                    proc.kill()
                except OSError:
                    pass
            stdout, stderr = proc.communicate()
            returncode = proc.returncode if proc.returncode is not None else 1
    except Exception as exc:  # noqa: BLE001
        _chmod_writable(test_root)
        return SuiteResult(
            returncode=2,
            passed=[], failed=[],
            stdout="", stderr=str(exc),
            isolated=isolated,
            error=str(exc),
        )

    # Tamper check: re-hash before anything else (read-only perms do not
    # block a same-UID test from chmod-ing the file back and writing).
    post_hashes = _hash_tree(test_root)
    tampered = post_hashes != pre_hashes
    _chmod_writable(test_root)

    if timed_out:
        return SuiteResult(
            returncode=1,
            passed=[], failed=[],
            stdout=stdout or "", stderr=(stderr or "") + "\nSuite timed out",
            timed_out=True,
            isolated=isolated,
            tampered=tampered,
        )

    # Parse structured results from junit XML
    junit_path = work_dir / junit_name
    passed: list[str] = []
    failed: list[str] = []
    errored: list[str] = []
    skipped: list[str] = []
    collection_errors: list[str] = []
    parse_error = None
    if junit_path.exists():
        try:
            passed, failed, errored, skipped, collection_errors = _parse_junit(
                junit_path, suite_file
            )
        except ET.ParseError as exc:
            parse_error = f"junit XML parse error: {exc}"
    else:
        parse_error = "junit XML report missing (pytest crashed or usage error)"

    return SuiteResult(
        returncode=returncode,
        passed=passed,
        failed=failed,
        errored=errored,
        skipped=skipped,
        collection_errors=collection_errors,
        stdout=stdout or "",
        stderr=stderr or "",
        timed_out=False,
        isolated=isolated,
        tampered=tampered,
        error=parse_error,
    )


def get_env_for_test() -> dict[str, str]:
    """Return the stripped env dict for assertion in tests (AC10)."""
    return _build_env()
