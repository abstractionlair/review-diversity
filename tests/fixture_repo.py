"""Deterministic fixture git repository builder.

Builds a temporary git repository programmatically with fixed commit SHAs
(via fixed GIT_AUTHOR_DATE / GIT_COMMITTER_DATE and fixed author identity).
The fixture supports all Scenarios and acceptance criteria in the spec.

Commit inventory (all committed 2026-03-xx unless noted):
  root  -- initial commit with skeleton files
  c1    -- "Fix race in cache eviction"  2026-03-02  cache.py +3/-2  1 hunk  PASS
  c2    -- merge commit "Fix merge: resolve conflicts"  EXCLUDED (merge)
  c3    -- "Fix flaky test"              2026-03-03  tests/test_cache.py only  EXCLUDED
  c4    -- "Fix encoding bug"            2026-03-04  io.py +40/-12  EXCLUDED (too many lines)
  c5    -- "Prevent crash on empty key"  2026-03-05  store.py +2/-1  1 hunk  PASS
  c6    -- "Revert fix route bug"        2026-03-06  cache.py +1/-1  EXCLUDED (revert)
  c7    -- "Add documentation typo fix in readme"  2026-03-07  EXCLUDED (typo+doc in subject)
  c8    -- "Fix bad type check"          2026-03-08  util.py +1/-1   EXCLUDED (pure rename
           scenario: actually used for rename test, see build_fixture)
  c9    -- "Fix two source files"        2026-03-09  cache.py + util.py  EXCLUDED (2 source)
  c10   -- commit outside window        2025-12-31  cache.py +1/-1  EXCLUDED (date)
  c11   -- "Fix with source and test"    2026-03-10  store.py + tests/test_store.py  PASS
  c_binary -- "Fix binary issue"        2026-03-11  data.bin  EXCLUDED (binary)
  c_rename -- "Fix pure rename"         2026-03-12  rename only  EXCLUDED
  c12   -- "Fix wrong level default"     2026-03-13  calc.py -1/+1 where the
           changed line content starts with "--"  PASS (hunk-parser check)
  c13   -- "Fix crash by removing broken module"  2026-03-14  deletes tiny.py
           EXCLUDED (source deletion)
  c14   -- "Fix executable bit on module"  2026-03-15  chmod only, 0 lines
           EXCLUDED (degenerate change)
  c15   -- "Fix silent None on missing key"  committer 2025-12-31T22:00-05:00
           == 2026-01-01T03:00Z  PASS (UTC window boundary)
  c_noparent -- handled by root commit structure
"""

import os
import subprocess
import tempfile
from pathlib import Path

# Fixed identity for deterministic SHAs
GIT_AUTHOR_NAME = "Test Author"
GIT_AUTHOR_EMAIL = "test@example.com"
GIT_COMMITTER_NAME = "Test Committer"
GIT_COMMITTER_EMAIL = "test@example.com"


def _git(args, cwd, env=None, check=True):
    """Run a git command in the given directory."""
    base_env = os.environ.copy()
    base_env["GIT_AUTHOR_NAME"] = GIT_AUTHOR_NAME
    base_env["GIT_AUTHOR_EMAIL"] = GIT_AUTHOR_EMAIL
    base_env["GIT_COMMITTER_NAME"] = GIT_COMMITTER_NAME
    base_env["GIT_COMMITTER_EMAIL"] = GIT_COMMITTER_EMAIL
    base_env["GIT_CONFIG_NOSYSTEM"] = "1"
    base_env["HOME"] = str(cwd)  # avoid ~/.gitconfig
    if env:
        base_env.update(env)
    result = subprocess.run(
        ["git"] + args,
        cwd=str(cwd),
        env=base_env,
        capture_output=True,
        text=True,
    )
    if check and result.returncode != 0:
        raise RuntimeError(
            f"git {args!r} failed in {cwd}:\n"
            f"stdout: {result.stdout}\n"
            f"stderr: {result.stderr}"
        )
    return result


def _commit(repo, subject, date_str, env_extra=None):
    """Stage all changes and create a commit.

    date_str may be a bare date (noon UTC assumed) or a full ISO datetime
    with offset (used verbatim, e.g. for timezone-boundary commits).
    """
    full = date_str if "T" in date_str else f"{date_str}T12:00:00+00:00"
    env = {
        "GIT_AUTHOR_DATE": full,
        "GIT_COMMITTER_DATE": full,
    }
    if env_extra:
        env.update(env_extra)
    _git(["add", "-A"], cwd=repo)
    _git(["commit", "-m", subject, "--allow-empty"], cwd=repo, env=env)
    result = _git(["rev-parse", "HEAD"], cwd=repo)
    return result.stdout.strip()


