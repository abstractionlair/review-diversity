# Micro code review: data-integrity path of the bug-factory pilot harness

Implementation review (methodology gate already passed). This harness
manufactures ground-truth bugs for a published experiment; silent defects
here corrupt the answer key or the pilot's go/no-go evidence. Review ONLY:

1. generate.py + _sandbox.py — the three coherence gates (vacuous /
   unsatisfiable / flaky): can a bad bundle pass? Is the stub construction
   (AST-based body replacement) sound? Sandbox: env scrub, timeout,
   network denial — any leak path for OPENROUTER_API_KEY into suite runs?
2. implement.py — test immutability enforcement (re-copy before each run;
   can a model response touch test content used by any run?); meta.jsonl
   consistency with git history.
3. harvest.py — qualification rule, probe rule (earliest failing commit
   with strictly different failing-test set; probe diff goes probe-state ->
   primary passing state), and the diff round-trip verification.
4. screen.py — is stage-1 blindness airtight (no oracle info printed or
   derivable before stage-1 fields are persisted)? Append-only/resume
   semantics; acceptable_spans fallback logic.
5. smoke_review.py — scoring: overlap/±3-line tolerance vs curated spans;
   location parsing of both prompt formats; malformed-output handling.
   DESIGN QUESTION to answer explicitly: the code under review is rendered
   WITHOUT line numbers in the prompts; pointing accuracy is the measured
   outcome and weak models may miscount lines in long files, confounding
   the point-only condition. Should solution code be line-numbered in both
   prompt variants (and is ±3 tolerance then right)? Recommend.

Out of scope: prompt wording beyond the line-numbering question, CLI
ergonomics, style, test-suite quality.

Output: numbered findings with severity (BLOCKING = corrupts answer key
or falsely validates / IMPORTANT / MINOR), exact location, concrete fix.
End: APPROVE / FIX-THEN-APPROVE / NEEDS-REWORK.

---


---

# factory/_api.py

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

# factory/_sandbox.py

```python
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
```

---

