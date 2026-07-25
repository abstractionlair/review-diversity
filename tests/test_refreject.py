"""Tests for factory/refreject.py -- reference-reject harvesting (mini-pilot A).

Covers the pure/structural logic without spending API budget (fake
transports throughout) plus a couple of true end-to-end passes through the
real sandbox (gate rerun, repair loop, round-trip verification) using
synthetic bundles and the actual 2026-06-12 pilot's committed rejects.
"""

import json
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from factory import refreject


REJECTED_DIR = _ROOT / "factory" / "pilot" / "tasks" / "_rejected"


# ── Fake transports ────────────────────────────────────────────────────────────

def _fake_transport(content: str, tokens: int = 100):
    def transport(req: dict) -> dict:
        return {
            "choices": [{"message": {"content": content}}],
            "usage": {"prompt_tokens": tokens, "completion_tokens": tokens, "total_tokens": tokens * 2},
        }
    return transport


def _counting_transport(responses: list[str]):
    idx = [0]
    def transport(req: dict) -> dict:
        if idx[0] >= len(responses):
            raise RuntimeError("transport exhausted")
        content = responses[idx[0]]
        idx[0] += 1
        return {
            "choices": [{"message": {"content": content}}],
            "usage": {"prompt_tokens": 50, "completion_tokens": 50, "total_tokens": 100},
        }
    return transport


def _variant_dispatch_transport(point_resp: str, expl_resp: str):
    """_screen_one now fires point-only and explanatory calls CONCURRENTLY
    (see the ThreadPoolExecutor in _screen_one), so a plain
    order-of-arrival fake (like _counting_transport) is racy across the two
    variants. Dispatch on prompt content instead -- the explanatory prompt
    is the only one that asks for a RATIONALE line -- so the right canned
    response goes to the right variant regardless of thread scheduling."""
    def transport(req: dict) -> dict:
        content = req["messages"][0]["content"]
        resp = expl_resp if "RATIONALE" in content else point_resp
        return {
            "choices": [{"message": {"content": resp}}],
            "usage": {"prompt_tokens": 50, "completion_tokens": 50, "total_tokens": 100},
        }
    return transport


def _judge_json(tests: dict, overall="coherent", self_contra=False) -> str:
    body = {
        "tests": [{"name": n, "verdict": v, "reason": "r"} for n, v in tests.items()],
        "self_contradiction_found": self_contra,
        "self_contradiction_detail": "",
        "overall": overall,
    }
    return "```json\n" + json.dumps(body) + "\n```"


# ── Structural self-contradiction detector ────────────────────────────────────

class TestStructuralContradiction:
    def test_flags_the_real_t1_reject(self):
        """t1's committed test file has two contradictory `assert result[2]
        == ...` statements in test_missing_left_child -- the exact case
        this pipeline exists to catch cheaply, pre-model-call."""
        test_src = (REJECTED_DIR / "t1-claude-sonnet-4.6" / "tests" / "test_task.py").read_text()
        bad, detail = refreject._structural_self_contradiction(test_src)
        assert bad is True
        assert "test_missing_left_child" in detail

    @pytest.mark.parametrize("task_id", ["t2-claude-sonnet-4.6", "t4-gpt-5.5"])
    def test_does_not_flag_real_local_bug_rejects(self, task_id):
        """t2/t4 are (per the pilot's inspection) genuine local reference
        bugs, not oracle corruption -- the structural check must not
        false-positive on them."""
        test_src = (REJECTED_DIR / task_id / "tests" / "test_task.py").read_text()
        bad, _ = refreject._structural_self_contradiction(test_src)
        assert bad is False

    def test_clean_suite_not_flagged(self):
        src = (
            "def test_a():\n"
            "    assert f(1) == 2\n"
            "def test_b():\n"
            "    assert f(2) == 4\n"
        )
        bad, _ = refreject._structural_self_contradiction(src)
        assert bad is False

    def test_contradiction_across_same_function_different_literal_lists(self):
        src = (
            "def test_x():\n"
            "    result = compute()\n"
            "    assert result == [1, 2]\n"
            "    assert result == [2, 1]\n"
        )
        bad, detail = refreject._structural_self_contradiction(src)
        assert bad is True
        assert "test_x" in detail

    def test_dynamic_rhs_not_treated_as_literal(self):
        """Non-literal RHS (e.g. another variable) must not trip the
        heuristic -- it is deliberately conservative."""
        src = (
            "def test_x():\n"
            "    assert result == other\n"
            "    assert result == another\n"
        )
        bad, _ = refreject._structural_self_contradiction(src)
        assert bad is False

    def test_unparseable_test_file_flags_contradiction(self):
        bad, detail = refreject._structural_self_contradiction("def broken(:\n")
        assert bad is True
        assert "does not parse" in detail