def _write(repo, path, content):
    """Write file content relative to repo root."""
    target = Path(repo) / path
    target.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        target.write_bytes(content)
    else:
        target.write_text(content)


def build_fixture(tmp_dir=None):
    """Build the fixture repo and return (repo_path, commit_map).

    commit_map keys: root, c1, c2, c3, c4, c5, c6, c7, c9, c10, c11,
                     c_binary, c_rename, plus branch refs used for c2 merge.

    Returns:
        (repo_path: Path, shas: dict[str, str])
    """
    if tmp_dir is None:
        tmp_dir = tempfile.mkdtemp(prefix="review_diversity_fixture_")
    repo = Path(tmp_dir)
    repo.mkdir(parents=True, exist_ok=True)

    # Init
    _git(["init", "--initial-branch=main"], cwd=repo)
    _git(["config", "user.email", GIT_AUTHOR_EMAIL], cwd=repo)
    _git(["config", "user.name", GIT_AUTHOR_NAME], cwd=repo)

    shas = {}

    # ── root commit ──────────────────────────────────────────────────────────
    _write(repo, "cache.py", _CACHE_V0)
    _write(repo, "io.py", _IO_V0)
    _write(repo, "store.py", _STORE_V0)
    _write(repo, "util.py", _UTIL_V0)
    _write(repo, "calc.py", _CALC_V0)
    _write(repo, "tiny.py", _TINY_V0)
    _write(repo, "tests/test_cache.py", _TEST_CACHE_V0)
    _write(repo, "tests/test_store.py", _TEST_STORE_V0)
    _write(repo, "README.md", "# test repo\n")
    shas["root"] = _commit(repo, "Initial commit", "2026-01-01")

    # ── c10: out-of-window commit (2025-12-31 is before default since=2026-01-01) ──
    # Changes a separate file (util.py) so it doesn't affect cache.py diff stats.
    _write(repo, "util.py", _UTIL_V0 + "\n# pre-2026 fix\n")
    shas["c10"] = _commit(
        repo,
        "Fix old bug before window",
        "2025-12-31",
    )

    # ── c1: "Fix race in cache eviction" 2026-03-02 — PASSES all filters ────
    _write(repo, "cache.py", _CACHE_V1)
    shas["c1"] = _commit(repo, "Fix race in cache eviction", "2026-03-02")

    # ── c3: "Fix flaky test" — only test file changed — EXCLUDED ─────────────
    _write(repo, "tests/test_cache.py", _TEST_CACHE_V1)
    shas["c3"] = _commit(repo, "Fix flaky test", "2026-03-03")

    # ── c4: "Fix encoding bug" — too many lines — EXCLUDED ───────────────────
    _write(repo, "io.py", _IO_V1)  # +40/-12
    shas["c4"] = _commit(repo, "Fix encoding bug", "2026-03-04")

    # ── c5: "Prevent crash on empty key" 2026-03-05 — PASSES ─────────────────
    _write(repo, "store.py", _STORE_V1)
    shas["c5"] = _commit(repo, "Prevent crash on empty key", "2026-03-05")

    # ── c6: "Revert fix route bug" — revert keyword — EXCLUDED ───────────────
    _write(repo, "cache.py", _CACHE_V1 + "\n# reverted\n")
    shas["c6"] = _commit(repo, "Revert fix route bug", "2026-03-06")

    # ── c7: typo in doc — EXCLUDED by "typo"+"doc" in subject ────────────────
    _write(repo, "README.md", "# test repo\nUpdated\n")
    shas["c7"] = _commit(repo, "Fix typo in documentation comment", "2026-03-07")

    # ── c9: "Fix two source files" — two non-test source files — EXCLUDED ────
    _write(repo, "cache.py", _CACHE_V1.replace("# lock", "# lock2"))
    _write(repo, "util.py", _UTIL_V0 + "\n# two\n")
    shas["c9"] = _commit(repo, "Fix two source files", "2026-03-09")

    # ── c11: "Fix with source and test" — one source + test files — PASSES ───
    _write(repo, "store.py", _STORE_V2)
    _write(repo, "tests/test_store.py", _TEST_STORE_V1)
    shas["c11"] = _commit(repo, "Fix null pointer in store lookup", "2026-03-10")

    # ── c_binary: "Fix binary issue" — binary change — EXCLUDED ──────────────
    _write(repo, "data.bin", b"\x00\x01\x02\x03\xff\xfe")
    shas["c_binary"] = _commit(repo, "Fix binary data corruption", "2026-03-11")

    # ── c_rename: "Fix pure rename" — pure rename only — EXCLUDED ─────────────
    # We rename util.py -> utils.py; that's a delete+add which git sees as rename
    _write(repo, "utils.py", _UTIL_V0 + "\n# renamed\n")
    (repo / "util.py").unlink()
    shas["c_rename"] = _commit(repo, "Fix module naming", "2026-03-12")

    # ── c12: "Fix wrong level default" — changed line starts with "--" ──────
    # PASSES; exercises stateful hunk parsing (a removed line whose content
    # begins with "--" appears as "---..." in the diff and must be counted).
    _write(repo, "calc.py", _CALC_V1)
    shas["c12"] = _commit(repo, "Fix wrong level default", "2026-03-13")

    # ── c13: "Fix crash by removing broken module" — deletion — EXCLUDED ────
    (repo / "tiny.py").unlink()
    shas["c13"] = _commit(
        repo, "Fix crash by removing broken module", "2026-03-14"
    )

    # ── c14: mode-only change (chmod) — 0 lines / 0 hunks — EXCLUDED ─────────
    os.chmod(repo / "store.py", 0o755)
    shas["c14"] = _commit(repo, "Fix executable bit on module", "2026-03-15")

    # ── c15: timezone-boundary commit — PASSES, UTC date 2026-01-01 ──────────
    # Committer date 2025-12-31T22:00:00-05:00 == 2026-01-01T03:00Z: in the
    # default window once dates are compared in UTC.
    _write(repo, "store.py", _STORE_V3)
    shas["c15"] = _commit(
        repo, "Fix silent None on missing key", "2025-12-31T22:00:00-05:00"
    )

    # ── c2: merge commit — EXCLUDED ──────────────────────────────────────────
    # Create a side branch from current HEAD, add a non-conflicting file, merge
    current_head = _git(["rev-parse", "HEAD"], cwd=repo).stdout.strip()
    _git(["checkout", "-b", "side-branch"], cwd=repo)
    _write(repo, "config.py", "# config\nDEBUG = False\n")
    side_sha = _commit(repo, "Side branch fix", "2026-03-01")
    shas["side"] = side_sha
    _git(["checkout", "main"], cwd=repo)
    # Merge creates a merge commit (no conflict since config.py is new)
    merge_env = {
        **os.environ,
        "GIT_AUTHOR_NAME": GIT_AUTHOR_NAME,
        "GIT_AUTHOR_EMAIL": GIT_AUTHOR_EMAIL,
        "GIT_COMMITTER_NAME": GIT_COMMITTER_NAME,
        "GIT_COMMITTER_EMAIL": GIT_COMMITTER_EMAIL,
        "GIT_AUTHOR_DATE": "2026-03-08T12:00:00+00:00",
        "GIT_COMMITTER_DATE": "2026-03-08T12:00:00+00:00",
        "GIT_CONFIG_NOSYSTEM": "1",
        "HOME": str(repo),
    }
    merge_result = subprocess.run(
        ["git", "merge", "--no-ff", "side-branch",
         "-m", "Fix merge: resolve conflicts"],
        cwd=str(repo),
        env=merge_env,
        capture_output=True,
        text=True,
    )
    if merge_result.returncode != 0:
        raise RuntimeError(
            f"merge failed: {merge_result.stdout}\n{merge_result.stderr}"
        )
    shas["c2"] = _git(["rev-parse", "HEAD"], cwd=repo).stdout.strip()

    return repo, shas