# factory/generate.py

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
```

---

# factory/implement.py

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
    2  missing OPENROUTER_API_KEY or bad arguments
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

    args = ap.parse_args(argv)

    if transport is None and not os.environ.get("OPENROUTER_API_KEY"):
        print("error: OPENROUTER_API_KEY not set", file=sys.stderr)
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
        commit_msg = f"iter {iteration}: {status_str} pass={passed_count} fail={failed_count}"
        _git(["commit", "-m", commit_msg], cwd=run_dir)
        sha = _get_sha(run_dir)

        pytest_output = suite_result.stdout + suite_result.stderr

        iter_meta = {
            "iteration": iteration,
            "sha": sha,
            "passed": suite_result.passed,
            "failed": suite_result.failed,
            "passed_count": passed_count,
            "failed_count": failed_count,
            "timed_out": suite_result.timed_out,
            "wall_time": round(wall_time, 2),
            "model": args.model,
            "temperature": args.temp,
        }
        meta_lines.append(iter_meta)

        if suite_result.timed_out:
            print(f"  Iteration {iteration}: TIMEOUT", file=sys.stderr)
            continue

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

# factory/harvest.py

```python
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
```

---

# factory/screen.py

```python
"""Two-stage blinded human screening of harvested bugs.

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


def _load_screen_verdicts(out_path: Path) -> dict[str, dict]:
    """Load screen.jsonl; last-line-wins per bug_id."""
    records = _read_jsonl(out_path)
    result = {}
    for rec in records:
        if "bug_id" in rec:
            result[rec["bug_id"]] = rec
    return result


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
        if valid and raw not in valid:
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


# ── Bug content retrieval ─────────────────────────────────────────────────────

def _get_buggy_content(harvest_rec: dict, runs_dir: Path | None) -> str | None:
    """Try to retrieve buggy solution.py from run directory."""
    if runs_dir is None:
        return None
    run_id = harvest_rec.get("run_id") or harvest_rec.get("bug_id", "").split("__probe")[0]
    buggy_sha = harvest_rec.get("buggy_sha")
    if not run_id or not buggy_sha:
        return None
    run_dir = runs_dir / run_id
    if not run_dir.exists():
        return None
    import subprocess
    result = subprocess.run(
        ["git", "show", f"{buggy_sha}:solution.py"],
        cwd=str(run_dir),
        capture_output=True,
    )
    if result.returncode != 0:
        return None
    return result.stdout.decode(errors="replace")


def _get_fix_diff(harvest_rec: dict, runs_dir: Path | None) -> str | None:
    """Try to retrieve fix diff from run directory."""
    if runs_dir is None:
        return None
    run_id = harvest_rec.get("run_id") or harvest_rec.get("bug_id", "").split("__probe")[0]
    buggy_sha = harvest_rec.get("buggy_sha")
    fix_sha = harvest_rec.get("fix_sha")
    if not run_id or not buggy_sha or not fix_sha:
        return None
    run_dir = runs_dir / run_id
    if not run_dir.exists():
        return None
    import subprocess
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

def _display_stage1(harvest_rec: dict, task_md: str | None, buggy_code: str | None):
    """Show ONLY task.md and buggy solution.py. No oracle info."""
    print("=" * 72)
    print(f"  Bug ID:  {harvest_rec['bug_id']}")
    print(f"  Probe:   {harvest_rec.get('probe', False)}")
    print()
    if task_md:
        print("── task.md ──────────────────────────────────────────────────────────")
        print(task_md)
        print()
    if buggy_code:
        print("── buggy solution.py ────────────────────────────────────────────────")
        # Number lines for easier span entry
        for i, line in enumerate(buggy_code.splitlines(), 1):
            print(f"  {i:4d}: {line}")
        print()
    else:
        print("  [buggy solution.py not available — check runs directory]")
        print()


def _display_stage2(harvest_rec: dict, fix_diff: str | None):
    """Show oracle information: failing tests and fix diff."""
    print("── Stage 2 reveal ───────────────────────────────────────────────────")
    print(f"  Failing tests: {harvest_rec.get('failing_tests', [])}")
    if fix_diff:
        print()
        print("── Fix diff ─────────────────────────────────────────────────────────")
        print(fix_diff)
    else:
        print("  [fix diff not available]")
    print()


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

    # Only screen primaries (probes are also screened per spec, but labeled)
    # Actually spec says "Probes go through the same screening"
    to_screen = harvest_records

    # Load existing verdicts (last-line-wins, resumable)
    existing = _load_screen_verdicts(out_path)

    pending = [r for r in to_screen if r["bug_id"] not in existing]
    if not pending:
        print("All records already screened.")
        return

    out_path.parent.mkdir(parents=True, exist_ok=True)
    verdict_file = open(out_path, "a")

    try:
        for harvest_rec in pending:
            bug_id = harvest_rec["bug_id"]

            # Get content from run dirs
            task_md = None
            buggy_code = None
            fix_diff = None

            if runs_dir:
                buggy_code = _get_buggy_content(harvest_rec, runs_dir)
                fix_diff = _get_fix_diff(harvest_rec, runs_dir)

            if tasks_dir:
                task_id = harvest_rec.get("task_id", "")
                task_dir = tasks_dir / task_id
                task_md_path = task_dir / "task.md"
                if task_md_path.exists():
                    task_md = task_md_path.read_text()

            # ── STAGE 1: BLIND ────────────────────────────────────────────────
            _display_stage1(harvest_rec, task_md, buggy_code)

            # Prompt for stage-1 fields
            suspected_spans_raw = _prompt_spans("suspected_spans")
            expected_behavior_note = _prompt(
                "expected_behavior_note (one line: what should the code do that it doesn't)",
            )

            # ── RECORD STAGE-1 BEFORE REVEALING ORACLE ────────────────────────
            # Stage-2 info MUST NOT be displayed before stage-1 fields are recorded.
            # We record stage-1 to a partial record here; stage-2 fields added after reveal.
            stage1_record = {
                "bug_id": bug_id,
                "suspected_spans": suspected_spans_raw if isinstance(suspected_spans_raw, str) else suspected_spans_raw,
                "expected_behavior_note": expected_behavior_note,
            }
            # Write stage-1 partial record (append-only; stage-2 will overwrite with full record)
            verdict_file.write(json.dumps({**stage1_record, "_stage": 1}) + "\n")
            verdict_file.flush()

            # ── STAGE 2: REVEAL ───────────────────────────────────────────────
            _display_stage2(harvest_rec, fix_diff)

            # Fix spans from diff
            fix_spans = _extract_fix_spans(fix_diff) if fix_diff else []

            # Prompt for stage-2 fields
            matched_oracle = _prompt("matched_oracle", valid=MATCH_VALUES)
            nl_visible = _prompt("nl_visible (y/n) — is the bug detectable from task + code alone?", valid=NL_VISIBLE_VALUES)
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

            # Reconcile spans if stage-1 suspect matches oracle
            acceptable_spans = None
            if matched_oracle != "no" and isinstance(suspected_spans_raw, list):
                raw2 = input(
                    "  acceptable_spans (reconciled answer-key spans, or Enter to use suspected_spans): "
                ).strip()
                if raw2:
                    acceptable_spans = _parse_spans(raw2)
                if not acceptable_spans:
                    acceptable_spans = suspected_spans_raw

            # Build full screen record
            screen_record = {
                "bug_id": bug_id,
                "screener_spans": suspected_spans_raw,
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

# factory/smoke_review.py

```python
"""Smoke review: run models over screened bugs and score against curated spans.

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


