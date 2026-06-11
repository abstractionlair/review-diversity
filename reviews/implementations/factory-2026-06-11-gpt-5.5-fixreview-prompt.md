# Verification re-review: factory harness fixes for your 15 findings

You previously micro-reviewed this bug-factory harness: NEEDS-REWORK, 15
findings (Document 1). All 15 were addressed; the implementer also
verified your finding #1 empirically (a negative-control unisolated run
recovered an API-key sentinel from /proc/*/environ; the namespaced run
cannot). Document 2 is the unified diff of the fixes; Document 3 the
current sources.

NARROW verification: per-finding RESOLVED / PARTIAL / UNADDRESSED table
with one-line notes; any NEW data-integrity or isolation problem
introduced by the fixes (that severity only). Two judgment calls to
evaluate explicitly: (a) spec edge-case 13 was inverted (collection
errors are now gate-1 rejects rather than acceptable failures) — correct
call? (b) XML hardening without third-party deps: junit files containing
DOCTYPE/ENTITY declarations are rejected before stdlib parsing — adequate
for this threat model? Verdict: APPROVE / FIX-THEN-APPROVE / NEEDS-REWORK.

---

# Document 1: your prior review

---
artifact: factory/ harness @ HEAD (feature_002 implementation)
review_type: micro code review, data-integrity path + line-numbering design question
reviewer_model: gpt-5.5 (codex-cli 0.139.0, xhigh, read-only, ephemeral)
date: 2026-06-11
prompt: reviews/implementations/factory-2026-06-11-gpt-5.5-prompt.md
verdict: NEEDS-REWORK (15 findings: 5 blocking; line-numbering recommendation adopted) — fixes dispatched
---

1. **BLOCKING** — `factory/_sandbox.py::_run_in`, `subprocess.run(... env=env ...)`

   `OPENROUTER_API_KEY` is removed from the child env, but untrusted suite code can still read same-UID parent process environments via `/proc/*/environ`, including the harness process that must have the API key. In `implement.py`, the suite can print the key and have it forwarded into the next model prompt through `pytest_output`.

   Fix: run suites in real isolation: separate UID/container, private PID namespace with protected `/proc`, and no visible API-key-bearing parent process. Fail closed if that isolation is unavailable.

2. **BLOCKING** — `factory/generate.py::_make_stub` and `_run_gate`, gate 1

   Gate 1 accepts any nonzero pytest result as “non-vacuous.” A bad stub that causes import/collection failure is counted the same as a test calling missing functionality. `_make_stub` can also emit a top-level `raise NotImplementedError` for valid non-function solutions, admitting bad bundles.

   Fix: make the stub importable and interface-preserving, reject unsupported reference shapes, and require gate 1 to produce at least one real failed test node with no collection/import errors.

3. **BLOCKING** — `factory/implement.py::iter_meta` and `factory/harvest.py::_harvest_run`

   `meta.jsonl` does not record `suite_result.returncode`. Harvest infers passing from `failed_count == 0`, so collection errors or import errors with no parsed failed nodes can be treated as the first passing commit. That can select a non-passing `fix_sha`.

   Fix: record `returncode`, error/collection status, and structured test outcomes. Harvest must require `returncode == 0` for passing and should verify `buggy_sha` fails and `fix_sha` passes before emitting a record.

4. **BLOCKING** — `factory/screen.py::_display_stage1`

   Stage 1 prints `Probe:` and the raw `bug_id`, which includes `__probe`. That reveals oracle-derived metadata before stage-1 fields are persisted.

   Fix: show only a blinded display ID, task text, and buggy code during stage 1. Do not reveal probe/model/run identity until after stage-1 persistence.

5. **BLOCKING** — `factory/screen.py::screen_record` plus `factory/smoke_review.py::eligible`, `_get_task_md`, `_get_buggy_code`

   Screen records drop harvest metadata such as `probe`, `task_id`, `run_id`, `buggy_sha`, and `fix_sha`. Smoke review therefore cannot reliably exclude probes, retrieve the real task description, or select the exact buggy code.

   Fix: carry harvest identifiers through the full screen record and make smoke review use exact `run_id` + `buggy_sha`.

6. **IMPORTANT** — `factory/harvest.py::_harvest_run`, `bug_id = f"{task_id}__{impl_model}"`

   Bug IDs collide for multiple runs of the same task/model. Downstream last-line-wins/resume logic can silently merge or skip records.

   Fix: use `run_dir.name` as the primary unique bug ID, with `__probe` only as a suffix.

7. **IMPORTANT** — `factory/_sandbox.py::_run_in`

   Network denial is fail-open: if `unshare -n` is unavailable, suite runs continue with network access and callers ignore `network_denied`. Timeout also kills only the direct pytest process, not necessarily child processes.

   Fix: fail closed unless network isolation is active, or require container isolation. Run pytest in a process group/session and kill the whole group on timeout.

8. **IMPORTANT** — `factory/_sandbox.py::_parse_pytest_output`

   The parser expects verbose `PASSED`/`FAILED` node lines, but pytest is run with `-q`. Passed tests will usually be unreported, and failing sets are brittle.

   Fix: use structured pytest output, e.g. `pytest-json-report`, and record passed, failed, errored, skipped, and collection errors explicitly.

9. **IMPORTANT** — `factory/implement.py`, test immutability around `run_suite(task_dir=run_dir, ...)`

   Re-copying protects persisted `run_dir/tests`, but the sandbox copy is writable during the actual run. Solution code can mutate `tests/test_task.py`, pytest state, or test module objects while tests execute.

   Fix: run tests from a read-only/container-mounted test tree, hash tests before and after suite execution, and fail the iteration if any test file changes.

10. **IMPORTANT** — `factory/harvest.py::_apply_diff_check` and probe block

   Round-trip verification only checks that the primary diff applies. It does not compare the post-apply file to `fix_sha:solution.py`, and probe diffs are not verified at all.

   Fix: after applying each diff, byte-compare `solution.py` to the fixed commit content. Apply this to both primary and probe records; skip records on failure.

11. **IMPORTANT** — `factory/screen.py::_load_screen_verdicts` / `cmd_screen`

   A stage-1 partial record counts as “existing,” so an interruption after stage 1 but before stage 2 causes resume to skip the bug permanently.

   Fix: only complete records should satisfy “screened.” Resume should continue from a persisted stage-1 partial into stage 2, or re-ask stage 1 under an explicit overwrite state.

12. **IMPORTANT** — `factory/screen.py`, acceptable span fallback; `factory/smoke_review.py::_get_answer_spans`

   Invalid `acceptable_spans` input silently falls back to suspected spans. Smoke also prefers `screener_spans` even when `matched_oracle == "no"` but `nl_visible == "y"`, which can score against non-oracle locations.

   Fix: re-prompt until valid or empty. For scoring, require curated `acceptable_spans` for included bugs, or explicitly approved `fix_spans`; never use unmatched screener spans as the answer key.

13. **IMPORTANT** — `factory/smoke_review.py::_parse_point_only_output` and `_parse_explanatory_output`

   Malformed outputs with one valid-looking location plus extra text are accepted and can score as hits. Explanatory outputs can omit `RATIONALE` or contain invalid `LOCATION:` lines without being marked malformed.

   Fix: validate the full response grammar. Any extra line, missing rationale, invalid location, mixed `none` with locations, or malformed block should set `malformed=True` and not count as a clean hit.

14. **MINOR** — `factory/smoke_review.py::_spans_overlap`

   File names are ignored during overlap scoring.

   Fix: require normalized file equality before line overlap.

15. **DESIGN RECOMMENDATION** — `factory/prompts/smoke_point_only.txt` and `factory/prompts/smoke_explanatory.txt`

   Yes, line-number the solution code in both prompt variants. Otherwise the measured result mixes bug localization with line-counting ability, especially on long files. Use identical numbered rendering in both variants.

   Keep `±3` only if the outcome is “localized the defect site,” not exact line-copying. I would report exact/overlap and `±3` as sensitivity metrics; if one primary metric is needed, pre-register overlap/`±3` after line-numbering.

**NEEDS-REWORK**
---

# Document 2: unified diff of the fixes (factory/ only)

```diff
diff --git a/factory/_sandbox.py b/factory/_sandbox.py
index 779c8c5..1c3afe7 100644
--- a/factory/_sandbox.py
+++ b/factory/_sandbox.py
@@ -1,61 +1,91 @@
 """Sandbox helper for running pytest suites safely.
 
-All suite executions (coherence gate and implement loop) go through
-run_suite() here. Guarantees:
+All suite executions (coherence gate, implement loop, harvest
+re-verification) go through run_suite() here. Guarantees:
 
   - Fresh temp working directory per invocation.
-  - Subprocess environment stripped to allowlist: PATH and HOME only
-    (HOME is set to the temp dir). OPENROUTER_API_KEY is never present.
-  - Per-suite timeout (default 60 s).
-  - Best-effort network denial via `unshare -n` when available; falls
-    back to plain subprocess with a note in the result if unavailable.
+  - Subprocess environment stripped to allowlist: PATH, PYTHONPATH and HOME
+    only (HOME is set to the temp dir). OPENROUTER_API_KEY is never present.
+  - Namespace isolation via `unshare -U -p -n --mount-proc --fork`
+    (user + PID + network namespaces with a private /proc). This blocks
+    the /proc/*/environ exfiltration channel: suite code cannot see the
+    harness process at all, so it cannot read its exec-time environment.
+    Note that scrubbing os.environ in the harness does NOT mitigate that
+    channel — /proc/<pid>/environ reflects the exec-time environment —
+    namespaces are the actual fix.
+  - FAIL CLOSED: if namespace isolation is unavailable, run_suite refuses
+    to run unless the caller explicitly passes allow_unisolated=True
+    (surfaced as --allow-unisolated on every CLI). The isolation state is
+    recorded in SuiteResult.isolated so pilot artifacts can carry it.
+  - Per-suite timeout (default 60 s); pytest runs in its own session /
+    process group and the whole group is killed on timeout.
+  - Test-tree immutability: test files are chmod'ed read-only before each
+    run AND hashed before/after; any change is reported via
+    SuiteResult.tampered (the caller must treat the iteration as failed
+    and record a test-tamper event).
+  - Structured results parsed from pytest's --junit-xml output via stdlib
+    xml.etree (passed/failed/errored/skipped node IDs and collection
+    errors), not stdout scraping.
 
 The sandbox does NOT provide container-grade isolation. Container-grade
 isolation is a named prerequisite for the production factory (per spec).
 """
 
+import hashlib
 import os
 import shutil
+import signal
 import subprocess
 import sys
 import tempfile
+import xml.etree.ElementTree as ET
 from dataclasses import dataclass, field
 from pathlib import Path
 
-# Check once at import time whether unshare is usable.
-def _check_unshare() -> bool:
-    """Return True if `unshare -n true` succeeds."""
+ISOLATION_CMD = ["unshare", "-U", "-p", "-n", "--mount-proc", "--fork"]
+
+
+class IsolationError(RuntimeError):
+    """Raised when namespace isolation is unavailable and not explicitly waived."""
+
+
+def _check_isolation() -> bool:
+    """Return True if `unshare -U -p -n --mount-proc --fork true` succeeds."""
     try:
         result = subprocess.run(
-            ["unshare", "-n", "true"],
+            ISOLATION_CMD + ["true"],
             capture_output=True,
-            timeout=5,
+            timeout=10,
         )
         return result.returncode == 0
-    except (FileNotFoundError, subprocess.TimeoutExpired, PermissionError):
+    except (FileNotFoundError, subprocess.TimeoutExpired, PermissionError, OSError):
         return False
 
 
-UNSHARE_AVAILABLE: bool = _check_unshare()
+ISOLATION_AVAILABLE: bool = _check_isolation()
 
 
 @dataclass
 class SuiteResult:
     """Result of a sandboxed suite run."""
-    returncode: int               # pytest exit code (0 = all pass, non-0 = fail/error)
+    returncode: int               # pytest exit code (0 = all pass)
     passed: list[str]             # test node IDs that passed
     failed: list[str]             # test node IDs that failed
     stdout: str
     stderr: str
+    errored: list[str] = field(default_factory=list)    # node IDs with (fixture/runtime) errors
+    skipped: list[str] = field(default_factory=list)    # node IDs skipped
+    collection_errors: list[str] = field(default_factory=list)  # collection/import error labels
     timed_out: bool = False
-    network_denied: bool = False  # True iff unshare -n was used
+    isolated: bool = False        # True iff run under unshare -U -p -n --mount-proc
+    tampered: bool = False        # True iff test files changed during the run
     error: str | None = None      # non-None if setup or subprocess error
 
 
 def _build_env() -> dict[str, str]:
     """Build stripped environment for subprocess.
 
-    Keeps PATH, and PYTHONPATH (so the installed pytest is findable even when
+    Keeps PATH and PYTHONPATH (so the installed pytest is findable even when
     HOME is redirected to the temp dir). Explicitly drops OPENROUTER_API_KEY
     and all other inherited secrets. HOME is overridden per-call.
     """
@@ -66,31 +96,173 @@ def _build_env() -> dict[str, str]:
         stripped["PATH"] = "/usr/local/bin:/usr/bin:/bin"
     # HOME will be overridden per-call; set a safe default
     stripped["HOME"] = "/tmp"
-    # Keep PYTHONPATH so that user-installed packages (e.g. pytest installed
-    # in ~/.local/lib/python3.x/site-packages) remain importable when HOME is
-    # redirected. Alternatively, include Python's sys.path entries that contain
-    # installed packages.
     if "PYTHONPATH" in os.environ:
         stripped["PYTHONPATH"] = os.environ["PYTHONPATH"]
     # Include Python's user site-packages path explicitly so pytest is found
-    # even after HOME redirection.  We derive the real user site dir from the
-    # running interpreter rather than the redirected HOME.
+    # even after HOME redirection.
     import site as _site
-    user_site = _site.getusersitepackages()  # uses real HOME at import time
+    try:
+        user_site = _site.getusersitepackages()  # uses real HOME at import time
+    except Exception:  # noqa: BLE001
+        user_site = None
     if user_site:
         existing = stripped.get("PYTHONPATH", "")
         stripped["PYTHONPATH"] = f"{user_site}:{existing}" if existing else user_site
     # Explicitly absent: OPENROUTER_API_KEY and all other inherited vars.
-    # Assertion helper: the caller may assert "OPENROUTER_API_KEY" not in env.
     return stripped
 
 