# ── File content constants ────────────────────────────────────────────────────

_CACHE_V0 = """\
\"\"\"Cache module.\"\"\"


class Cache:
    def __init__(self):
        self._data = {}

    def get(self, key):
        return self._data.get(key)

    def set(self, key, value):
        self._data[key] = value

    def evict(self, key):
        del self._data[key]
        self._data.pop(key, None)
"""

# +3/-2 vs V0 (lines_changed = 5, 1 hunk):
# evict body: remove 2 lines, add 3 lines
_CACHE_V1 = """\
\"\"\"Cache module.\"\"\"


class Cache:
    def __init__(self):
        self._data = {}

    def get(self, key):
        return self._data.get(key)

    def set(self, key, value):
        self._data[key] = value

    def evict(self, key):
        if key in self._data:
            del self._data[key]
            self._data.pop(key, None)
"""

_IO_V0 = "\n".join([f"# io line {i}" for i in range(50)]) + "\n"

# Simulate +40/-12: replace 12 lines, add 40 new lines
_IO_V1 = (
    "\n".join([f"# io line {i}" for i in range(38)])  # kept 38 of original 50
    + "\n"
    + "\n".join([f"# new io line {i}" for i in range(40)])  # 40 new lines
    + "\n"
)

_STORE_V0 = """\
\"\"\"Store module.\"\"\"


class Store:
    def __init__(self):
        self._items = {}

    def put(self, key, value):
        assert key
        self._items[key] = value

    def fetch(self, key):
        return self._items[key]
"""