# ── Location parsing from model output ───────────────────────────────────────

def _parse_point_only_output(text: str) -> tuple[list[dict], bool]:
    """Parse point-only prompt output.

    Expected format: one location per line: solution.py:<line> or solution.py:<start>-<end>
    or 'none'.

    Returns (locations, malformed).
    Malformed = True if output has no recognizable locations and isn't 'none'.
    """
    text = text.strip()
    if text.lower() == "none":
        return [], False

    locations = []
    found_any = False
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        # Match: solution.py:N or solution.py:N-M or bare N or N-M
        m = re.match(r"(?:solution\.py:)?(\d+(?:-\d+)?)\s*$", line)
        if m:
            found_any = True
            span = _parse_span(m.group(1))
            if span:
                locations.append(span)

    malformed = not found_any and bool(text)
    return locations, malformed


def _parse_explanatory_output(text: str) -> tuple[list[dict], bool]:
    """Parse explanatory prompt output.

    Expected format:
        LOCATION: solution.py:<line>
        RATIONALE: <one sentence>

    Returns (locations, malformed).
    """
    text = text.strip()
    if text.lower() == "none":
        return [], False

    locations = []
    found_any = False
    for line in text.splitlines():
        line = line.strip()
        if line.upper().startswith("LOCATION:"):
            rest = line[len("LOCATION:"):].strip()
            found_any = True
            # Extract the span part
            m = re.match(r"(?:solution\.py:)?(\d+(?:-\d+)?)\s*$", rest)
            if m:
                span = _parse_span(m.group(1))
                if span:
                    locations.append(span)

    malformed = not found_any and bool(text)
    return locations, malformed


# ── Scoring ───────────────────────────────────────────────────────────────────

def _spans_overlap(span_a: dict, span_b: dict, tolerance: int = 3) -> bool:
    """Return True if span_a overlaps span_b within ±tolerance lines."""
    a_start, a_end = span_a["start"], span_a["end"]
    b_start, b_end = span_b["start"], span_b["end"]
    # Expand b by tolerance
    b_start_exp = b_start - tolerance
    b_end_exp = b_end + tolerance
    # Overlap check
    return a_start <= b_end_exp and a_end >= b_start_exp


def _score_locations(
    claimed_locations: list[dict],
    answer_spans: list[dict],
    tolerance: int = 3,
) -> bool:
    """Return True (hit) iff at least one claimed location overlaps any answer span.

    Per spec: "overlap or within ±3 lines".
    """
    for loc in claimed_locations:
        for ans in answer_spans:
            if _spans_overlap(loc, ans, tolerance):
                return True
    return False


# ── Content retrieval ─────────────────────────────────────────────────────────