# ── Judge JSON extraction ──────────────────────────────────────────────────────

class TestExtractJsonBlock:
    def test_fenced_block(self):
        text = "some preamble\n```json\n{\"a\": 1}\n```\ntrailer"
        assert refreject._extract_json_block(text) == {"a": 1}

    def test_bare_json_fallback(self):
        assert refreject._extract_json_block('{"a": 1}') == {"a": 1}

    def test_garbage_returns_none(self):
        assert refreject._extract_json_block("not json at all") is None


# ── Gate stage (real sandbox rerun + fake judge transport) ────────────────────

class TestGateStage:
    def test_t1_rejected_by_structural_check_alone(self, tmp_path):
        """Even if the judge model were to (wrongly) call it coherent, the
        structural tripwire should already have condemned t1 -- but here we
        also feed the judge a plausible verdict to confirm both signals
        agree on the real committed bundle."""
        task_dir = REJECTED_DIR / "t1-claude-sonnet-4.6"
        judge_resp = _judge_json(
            {"test_missing_left_child": "contradicts",
             "test_five_levels_alternation": "consistent"},
            overall="incoherent", self_contra=True,
        )
        rec = refreject._gate_one(
            REJECTED_DIR, task_dir,
            judge_model="fake/judge", judge_temp=0.0,
            timeout=30, allow_unisolated=False,
            transport=_fake_transport(judge_resp),
            transcript_path=tmp_path / "t.jsonl",
        )
        assert rec is not None
        assert rec["verdict"] == "reject"
        assert rec["structural_self_contradiction"] is True

    def test_t2_passes_when_judge_says_coherent(self, tmp_path):
        task_dir = REJECTED_DIR / "t2-claude-sonnet-4.6"
        # Recover the actual failing test names by rerunning, so the fake
        # judge response covers exactly what the pipeline will ask about.
        result = refreject._rerun_reference(task_dir, timeout=30, allow_unisolated=False)
        failing = sorted(set(result.failed) | set(result.errored))
        assert failing, "t2 should still fail against its own reference"
        judge_resp = _judge_json({t: "consistent" for t in failing}, overall="coherent")
        rec = refreject._gate_one(
            REJECTED_DIR, task_dir,
            judge_model="fake/judge", judge_temp=0.0,
            timeout=30, allow_unisolated=False,
            transport=_fake_transport(judge_resp),
            transcript_path=tmp_path / "t.jsonl",
        )
        assert rec["verdict"] == "pass"
        assert rec["failing_tests"] == failing

    def test_any_single_contradicts_verdict_rejects_whole_bundle(self, tmp_path):
        """Full-suite-must-pass discipline: one bad test among many failing
        tests is enough to reject (mirrors t3's build-metadata hyphen
        ambiguity, where 11/12 assertions in the list are fine but one
        contradicts the task)."""
        task_dir = REJECTED_DIR / "t3-gpt-5.5"
        result = refreject._rerun_reference(task_dir, timeout=30, allow_unisolated=False)
        failing = sorted(set(result.failed) | set(result.errored))
        verdicts = {t: "consistent" for t in failing}
        # Force exactly one contradiction. Deliberately mislabel overall as
        # "coherent" to prove the per-test signal is caught independently
        # of whether the judge's own summary field agrees (defense in depth
        # against a judge that mislabels its own overall field).
        verdicts[failing[0]] = "contradicts"
        judge_resp = _judge_json(verdicts, overall="coherent")
        rec = refreject._gate_one(
            REJECTED_DIR, task_dir,
            judge_model="fake/judge", judge_temp=0.0,
            timeout=30, allow_unisolated=False,
            transport=_fake_transport(judge_resp),
            transcript_path=tmp_path / "t.jsonl",
        )
        assert rec["verdict"] == "reject"
        assert "judge_contradicts" in rec["reason"]

    def test_unparseable_judge_output_fails_closed(self, tmp_path):
        task_dir = REJECTED_DIR / "t4-gpt-5.5"
        rec = refreject._gate_one(
            REJECTED_DIR, task_dir,
            judge_model="fake/judge", judge_temp=0.0,
            timeout=30, allow_unisolated=False,
            transport=_fake_transport("not valid json output"),
            transcript_path=tmp_path / "t.jsonl",
        )
        assert rec["verdict"] == "reject"
        assert rec["reason"] == "judge_output_unparseable"

    def test_non_gate2_reject_is_out_of_scope(self, tmp_path):
        """A bundle rejected for a different reason (e.g. gate1_vacuous)
        must be skipped by the gate stage, not processed."""
        bundle_dir = tmp_path / "bogus"
        (bundle_dir / "tests").mkdir(parents=True)
        (bundle_dir / "task.md").write_text("# task")
        (bundle_dir / "reference.py").write_text("def f(): return 1\n")
        (bundle_dir / "tests" / "test_task.py").write_text("def test_a():\n    assert True\n")
        (bundle_dir / "gate.json").write_text(json.dumps({"reason": "gate1_vacuous: ..."}))
        rec = refreject._gate_one(
            tmp_path, bundle_dir,
            judge_model="fake/judge", judge_temp=0.0,
            timeout=30, allow_unisolated=False,
            transport=_fake_transport(_judge_json({})),
            transcript_path=tmp_path / "t.jsonl",
        )
        assert rec is None