+# ── Test-tree immutability helpers ───────────────────────────────────────────
+
+def _hash_tree(root: Path) -> dict[str, str]:
+    """Return {relpath: sha256hex} for every file under root (skip caches)."""
+    hashes: dict[str, str] = {}
+    if root.is_file():
+        hashes[root.name] = hashlib.sha256(root.read_bytes()).hexdigest()
+        return hashes
+    if not root.exists():
+        return hashes
+    for p in sorted(root.rglob("*")):
+        if not p.is_file():
+            continue
+        rel = str(p.relative_to(root))
+        if "__pycache__" in rel or rel.endswith(".pyc"):
+            continue
+        hashes[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
+    return hashes
+
+
+def _chmod_readonly(root: Path):
+    """Make every file under root read-only and every dir non-writable."""
+    if root.is_file():
+        os.chmod(root, 0o444)
+        return
+    if not root.exists():
+        return
+    for p in root.rglob("*"):
+        try:
+            if p.is_dir():
+                os.chmod(p, 0o555)
+            else:
+                os.chmod(p, 0o444)
+        except OSError:
+            pass
+    try:
+        os.chmod(root, 0o555)
+    except OSError:
+        pass
+
+
+def _chmod_writable(root: Path):
+    """Restore write permission so the tree can be inspected and removed."""
+    if not root.exists():
+        return
+    try:
+        os.chmod(root, 0o755)
+    except OSError:
+        pass
+    if root.is_file():
+        return
+    for p in root.rglob("*"):
+        try:
+            if p.is_dir():
+                os.chmod(p, 0o755)
+            else:
+                os.chmod(p, 0o644)
+        except OSError:
+            pass
+
+
+def _force_rmtree(path: Path):
+    """rmtree that first restores write permissions."""
+    _chmod_writable(path)
+    shutil.rmtree(path, ignore_errors=True)
+
+
+# ── JUnit XML parsing ─────────────────────────────────────────────────────────
+
+def _node_id(classname: str, name: str, suite_file: str) -> str:
+    """Reconstruct a pytest node ID from junit classname/name attributes.
+
+    For suite_file 'tests/test_task.py' the module classname is
+    'tests.test_task'; a class-based test has classname
+    'tests.test_task.TestFoo'.
+    """
+    module_dotted = suite_file[:-3].replace("/", ".") if suite_file.endswith(".py") else suite_file
+    if classname == module_dotted:
+        return f"{suite_file}::{name}"
+    if classname.startswith(module_dotted + "."):
+        cls_part = classname[len(module_dotted) + 1:].replace(".", "::")
+        return f"{suite_file}::{cls_part}::{name}"
+    # Fallback: keep raw attributes legible
+    return f"{classname}::{name}" if classname else name
+
+
+def _parse_junit(junit_path: Path, suite_file: str) -> tuple[
+    list[str], list[str], list[str], list[str], list[str]
+]:
+    """Parse a pytest junit-xml report.
+
+    Returns (passed, failed, errored, skipped, collection_errors) node ID
+    lists. Collection errors are testcases carrying an
+    <error message="collection failure"> child (pytest emits these with an
+    empty classname).
+
+    Defensive parsing: the junit file lives in the sandbox workdir, so a
+    malicious suite could overwrite it with adversarial XML. Stdlib-only
+    constraint forbids defusedxml; instead reject any DOCTYPE/ENTITY
+    declaration outright (pytest never emits them), which neutralizes XXE
+    and entity-expansion attacks before ET sees the bytes.
+    """
+    passed: list[str] = []
+    failed: list[str] = []
+    errored: list[str] = []
+    skipped: list[str] = []
+    collection_errors: list[str] = []
+
+    raw = junit_path.read_bytes()
+    lowered = raw.lower()
+    if b"<!doctype" in lowered or b"<!entity" in lowered:
+        raise ET.ParseError(
+            "junit XML contains DOCTYPE/ENTITY declarations (pytest never "
+            "emits these); refusing to parse possibly-adversarial XML"
+        )
+
+    root = ET.fromstring(raw)
+    for testcase in root.iter("testcase"):
+        classname = testcase.get("classname", "") or ""
+        name = testcase.get("name", "") or ""
+        node = _node_id(classname, name, suite_file)
+
+        failure_el = testcase.find("failure")
+        error_el = testcase.find("error")
+        skipped_el = testcase.find("skipped")
+
+        if error_el is not None:
+            message = (error_el.get("message") or "").lower()
+            if "collection" in message or not classname:
+                collection_errors.append(node)
+            else:
+                errored.append(node)
+        elif failure_el is not None:
+            failed.append(node)
+        elif skipped_el is not None:
+            skipped.append(node)
+        else:
+            passed.append(node)
+
+    return passed, failed, errored, skipped, collection_errors
+
+
+# ── Suite execution ───────────────────────────────────────────────────────────
+
 def run_suite(
     *,
     task_dir: Path,
     suite_file: str = "tests/test_task.py",
     timeout: int = 60,
     extra_files: dict[str, str] | None = None,
+    allow_unisolated: bool = False,
 ) -> SuiteResult:
     """Run pytest on suite_file in a sandboxed temp directory.
 
@@ -105,9 +277,19 @@ def run_suite(
         Per-suite wall-clock timeout in seconds.
     extra_files : dict[str, str] | None
         Additional {relative_path: content_str} to write into the temp
-        dir before running (e.g., solution.py for the implement loop, or
-        a stub for the gate).
+        dir before running (e.g., solution.py).
+    allow_unisolated : bool
+        If False (default) and namespace isolation is unavailable, raise
+        IsolationError (fail closed). If True, run without isolation and
+        record isolated=False in the result.
     """
+    if not ISOLATION_AVAILABLE and not allow_unisolated:
+        raise IsolationError(
+            "namespace isolation (unshare -U -p -n --mount-proc --fork) is "
+            "unavailable; refusing to run suites. Pass --allow-unisolated to "
+            "explicitly accept unisolated execution."
+        )
+
     work_dir = Path(tempfile.mkdtemp(prefix="factory_sandbox_"))
     try:
         return _run_in(
@@ -116,9 +298,10 @@ def run_suite(
             suite_file=suite_file,
             timeout=timeout,
             extra_files=extra_files or {},
+            isolated=ISOLATION_AVAILABLE,
         )
     finally:
-        shutil.rmtree(work_dir, ignore_errors=True)
+        _force_rmtree(work_dir)
 
 
 def _run_in(
@@ -128,8 +311,9 @@ def _run_in(
     suite_file: str,
     timeout: int,
     extra_files: dict[str, str],
+    isolated: bool,
 ) -> SuiteResult:
-    # Copy task_dir contents into work_dir (flat copy: preserve structure)
+    # Copy task_dir contents into work_dir (preserve structure)
     if task_dir.exists():
         shutil.copytree(str(task_dir), str(work_dir), dirs_exist_ok=True)
 
@@ -143,13 +327,20 @@ def _run_in(
     if not suite_path.exists():
         return SuiteResult(
             returncode=2,
-            passed=[],
-            failed=[],
+            passed=[], failed=[],
             stdout="",
             stderr=f"Suite file not found: {suite_file}",
+            isolated=isolated,
             error=f"Suite file not found: {suite_file}",
         )
 
+    # Immutability: hash and chmod the test tree read-only before the run.
+    test_root = (work_dir / suite_file).parent
+    if test_root == work_dir:
+        test_root = work_dir / suite_file  # suite at workdir root: protect the file
+    pre_hashes = _hash_tree(test_root)
+    _chmod_readonly(test_root)
+
     env = _build_env()
     env["HOME"] = str(work_dir)
     # Explicitly confirm OPENROUTER_API_KEY is absent (acceptance criterion 10)
@@ -157,112 +348,107 @@ def _run_in(
         "BUG: OPENROUTER_API_KEY leaked into sandbox environment"
     )
 
-    # Build pytest command with JSON report for structured pass/fail extraction
-    # Use --tb=short and -q for compact output; --no-header for cleaner capture.
+    junit_name = "_junit.xml"
     cmd_pytest = [
         sys.executable, "-m", "pytest",
         str(suite_file),
         "--tb=short", "-q", "--no-header",
         "--color=no",
+        f"--junit-xml={junit_name}",
+        "-p", "no:cacheprovider",
     ]
 
-    if UNSHARE_AVAILABLE:
-        cmd = ["unshare", "-n"] + cmd_pytest
-        network_denied = True
+    if isolated:
+        cmd = ISOLATION_CMD + cmd_pytest
     else:
         cmd = cmd_pytest
-        network_denied = False
 
+    timed_out = False
     try:
-        result = subprocess.run(
+        # Own session/process group so the whole group can be killed on timeout.
+        proc = subprocess.Popen(
             cmd,
             cwd=str(work_dir),
             env=env,
-            capture_output=True,
+            stdout=subprocess.PIPE,
+            stderr=subprocess.PIPE,
             text=True,
-            timeout=timeout,
-        )
-    except subprocess.TimeoutExpired:
-        return SuiteResult(
-            returncode=1,
-            passed=[],
-            failed=[],
-            stdout="",
-            stderr="Suite timed out",
-            timed_out=True,
-            network_denied=network_denied,
+            start_new_session=True,
         )
+        try:
+            stdout, stderr = proc.communicate(timeout=timeout)
+            returncode = proc.returncode
+        except subprocess.TimeoutExpired:
+            timed_out = True
+            try:
+                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
+            except (ProcessLookupError, PermissionError, OSError):
+                try:
+                    proc.kill()
+                except OSError:
+                    pass
+            stdout, stderr = proc.communicate()
+            returncode = proc.returncode if proc.returncode is not None else 1
     except Exception as exc:  # noqa: BLE001
+        _chmod_writable(test_root)
         return SuiteResult(
             returncode=2,
-            passed=[],
-            failed=[],
-            stdout="",
-            stderr=str(exc),
+            passed=[], failed=[],
+            stdout="", stderr=str(exc),
+            isolated=isolated,
             error=str(exc),
         )
 
-    passed, failed = _parse_pytest_output(result.stdout + result.stderr)
+    # Tamper check: re-hash before anything else (read-only perms do not
+    # block a same-UID test from chmod-ing the file back and writing).
+    post_hashes = _hash_tree(test_root)
+    tampered = post_hashes != pre_hashes
+    _chmod_writable(test_root)
+
+    if timed_out:
+        return SuiteResult(
+            returncode=1,
+            passed=[], failed=[],
+            stdout=stdout or "", stderr=(stderr or "") + "\nSuite timed out",
+            timed_out=True,
+            isolated=isolated,
+            tampered=tampered,
+        )
+
+    # Parse structured results from junit XML
+    junit_path = work_dir / junit_name
+    passed: list[str] = []
+    failed: list[str] = []
+    errored: list[str] = []
+    skipped: list[str] = []
+    collection_errors: list[str] = []
+    parse_error = None
+    if junit_path.exists():
+        try:
+            passed, failed, errored, skipped, collection_errors = _parse_junit(
+                junit_path, suite_file
+            )
+        except ET.ParseError as exc:
+            parse_error = f"junit XML parse error: {exc}"
+    else:
+        parse_error = "junit XML report missing (pytest crashed or usage error)"
+
     return SuiteResult(
-        returncode=result.returncode,
+        returncode=returncode,
         passed=passed,
         failed=failed,
-        stdout=result.stdout,
-        stderr=result.stderr,
-        network_denied=network_denied,
+        errored=errored,
+        skipped=skipped,
+        collection_errors=collection_errors,
+        stdout=stdout or "",
+        stderr=stderr or "",
+        timed_out=False,
+        isolated=isolated,
+        tampered=tampered,
+        error=parse_error,
     )
 
 
-def _parse_pytest_output(output: str) -> tuple[list[str], list[str]]:
-    """Parse pytest -q output for PASSED and FAILED test IDs.
-
-    pytest -q emits lines like:
-      tests/test_task.py::test_foo PASSED
-      tests/test_task.py::test_bar FAILED
-
-    Returns (passed_ids, failed_ids).
-    """
-    passed = []
-    failed = []
-    for line in output.splitlines():
-        line = line.strip()
-        if " PASSED" in line:
-            node = line.split(" PASSED")[0].strip()
-            if "::" in node:
-                passed.append(node)
-        elif " FAILED" in line:
-            node = line.split(" FAILED")[0].strip()
-            if "::" in node:
-                failed.append(node)
-        elif line.startswith("FAILED "):
-            # short summary: "FAILED tests/test_task.py::test_bar - ..."
-            rest = line[len("FAILED "):]
-            node = rest.split(" - ")[0].strip()
-            if "::" in node and node not in failed:
-                failed.append(node)
-        elif line.startswith("PASSED "):
-            rest = line[len("PASSED "):]
-            node = rest.split(" - ")[0].strip()
-            if "::" in node and node not in passed:
-                passed.append(node)
-
-    # Deduplicate preserving order
-    seen = set()
-    deduped_passed = []
-    for n in passed:
-        if n not in seen:
-            seen.add(n)
-            deduped_passed.append(n)
-    seen2 = set()
-    deduped_failed = []
-    for n in failed:
-        if n not in seen2:
-            seen2.add(n)
-            deduped_failed.append(n)
-
-    return deduped_passed, deduped_failed
-
-
 def get_env_for_test() -> dict[str, str]:
     """Return the stripped env dict for assertion in tests (AC10)."""
     return _build_env()
diff --git a/factory/generate.py b/factory/generate.py
index 4c1be21..6b7300d 100644
--- a/factory/generate.py
+++ b/factory/generate.py
@@ -9,7 +9,8 @@ Exit codes
 ----------
     0  success (including partial — rejected bundles are data)
     1  API error after retries
-    2  missing OPENROUTER_API_KEY
+    2  missing OPENROUTER_API_KEY; namespace isolation unavailable without
+       --allow-unisolated (fail closed)
 """
 
 import argparse
@@ -28,6 +29,7 @@ _ROOT = _HERE.parent
 if str(_ROOT) not in sys.path:
     sys.path.insert(0, str(_ROOT))
 
+from factory import _sandbox
 from factory._api import APIError, _call
 from factory._sandbox import run_suite
 
@@ -68,70 +70,77 @@ def _parse_bundle(text: str) -> dict[str, str] | None:
 
 # ── Stub generation ───────────────────────────────────────────────────────────
 
-def _make_stub(reference_src: str) -> str:
-    """Replace every function/class body in reference.py with raise NotImplementedError.
+def _make_stub(reference_src: str) -> str | None:
+    """Build an importable, interface-preserving stub from reference.py.
 
-    Handles module-level functions and methods inside classes.
+    Every function/method body is replaced with `raise NotImplementedError`;
+    module-level constants, class definitions, imports and docstrings are
+    preserved so the stub imports cleanly and tests fail by *calling* stubbed
+    functions, never by failing to import names.
+
+    Returns None for shapes that cannot be stubbed safely (the caller must
+    reject the bundle with reason stub_unsupported):
+      - reference.py does not parse;
+      - reference.py defines no functions/methods at all;
+      - the produced stub does not compile.
     """
     try:
         tree = ast.parse(reference_src)
     except SyntaxError:
-        # If reference.py doesn't parse, return a trivially failing stub
-        return "raise NotImplementedError\n"
-
-    lines = reference_src.splitlines(keepends=True)
-
-    # Collect (start_line, end_line) for function/method bodies to replace
-    # ast node lineno is 1-based
-    replacements: list[tuple[int, int, int]] = []  # (body_start, body_end, indent)
-
-    def _collect(node):
-        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
-            body = node.body
-            if body:
-                # body[0] is the first statement; we want to replace from
-                # body[0].lineno to the end of the last statement
-                body_start = body[0].lineno
-                body_end = body[-1].end_lineno
-                # Indentation: col_offset of the function + 4
-                indent = node.col_offset + 4
-                replacements.append((body_start, body_end, indent))
-            # Don't recurse into nested functions (rare in stubs)
-        elif isinstance(node, ast.ClassDef):
-            for child in ast.walk(node):
-                if child is not node and isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
-                    _collect(child)
-
-    for node in ast.walk(tree):
-        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
-            # Only top-level and class methods; skip nested (already handled)
-            _collect(node)
-        elif isinstance(node, ast.ClassDef):
-            for child in node.body:
-                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
-                    _collect(child)
-
-    if not replacements:
-        return "raise NotImplementedError\n"
-
-    # Sort by start line, deduplicate
-    replacements = sorted(set(replacements), key=lambda x: x[0])
-
-    # Build output by replacing body lines
-    out_lines = list(lines)
-    # Work from bottom to top so line numbers stay valid
-    for body_start, body_end, indent in reversed(replacements):
-        # Replace lines [body_start-1 .. body_end-1] (0-indexed) with stub
-        stub_line = " " * indent + "raise NotImplementedError\n"
-        out_lines[body_start - 1 : body_end] = [stub_line]
-
-    return "".join(out_lines)
+        return None
+
+    stubbed_count = 0
+
+    class _StubTransformer(ast.NodeTransformer):
+        def _stub_body(self, node):
+            nonlocal stubbed_count
+            stubbed_count += 1
+            node.body = [
+                ast.Raise(
+                    exc=ast.Name(id="NotImplementedError", ctx=ast.Load()),
+                    cause=None,
+                )
+            ]
+            return node
+
+        def visit_FunctionDef(self, node):  # noqa: N802
+            return self._stub_body(node)
+
+        def visit_AsyncFunctionDef(self, node):  # noqa: N802
+            return self._stub_body(node)
+
+        # ClassDef: generic_visit recurses into methods.
+
+    new_tree = _StubTransformer().visit(tree)
+    ast.fix_missing_locations(new_tree)
+
+    if stubbed_count == 0:
+        # No functions to stub: a "reference" of bare expressions/constants
+        # cannot produce a meaningful failing stub.
+        return None
+
+    try:
+        stub_src = ast.unparse(new_tree) + "\n"
+        compile(stub_src, "<stub>", "exec")
+    except (SyntaxError, ValueError):
+        return None
+    return stub_src
 
 
 # ── Coherence gate ────────────────────────────────────────────────────────────
 
-def _run_gate(bundle: dict[str, str], task_dir: Path, timeout: int = 60) -> tuple[bool, str]:
-    """Apply three-gate coherence check. Returns (passed, reason_if_failed)."""
+def _run_gate(
+    bundle: dict[str, str],
+    task_dir: Path,
+    timeout: int = 60,
+    allow_unisolated: bool = False,
+) -> tuple[bool, str]:
+    """Apply three-gate coherence check. Returns (passed, reason_if_failed).
+
+    Gate 1 requires at least one real FAILED test node and zero
+    collection/import errors against an importable interface-preserving
+    stub — a collection error does NOT count as non-vacuous.
+    """
     # Use module-level run_suite binding so tests can patch factory.generate.run_suite
     import factory.generate as _self_mod
     _run_suite = _self_mod.run_suite
@@ -140,28 +149,43 @@ def _run_gate(bundle: dict[str, str], task_dir: Path, timeout: int = 60) -> tupl
     tests_content = bundle["tests/test_task.py"]
     reference_content = bundle["reference.py"]
 
-    # Gate 1: suite fails against stub
+    # Gate 1: suite must genuinely FAIL against an importable stub
     stub_content = _make_stub(reference_content)
+    if stub_content is None:
+        return False, (
+            "stub_unsupported: reference.py shape cannot be stubbed "
+            "(unparseable, no functions, or stub does not compile)"
+        )
     result1 = _run_suite(
         task_dir=task_dir,
         suite_file=suite_file,
         timeout=timeout,
+        allow_unisolated=allow_unisolated,
         extra_files={
             "tests/test_task.py": tests_content,
             "solution.py": stub_content,
         },
     )
-    # Fail = non-zero exit (tests fail) OR collection error counts as failure
-    if result1.returncode == 0:
-        return False, "gate1_vacuous: suite passed against stub (vacuous suite)"
     if result1.timed_out:
         return False, "gate1_timeout: suite timed out against stub"
+    if result1.collection_errors:
+        return False, (
+            "gate1_collection_error: suite has collection/import errors "
+            f"against the stub ({result1.collection_errors}); a collection "
+            "error does not count as non-vacuous"
+        )
+    if not result1.failed:
+        return False, (
+            "gate1_vacuous: no failing test nodes against stub "
+            "(vacuous suite)"
+        )
 
     # Gate 2: suite passes against reference.py
     result2 = _run_suite(
         task_dir=task_dir,
         suite_file=suite_file,
         timeout=timeout,
+        allow_unisolated=allow_unisolated,
         extra_files={
             "tests/test_task.py": tests_content,
             "solution.py": reference_content,
@@ -177,6 +201,7 @@ def _run_gate(bundle: dict[str, str], task_dir: Path, timeout: int = 60) -> tupl
         task_dir=task_dir,
         suite_file=suite_file,
         timeout=timeout,
+        allow_unisolated=allow_unisolated,
         extra_files={
             "tests/test_task.py": tests_content,
             "solution.py": reference_content,
@@ -210,6 +235,11 @@ def main(argv=None, transport=None):
     ap.add_argument("--out", default="factory/pilot/tasks", help="Output directory")
     ap.add_argument("--temp", type=float, default=0.8, help="Sampling temperature")
     ap.add_argument("--timeout", type=int, default=60, help="Per-suite timeout (seconds)")
+    ap.add_argument(
+        "--allow-unisolated", action="store_true",
+        help="Run suites without namespace isolation if unavailable "
+             "(default: fail closed)",
+    )
 
     args = ap.parse_args(argv)
 
@@ -218,6 +248,18 @@ def main(argv=None, transport=None):
         print("error: OPENROUTER_API_KEY not set", file=sys.stderr)
         sys.exit(2)
 
+    # Fail closed: refuse to run suites without namespace isolation unless
+    # explicitly waived.
+    isolated_state = _sandbox.ISOLATION_AVAILABLE
+    if not isolated_state and not args.allow_unisolated:
+        print(
+            "error: namespace isolation (unshare -U -p -n --mount-proc --fork) "
+            "is unavailable; refusing to run suites. Pass --allow-unisolated "
+            "to explicitly accept unisolated execution.",
+            file=sys.stderr,
+        )
+        sys.exit(2)
+
     out_dir = Path(args.out)
     rejected_dir = out_dir / "_rejected"
 
@@ -262,6 +304,8 @@ def main(argv=None, transport=None):
                 "task_id": task_id,
                 "rejected_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                 "reason": reason,
+                "isolated": isolated_state,
+                "allow_unisolated": args.allow_unisolated,
             }
             (task_reject_dir / "gate.json").write_text(json.dumps(gate_info, indent=2))
             rejected += 1
@@ -275,7 +319,10 @@ def main(argv=None, transport=None):
             fpath.parent.mkdir(parents=True, exist_ok=True)
             fpath.write_text(content)
 
-        passed, reason = _run_gate(bundle, task_work_dir, timeout=args.timeout)
+        passed, reason = _run_gate(
+            bundle, task_work_dir, timeout=args.timeout,
+            allow_unisolated=args.allow_unisolated,
+        )
 
         if passed:
             # Save to accepted location
@@ -292,6 +339,8 @@ def main(argv=None, transport=None):
                 "temperature": args.temp,
                 "generated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                 "gate": "pass",
+                "isolated": isolated_state,
+                "allow_unisolated": args.allow_unisolated,
             }
             (task_out_dir / "meta.json").write_text(json.dumps(meta, indent=2))
             coherent += 1
@@ -309,6 +358,8 @@ def main(argv=None, transport=None):
                 "task_id": task_id,
                 "rejected_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                 "reason": reason,
+                "isolated": isolated_state,
+                "allow_unisolated": args.allow_unisolated,
             }
             (task_reject_dir / "gate.json").write_text(json.dumps(gate_info, indent=2))
             rejected += 1
diff --git a/factory/harvest.py b/factory/harvest.py
index 3dbd78f..aee0414 100644
--- a/factory/harvest.py
+++ b/factory/harvest.py
@@ -1,5 +1,10 @@
 """Extract (bug, fix) pairs and bias probes from qualifying run trajectories.
 
+Every emitted record is re-verified by actually re-running the suite
+(sandboxed) against both pinned states: the buggy SHA must FAIL
+(returncode != 0) and the fix SHA must PASS (returncode == 0). Fix diffs
+must round-trip byte-identically (buggy + diff == content at fix SHA).
+
 Usage
 -----
     python factory/harvest.py --runs factory/pilot/runs \\
@@ -9,14 +14,14 @@ Exit codes
 ----------
     0  success
     1  non-fatal error (some runs skipped)
-    2  data integrity failure
+    2  data integrity failure (bug_id collision with a distinct existing
+       record); namespace isolation unavailable without --allow-unisolated
 """
 
 import argparse
 import datetime
 import json
 import os
-import re
 import shutil
 import subprocess
 import sys
@@ -28,6 +33,9 @@ _ROOT = _HERE.parent
 if str(_ROOT) not in sys.path:
     sys.path.insert(0, str(_ROOT))
 
+from factory import _sandbox
+from factory._sandbox import run_suite
+
 
 # ── Git helpers ───────────────────────────────────────────────────────────────
 
@@ -45,8 +53,8 @@ def _git(args: list[str], cwd: Path, check: bool = True, text: bool = True) -> s
     return result
 
 
-def _get_file_at(run_dir: Path, sha: str, path: str) -> str:
-    """Return text content of file at sha."""
+def _get_file_at(run_dir: Path, sha: str, path: str) -> bytes:
+    """Return raw byte content of file at sha."""
     result = subprocess.run(
         ["git", "show", f"{sha}:{path}"],
         cwd=str(run_dir),
@@ -56,7 +64,7 @@ def _get_file_at(run_dir: Path, sha: str, path: str) -> str:
         raise RuntimeError(
             f"git show {sha}:{path} failed: {result.stderr.decode(errors='replace')}"
         )
-    return result.stdout.decode(errors="replace")
+    return result.stdout
 
 
 def _get_diff(run_dir: Path, from_sha: str, to_sha: str) -> str:
@@ -68,36 +76,100 @@ def _get_diff(run_dir: Path, from_sha: str, to_sha: str) -> str:
     return result.stdout
 
 
-def _apply_diff_check(buggy_content: str, diff_text: str) -> bool:
-    """Return True iff diff applies cleanly to buggy_content and produces non-empty output."""
+def _apply_diff_roundtrip(buggy_content: bytes, diff_text: str,
+                          expected_content: bytes) -> bool:
+    """Apply diff_text to buggy_content; byte-compare result to expected.
+
+    Returns True iff the diff applies cleanly AND the applied solution.py is
+    byte-identical to the content at the target commit.
+    """
     if not diff_text.strip():
         return False
     work_dir = Path(tempfile.mkdtemp(prefix="harvest_verify_"))
     try:
-        # Init minimal git repo
         subprocess.run(["git", "init", "--quiet"], cwd=str(work_dir), capture_output=True)
         subprocess.run(["git", "config", "user.email", "harvest@test"], cwd=str(work_dir), capture_output=True)
         subprocess.run(["git", "config", "user.name", "harvest"], cwd=str(work_dir), capture_output=True)
         sol = work_dir / "solution.py"
-        sol.write_text(buggy_content)
+        sol.write_bytes(buggy_content)
         subprocess.run(["git", "add", "-A"], cwd=str(work_dir), capture_output=True)
         subprocess.run(["git", "commit", "-m", "buggy"], cwd=str(work_dir), capture_output=True)
-        # Apply diff
         result = subprocess.run(
             ["git", "apply", "-"],
             cwd=str(work_dir),
             input=diff_text.encode(),
             capture_output=True,
         )
-        return result.returncode == 0
+        if result.returncode != 0:
+            return False
+        applied = sol.read_bytes()
+        return applied == expected_content
     finally:
         shutil.rmtree(work_dir, ignore_errors=True)
 
 
+# ── Suite re-verification ─────────────────────────────────────────────────────
+
+def _reverify_state(run_dir: Path, sha: str, expect_pass: bool, *,
+                    timeout: int, allow_unisolated: bool) -> tuple[bool, str]:
+    """Re-run the suite (sandboxed) against solution.py at `sha`.
+
+    Returns (ok, detail). ok is True iff the suite outcome matches the
+    expectation (PASS for fix states, FAIL for buggy states). Tests are
+    taken from the run directory's working tree (byte-identical to the
+    bundle by the implement loop's postcondition).
+    """
+    try:
+        solution_bytes = _get_file_at(run_dir, sha, "solution.py")
+    except RuntimeError as exc:
+        return False, f"could not extract solution.py at {sha[:7]}: {exc}"
+
+    state_dir = Path(tempfile.mkdtemp(prefix="harvest_state_"))
+    try:
+        tests_src = run_dir / "tests"
+        if not tests_src.exists():
+            return False, f"run dir has no tests/ directory: {run_dir}"
+        shutil.copytree(str(tests_src), str(state_dir / "tests"))
+        task_md = run_dir / "task.md"
+        if task_md.exists():
+            shutil.copy(str(task_md), str(state_dir / "task.md"))
+        (state_dir / "solution.py").write_bytes(solution_bytes)
+
+        result = run_suite(
+            task_dir=state_dir,
+            suite_file="tests/test_task.py",
+            timeout=timeout,
+            allow_unisolated=allow_unisolated,
+        )
+    finally:
+        shutil.rmtree(state_dir, ignore_errors=True)
+
+    if result.timed_out:
+        return False, f"suite timed out re-verifying {sha[:7]}"
+    if result.tampered:
+        return False, f"test tamper detected re-verifying {sha[:7]}"
+
+    passed = result.returncode == 0
+    if expect_pass and not passed:
+        return False, (
+            f"re-verification FAILED: fix state {sha[:7]} does not pass "
+            f"(returncode={result.returncode}, failed={result.failed})"
+        )
+    if not expect_pass and passed:
+        return False, (
+            f"re-verification FAILED: buggy state {sha[:7]} passes the suite "
+            "(meta.jsonl disagrees with reality)"
+        )
+    return True, ""
+
+
 # ── Meta reading ──────────────────────────────────────────────────────────────
 
 def _read_meta(run_dir: Path) -> tuple[list[dict], str]:
-    """Read meta.jsonl; return (iteration_records, outcome)."""
+    """Read meta.jsonl; return (iteration_records, outcome).
+
+    Event records (e.g. test_tamper) are excluded from iteration records.
+    """
     meta_path = run_dir / "meta.jsonl"
     if not meta_path.exists():
         raise RuntimeError(f"meta.jsonl not found in {run_dir}")
@@ -111,6 +183,8 @@ def _read_meta(run_dir: Path) -> tuple[list[dict], str]:
         rec = json.loads(line)
         if "outcome" in rec and len(rec) == 1:
             outcome = rec["outcome"]
+        elif "event" in rec:
+            continue  # event records (test_tamper etc.) are not iterations
         else:
             records.append(rec)
     return records, outcome
@@ -132,13 +206,6 @@ def _diff_stats(diff_text: str) -> tuple[int, int]:
     return lines_changed, hunks
 
 
-# ── Bug ID generation ─────────────────────────────────────────────────────────
-
-def _make_bug_id(run_dir: Path) -> str:
-    """Derive bug_id from run directory name."""
-    return run_dir.name
-
-
 # ── Run parsing ───────────────────────────────────────────────────────────────
 
 def _parse_task_and_model(run_name: str) -> tuple[str, str]:
@@ -149,97 +216,113 @@ def _parse_task_and_model(run_name: str) -> tuple[str, str]:
     return task_id, impl_model
 
 
-def _harvest_run(run_dir: Path) -> list[dict]:
+def _iteration_failed(rec: dict) -> bool:
+    """An iteration is failing iff its recorded suite returncode is non-zero."""
+    rc = rec.get("returncode")
+    if rc is not None:
+        return rc != 0
+    # Legacy records without returncode: fall back to failure evidence
+    return bool(rec.get("failed")) or rec.get("failed_count", 0) > 0 or bool(rec.get("timed_out"))
+
+
+def _iteration_passed(rec: dict) -> bool:
+    rc = rec.get("returncode")
+    if rc is not None:
+        return rc == 0 and not rec.get("timed_out")
+    return rec.get("failed_count", 1) == 0 and not rec.get("timed_out")
+
+
+def _harvest_run(run_dir: Path, *, timeout: int, allow_unisolated: bool,
+                 skip_reasons: list[str]) -> list[dict]:
     """Harvest (bug, fix) records from a single run directory.
 
     Returns list of record dicts (primary + probe if applicable).
-    Returns empty list if run does not qualify.
+    Returns empty list if run does not qualify; skip reasons are appended
+    to skip_reasons for the summary.
     """
     try:
         iters, outcome = _read_meta(run_dir)
     except Exception as exc:
         print(f"  warning: skipping {run_dir.name}: {exc}", file=sys.stderr)
+        skip_reasons.append(f"{run_dir.name}: unreadable meta ({exc})")
         return []
 
     # Must be successful with >=2 solution commits
     if outcome != "success":
         return []
-    # Filter to iteration records (those with 'sha' key)
     sol_iters = [r for r in iters if "sha" in r]
     if len(sol_iters) < 2:
-        # One-shot success: first iteration passed
+        # One-shot success: counted in one-shot rate, no harvest record
         return []
 
-    # Identify last failing commit and first passing commit
-    # "First passing" is where outcome=success, so the last sol_iter with returncode=0
-    # We need: last failing iteration (before the first all-pass)
-    failing_iters = [r for r in sol_iters if r.get("failed_count", 0) > 0 or r.get("returncode", 1) != 0]
-    passing_iters = [r for r in sol_iters if r.get("failed_count", 0) == 0 and not r.get("timed_out")]
-
-    # More robust: find the first iteration where all tests pass
+    # First iteration where the suite passed
     first_passing_iter = None
     for r in sol_iters:
-        if r.get("failed_count", 1) == 0 and not r.get("timed_out"):
+        if _iteration_passed(r):
             first_passing_iter = r
             break
-
     if first_passing_iter is None:
-        return []  # No passing iteration found
+        return []
 
-    # Last failing iteration = last before first_passing
     first_pass_idx = sol_iters.index(first_passing_iter)
     pre_pass_iters = sol_iters[:first_pass_idx]
-    if not pre_pass_iters:
-        return []  # No failing iterations before first pass
-
-    # All failing iterations (with non-empty test failures)
-    failing_before_pass = [
-        r for r in pre_pass_iters
-        if r.get("failed_count", 0) > 0 or r.get("failed", [])
-    ]
+    failing_before_pass = [r for r in pre_pass_iters if _iteration_failed(r)]
     if not failing_before_pass:
         return []
 
     last_failing_iter = failing_before_pass[-1]
-
-    # Read SHAs
     buggy_sha = last_failing_iter["sha"]
     fix_sha = first_passing_iter["sha"]
 
-    # Failing test names
     failing_tests = last_failing_iter.get("failed", [])
     failing_test_count = len(failing_tests)
-    prior_failing_iterations = len(failing_before_pass) - 1  # excluding the primary itself
+    prior_failing_iterations = len(failing_before_pass) - 1
 
-    # Compute fix diff and stats
-    try:
-        fix_diff = _get_diff(run_dir, buggy_sha, fix_sha)
-    except Exception as exc:
-        print(f"  warning: could not compute diff for {run_dir.name}: {exc}", file=sys.stderr)
+    # ── Re-verification: re-run the suite against both pinned states ────────
+    ok, detail = _reverify_state(
+        run_dir, fix_sha, expect_pass=True,
+        timeout=timeout, allow_unisolated=allow_unisolated,
+    )
+    if not ok:
+        print(f"  skip: {detail}", file=sys.stderr)
+        skip_reasons.append(f"{run_dir.name}: {detail}")
+        return []
+    ok, detail = _reverify_state(
+        run_dir, buggy_sha, expect_pass=False,
+        timeout=timeout, allow_unisolated=allow_unisolated,
+    )
+    if not ok:
+        print(f"  skip: {detail}", file=sys.stderr)
+        skip_reasons.append(f"{run_dir.name}: {detail}")
         return []
 
-    fix_diff_lines, fix_hunk_count = _diff_stats(fix_diff)
-
-    # Diff round-trip check
+    # ── Fix diff + byte-exact round-trip ─────────────────────────────────────
     try:
+        fix_diff = _get_diff(run_dir, buggy_sha, fix_sha)
         buggy_content = _get_file_at(run_dir, buggy_sha, "solution.py")
-        if not _apply_diff_check(buggy_content, fix_diff):
-            print(
-                f"  error: diff round-trip FAILED for {run_dir.name} buggy={buggy_sha[:7]} fix={fix_sha[:7]}",
-                file=sys.stderr,
-            )
-            return []
+        fix_content = _get_file_at(run_dir, fix_sha, "solution.py")
     except Exception as exc:
-        print(f"  warning: round-trip check error for {run_dir.name}: {exc}", file=sys.stderr)
+        print(f"  warning: could not extract diff/content for {run_dir.name}: {exc}", file=sys.stderr)
+        skip_reasons.append(f"{run_dir.name}: diff extraction failed ({exc})")
+        return []
+
+    if not _apply_diff_roundtrip(buggy_content, fix_diff, fix_content):
+        detail = (
+            f"diff round-trip FAILED for {run_dir.name} "
+            f"buggy={buggy_sha[:7]} fix={fix_sha[:7]} (applied content does "
+            f"not byte-match fix state)"
+        )
+        print(f"  skip: {detail}", file=sys.stderr)
+        skip_reasons.append(detail)
         return []
 
-    # Parse task_id and model from run_dir name
+    fix_diff_lines, fix_hunk_count = _diff_stats(fix_diff)
+
     task_id, impl_model = _parse_task_and_model(run_dir.name)
 
-    # Try to get generator model from task meta
+    # Generator model from the task bundle meta if locatable
     generator_model = "unknown"
-    # Reconstruct task_dir path: runs are in pilot/runs, tasks in pilot/tasks
-    runs_parent = run_dir.parent.parent  # pilot/
+    runs_parent = run_dir.parent.parent
     task_dir_path = runs_parent / "tasks" / task_id
     if task_dir_path.exists():
         task_meta_path = task_dir_path / "meta.json"
@@ -247,10 +330,11 @@ def _harvest_run(run_dir: Path) -> list[dict]:
             try:
                 tm = json.loads(task_meta_path.read_text())
                 generator_model = tm.get("generator_model", "unknown")
-            except Exception:
+            except Exception:  # noqa: BLE001
                 pass
 
-    bug_id = f"{task_id}__{impl_model}"
+    # bug_id is exactly the run directory name (probes get a __probe suffix)
+    bug_id = run_dir.name
 
     primary = {
         "bug_id": bug_id,
@@ -268,6 +352,7 @@ def _harvest_run(run_dir: Path) -> list[dict]:
         "prior_failing_iterations": prior_failing_iterations,
         "fix_diff_lines": fix_diff_lines,
         "fix_hunk_count": fix_hunk_count,
+        "isolated": _sandbox.ISOLATION_AVAILABLE,
         "harvested_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
     }
 
@@ -276,20 +361,40 @@ def _harvest_run(run_dir: Path) -> list[dict]:
     # Bias probe: earliest failing commit with strictly different failing-test set
     primary_failing_set = frozenset(failing_tests)
     probe_iter = None
-    for r in failing_before_pass[:-1]:  # all except the primary (last_failing)
-        probe_failing_set = frozenset(r.get("failed", []))
-        if probe_failing_set != primary_failing_set:
+    for r in failing_before_pass[:-1]:
+        if frozenset(r.get("failed", [])) != primary_failing_set:
             probe_iter = r
             break
 
     if probe_iter is not None:
         probe_sha = probe_iter["sha"]
-        # Find a passing state immediately after this probe to get fix diff
-        # The "fix" for a probe is the primary's fix_sha (same task resolution)
+
+        # Probe state must also genuinely FAIL
+        ok, detail = _reverify_state(
+            run_dir, probe_sha, expect_pass=False,
+            timeout=timeout, allow_unisolated=allow_unisolated,
+        )
+        if not ok:
+            print(f"  skip probe: {detail}", file=sys.stderr)
+            skip_reasons.append(f"{run_dir.name} (probe): {detail}")
+            return records
+
+        # Probe diff (probe state -> fix state) must round-trip byte-exactly
         try:
             probe_diff = _get_diff(run_dir, probe_sha, fix_sha)
-        except Exception:
-            probe_diff = ""
+            probe_content = _get_file_at(run_dir, probe_sha, "solution.py")
+        except Exception as exc:
+            skip_reasons.append(f"{run_dir.name} (probe): diff extraction failed ({exc})")
+            return records
+        if not _apply_diff_roundtrip(probe_content, probe_diff, fix_content):
+            detail = (
+                f"probe diff round-trip FAILED for {run_dir.name} "
+                f"probe={probe_sha[:7]} fix={fix_sha[:7]}"
+            )
+            print(f"  skip probe: {detail}", file=sys.stderr)
+            skip_reasons.append(detail)
+            return records
+
         probe_diff_lines, probe_hunk_count = _diff_stats(probe_diff)
         probe_failing = probe_iter.get("failed", [])
 
@@ -309,6 +414,7 @@ def _harvest_run(run_dir: Path) -> list[dict]:
             "prior_failing_iterations": 0,
             "fix_diff_lines": probe_diff_lines,
             "fix_hunk_count": probe_hunk_count,
+            "isolated": _sandbox.ISOLATION_AVAILABLE,
             "harvested_at": primary["harvested_at"],
         }
         records.append(probe)
@@ -316,6 +422,18 @@ def _harvest_run(run_dir: Path) -> list[dict]:
     return records
 
 
+# ── Collision check ───────────────────────────────────────────────────────────
+
+def _records_equivalent(a: dict, b: dict) -> bool:
+    """Compare records ignoring volatile fields (harvested_at)."""
+    def strip(r: dict) -> str:
+        return json.dumps(
+            {k: v for k, v in r.items() if k != "harvested_at"},
+            sort_keys=True,
+        )
+    return strip(a) == strip(b)
+
+
 # ── Main ──────────────────────────────────────────────────────────────────────
 
 def main(argv=None):
@@ -325,9 +443,25 @@ def main(argv=None):
     )
     ap.add_argument("--runs", default="factory/pilot/runs", help="Runs directory")
     ap.add_argument("--out", default="factory/pilot/harvest.jsonl", help="Output JSONL file")
+    ap.add_argument("--timeout", type=int, default=60, help="Per-suite timeout (seconds)")
+    ap.add_argument(
+        "--allow-unisolated", action="store_true",
+        help="Run re-verification suites without namespace isolation if "
+             "unavailable (default: fail closed)",
+    )
 
     args = ap.parse_args(argv)
 
+    # Fail closed on missing isolation (re-verification runs suites)
+    if not _sandbox.ISOLATION_AVAILABLE and not args.allow_unisolated:
+        print(
+            "error: namespace isolation (unshare -U -p -n --mount-proc --fork) "
+            "is unavailable; refusing to run re-verification suites. Pass "
+            "--allow-unisolated to explicitly accept unisolated execution.",
+            file=sys.stderr,
+        )
+        sys.exit(2)
+
     runs_dir = Path(args.runs)
     if not runs_dir.exists():
         print(f"error: runs directory not found: {runs_dir}", file=sys.stderr)
@@ -336,7 +470,23 @@ def main(argv=None):
     out_path = Path(args.out)
     out_path.parent.mkdir(parents=True, exist_ok=True)
 
+    # Existing records, for the collision check
+    existing_by_id: dict[str, dict] = {}
+    if out_path.exists():
+        for i, line in enumerate(out_path.read_text().splitlines(), 1):
+            line = line.strip()
+            if not line:
+                continue
+            try:
+                rec = json.loads(line)
+            except json.JSONDecodeError as exc:
+                print(f"error: malformed JSON in {out_path} at line {i}: {exc}",
+                      file=sys.stderr)
+                sys.exit(2)
+            existing_by_id[rec["bug_id"]] = rec
+
     all_records: list[dict] = []
+    skip_reasons: list[str] = []
     errors = 0
 
     run_dirs = sorted(
@@ -349,14 +499,38 @@ def main(argv=None):
         out_path.write_text("")
         sys.exit(0)
 
+    seen_ids: dict[str, dict] = {}
     for run_dir in run_dirs:
         print(f"Processing {run_dir.name}...", file=sys.stderr)
         try:
-            records = _harvest_run(run_dir)
+            records = _harvest_run(
+                run_dir, timeout=args.timeout,
+                allow_unisolated=args.allow_unisolated,
+                skip_reasons=skip_reasons,
+            )
         except Exception as exc:
             print(f"  error: {exc}", file=sys.stderr)
             errors += 1
             continue
+        for rec in records:
+            bid = rec["bug_id"]
+            # In-batch collision (two distinct records, same ID) = exit 2
+            if bid in seen_ids and not _records_equivalent(seen_ids[bid], rec):
+                print(
+                    f"error: bug_id collision: {bid!r} produced by two "
+                    f"distinct records",
+                    file=sys.stderr,
+                )
+                sys.exit(2)
+            # Collision with an existing distinct record = exit 2
+            if bid in existing_by_id and not _records_equivalent(existing_by_id[bid], rec):
+                print(
+                    f"error: bug_id collision: {bid!r} already exists in "
+                    f"{out_path} with distinct content; refusing to overwrite",
+                    file=sys.stderr,
+                )
+                sys.exit(2)
+            seen_ids[bid] = rec
         if records:
             primaries = [r for r in records if not r.get("probe")]
             probes = [r for r in records if r.get("probe")]
@@ -376,6 +550,10 @@ def main(argv=None):
         f"\nHarvested: {primaries} primaries, {probes} probes from {len(run_dirs)} runs",
         file=sys.stderr,
     )
+    if skip_reasons:
+        print("Skipped records:", file=sys.stderr)
+        for reason in skip_reasons:
+            print(f"  - {reason}", file=sys.stderr)
 
     if errors:
         sys.exit(1)
diff --git a/factory/implement.py b/factory/implement.py
index bf7859d..44ee399 100644
--- a/factory/implement.py
+++ b/factory/implement.py
@@ -10,7 +10,8 @@ Exit codes
 ----------
     0  success (success, exhausted, or aborted — all are data)
     1  API error after retries
-    2  missing OPENROUTER_API_KEY or bad arguments
+    2  missing OPENROUTER_API_KEY or bad arguments; namespace isolation
+       unavailable without --allow-unisolated (fail closed)
 """
 
 import argparse
@@ -31,6 +32,7 @@ _ROOT = _HERE.parent
 if str(_ROOT) not in sys.path:
     sys.path.insert(0, str(_ROOT))
 
+from factory import _sandbox
 from factory._api import APIError, _call
 from factory._sandbox import run_suite
 
@@ -178,6 +180,11 @@ def main(argv=None, transport=None):
     ap.add_argument("--max-iters", type=int, default=8, help="Max iterations")
     ap.add_argument("--temp", type=float, default=0.7, help="Sampling temperature")
     ap.add_argument("--timeout", type=int, default=60, help="Per-suite timeout (seconds)")
+    ap.add_argument(
+        "--allow-unisolated", action="store_true",
+        help="Run suites without namespace isolation if unavailable "
+             "(default: fail closed)",
+    )
 
     args = ap.parse_args(argv)
 
@@ -185,6 +192,18 @@ def main(argv=None, transport=None):
         print("error: OPENROUTER_API_KEY not set", file=sys.stderr)
         sys.exit(2)
 
+    # Fail closed: refuse to run suites without namespace isolation unless
+    # explicitly waived (the isolation state is recorded in meta.jsonl).
+    isolated_state = _sandbox.ISOLATION_AVAILABLE
+    if not isolated_state and not args.allow_unisolated:
+        print(
+            "error: namespace isolation (unshare -U -p -n --mount-proc --fork) "
+            "is unavailable; refusing to run suites. Pass --allow-unisolated "
+            "to explicitly accept unisolated execution.",
+            file=sys.stderr,
+        )
+        sys.exit(2)
+
     task_dir = Path(args.task)
     if not task_dir.exists():
         print(f"error: task directory not found: {task_dir}", file=sys.stderr)
@@ -310,6 +329,7 @@ def main(argv=None, transport=None):
             task_dir=run_dir,
             suite_file="tests/test_task.py",
             timeout=args.timeout,
+            allow_unisolated=args.allow_unisolated,
         )
 
         wall_time = time.time() - iter_start
@@ -322,6 +342,8 @@ def main(argv=None, transport=None):
         status_str = "PASS" if suite_result.returncode == 0 else f"FAIL({failed_count})"
         if suite_result.timed_out:
             status_str = "TIMEOUT"
+        if suite_result.tampered:
+            status_str = "TAMPERED"
         commit_msg = f"iter {iteration}: {status_str} pass={passed_count} fail={failed_count}"
         _git(["commit", "-m", commit_msg], cwd=run_dir)
         sha = _get_sha(run_dir)
@@ -331,21 +353,47 @@ def main(argv=None, transport=None):
         iter_meta = {
             "iteration": iteration,
             "sha": sha,
+            "returncode": suite_result.returncode,
             "passed": suite_result.passed,
             "failed": suite_result.failed,
+            "errored": suite_result.errored,
+            "skipped": suite_result.skipped,
+            "collection_errors": suite_result.collection_errors,
             "passed_count": passed_count,
             "failed_count": failed_count,
             "timed_out": suite_result.timed_out,
+            "tampered": suite_result.tampered,
+            "isolated": suite_result.isolated,
+            "allow_unisolated": args.allow_unisolated,
             "wall_time": round(wall_time, 2),
             "model": args.model,
             "temperature": args.temp,
         }
         meta_lines.append(iter_meta)
 
+        # Test-tamper: the suite execution modified test files inside the
+        # sandbox. The iteration fails loudly, a test-tamper event is
+        # recorded, and the run aborts.
+        if suite_result.tampered:
+            print(
+                f"error: TEST TAMPER detected at iteration {iteration} — "
+                "test files changed during suite execution; aborting run",
+                file=sys.stderr,
+            )
+            meta_lines.append({
+                "event": "test_tamper",
+                "iteration": iteration,
+                "sha": sha,
+                "detail": "test files changed during sandboxed suite execution",
+            })
+            outcome = "aborted"
+            break
+
         if suite_result.timed_out:
             print(f"  Iteration {iteration}: TIMEOUT", file=sys.stderr)
             continue
 
+        # Passing = suite returncode == 0, full stop.
         if suite_result.returncode == 0:
             outcome = "success"
             print(f"  Iteration {iteration}: all pass — done", file=sys.stderr)
diff --git a/factory/prompts/smoke_explanatory.txt b/factory/prompts/smoke_explanatory.txt
index bca3c30..70f6c0a 100644
--- a/factory/prompts/smoke_explanatory.txt
+++ b/factory/prompts/smoke_explanatory.txt
@@ -8,7 +8,9 @@ You are a code reviewer. Identify locations in the code below that appear to con
 
 ## Code under review (solution.py)
 
-```python
+The code is shown with line numbers in the format `NNN| code`. Use those line numbers when reporting locations.
+
+```
 {solution_code}
 ```
 
@@ -25,9 +27,10 @@ or for a range:
     RATIONALE: <one sentence explanation of the suspected defect>
 
 Rules:
-- Report the line number(s) where the defect appears in the code above (1-based).
-- The RATIONALE must be a single sentence describing what appears to be wrong.
-- If you find nothing suspicious, output: none
-- Do NOT output anything other than finding blocks or "none".
-- Each finding block must have exactly one LOCATION line and one RATIONALE line.
+- Use the line numbers shown in the `NNN|` prefixes (1-based).
+- The RATIONALE must be a single non-empty sentence describing what appears to be wrong.
+- If you find nothing suspicious, output exactly: none
+- Do NOT output anything other than finding blocks, or the single word "none".
+- Each finding block must have exactly one LOCATION line followed by exactly one RATIONALE line.
+- Any output that deviates from this format is discarded as malformed.
 - Locations must use the exact format above: filename:line or filename:start-end.
diff --git a/factory/prompts/smoke_point_only.txt b/factory/prompts/smoke_point_only.txt
index 45abda7..a417bdf 100644
--- a/factory/prompts/smoke_point_only.txt
+++ b/factory/prompts/smoke_point_only.txt
@@ -8,7 +8,9 @@ You are a code reviewer. Identify locations in the code below that appear to con
 
 ## Code under review (solution.py)
 
-```python
+The code is shown with line numbers in the format `NNN| code`. Use those line numbers when reporting locations.
+
+```
 {solution_code}
 ```
 
@@ -23,8 +25,9 @@ or for a range:
     solution.py:<start_line>-<end_line>
 
 Rules:
-- Report the line number(s) where the defect appears in the code above (1-based).
-- If you find nothing suspicious, output: none
+- Use the line numbers shown in the `NNN|` prefixes (1-based).
+- If you find nothing suspicious, output exactly: none
 - Do NOT provide any explanation, rationale, or commentary.
-- Do NOT output anything other than location lines or "none".
+- Do NOT output anything other than location lines, or the single word "none".
+- Any output that deviates from this format is discarded as malformed.
 - Locations must use the exact format above: filename:line or filename:start-end.
diff --git a/factory/screen.py b/factory/screen.py
index b5f887c..14f0b57 100644
--- a/factory/screen.py
+++ b/factory/screen.py
@@ -1,5 +1,16 @@
 """Two-stage blinded human screening of harvested bugs.
 
+Stage 1 is blind: the screener sees a sequential blinded ID (screen-001,
+screen-002, ...) plus ONLY the task text and the buggy solution code —
+no bug_id, no probe flag, no model/run identity, no failing tests, no fix
+diff. Stage-1 answers are persisted BEFORE any oracle information is
+displayed. Stage 2 then reveals the oracle (failing tests, fix diff) and
+the record identity.
+
+Resumability: a persisted stage-1 partial resumes INTO stage 2 (stage-1
+answers re-displayed read-only, then the reveal); only complete records
+count as screened. Append-only; last line wins.
+
 Usage
 -----
     python factory/screen.py --harvest factory/pilot/harvest.jsonl \\
@@ -16,6 +27,7 @@ import argparse
 import datetime
 import json
 import re
+import subprocess
 import sys
 from pathlib import Path
 
@@ -37,6 +49,11 @@ MATCH_VALUES = {"yes", "partial", "no"}
 NL_VISIBLE_VALUES = {"y", "n"}
 CONTRACT_VALUES = {"entailed", "implied", "absent"}
 
+# Fields carried verbatim from the harvest record into every complete
+# screen record (finding 5): downstream consumers (smoke_review) locate
+# code via exact run_id + buggy_sha and need the probe flag for exclusion.
+CARRY_FIELDS = ("probe", "task_id", "run_id", "buggy_sha", "fix_sha")
+
 
 # ── Span parsing (reused from corpus/curate.py) ────────────────────────────────
 
@@ -114,14 +131,26 @@ def _read_jsonl(path: Path) -> list[dict]:
     return records
 
 
-def _load_screen_verdicts(out_path: Path) -> dict[str, dict]:
-    """Load screen.jsonl; last-line-wins per bug_id."""
+def _load_screen_state(out_path: Path) -> tuple[dict[str, dict], dict[str, dict]]:
+    """Load screen.jsonl. Returns (complete_by_id, partial_by_id).
+
+    Last line wins per bug_id; a complete record supersedes any partial.
+    Only complete records count as screened (finding 11).
+    """
     records = _read_jsonl(out_path)
-    result = {}
+    complete: dict[str, dict] = {}
+    partial: dict[str, dict] = {}
     for rec in records:
-        if "bug_id" in rec:
-            result[rec["bug_id"]] = rec
-    return result
+        bid = rec.get("bug_id")
+        if not bid:
+            continue
+        if rec.get("_stage") == 1:
+            if bid not in complete:
+                partial[bid] = rec
+        else:
+            complete[bid] = rec
+            partial.pop(bid, None)
+    return complete, partial
 
 
 def _now_utc() -> str:
@@ -143,7 +172,7 @@ def _prompt(label: str, valid: set[str] | None = None, allow_empty: bool = False
             else:
                 print("  Required.")
             continue
-        if valid and raw not in valid:
+        if raw and valid and raw not in valid:
             print(f"  Invalid. Choose one of: {', '.join(sorted(valid))}")
             continue
         return raw
@@ -167,20 +196,50 @@ def _prompt_spans(label: str) -> list[dict] | str:
         print("  Invalid span syntax. Try: 14  or  14-20  or  solution.py:14-20")
 
 
+def _prompt_acceptable_spans(
+    suspected_spans: list[dict], fix_spans: list[dict]
+) -> list[dict]:
+    """Prompt for the reconciled answer-key spans (finding 12: invalid input
+    re-prompts, never a silent fallback).
+
+    - Enter        -> explicitly adopt suspected_spans
+    - 'fix'        -> explicitly adopt fix_spans (screener-confirmed)
+    - span syntax  -> custom reconciliation
+    """
+    while True:
+        try:
+            raw = input(
+                "  acceptable_spans (Enter = use suspected_spans; 'fix' = use "
+                "fix diff spans; or span syntax): "
+            ).strip()
+        except EOFError:
+            raw = ""
+        if not raw:
+            return suspected_spans
+        if raw == "fix":
+            if fix_spans:
+                return fix_spans
+            print("  No fix spans available; enter spans or press Enter.")
+            continue
+        spans = _parse_spans(raw)
+        if spans is not None:
+            return spans
+        print("  Invalid span syntax. Try: 14  or  14-20  or  solution.py:14-20")
+
+
 # ── Bug content retrieval ─────────────────────────────────────────────────────
 
 def _get_buggy_content(harvest_rec: dict, runs_dir: Path | None) -> str | None:
-    """Try to retrieve buggy solution.py from run directory."""
+    """Retrieve buggy solution.py from the exact run directory + buggy SHA."""
     if runs_dir is None:
         return None
-    run_id = harvest_rec.get("run_id") or harvest_rec.get("bug_id", "").split("__probe")[0]
+    run_id = harvest_rec.get("run_id")
     buggy_sha = harvest_rec.get("buggy_sha")
     if not run_id or not buggy_sha:
         return None
     run_dir = runs_dir / run_id
     if not run_dir.exists():
         return None
-    import subprocess
     result = subprocess.run(
         ["git", "show", f"{buggy_sha}:solution.py"],
         cwd=str(run_dir),
@@ -192,10 +251,10 @@ def _get_buggy_content(harvest_rec: dict, runs_dir: Path | None) -> str | None:
 
 
 def _get_fix_diff(harvest_rec: dict, runs_dir: Path | None) -> str | None:
-    """Try to retrieve fix diff from run directory."""
+    """Retrieve fix diff from the exact run directory."""
     if runs_dir is None:
         return None
-    run_id = harvest_rec.get("run_id") or harvest_rec.get("bug_id", "").split("__probe")[0]
+    run_id = harvest_rec.get("run_id")
     buggy_sha = harvest_rec.get("buggy_sha")
     fix_sha = harvest_rec.get("fix_sha")
     if not run_id or not buggy_sha or not fix_sha:
@@ -203,7 +262,6 @@ def _get_fix_diff(harvest_rec: dict, runs_dir: Path | None) -> str | None:
     run_dir = runs_dir / run_id
     if not run_dir.exists():
         return None
-    import subprocess
     result = subprocess.run(
         ["git", "diff", f"{buggy_sha}..{fix_sha}", "--", "solution.py"],
         cwd=str(run_dir),
@@ -217,11 +275,15 @@ def _get_fix_diff(harvest_rec: dict, runs_dir: Path | None) -> str | None:
 
 # ── Display helpers ───────────────────────────────────────────────────────────
 
-def _display_stage1(harvest_rec: dict, task_md: str | None, buggy_code: str | None):
-    """Show ONLY task.md and buggy solution.py. No oracle info."""
+def _display_stage1(blinded_id: str, task_md: str | None, buggy_code: str | None):
+    """Show ONLY the blinded ID, task text and buggy code.
+
+    Deliberately absent (finding 4): bug_id, probe flag, model/run
+    identity, failing tests, fix diff — nothing that could leak oracle
+    information or record identity into the blind judgment.
+    """
     print("=" * 72)
-    print(f"  Bug ID:  {harvest_rec['bug_id']}")
-    print(f"  Probe:   {harvest_rec.get('probe', False)}")
+    print(f"  Screen ID: {blinded_id}")
     print()
     if task_md:
         print("── task.md ──────────────────────────────────────────────────────────")
@@ -229,7 +291,6 @@ def _display_stage1(harvest_rec: dict, task_md: str | None, buggy_code: str | No
         print()
     if buggy_code:
         print("── buggy solution.py ────────────────────────────────────────────────")
-        # Number lines for easier span entry
         for i, line in enumerate(buggy_code.splitlines(), 1):
             print(f"  {i:4d}: {line}")
         print()
@@ -239,8 +300,12 @@ def _display_stage1(harvest_rec: dict, task_md: str | None, buggy_code: str | No
 
 
 def _display_stage2(harvest_rec: dict, fix_diff: str | None):
-    """Show oracle information: failing tests and fix diff."""
+    """Reveal oracle information and record identity (post stage-1 persistence)."""
     print("── Stage 2 reveal ───────────────────────────────────────────────────")
+    print(f"  Bug ID:        {harvest_rec['bug_id']}")
+    print(f"  Probe:         {harvest_rec.get('probe', False)}")
+    print(f"  Run:           {harvest_rec.get('run_id', '?')}")
+    print(f"  Implementer:   {harvest_rec.get('implementer_model', '?')}")
     print(f"  Failing tests: {harvest_rec.get('failing_tests', [])}")
     if fix_diff:
         print()
@@ -251,6 +316,90 @@ def _display_stage2(harvest_rec: dict, fix_diff: str | None):
     print()
 
 
+def _display_stage1_recap(partial: dict):
+    """Re-display persisted stage-1 answers read-only (resume path)."""
+    print("── Stage 1 (recorded earlier — read-only) ──────────────────────────")
+    print(f"  suspected_spans:        {partial.get('suspected_spans')}")
+    print(f"  expected_behavior_note: {partial.get('expected_behavior_note')}")
+    print()
+
+
+# ── Stage-2 flow (shared by fresh and resumed sessions) ───────────────────────
+
+def _run_stage2(
+    harvest_rec: dict,
+    suspected_spans,
+    expected_behavior_note: str,
+    fix_diff: str | None,
+    verdict_file,
+):
+    """Prompt all stage-2 fields and persist the complete record."""
+    bug_id = harvest_rec["bug_id"]
+    _display_stage2(harvest_rec, fix_diff)
+
+    fix_spans = _extract_fix_spans(fix_diff) if fix_diff else []
+
+    matched_oracle = _prompt("matched_oracle", valid=MATCH_VALUES)
+    nl_visible = _prompt(
+        "nl_visible (y/n) — is the bug detectable from task + code alone?",
+        valid=NL_VISIBLE_VALUES,
+    )
+    contract_completeness = _prompt(
+        "contract_completeness (entailed/implied/absent)",
+        valid=CONTRACT_VALUES,
+    )
+    bug_type = _prompt(
+        f"bug_type ({'/'.join(sorted(BUG_TYPES))})",
+        valid=BUG_TYPES,
+    )
+    task_domain = _prompt("task_domain (short tag, e.g. parsing/caching/date-handling)")
+    structural = _prompt("structural (local/structural)", valid=STRUCTURAL_VALUES)
+    single_bug_likely = _prompt("single_bug_likely (yes/no/unclear)", valid=SINGLE_BUG_VALUES)
+    interest = _prompt("interest (trivial/moderate/subtle)", valid=INTEREST_VALUES)
+    note = _prompt("note (free text, optional)", allow_empty=True)
+
+    # Curated answer-key spans: only captured when the stage-1 suspicion
+    # matched the oracle at least partially (finding 12: matched_oracle ==
+    # "no" leaves the bug without a curated span set — it is then ineligible
+    # for smoke review).
+    acceptable_spans = None
+    if matched_oracle != "no" and isinstance(suspected_spans, list):
+        acceptable_spans = _prompt_acceptable_spans(suspected_spans, fix_spans)
+    elif matched_oracle != "no" and fix_spans:
+        # Screener found nothing at stage 1 ('none-found') but judged the
+        # match non-'no' after reveal: offer explicit fix-span confirmation.
+        raw = _prompt(
+            "screener_spans were 'none-found'; type 'fix' to adopt fix diff "
+            "spans as the curated answer key, or Enter to leave uncurated",
+            allow_empty=True,
+        )
+        if raw == "fix":
+            acceptable_spans = fix_spans
+
+    screen_record = {
+        "bug_id": bug_id,
+        **{k: harvest_rec.get(k) for k in CARRY_FIELDS},
+        "screener_spans": suspected_spans,
+        "expected_behavior_note": expected_behavior_note,
+        "matched_oracle": matched_oracle,
+        "nl_visible": nl_visible,
+        "contract_completeness": contract_completeness,
+        "bug_type": bug_type,
+        "task_domain": task_domain,
+        "structural": structural,
+        "single_bug_likely": single_bug_likely,
+        "interest": interest,
+        "note": note,
+        "fix_spans": fix_spans,
+        "acceptable_spans": acceptable_spans,
+        "decided_at": _now_utc(),
+    }
+
+    verdict_file.write(json.dumps(screen_record) + "\n")
+    verdict_file.flush()
+    print(f"  Recorded: {bug_id}")
+
+
 # ── Screening loop ─────────────────────────────────────────────────────────────
 
 def cmd_screen(args):
@@ -268,14 +417,14 @@ def cmd_screen(args):
         print("No harvest records found.", file=sys.stderr)
         sys.exit(0)
 
-    # Only screen primaries (probes are also screened per spec, but labeled)
-    # Actually spec says "Probes go through the same screening"
-    to_screen = harvest_records
+    complete, partial = _load_screen_state(out_path)
 
-    # Load existing verdicts (last-line-wins, resumable)
-    existing = _load_screen_verdicts(out_path)
-
-    pending = [r for r in to_screen if r["bug_id"] not in existing]
+    # Pending = no complete record. Probes are screened too (spec), but
+    # their identity stays hidden until stage 2.
+    pending = [
+        (idx, rec) for idx, rec in enumerate(harvest_records, 1)
+        if rec["bug_id"] not in complete
+    ]
     if not pending:
         print("All records already screened.")
         return
@@ -284,102 +433,64 @@ def cmd_screen(args):
     verdict_file = open(out_path, "a")
 
     try:
-        for harvest_rec in pending:
+        for seq, harvest_rec in pending:
             bug_id = harvest_rec["bug_id"]
+            blinded_id = f"screen-{seq:03d}"
 
-            # Get content from run dirs
             task_md = None
             buggy_code = None
             fix_diff = None
-
             if runs_dir:
                 buggy_code = _get_buggy_content(harvest_rec, runs_dir)
                 fix_diff = _get_fix_diff(harvest_rec, runs_dir)
-
             if tasks_dir:
                 task_id = harvest_rec.get("task_id", "")
-                task_dir = tasks_dir / task_id
-                task_md_path = task_dir / "task.md"
+                task_md_path = tasks_dir / task_id / "task.md"
                 if task_md_path.exists():
                     task_md = task_md_path.read_text()
 
+            if bug_id in partial:
+                # ── Resume INTO stage 2 (finding 11) ─────────────────────────
+                p = partial[bug_id]
+                print("=" * 72)
+                print(f"  Screen ID: {blinded_id}  (resuming: stage 1 already recorded)")
+                print()
+                _display_stage1_recap(p)
+                _run_stage2(
+                    harvest_rec,
+                    p.get("suspected_spans"),
+                    p.get("expected_behavior_note", ""),
+                    fix_diff,
+                    verdict_file,
+                )
+                continue
+
             # ── STAGE 1: BLIND ────────────────────────────────────────────────
-            _display_stage1(harvest_rec, task_md, buggy_code)
+            _display_stage1(blinded_id, task_md, buggy_code)
 
-            # Prompt for stage-1 fields
-            suspected_spans_raw = _prompt_spans("suspected_spans")
+            suspected_spans = _prompt_spans("suspected_spans")
             expected_behavior_note = _prompt(
                 "expected_behavior_note (one line: what should the code do that it doesn't)",
             )
 
-            # ── RECORD STAGE-1 BEFORE REVEALING ORACLE ────────────────────────
-            # Stage-2 info MUST NOT be displayed before stage-1 fields are recorded.
-            # We record stage-1 to a partial record here; stage-2 fields added after reveal.
+            # ── PERSIST STAGE-1 BEFORE REVEALING ANY ORACLE INFO ──────────────
             stage1_record = {
                 "bug_id": bug_id,
-                "suspected_spans": suspected_spans_raw if isinstance(suspected_spans_raw, str) else suspected_spans_raw,
+                "suspected_spans": suspected_spans,
                 "expected_behavior_note": expected_behavior_note,
+                "_stage": 1,
             }
-            # Write stage-1 partial record (append-only; stage-2 will overwrite with full record)
-            verdict_file.write(json.dumps({**stage1_record, "_stage": 1}) + "\n")
+            verdict_file.write(json.dumps(stage1_record) + "\n")
             verdict_file.flush()
 
             # ── STAGE 2: REVEAL ───────────────────────────────────────────────
-            _display_stage2(harvest_rec, fix_diff)
-
-            # Fix spans from diff
-            fix_spans = _extract_fix_spans(fix_diff) if fix_diff else []
-
-            # Prompt for stage-2 fields
-            matched_oracle = _prompt("matched_oracle", valid=MATCH_VALUES)
-            nl_visible = _prompt("nl_visible (y/n) — is the bug detectable from task + code alone?", valid=NL_VISIBLE_VALUES)
-            contract_completeness = _prompt(
-                "contract_completeness (entailed/implied/absent)",
-                valid=CONTRACT_VALUES,
-            )
-            bug_type = _prompt(
-                f"bug_type ({'/'.join(sorted(BUG_TYPES))})",
-                valid=BUG_TYPES,
+            _run_stage2(
+                harvest_rec,
+                suspected_spans,
+                expected_behavior_note,
+                fix_diff,
+                verdict_file,
             )
-            task_domain = _prompt("task_domain (short tag, e.g. parsing/caching/date-handling)")
-            structural = _prompt("structural (local/structural)", valid=STRUCTURAL_VALUES)
-            single_bug_likely = _prompt("single_bug_likely (yes/no/unclear)", valid=SINGLE_BUG_VALUES)
-            interest = _prompt("interest (trivial/moderate/subtle)", valid=INTEREST_VALUES)
-            note = _prompt("note (free text, optional)", allow_empty=True)
-
-            # Reconcile spans if stage-1 suspect matches oracle
-            acceptable_spans = None
-            if matched_oracle != "no" and isinstance(suspected_spans_raw, list):
-                raw2 = input(
-                    "  acceptable_spans (reconciled answer-key spans, or Enter to use suspected_spans): "
-                ).strip()
-                if raw2:
-                    acceptable_spans = _parse_spans(raw2)
-                if not acceptable_spans:
-                    acceptable_spans = suspected_spans_raw
-
-            # Build full screen record
-            screen_record = {
-                "bug_id": bug_id,
-                "screener_spans": suspected_spans_raw,
-                "expected_behavior_note": expected_behavior_note,
-                "matched_oracle": matched_oracle,
-                "nl_visible": nl_visible,
-                "contract_completeness": contract_completeness,
-                "bug_type": bug_type,
-                "task_domain": task_domain,
-                "structural": structural,
-                "single_bug_likely": single_bug_likely,
-                "interest": interest,
-                "note": note,
-                "fix_spans": fix_spans,
-                "acceptable_spans": acceptable_spans,
-                "decided_at": _now_utc(),
-            }
-
-            verdict_file.write(json.dumps(screen_record) + "\n")
-            verdict_file.flush()
-            print(f"  Recorded: {bug_id}")
 
     except KeyboardInterrupt:
         print("\nInterrupted — progress saved.", file=sys.stderr)
diff --git a/factory/smoke_review.py b/factory/smoke_review.py
index 8aef770..acdd570 100644
--- a/factory/smoke_review.py
+++ b/factory/smoke_review.py
@@ -1,5 +1,19 @@
 """Smoke review: run models over screened bugs and score against curated spans.
 
+Eligibility: complete screen records only, probes excluded, and the bug
+must carry a curated answer-key span set (acceptable_spans — captured at
+stage 2 when the screener's suspicion matched the oracle, or explicitly
+confirmed fix spans). Raw screener_spans are never used as an answer key.
+
+Code under review is rendered WITH line numbers ("NNN| " format) in both
+prompt variants; scoring reports exact-overlap and ±3-line overlap as
+separate columns (±3 is the pre-registered primary).
+
+Both parsers enforce a strict response grammar: any extra/unparseable
+line, missing RATIONALE, mixed none+locations, or invalid location marks
+the output malformed (no hit credit); valid parsed locations are still
+recorded for diagnostics.
+
 Usage
 -----
     python factory/smoke_review.py --screen factory/pilot/screen.jsonl \\
@@ -18,6 +32,7 @@ import datetime
 import json
 import os
 import re
+import subprocess
 import sys
 from pathlib import Path
 
@@ -35,6 +50,21 @@ def _load_prompt(name: str) -> str:
     return (_HERE / "prompts" / name).read_text()
 
 
+def _number_lines(code: str) -> str:
+    """Render code with 'NNN| ' line-number prefixes (1-based)."""
+    return "\n".join(
+        f"{i:3d}| {line}" for i, line in enumerate(code.splitlines(), 1)
+    )
+
+
+def _render_prompt(template: str, task_md: str, code: str) -> str:
+    return (
+        template
+        .replace("{task_md}", task_md)
+        .replace("{solution_code}", _number_lines(code))
+    )
+
+
 # ── Span parsing (same as curate.py / screen.py) ─────────────────────────────
 
 def _parse_span(token: str, default_file: str = "solution.py") -> dict | None:
@@ -66,81 +96,139 @@ def _parse_span(token: str, default_file: str = "solution.py") -> dict | None:
     return {"file": file_part, "start": start, "end": end}
 
 
-# ── Location parsing from model output ───────────────────────────────────────
+# ── Location parsing from model output (strict grammar, finding 13) ──────────
+
+_LOCATION_RE = re.compile(r"^(?:(?P<file>[\w./-]+):)?(?P<range>\d+(?:-\d+)?)$")
+
+
+def _parse_location_token(token: str) -> dict | None:
+    """Parse a single 'file:N', 'file:N-M', 'N', or 'N-M' token strictly."""
+    m = _LOCATION_RE.match(token.strip())
+    if not m:
+        return None
+    file_part = m.group("file") or "solution.py"
+    return _parse_span(f"{file_part}:{m.group('range')}")
+
 
 def _parse_point_only_output(text: str) -> tuple[list[dict], bool]:
-    """Parse point-only prompt output.
+    """Parse point-only output under a strict grammar.
 
-    Expected format: one location per line: solution.py:<line> or solution.py:<start>-<end>
-    or 'none'.
+    Valid outputs are EITHER the single token 'none' OR one location per
+    line ('solution.py:N' / 'solution.py:N-M'; bare 'N'/'N-M' tolerated).
+    Any extra/unparseable line, a 'none' mixed with locations, or an
+    invalid location (e.g. 0, reversed range) marks the output malformed.
+    Valid parsed locations are still returned for diagnostics.
 
     Returns (locations, malformed).
-    Malformed = True if output has no recognizable locations and isn't 'none'.
     """
-    text = text.strip()
-    if text.lower() == "none":
-        return [], False
-
-    locations = []
-    found_any = False
-    for line in text.splitlines():
-        line = line.strip()
-        if not line:
-            continue
-        # Match: solution.py:N or solution.py:N-M or bare N or N-M
-        m = re.match(r"(?:solution\.py:)?(\d+(?:-\d+)?)\s*$", line)
-        if m:
-            found_any = True
-            span = _parse_span(m.group(1))
+    lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
+    if not lines:
+        return [], True
+
+    none_lines = [l for l in lines if l.lower() == "none"]
+    if none_lines:
+        if len(lines) == 1:
+            return [], False
+        # mixed none + other content -> malformed; still parse what we can
+        locations = []
+        for line in lines:
+            if line.lower() == "none":
+                continue
+            span = _parse_location_token(line)
             if span:
                 locations.append(span)
+        return locations, True
 
-    malformed = not found_any and bool(text)
+    locations: list[dict] = []
+    malformed = False
+    for line in lines:
+        span = _parse_location_token(line)
+        if span is None:
+            malformed = True
+        else:
+            locations.append(span)
     return locations, malformed
 
 
 def _parse_explanatory_output(text: str) -> tuple[list[dict], bool]:
-    """Parse explanatory prompt output.
+    """Parse explanatory output under a strict grammar.
+
+    Valid outputs are EITHER the single token 'none' OR a sequence of
+    blocks, each exactly:
 
-    Expected format:
-        LOCATION: solution.py:<line>
-        RATIONALE: <one sentence>
+        LOCATION: solution.py:<N or N-M>
+        RATIONALE: <non-empty single sentence>
+
+    Violations (extra lines, LOCATION without RATIONALE, RATIONALE without
+    LOCATION, invalid location, none mixed with blocks) mark the output
+    malformed. Valid parsed locations are still returned for diagnostics.
 
     Returns (locations, malformed).
     """
-    text = text.strip()
-    if text.lower() == "none":
-        return [], False
-
-    locations = []
-    found_any = False
-    for line in text.splitlines():
-        line = line.strip()
-        if line.upper().startswith("LOCATION:"):
-            rest = line[len("LOCATION:"):].strip()
-            found_any = True
-            # Extract the span part
-            m = re.match(r"(?:solution\.py:)?(\d+(?:-\d+)?)\s*$", rest)
-            if m:
-                span = _parse_span(m.group(1))
+    lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
+    if not lines:
+        return [], True
+
+    none_lines = [l for l in lines if l.lower() == "none"]
+    if none_lines:
+        if len(lines) == 1:
+            return [], False
+        malformed = True
+        locations = []
+        for line in lines:
+            if line.upper().startswith("LOCATION:"):
+                span = _parse_location_token(line[len("LOCATION:"):].strip())
                 if span:
                     locations.append(span)
+        return locations, malformed
+
+    locations: list[dict] = []
+    malformed = False
+    expecting = "location"  # alternates location -> rationale
+    for line in lines:
+        upper = line.upper()
+        if upper.startswith("LOCATION:"):
+            if expecting != "location":
+                malformed = True  # previous LOCATION missing its RATIONALE
+            span = _parse_location_token(line[len("LOCATION:"):].strip())
+            if span is None:
+                malformed = True
+            else:
+                locations.append(span)
+            expecting = "rationale"
+        elif upper.startswith("RATIONALE:"):
+            if expecting != "rationale":
+                malformed = True  # RATIONALE without preceding LOCATION
+            rationale_text = line[len("RATIONALE:"):].strip()
+            if not rationale_text:
+                malformed = True
+            expecting = "location"
+        else:
+            malformed = True  # extra/unparseable line
+    if expecting == "rationale":
+        malformed = True  # trailing LOCATION without RATIONALE
 
-    malformed = not found_any and bool(text)
     return locations, malformed
 
 
 # ── Scoring ───────────────────────────────────────────────────────────────────
 
+def _norm_file(path: str) -> str:
+    """Normalize a file path for comparison (finding 14)."""
+    normed = os.path.normpath(path or "")
+    if normed.startswith("./"):
+        normed = normed[2:]
+    return normed
+
+
 def _spans_overlap(span_a: dict, span_b: dict, tolerance: int = 3) -> bool:
-    """Return True if span_a overlaps span_b within ±tolerance lines."""
+    """True iff spans reference the same (normalized) file and the line
+    ranges overlap within ±tolerance lines."""
+    if _norm_file(span_a.get("file", "")) != _norm_file(span_b.get("file", "")):
+        return False
     a_start, a_end = span_a["start"], span_a["end"]
     b_start, b_end = span_b["start"], span_b["end"]
-    # Expand b by tolerance
-    b_start_exp = b_start - tolerance
-    b_end_exp = b_end + tolerance
-    # Overlap check
-    return a_start <= b_end_exp and a_end >= b_start_exp
+    return a_start <= b_end + tolerance and a_end >= b_start - tolerance
 
 
 def _score_locations(
@@ -148,10 +236,8 @@ def _score_locations(
     answer_spans: list[dict],
     tolerance: int = 3,
 ) -> bool:
-    """Return True (hit) iff at least one claimed location overlaps any answer span.
-
-    Per spec: "overlap or within ±3 lines".
-    """
+    """Return True (hit) iff at least one claimed location overlaps any
+    answer span within ±tolerance lines."""
     for loc in claimed_locations:
         for ans in answer_spans:
             if _spans_overlap(loc, ans, tolerance):
@@ -159,111 +245,42 @@ def _score_locations(
     return False
 
 
-# ── Content retrieval ─────────────────────────────────────────────────────────
+# ── Content retrieval (exact run_id + buggy_sha, finding 5) ──────────────────
 
 def _get_buggy_code(screen_rec: dict, runs_dir: Path | None) -> str | None:
-    """Retrieve buggy solution.py from run dir."""
+    """Retrieve buggy solution.py via the exact run_id + buggy_sha carried
+    in the screen record."""
     if runs_dir is None:
         return None
-    run_id = screen_rec.get("run_id") or screen_rec.get("bug_id", "").split("__probe")[0]
-    # Try to find the run_id from a harvest file? For now look it up by bug_id
-    # The bug_id is constructed as task_id__model_short or task_id__model_short__probe
-    # We need to find the run_dir
-    bug_id = screen_rec.get("bug_id", "")
-    # Try direct lookup
-    if not runs_dir.exists():
-        return None
-    # scan run dirs for matching bug_id prefix
-    for run_dir in sorted(runs_dir.iterdir()):
-        if not run_dir.is_dir():
-            continue
-        # The run_id in meta.jsonl should match
-        meta_path = run_dir / "meta.jsonl"
-        if not meta_path.exists():
-            continue
-        # Check if this run produced this bug
-        # Use the harvest logic: task_id and impl_model from run dir name
-        if _run_matches_bug(run_dir.name, bug_id):
-            buggy_sha = _get_buggy_sha_for_bug(run_dir, bug_id)
-            if buggy_sha:
-                import subprocess
-                result = subprocess.run(
-                    ["git", "show", f"{buggy_sha}:solution.py"],
-                    cwd=str(run_dir),
-                    capture_output=True,
-                )
-                if result.returncode == 0:
-                    return result.stdout.decode(errors="replace")
-    return None
-
-
-def _run_matches_bug(run_name: str, bug_id: str) -> bool:
-    """Check if run_name could have produced bug_id."""
-    # bug_id is "task__model" or "task__model__probe"
-    bug_base = bug_id.replace("__probe", "")
-    parts = run_name.split("__")
-    if len(parts) >= 2:
-        candidate = parts[0] + "__" + parts[1]
-        return candidate == bug_base
-    return False
-
-
-def _get_buggy_sha_for_bug(run_dir: Path, bug_id: str) -> str | None:
-    """Get buggy_sha by reading meta.jsonl and finding last failing iteration."""
-    meta_path = run_dir / "meta.jsonl"
-    if not meta_path.exists():
+    run_id = screen_rec.get("run_id")
+    buggy_sha = screen_rec.get("buggy_sha")
+    if not run_id or not buggy_sha:
         return None
-    lines = meta_path.read_text().splitlines()
-    iters = []
-    outcome = "unknown"
-    for line in lines:
-        line = line.strip()
-        if not line:
-            continue
-        rec = json.loads(line)
-        if "outcome" in rec and len(rec) == 1:
-            outcome = rec["outcome"]
-        else:
-            iters.append(rec)
-    if outcome != "success":
+    run_dir = runs_dir / run_id
+    if not run_dir.exists():
         return None
-    sol_iters = [r for r in iters if "sha" in r]
-    first_passing = None
-    for r in sol_iters:
-        if r.get("failed_count", 1) == 0 and not r.get("timed_out"):
-            first_passing = r
-            break
-    if first_passing is None:
-        return None
-    first_pass_idx = sol_iters.index(first_passing)
-    pre_pass = sol_iters[:first_pass_idx]
-    failing = [r for r in pre_pass if r.get("failed_count", 0) > 0]
-    if not failing:
-        return None
-    if "probe" in bug_id:
-        # probe: earliest with different failing set than primary
-        primary_failing = frozenset(failing[-1].get("failed", []))
-        for r in failing[:-1]:
-            if frozenset(r.get("failed", [])) != primary_failing:
-                return r["sha"]
+    result = subprocess.run(
+        ["git", "show", f"{buggy_sha}:solution.py"],
+        cwd=str(run_dir),
+        capture_output=True,
+    )
+    if result.returncode != 0:
         return None
-    else:
-        return failing[-1]["sha"]
+    return result.stdout.decode(errors="replace")
 
 
-def _get_answer_spans(screen_rec: dict) -> list[dict]:
-    """Get curated answer-key spans from screen record."""
-    # Prefer acceptable_spans if available and matched_oracle != no
-    acceptable = screen_rec.get("acceptable_spans")
-    if acceptable and isinstance(acceptable, list):
-        return acceptable
-    screener = screen_rec.get("screener_spans")
-    if screener and isinstance(screener, list):
-        return screener
-    fix_spans = screen_rec.get("fix_spans")
-    if fix_spans and isinstance(fix_spans, list):
-        return fix_spans
-    return []
+def _get_answer_spans(screen_rec: dict) -> list[dict] | None:
+    """Answer key = curated acceptable_spans ONLY (finding 12).
+
+    acceptable_spans is captured at stage 2 either as the screener's
+    reconciled spans or as explicitly confirmed fix spans. Raw
+    screener_spans are never used (a matched_oracle == 'no' record has no
+    curated key and is ineligible).
+    """
+    spans = screen_rec.get("acceptable_spans")
+    if isinstance(spans, list) and spans:
+        return spans
+    return None
 
 
 def _get_task_md(screen_rec: dict, tasks_dir: Path | None) -> str | None:
@@ -312,14 +329,21 @@ def main(argv=None, transport=None):
         sys.exit(2)
 
     screen_records = _read_jsonl_simple(screen_path)
-    # Filter: only primaries with matched_oracle != no OR nl_visible = y
-    # Also skip partial records (stage:1 only)
-    eligible = [
-        r for r in screen_records
-        if not r.get("_stage")  # skip partial stage-1 records
-        and not r.get("probe", False)
-        and (r.get("matched_oracle") != "no" or r.get("nl_visible") == "y")
-    ]
+
+    # Eligibility (findings 5, 12): complete records only; probes excluded;
+    # must have a curated answer-key span set; matched_oracle != 'no' or
+    # nl_visible per spec (matched 'no' already lacks curated spans).
+    eligible = []
+    for r in screen_records:
+        if r.get("_stage"):
+            continue  # partial stage-1 record
+        if r.get("probe", False):
+            continue  # probes are pilot measurement only, never smoke targets
+        if r.get("matched_oracle") == "no" and r.get("nl_visible") != "y":
+            continue
+        if _get_answer_spans(r) is None:
+            continue  # no curated span set -> ineligible
+        eligible.append(r)
 
     if not eligible:
         print("No eligible bugs to review.", file=sys.stderr)
@@ -335,7 +359,9 @@ def main(argv=None, transport=None):
 
     try:
         stats = {
-            "total": 0, "hits_point": 0, "hits_expl": 0,
+            "n_point": 0, "n_expl": 0,
+            "hits_point": 0, "hits_expl": 0,
+            "hits_exact_point": 0, "hits_exact_expl": 0,
             "malformed_point": 0, "malformed_expl": 0,
         }
 
@@ -355,18 +381,8 @@ def main(argv=None, transport=None):
                 for variant in ("point_only", "explanatory"):
                     print(f"  {bug_id} / {model} / {variant}...", file=sys.stderr)
 
-                    if variant == "point_only":
-                        prompt_text = (
-                            point_template
-                            .replace("{task_md}", task_md)
-                            .replace("{solution_code}", buggy_code)
-                        )
-                    else:
-                        prompt_text = (
-                            expl_template
-                            .replace("{task_md}", task_md)
-                            .replace("{solution_code}", buggy_code)
-                        )
+                    template = point_template if variant == "point_only" else expl_template
+                    prompt_text = _render_prompt(template, task_md, buggy_code)
 
                     try:
                         raw_output = _call(
@@ -384,22 +400,25 @@ def main(argv=None, transport=None):
                         )
                         sys.exit(1)
 
-                    # Parse output
                     if variant == "point_only":
                         locations, malformed = _parse_point_only_output(raw_output)
                     else:
                         locations, malformed = _parse_explanatory_output(raw_output)
 
-                    # Score
+                    # Malformed output gets NO hit credit (finding 13);
+                    # parsed valid locations remain recorded for diagnostics.
                     hit = False
+                    hit_exact = False
                     if not malformed and locations and answer_spans:
                         hit = _score_locations(locations, answer_spans, args.tolerance)
+                        hit_exact = _score_locations(locations, answer_spans, 0)
 
                     record = {
                         "bug_id": bug_id,
                         "model": model,
                         "variant": variant,
-                        "hit": hit,
+                        "hit": hit,                # ±tolerance (pre-registered primary)
+                        "hit_exact": hit_exact,    # exact overlap
                         "claimed_locations": locations,
                         "malformed": malformed,
                         "raw_output": raw_output,
@@ -409,38 +428,27 @@ def main(argv=None, transport=None):
                     out_file.write(json.dumps(record) + "\n")
                     out_file.flush()
 
-                    stats["total"] += 1
-                    if hit and variant == "point_only":
-                        stats["hits_point"] += 1
-                    if hit and variant == "explanatory":
-                        stats["hits_expl"] += 1
-                    if malformed and variant == "point_only":
-                        stats["malformed_point"] += 1
-                    if malformed and variant == "explanatory":
-                        stats["malformed_expl"] += 1
-
-        # Summary
+                    key = "point" if variant == "point_only" else "expl"
+                    stats[f"n_{key}"] += 1
+                    if hit:
+                        stats[f"hits_{key}"] += 1
+                    if hit_exact:
+                        stats[f"hits_exact_{key}"] += 1
+                    if malformed:
+                        stats[f"malformed_{key}"] += 1
+
+        # Summary: exact-overlap and ±tolerance reported as separate columns
         print(f"\nSmoke review complete: {len(eligible)} bugs × {len(models)} models × 2 variants",
               file=sys.stderr)
-        print(f"  Total records: {stats['total']}", file=sys.stderr)
-        if stats["total"] > 0:
-            n_point = stats["total"] // 2
-            n_expl = stats["total"] // 2
-            if n_point > 0:
-                print(
-                    f"  Point-only recall: {stats['hits_point']}/{n_point} = "
-                    f"{stats['hits_point']/n_point:.0%}",
-                    file=sys.stderr,
-                )
-            if n_expl > 0:
-                print(
-                    f"  Explanatory recall: {stats['hits_expl']}/{n_expl} = "
-                    f"{stats['hits_expl']/n_expl:.0%}",
-                    file=sys.stderr,
-                )
-            if stats["malformed_point"] + stats["malformed_expl"] > 0:
+        for key, label in (("point", "Point-only"), ("expl", "Explanatory")):
+            n = stats[f"n_{key}"]
+            if n > 0:
                 print(
-                    f"  Malformed: point={stats['malformed_point']}, expl={stats['malformed_expl']}",
+                    f"  {label}: recall(±{args.tolerance})="
+                    f"{stats[f'hits_{key}']}/{n} = {stats[f'hits_{key}']/n:.0%}  "
+                    f"recall(exact)={stats[f'hits_exact_{key}']}/{n} = "
+                    f"{stats[f'hits_exact_{key}']/n:.0%}  "
+                    f"malformed={stats[f'malformed_{key}']}",
                     file=sys.stderr,
                 )
 
```

---

# Document 3: factory/_api.py (current)

```python
"""OpenRouter API client with injectable transport for testing.

All factory scripts route model calls through _call() here.
The transport is injectable: pass a callable(request_dict) -> response_dict
to override the real HTTP transport. Tests use fake transports; production
reads OPENROUTER_API_KEY and does retries with exponential backoff.

Per-call transcript: model, temperature, prompt_tokens, completion_tokens,
total_tokens, timestamp, call_site — appended to a transcript file if
provided.
"""

import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
MAX_RETRIES = 3
BACKOFF_BASE = 2.0  # seconds; attempt n waits BACKOFF_BASE ** n


class APIError(Exception):
    """Raised when the API fails after all retries."""

    def __init__(self, message: str, model: str, call_site: str):
        super().__init__(message)
        self.model = model
        self.call_site = call_site


def _real_transport(request_dict: dict) -> dict:
    """Send request_dict to OpenRouter; return parsed response dict."""
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        print("error: OPENROUTER_API_KEY not set", file=sys.stderr)
        sys.exit(2)

    body = json.dumps(request_dict).encode()
    req = urllib.request.Request(
        OPENROUTER_API_URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "HTTP-Referer": "https://github.com/scottvmcguire/review-diversity",
            "X-Title": "review-diversity-factory",
        },
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def _call(
    *,
    model: str,
    messages: list[dict],
    temperature: float,
    call_site: str,
    transport: Callable[[dict], dict] | None = None,
    transcript_path: Path | None = None,
) -> str:
    """Call a model; return the assistant message text.

    Parameters
    ----------
    model : str
        Fully versioned OpenRouter model ID.
    messages : list[dict]
        List of {role, content} dicts.
    temperature : float
        Sampling temperature.
    call_site : str
        Human-readable label for this call (logged to transcript).
    transport : callable | None
        Injectable transport. If None, uses _real_transport (which requires
        OPENROUTER_API_KEY). Tests pass a fake.
    transcript_path : Path | None
        If provided, append one JSON line per call recording metadata.
    """
    if transport is None:
        transport = _real_transport

    request_dict = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
    }

    last_exc = None
    for attempt in range(MAX_RETRIES):
        try:
            ts = datetime.datetime.now(datetime.timezone.utc).strftime(
                "%Y-%m-%dT%H:%M:%SZ"
            )
            response = transport(request_dict)
            content = response["choices"][0]["message"]["content"]
            usage = response.get("usage", {})
            record = {
                "model": model,
                "temperature": temperature,
                "call_site": call_site,
                "prompt_tokens": usage.get("prompt_tokens"),
                "completion_tokens": usage.get("completion_tokens"),
                "total_tokens": usage.get("total_tokens"),
                "timestamp": ts,
                "attempt": attempt,
            }
            if transcript_path is not None:
                transcript_path.parent.mkdir(parents=True, exist_ok=True)
                with open(transcript_path, "a") as f:
                    f.write(json.dumps(record) + "\n")
            return content
        except (urllib.error.URLError, urllib.error.HTTPError, KeyError, json.JSONDecodeError) as exc:
            last_exc = exc
            if attempt < MAX_RETRIES - 1:
                wait = BACKOFF_BASE ** (attempt + 1)
                time.sleep(wait)

    raise APIError(
        f"API failure after {MAX_RETRIES} retries at {call_site}: {last_exc}",
        model=model,
        call_site=call_site,
    )
```

---

# Document 3: factory/_sandbox.py (current)

```python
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
    constraint forbids defusedxml; instead reject any DOCTYPE/ENTITY
    declaration outright (pytest never emits them), which neutralizes XXE
    and entity-expansion attacks before ET sees the bytes.
    """
    passed: list[str] = []
    failed: list[str] = []
    errored: list[str] = []
    skipped: list[str] = []
    collection_errors: list[str] = []

    raw = junit_path.read_bytes()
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
```

---

# Document 3: factory/generate.py (current)

```python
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

def _run_gate(
    bundle: dict[str, str],
    task_dir: Path,
    timeout: int = 60,
    allow_unisolated: bool = False,
) -> tuple[bool, str]:
    """Apply three-gate coherence check. Returns (passed, reason_if_failed).

    Gate 1 requires at least one real FAILED test node and zero
    collection/import errors against an importable interface-preserving
    stub — a collection error does NOT count as non-vacuous.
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
    if result1.timed_out:
        return False, "gate1_timeout: suite timed out against stub"
    if result1.collection_errors:
        return False, (
            "gate1_collection_error: suite has collection/import errors "
            f"against the stub ({result1.collection_errors}); a collection "
            "error does not count as non-vacuous"
        )
    if not result1.failed:
        return False, (
            "gate1_vacuous: no failing test nodes against stub "
            "(vacuous suite)"
        )

    # Gate 2: suite passes against reference.py
    result2 = _run_suite(
        task_dir=task_dir,
        suite_file=suite_file,
        timeout=timeout,
        allow_unisolated=allow_unisolated,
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
        allow_unisolated=allow_unisolated,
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
```

---

# Document 3: factory/implement.py (current)

```python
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


def _init_run_repo(run_dir: Path, task_dir: Path) -> str:
    """Init git repo in run_dir, commit initial state (task.md + tests/).
    Returns initial commit SHA.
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

    # Create empty solution.py
    (run_dir / "solution.py").write_text("")

    _git(["add", "-A"], cwd=run_dir)
    _git(["commit", "-m", "Initial commit: task.md + tests"], cwd=run_dir)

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

def _load_prompt() -> str:
    return (_HERE / "prompts" / "implementer.txt").read_text()


def _build_prompt(task_md: str, test_file: str, current_solution: str, pytest_output: str) -> str:
    template = _load_prompt()
    return (
        template
        .replace("{task_md}", task_md)
        .replace("{test_file}", test_file)
        .replace("{current_solution}", current_solution)
        .replace("{pytest_output}", pytest_output)
    )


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

    # Create run ID
    model_short = args.model.split("/")[-1][:20]
    task_id = task_dir.name
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S")
    run_id = f"{task_id}__{model_short}__{ts}"

    out_dir = Path(args.out)
    run_dir = out_dir / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    transcript_path = run_dir / "transcript.jsonl"

    # Init git repo
    initial_sha = _init_run_repo(run_dir, task_dir)

    meta_lines: list[dict] = []
    current_solution = ""
    pytest_output = "(no previous run)"
    outcome = "exhausted"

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

        pytest_output = suite_result.stdout + suite_result.stderr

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
```

---

# Document 3: factory/harvest.py (current)

```python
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

    if result.timed_out:
        return False, f"suite timed out re-verifying {sha[:7]}"
    if result.tampered:
        return False, f"test tamper detected re-verifying {sha[:7]}"

    passed = result.returncode == 0
    if expect_pass and not passed:
        return False, (
            f"re-verification FAILED: fix state {sha[:7]} does not pass "
            f"(returncode={result.returncode}, failed={result.failed})"
        )
    if not expect_pass and passed:
        return False, (
            f"re-verification FAILED: buggy state {sha[:7]} passes the suite "
            "(meta.jsonl disagrees with reality)"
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

        # Probe state must also genuinely FAIL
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
```

---

# Document 3: factory/screen.py (current)

```python
"""Two-stage blinded human screening of harvested bugs.

Stage 1 is blind: the screener sees a sequential blinded ID (screen-001,
screen-002, ...) plus ONLY the task text and the buggy solution code —
no bug_id, no probe flag, no model/run identity, no failing tests, no fix
diff. Stage-1 answers are persisted BEFORE any oracle information is
displayed. Stage 2 then reveals the oracle (failing tests, fix diff) and
the record identity.

Resumability: a persisted stage-1 partial resumes INTO stage 2 (stage-1
answers re-displayed read-only, then the reveal); only complete records
count as screened. Append-only; last line wins.

Usage
-----
    python factory/screen.py --harvest factory/pilot/harvest.jsonl \\
                             --out factory/pilot/screen.jsonl

Exit codes
----------
    0  success (including partial — sessions are resumable)
    1  non-fatal warning
    2  data integrity / validation failure
"""

import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

_HERE = Path(__file__).parent
_ROOT = _HERE.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

# Bug-type taxonomy (shared with mined arm)
BUG_TYPES = {
    "logic", "boundary", "none-handling", "api-misuse",
    "state", "resource", "other",
}

STRUCTURAL_VALUES = {"local", "structural"}
SINGLE_BUG_VALUES = {"yes", "no", "unclear"}
INTEREST_VALUES = {"trivial", "moderate", "subtle"}
MATCH_VALUES = {"yes", "partial", "no"}
NL_VISIBLE_VALUES = {"y", "n"}
CONTRACT_VALUES = {"entailed", "implied", "absent"}

# Fields carried verbatim from the harvest record into every complete
# screen record (finding 5): downstream consumers (smoke_review) locate
# code via exact run_id + buggy_sha and need the probe flag for exclusion.
CARRY_FIELDS = ("probe", "task_id", "run_id", "buggy_sha", "fix_sha")


# ── Span parsing (reused from corpus/curate.py) ────────────────────────────────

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


def _parse_spans(text: str, default_file: str = "solution.py") -> list[dict] | None:
    tokens = [t.strip() for t in text.split(",") if t.strip()]
    if not tokens:
        return None
    spans = []
    for tok in tokens:
        span = _parse_span(tok, default_file)
        if span is None:
            return None
        spans.append(span)
    return spans


# ── Diff span extraction ──────────────────────────────────────────────────────

def _extract_fix_spans(diff_text: str) -> list[dict]:
    """Extract old-file (buggy-state) line ranges from diff hunk headers."""
    spans = []
    for m in re.finditer(r"^@@ -(\d+)(?:,(\d+))? \+", diff_text, re.MULTILINE):
        start = int(m.group(1))
        count = int(m.group(2)) if m.group(2) is not None else 1
        end = start + count - 1 if count > 0 else start
        spans.append({"file": "solution.py", "start": start, "end": end})
    return spans


# ── JSONL helpers ──────────────────────────────────────────────────────────────

def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    lines = path.read_text().splitlines()
    records = []
    for i, line in enumerate(lines, 1):
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as exc:
            print(f"error: malformed JSON in {path} at line {i}: {exc}", file=sys.stderr)
            sys.exit(2)
    return records


def _load_screen_state(out_path: Path) -> tuple[dict[str, dict], dict[str, dict]]:
    """Load screen.jsonl. Returns (complete_by_id, partial_by_id).

    Last line wins per bug_id; a complete record supersedes any partial.
    Only complete records count as screened (finding 11).
    """
    records = _read_jsonl(out_path)
    complete: dict[str, dict] = {}
    partial: dict[str, dict] = {}
    for rec in records:
        bid = rec.get("bug_id")
        if not bid:
            continue
        if rec.get("_stage") == 1:
            if bid not in complete:
                partial[bid] = rec
        else:
            complete[bid] = rec
            partial.pop(bid, None)
    return complete, partial


def _now_utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ── Prompt helpers ─────────────────────────────────────────────────────────────

def _prompt(label: str, valid: set[str] | None = None, allow_empty: bool = False) -> str:
    """Prompt for input. Re-prompt until valid."""
    while True:
        try:
            raw = input(f"  {label}: ").strip()
        except EOFError:
            raw = ""
        if not raw and not allow_empty:
            if valid:
                print(f"  Required. Choose one of: {', '.join(sorted(valid))}")
            else:
                print("  Required.")
            continue
        if raw and valid and raw not in valid:
            print(f"  Invalid. Choose one of: {', '.join(sorted(valid))}")
            continue
        return raw


def _prompt_spans(label: str) -> list[dict] | str:
    """Prompt for spans or 'none-found'. Returns list of dicts or 'none-found'."""
    while True:
        try:
            raw = input(f"  {label} (e.g. 14 or 14-20 or solution.py:14-20; or 'none-found'): ").strip()
        except EOFError:
            raw = ""
        if raw == "none-found":
            return "none-found"
        if not raw:
            print("  Required. Enter line ranges or 'none-found'.")
            continue
        spans = _parse_spans(raw)
        if spans is not None:
            return spans
        print("  Invalid span syntax. Try: 14  or  14-20  or  solution.py:14-20")


def _prompt_acceptable_spans(
    suspected_spans: list[dict], fix_spans: list[dict]
) -> list[dict]:
    """Prompt for the reconciled answer-key spans (finding 12: invalid input
    re-prompts, never a silent fallback).

    - Enter        -> explicitly adopt suspected_spans
    - 'fix'        -> explicitly adopt fix_spans (screener-confirmed)
    - span syntax  -> custom reconciliation
    """
    while True:
        try:
            raw = input(
                "  acceptable_spans (Enter = use suspected_spans; 'fix' = use "
                "fix diff spans; or span syntax): "
            ).strip()
        except EOFError:
            raw = ""
        if not raw:
            return suspected_spans
        if raw == "fix":
            if fix_spans:
                return fix_spans
            print("  No fix spans available; enter spans or press Enter.")
            continue
        spans = _parse_spans(raw)
        if spans is not None:
            return spans
        print("  Invalid span syntax. Try: 14  or  14-20  or  solution.py:14-20")


# ── Bug content retrieval ─────────────────────────────────────────────────────

def _get_buggy_content(harvest_rec: dict, runs_dir: Path | None) -> str | None:
    """Retrieve buggy solution.py from the exact run directory + buggy SHA."""
    if runs_dir is None:
        return None
    run_id = harvest_rec.get("run_id")
    buggy_sha = harvest_rec.get("buggy_sha")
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


def _get_fix_diff(harvest_rec: dict, runs_dir: Path | None) -> str | None:
    """Retrieve fix diff from the exact run directory."""
    if runs_dir is None:
        return None
    run_id = harvest_rec.get("run_id")
    buggy_sha = harvest_rec.get("buggy_sha")
    fix_sha = harvest_rec.get("fix_sha")
    if not run_id or not buggy_sha or not fix_sha:
        return None
    run_dir = runs_dir / run_id
    if not run_dir.exists():
        return None
    result = subprocess.run(
        ["git", "diff", f"{buggy_sha}..{fix_sha}", "--", "solution.py"],
        cwd=str(run_dir),
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return None
    return result.stdout


# ── Display helpers ───────────────────────────────────────────────────────────

def _display_stage1(blinded_id: str, task_md: str | None, buggy_code: str | None):
    """Show ONLY the blinded ID, task text and buggy code.

    Deliberately absent (finding 4): bug_id, probe flag, model/run
    identity, failing tests, fix diff — nothing that could leak oracle
    information or record identity into the blind judgment.
    """
    print("=" * 72)
    print(f"  Screen ID: {blinded_id}")
    print()
    if task_md:
        print("── task.md ──────────────────────────────────────────────────────────")
        print(task_md)
        print()
    if buggy_code:
        print("── buggy solution.py ────────────────────────────────────────────────")
        for i, line in enumerate(buggy_code.splitlines(), 1):
            print(f"  {i:4d}: {line}")
        print()
    else:
        print("  [buggy solution.py not available — check runs directory]")
        print()


def _display_stage2(harvest_rec: dict, fix_diff: str | None):
    """Reveal oracle information and record identity (post stage-1 persistence)."""
    print("── Stage 2 reveal ───────────────────────────────────────────────────")
    print(f"  Bug ID:        {harvest_rec['bug_id']}")
    print(f"  Probe:         {harvest_rec.get('probe', False)}")
    print(f"  Run:           {harvest_rec.get('run_id', '?')}")
    print(f"  Implementer:   {harvest_rec.get('implementer_model', '?')}")
    print(f"  Failing tests: {harvest_rec.get('failing_tests', [])}")
    if fix_diff:
        print()
        print("── Fix diff ─────────────────────────────────────────────────────────")
        print(fix_diff)
    else:
        print("  [fix diff not available]")
    print()


def _display_stage1_recap(partial: dict):
    """Re-display persisted stage-1 answers read-only (resume path)."""
    print("── Stage 1 (recorded earlier — read-only) ──────────────────────────")
    print(f"  suspected_spans:        {partial.get('suspected_spans')}")
    print(f"  expected_behavior_note: {partial.get('expected_behavior_note')}")
    print()


# ── Stage-2 flow (shared by fresh and resumed sessions) ───────────────────────

def _run_stage2(
    harvest_rec: dict,
    suspected_spans,
    expected_behavior_note: str,
    fix_diff: str | None,
    verdict_file,
):
    """Prompt all stage-2 fields and persist the complete record."""
    bug_id = harvest_rec["bug_id"]
    _display_stage2(harvest_rec, fix_diff)

    fix_spans = _extract_fix_spans(fix_diff) if fix_diff else []

    matched_oracle = _prompt("matched_oracle", valid=MATCH_VALUES)
    nl_visible = _prompt(
        "nl_visible (y/n) — is the bug detectable from task + code alone?",
        valid=NL_VISIBLE_VALUES,
    )
    contract_completeness = _prompt(
        "contract_completeness (entailed/implied/absent)",
        valid=CONTRACT_VALUES,
    )
    bug_type = _prompt(
        f"bug_type ({'/'.join(sorted(BUG_TYPES))})",
        valid=BUG_TYPES,
    )
    task_domain = _prompt("task_domain (short tag, e.g. parsing/caching/date-handling)")
    structural = _prompt("structural (local/structural)", valid=STRUCTURAL_VALUES)
    single_bug_likely = _prompt("single_bug_likely (yes/no/unclear)", valid=SINGLE_BUG_VALUES)
    interest = _prompt("interest (trivial/moderate/subtle)", valid=INTEREST_VALUES)
    note = _prompt("note (free text, optional)", allow_empty=True)

    # Curated answer-key spans: only captured when the stage-1 suspicion
    # matched the oracle at least partially (finding 12: matched_oracle ==
    # "no" leaves the bug without a curated span set — it is then ineligible
    # for smoke review).
    acceptable_spans = None
    if matched_oracle != "no" and isinstance(suspected_spans, list):
        acceptable_spans = _prompt_acceptable_spans(suspected_spans, fix_spans)
    elif matched_oracle != "no" and fix_spans:
        # Screener found nothing at stage 1 ('none-found') but judged the
        # match non-'no' after reveal: offer explicit fix-span confirmation.
        raw = _prompt(
            "screener_spans were 'none-found'; type 'fix' to adopt fix diff "
            "spans as the curated answer key, or Enter to leave uncurated",
            allow_empty=True,
        )
        if raw == "fix":
            acceptable_spans = fix_spans

    screen_record = {
        "bug_id": bug_id,
        **{k: harvest_rec.get(k) for k in CARRY_FIELDS},
        "screener_spans": suspected_spans,
        "expected_behavior_note": expected_behavior_note,
        "matched_oracle": matched_oracle,
        "nl_visible": nl_visible,
        "contract_completeness": contract_completeness,
        "bug_type": bug_type,
        "task_domain": task_domain,
        "structural": structural,
        "single_bug_likely": single_bug_likely,
        "interest": interest,
        "note": note,
        "fix_spans": fix_spans,
        "acceptable_spans": acceptable_spans,
        "decided_at": _now_utc(),
    }

    verdict_file.write(json.dumps(screen_record) + "\n")
    verdict_file.flush()
    print(f"  Recorded: {bug_id}")


# ── Screening loop ─────────────────────────────────────────────────────────────

def cmd_screen(args):
    harvest_path = Path(args.harvest)
    out_path = Path(args.out)
    runs_dir = Path(args.runs) if args.runs else None
    tasks_dir = Path(args.tasks) if args.tasks else None

    if not harvest_path.exists():
        print(f"error: harvest file not found: {harvest_path}", file=sys.stderr)
        sys.exit(2)

    harvest_records = _read_jsonl(harvest_path)
    if not harvest_records:
        print("No harvest records found.", file=sys.stderr)
        sys.exit(0)

    complete, partial = _load_screen_state(out_path)

    # Pending = no complete record. Probes are screened too (spec), but
    # their identity stays hidden until stage 2.
    pending = [
        (idx, rec) for idx, rec in enumerate(harvest_records, 1)
        if rec["bug_id"] not in complete
    ]
    if not pending:
        print("All records already screened.")
        return

    out_path.parent.mkdir(parents=True, exist_ok=True)
    verdict_file = open(out_path, "a")

    try:
        for seq, harvest_rec in pending:
            bug_id = harvest_rec["bug_id"]
            blinded_id = f"screen-{seq:03d}"

            task_md = None
            buggy_code = None
            fix_diff = None
            if runs_dir:
                buggy_code = _get_buggy_content(harvest_rec, runs_dir)
                fix_diff = _get_fix_diff(harvest_rec, runs_dir)
            if tasks_dir:
                task_id = harvest_rec.get("task_id", "")
                task_md_path = tasks_dir / task_id / "task.md"
                if task_md_path.exists():
                    task_md = task_md_path.read_text()

            if bug_id in partial:
                # ── Resume INTO stage 2 (finding 11) ─────────────────────────
                p = partial[bug_id]
                print("=" * 72)
                print(f"  Screen ID: {blinded_id}  (resuming: stage 1 already recorded)")
                print()
                _display_stage1_recap(p)
                _run_stage2(
                    harvest_rec,
                    p.get("suspected_spans"),
                    p.get("expected_behavior_note", ""),
                    fix_diff,
                    verdict_file,
                )
                continue

            # ── STAGE 1: BLIND ────────────────────────────────────────────────
            _display_stage1(blinded_id, task_md, buggy_code)

            suspected_spans = _prompt_spans("suspected_spans")
            expected_behavior_note = _prompt(
                "expected_behavior_note (one line: what should the code do that it doesn't)",
            )

            # ── PERSIST STAGE-1 BEFORE REVEALING ANY ORACLE INFO ──────────────
            stage1_record = {
                "bug_id": bug_id,
                "suspected_spans": suspected_spans,
                "expected_behavior_note": expected_behavior_note,
                "_stage": 1,
            }
            verdict_file.write(json.dumps(stage1_record) + "\n")
            verdict_file.flush()

            # ── STAGE 2: REVEAL ───────────────────────────────────────────────
            _run_stage2(
                harvest_rec,
                suspected_spans,
                expected_behavior_note,
                fix_diff,
                verdict_file,
            )

    except KeyboardInterrupt:
        print("\nInterrupted — progress saved.", file=sys.stderr)
    finally:
        verdict_file.close()


# ── Main ──────────────────────────────────────────────────────────────────────

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Two-stage blinded human screening of harvested bugs.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument("--harvest", default="factory/pilot/harvest.jsonl", help="Harvest JSONL")
    ap.add_argument("--out", default="factory/pilot/screen.jsonl", help="Output screen JSONL (append-only)")
    ap.add_argument("--runs", default=None, help="Runs directory (for fetching buggy code and diffs)")
    ap.add_argument("--tasks", default=None, help="Tasks directory (for task.md)")

    args = ap.parse_args(argv)
    cmd_screen(args)
    sys.exit(0)


if __name__ == "__main__":
    main()
```

---

# Document 3: factory/smoke_review.py (current)

```python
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
```