def _get_buggy_code(screen_rec: dict, runs_dir: Path | None) -> str | None:
    """Retrieve buggy solution.py from run dir."""
    if runs_dir is None:
        return None
    run_id = screen_rec.get("run_id") or screen_rec.get("bug_id", "").split("__probe")[0]
    # Try to find the run_id from a harvest file? For now look it up by bug_id
    # The bug_id is constructed as task_id__model_short or task_id__model_short__probe
    # We need to find the run_dir
    bug_id = screen_rec.get("bug_id", "")
    # Try direct lookup
    if not runs_dir.exists():
        return None
    # scan run dirs for matching bug_id prefix
    for run_dir in sorted(runs_dir.iterdir()):
        if not run_dir.is_dir():
            continue
        # The run_id in meta.jsonl should match
        meta_path = run_dir / "meta.jsonl"
        if not meta_path.exists():
            continue
        # Check if this run produced this bug
        # Use the harvest logic: task_id and impl_model from run dir name
        if _run_matches_bug(run_dir.name, bug_id):
            buggy_sha = _get_buggy_sha_for_bug(run_dir, bug_id)
            if buggy_sha:
                import subprocess
                result = subprocess.run(
                    ["git", "show", f"{buggy_sha}:solution.py"],
                    cwd=str(run_dir),
                    capture_output=True,
                )
                if result.returncode == 0:
                    return result.stdout.decode(errors="replace")
    return None


def _run_matches_bug(run_name: str, bug_id: str) -> bool:
    """Check if run_name could have produced bug_id."""
    # bug_id is "task__model" or "task__model__probe"
    bug_base = bug_id.replace("__probe", "")
    parts = run_name.split("__")
    if len(parts) >= 2:
        candidate = parts[0] + "__" + parts[1]
        return candidate == bug_base
    return False


def _get_buggy_sha_for_bug(run_dir: Path, bug_id: str) -> str | None:
    """Get buggy_sha by reading meta.jsonl and finding last failing iteration."""
    meta_path = run_dir / "meta.jsonl"
    if not meta_path.exists():
        return None
    lines = meta_path.read_text().splitlines()
    iters = []
    outcome = "unknown"
    for line in lines:
        line = line.strip()
        if not line:
            continue
        rec = json.loads(line)
        if "outcome" in rec and len(rec) == 1:
            outcome = rec["outcome"]
        else:
            iters.append(rec)
    if outcome != "success":
        return None
    sol_iters = [r for r in iters if "sha" in r]
    first_passing = None
    for r in sol_iters:
        if r.get("failed_count", 1) == 0 and not r.get("timed_out"):
            first_passing = r
            break
    if first_passing is None:
        return None
    first_pass_idx = sol_iters.index(first_passing)
    pre_pass = sol_iters[:first_pass_idx]
    failing = [r for r in pre_pass if r.get("failed_count", 0) > 0]
    if not failing:
        return None
    if "probe" in bug_id:
        # probe: earliest with different failing set than primary
        primary_failing = frozenset(failing[-1].get("failed", []))
        for r in failing[:-1]:
            if frozenset(r.get("failed", [])) != primary_failing:
                return r["sha"]
        return None
    else:
        return failing[-1]["sha"]