# +2/-1 vs V0 (lines_changed = 3, 1 hunk):
# replace "        assert key" (-1) with the None check (+2)
_STORE_V1 = """\
\"\"\"Store module.\"\"\"


class Store:
    def __init__(self):
        self._items = {}

    def put(self, key, value):
        if key is None:
            raise ValueError("key must not be None")
        self._items[key] = value

    def fetch(self, key):
        return self._items[key]
"""

# Further store version for c11
_STORE_V2 = """\
\"\"\"Store module.\"\"\"


class Store:
    def __init__(self):
        self._items = {}

    def put(self, key, value):
        if key is None:
            raise ValueError("key must not be None")
        self._items[key] = value

    def fetch(self, key):
        if key not in self._items:
            return None
        return self._items[key]
"""

# Further store version for c15 (timezone-boundary commit): -1/+1 in fetch
_STORE_V3 = """\
\"\"\"Store module.\"\"\"


class Store:
    def __init__(self):
        self._items = {}

    def put(self, key, value):
        if key is None:
            raise ValueError("key must not be None")
        self._items[key] = value

    def fetch(self, key):
        if key not in self._items:
            raise KeyError(key)
        return self._items[key]
"""

_UTIL_V0 = """\
\"\"\"Utility functions.\"\"\"


def clamp(value, lo, hi):
    return max(lo, min(hi, value))
"""

# calc.py docstring lines deliberately start with "--": when such a line is
# removed, the diff line is "---level: 1" which a naive ^-(?!--) regex skips.
_CALC_V0 = """\
\"\"\"Calc module.

usage:
--verbose: enable verbose mode
--level: 1
\"\"\"


def add(a, b):
    return a + b
"""

# c12: change "--level: 1" -> "--level: 2"  (-1/+1, lines_changed = 2, 1 hunk)
_CALC_V1 = """\
\"\"\"Calc module.

usage:
--verbose: enable verbose mode
--level: 2
\"\"\"


def add(a, b):
    return a + b
"""

_TINY_V0 = """\
\"\"\"Tiny module, deleted by c13.\"\"\"

VALUE = 3
"""

_TEST_CACHE_V0 = """\
\"\"\"Tests for cache module.\"\"\"
import pytest
from cache import Cache


def test_basic():
    c = Cache()
    c.set("k", 1)
    assert c.get("k") == 1
"""

_TEST_CACHE_V1 = """\
\"\"\"Tests for cache module.\"\"\"
import pytest
from cache import Cache


def test_basic():
    c = Cache()
    c.set("k", 1)
    assert c.get("k") == 1


def test_evict():
    c = Cache()
    c.set("k", 1)
    c.evict("k")
    assert c.get("k") is None
"""

_TEST_STORE_V0 = """\
\"\"\"Tests for store module.\"\"\"
from store import Store


def test_put_fetch():
    s = Store()
    s.put("a", 1)
    assert s.fetch("a") == 1
"""

_TEST_STORE_V1 = """\
\"\"\"Tests for store module.\"\"\"
from store import Store


def test_put_fetch():
    s = Store()
    s.put("a", 1)
    assert s.fetch("a") == 1


def test_none_key():
    s = Store()
    try:
        s.put(None, 1)
        assert False, "should raise"
    except ValueError:
        pass
"""


if __name__ == "__main__":
    import sys
    d = sys.argv[1] if len(sys.argv) > 1 else None
    repo_path, shas = build_fixture(d)
    print(f"Fixture repo: {repo_path}")
    for name, sha in shas.items():
        print(f"  {name}: {sha}")