# ── Repair stage (real sandbox loop, fake repairer transport) ─────────────────

def _write_synthetic_bundle(base: Path, *, reference_src: str, test_src: str, task_md: str = "# t\n"):
    (base / "tests").mkdir(parents=True, exist_ok=True)
    (base / "task.md").write_text(task_md)
    (base / "reference.py").write_text(reference_src)
    (base / "tests" / "test_task.py").write_text(test_src)
    (base / "gate.json").write_text(json.dumps({"reason": "gate2_fail: ..."}))


class TestRepairStage:
    def test_repair_succeeds_first_iteration_and_verifies(self, tmp_path):
        rejected_dir = tmp_path / "run" / "tasks" / "_rejected"
        task_dir = rejected_dir / "t1-fake"
        buggy_ref = (
            "def add(a, b):\n"
            "    return a - b\n"  # bug: subtracts instead of adds
        )
        fixed_ref = (
            "def add(a, b):\n"
            "    return a + b\n"
        )
        test_src = (
            "from solution import add\n"
            "def test_add():\n    assert add(2, 3) == 5\n"
            "def test_add_neg():\n    assert add(-1, 1) == 0\n"
        )
        _write_synthetic_bundle(task_dir, reference_src=buggy_ref, test_src=test_src)

        out_runs = tmp_path / "runs"
        rec = refreject._repair_one(
            rejected_dir, task_dir,
            model="fake/repairer", temp=0.7, max_iters=3,
            out_runs=out_runs, timeout=30, allow_unisolated=False,
            transport=_fake_transport(fixed_ref),
        )
        assert rec["outcome"] == "success"
        assert rec["fix_sha"] is not None
        assert rec["roundtrip_verified"] is True
        assert rec["structural"] == "local"
        assert rec["repair_iterations"] == 1
        # fix_spans should point at the buggy line (line 2: "return a - b")
        assert any(s["start"] <= 2 <= s["end"] for s in rec["fix_spans"])

    def test_repair_exhausts_when_model_never_converges(self, tmp_path):
        rejected_dir = tmp_path / "run" / "tasks" / "_rejected"
        task_dir = rejected_dir / "t2-fake"
        buggy_ref = "def add(a, b):\n    return a - b\n"
        test_src = "from solution import add\ndef test_add():\n    assert add(2, 3) == 5\n"
        _write_synthetic_bundle(task_dir, reference_src=buggy_ref, test_src=test_src)

        out_runs = tmp_path / "runs"
        # Repairer always returns the SAME buggy code -- never converges.
        rec = refreject._repair_one(
            rejected_dir, task_dir,
            model="fake/repairer", temp=0.7, max_iters=2,
            out_runs=out_runs, timeout=30, allow_unisolated=False,
            transport=_fake_transport(buggy_ref),
        )
        assert rec["outcome"] == "exhausted"
        assert rec["fix_sha"] is None
        assert rec["repair_iterations"] == 2

    def test_repair_multi_iteration_diff_is_seed_to_fix_not_stepwise(self, tmp_path):
        """The harvested fix diff must be computed from the ORIGINAL seed
        to the first green state, not from the last failing intermediate
        (which is a repair-loop artifact, not part of the original bug)."""
        rejected_dir = tmp_path / "run" / "tasks" / "_rejected"
        task_dir = rejected_dir / "t3-fake"
        buggy_ref = "def add(a, b):\n    return a - b\n"
        test_src = "from solution import add\ndef test_add():\n    assert add(2, 3) == 5\n"
        _write_synthetic_bundle(task_dir, reference_src=buggy_ref, test_src=test_src)

        out_runs = tmp_path / "runs"
        # First attempt: still wrong (multiplies). Second: correct.
        wrong_attempt = "def add(a, b):\n    return a * b\n"
        fixed_ref = "def add(a, b):\n    return a + b\n"
        rec = refreject._repair_one(
            rejected_dir, task_dir,
            model="fake/repairer", temp=0.7, max_iters=3,
            out_runs=out_runs, timeout=30, allow_unisolated=False,
            transport=_counting_transport([wrong_attempt, fixed_ref]),
        )
        assert rec["outcome"] == "success"
        assert rec["repair_iterations"] == 2
        # Diff round-trip already asserts seed+diff==fix byte-identically
        # (refreject._repair_one calls _apply_diff_roundtrip against seed_sha),
        # so a passing record with roundtrip_verified is sufficient evidence
        # the diff is seed-relative, not stepwise.
        assert rec["roundtrip_verified"] is True