def _get_answer_spans(screen_rec: dict) -> list[dict]:
    """Get curated answer-key spans from screen record."""
    # Prefer acceptable_spans if available and matched_oracle != no
    acceptable = screen_rec.get("acceptable_spans")
    if acceptable and isinstance(acceptable, list):
        return acceptable
    screener = screen_rec.get("screener_spans")
    if screener and isinstance(screener, list):
        return screener
    fix_spans = screen_rec.get("fix_spans")
    if fix_spans and isinstance(fix_spans, list):
        return fix_spans
    return []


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
    # Filter: only primaries with matched_oracle != no OR nl_visible = y
    # Also skip partial records (stage:1 only)
    eligible = [
        r for r in screen_records
        if not r.get("_stage")  # skip partial stage-1 records
        and not r.get("probe", False)
        and (r.get("matched_oracle") != "no" or r.get("nl_visible") == "y")
    ]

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
            "total": 0, "hits_point": 0, "hits_expl": 0,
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

                    if variant == "point_only":
                        prompt_text = (
                            point_template
                            .replace("{task_md}", task_md)
                            .replace("{solution_code}", buggy_code)
                        )
                    else:
                        prompt_text = (
                            expl_template
                            .replace("{task_md}", task_md)
                            .replace("{solution_code}", buggy_code)
                        )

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

                    # Parse output
                    if variant == "point_only":
                        locations, malformed = _parse_point_only_output(raw_output)
                    else:
                        locations, malformed = _parse_explanatory_output(raw_output)

                    # Score
                    hit = False
                    if not malformed and locations and answer_spans:
                        hit = _score_locations(locations, answer_spans, args.tolerance)

                    record = {
                        "bug_id": bug_id,
                        "model": model,
                        "variant": variant,
                        "hit": hit,
                        "claimed_locations": locations,
                        "malformed": malformed,
                        "raw_output": raw_output,
                        "answer_spans": answer_spans,
                        "scored_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    }
                    out_file.write(json.dumps(record) + "\n")
                    out_file.flush()

                    stats["total"] += 1
                    if hit and variant == "point_only":
                        stats["hits_point"] += 1
                    if hit and variant == "explanatory":
                        stats["hits_expl"] += 1
                    if malformed and variant == "point_only":
                        stats["malformed_point"] += 1
                    if malformed and variant == "explanatory":
                        stats["malformed_expl"] += 1

        # Summary
        print(f"\nSmoke review complete: {len(eligible)} bugs × {len(models)} models × 2 variants",
              file=sys.stderr)
        print(f"  Total records: {stats['total']}", file=sys.stderr)
        if stats["total"] > 0:
            n_point = stats["total"] // 2
            n_expl = stats["total"] // 2
            if n_point > 0:
                print(
                    f"  Point-only recall: {stats['hits_point']}/{n_point} = "
                    f"{stats['hits_point']/n_point:.0%}",
                    file=sys.stderr,
                )
            if n_expl > 0:
                print(
                    f"  Explanatory recall: {stats['hits_expl']}/{n_expl} = "
                    f"{stats['hits_expl']/n_expl:.0%}",
                    file=sys.stderr,
                )
            if stats["malformed_point"] + stats["malformed_expl"] > 0:
                print(
                    f"  Malformed: point={stats['malformed_point']}, expl={stats['malformed_expl']}",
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

---

# factory/prompts/smoke_point_only.txt

# v0 — pending orchestrator review

You are a code reviewer. Identify locations in the code below that appear to contain bugs.

## Task description

{task_md}

## Code under review (solution.py)

```python
{solution_code}
```

## Instructions

List every location that looks suspicious or wrong. For each location, output EXACTLY one line in this format:

    solution.py:<line_number>

or for a range:

    solution.py:<start_line>-<end_line>

Rules:
- Report the line number(s) where the defect appears in the code above (1-based).
- If you find nothing suspicious, output: none
- Do NOT provide any explanation, rationale, or commentary.
- Do NOT output anything other than location lines or "none".
- Locations must use the exact format above: filename:line or filename:start-end.

---

# factory/prompts/smoke_explanatory.txt

# v0 — pending orchestrator review

You are a code reviewer. Identify locations in the code below that appear to contain bugs and explain each finding.

## Task description

{task_md}

## Code under review (solution.py)

```python
{solution_code}
```

## Instructions

For each suspicious or incorrect location, output EXACTLY one finding block in this format:

    LOCATION: solution.py:<line_number>
    RATIONALE: <one sentence explanation of the suspected defect>

or for a range:

    LOCATION: solution.py:<start_line>-<end_line>
    RATIONALE: <one sentence explanation of the suspected defect>

Rules:
- Report the line number(s) where the defect appears in the code above (1-based).
- The RATIONALE must be a single sentence describing what appears to be wrong.
- If you find nothing suspicious, output: none
- Do NOT output anything other than finding blocks or "none".
- Each finding block must have exactly one LOCATION line and one RATIONALE line.
- Locations must use the exact format above: filename:line or filename:start-end.