# ── Screen stage (fake reviewer transport, scoring reuse) ─────────────────────

class TestScreenStage:
    def test_hit_when_reviewer_points_at_fix_span(self, tmp_path):
        rejected_dir = tmp_path / "run" / "tasks" / "_rejected"
        task_dir = rejected_dir / "t1-fake"
        _write_synthetic_bundle(
            task_dir,
            reference_src="def add(a, b):\n    return a - b\n",
            test_src="def test_add():\n    assert add(2, 3) == 5\n",
        )
        repair_rec = {
            "bug_id": "run::t1-fake", "task_id": "t1-fake",
            "fix_sha": "deadbeef", "fix_spans": [{"file": "solution.py", "start": 2, "end": 2}],
        }
        # point_only response hitting line 2; explanatory response also line 2.
        transport = _variant_dispatch_transport(
            point_resp="solution.py:2",
            expl_resp="LOCATION: solution.py:2\nRATIONALE: subtracts instead of adding",
        )
        recs = refreject._screen_one(
            rejected_dir, task_dir, repair_rec,
            models=["fake/reviewer"], temp=0.0, tolerance=3,
            transport=transport, transcript_dir=tmp_path,
        )
        assert len(recs) == 2
        assert all(r["hit"] for r in recs)

    def test_miss_when_reviewer_points_elsewhere(self, tmp_path):
        rejected_dir = tmp_path / "run" / "tasks" / "_rejected"
        task_dir = rejected_dir / "t1-fake"
        _write_synthetic_bundle(
            task_dir,
            reference_src="def add(a, b):\n    return a - b\n",
            test_src="def test_add():\n    assert add(2, 3) == 5\n",
        )
        repair_rec = {
            "bug_id": "run::t1-fake", "task_id": "t1-fake",
            "fix_sha": "deadbeef", "fix_spans": [{"file": "solution.py", "start": 2, "end": 2}],
        }
        transport = _variant_dispatch_transport(point_resp="none", expl_resp="none")
        recs = refreject._screen_one(
            rejected_dir, task_dir, repair_rec,
            models=["fake/reviewer"], temp=0.0, tolerance=3,
            transport=transport, transcript_dir=tmp_path,
        )
        assert all(not r["hit"] for r in recs)

    def test_malformed_output_never_scored_hit(self, tmp_path):
        rejected_dir = tmp_path / "run" / "tasks" / "_rejected"
        task_dir = rejected_dir / "t1-fake"
        _write_synthetic_bundle(
            task_dir,
            reference_src="def add(a, b):\n    return a - b\n",
            test_src="def test_add():\n    assert add(2, 3) == 5\n",
        )
        repair_rec = {
            "bug_id": "run::t1-fake", "task_id": "t1-fake",
            "fix_sha": "deadbeef", "fix_spans": [{"file": "solution.py", "start": 2, "end": 2}],
        }
        # Malformed: extra commentary line in a point-only response.
        transport = _variant_dispatch_transport(
            point_resp="I think line 2 looks wrong\nsolution.py:2",
            expl_resp="none",
        )
        recs = refreject._screen_one(
            rejected_dir, task_dir, repair_rec,
            models=["fake/reviewer"], temp=0.0, tolerance=3,
            transport=transport, transcript_dir=tmp_path,
        )
        point_rec = next(r for r in recs if r["variant"] == "point_only")
        assert point_rec["malformed"] is True
        assert point_rec["hit"] is False


# ── Bundle ID disambiguation ────────────────────────────────────────────────────

class TestBundleId:
    def test_disambiguates_original_vs_new_run_by_root_tag(self):
        original = Path("factory/pilot/tasks/_rejected")
        new_run = Path("factory/pilot_refreject/tasks_new/_rejected")
        task_dir_a = original / "t1-claude-sonnet-4.6"
        task_dir_b = new_run / "t1-claude-sonnet-4.6"
        id_a = refreject._bundle_id(original, task_dir_a)
        id_b = refreject._bundle_id(new_run, task_dir_b)
        assert id_a != id_b
        assert id_a.endswith("::t1-claude-sonnet-4.6")
        assert id_b.endswith("::t1-claude-sonnet-4.6")
