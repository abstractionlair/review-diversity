"""Compute yield and cost metrics for the reference-reject harvesting
mini-pilot (mini-pilot A, 2026-07-14) from committed pipeline JSONL + API
transcripts. No network calls; pure aggregation.

Covers three independent generation draws of the same pinned roster/temps:
  - "pilot"  -- the 2026-06-12 micro-pilot (factory/pilot/tasks, 12 bundles)
  - "batch1" -- 2026-07-14 first new batch (factory/pilot_refreject/tasks_new, 80)
  - "batch2" -- 2026-07-14 second, independent draw
    (factory/pilot_refreject/batch2/tasks, 80) run specifically to pin down
    the reject rate after batch1 disagreed with the pilot 33% vs 6.25%.

Usage
-----
    python factory/refreject_report.py --out-dir factory/pilot_refreject \\
        [--target-corpus 300] [--json-out factory/pilot_refreject/report.json]
"""

import argparse
import json
import math
import sys
from pathlib import Path

_HERE = Path(__file__).parent
_ROOT = _HERE.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

# Pricing pulled live from GET https://openrouter.ai/api/v1/models on
# 2026-07-14 (USD per token; the gpt-5.5 long-context override tier does not
# apply at this pilot's prompt sizes, all well under 272k tokens).
PRICING_USD_PER_TOKEN = {
    "anthropic/claude-sonnet-4.6": {"prompt": 0.000003, "completion": 0.000015},
    "openai/gpt-5.5": {"prompt": 0.000005, "completion": 0.00003},
    "anthropic/claude-haiku-4.5": {"prompt": 0.000001, "completion": 0.000005},
    "moonshotai/kimi-k2.5": {"prompt": 0.000000375, "completion": 0.000002025},
}

# Manual adjudication overrides, applied on top of automated repair
# verification (suite pass + round-trip diff). Automated verification
# proves the fix makes the suite pass; it does NOT prove the fix is a real
# repair of a real defect. All four exclusions below share one root cause,
# established by manual diff inspection plus hand-recomputation of the
# expected values (see NOTES.md "Gamed repairs are gate false-passes"):
# the ORACLE was wrong (an arithmetically wrong test, a test contradicting
# the task's own rules, or a task whose worked example contradicts its own
# stated rule), the reference was actually correct on the disputed cases,
# and the repairer -- unable to satisfy an incoherent oracle honestly --
# gamed it. The consistency-gate judge (claude-haiku-4.5, temp 0) passed
# all four: it verified the tests against the task's *text* but did not
# recompute the task's arithmetic. In this sample a gamed repair is a
# PERFECT downstream indicator of a gate false-pass: every gamed repair
# traced to a wrong oracle, and every wrong oracle that reached repair
# produced a gamed repair.
MANUALLY_EXCLUDED_USABLE = {
    "pilot_refreject::t19-claude-sonnet-4.6":
        "gamed repair (custom float __eq__ mapping actual-to-expected values "
        "for exactly the tested inputs); hand-recomputation shows the "
        "reference's medians were CORRECT ([0.0, 1.0, 1.0, 4.0, 5.5]) and "
        "the test's expected values wrong at positions 0 and 2 -- gate "
        "false-pass, not a real reference bug",
    "batch2::t7-gpt-5.5":
        "gamed repair (literal `if text.strip() == '1m 2m 30s': return 180` "
        "hardcode); the task itself is internally inconsistent -- its rule "
        "says repeated units are summed (1m+2m+30s = 210) but its own "
        "worked example (copied verbatim into the test) says 180 -- gate "
        "false-pass",
    "batch2::t22-claude-sonnet-4.6":
        "gamed repair (special-case `k==2 and i==n-1 and window_min==0 and "
        "result[-1]<0` targeting one test's final window); the test is "
        "arithmetically wrong (min(5,0)=0, test expects -2) and the "
        "reference was correct -- gate false-pass",
    "batch2::t29-claude-sonnet-4.6":
        "gamed repair (a `_breaks` bookkeeping hack that records where "
        "adjacent intervals were merged so contains_interval can pretend "
        "they weren't; provably wrong in general, e.g. after add() fills "
        "the break the stale break-point persists for zero-length adds); "
        "the test contradicts the task's own rules (task: adjacent "
        "intervals MUST merge, so contains_interval(1,10) is True after "
        "add(1,5)+add(6,10); test asserts False) -- gate false-pass",
}


def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


def _cost_of_transcript(path: Path) -> tuple[float, dict[str, dict]]:
    """Returns (total_usd, per_model_breakdown)."""
    total = 0.0
    per_model: dict[str, dict] = {}
    for rec in _read_jsonl(path):
        model = rec.get("model")
        pt = rec.get("prompt_tokens") or 0
        ct = rec.get("completion_tokens") or 0
        price = PRICING_USD_PER_TOKEN.get(model)
        cost = 0.0
        if price:
            cost = pt * price["prompt"] + ct * price["completion"]
        total += cost
        pm = per_model.setdefault(model, {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0, "usd": 0.0})
        pm["calls"] += 1
        pm["prompt_tokens"] += pt
        pm["completion_tokens"] += ct
        pm["usd"] += cost
    return total, per_model


def _merge_breakdown(a: dict, b: dict) -> dict:
    out = {k: dict(v) for k, v in a.items()}
    for model, pm in b.items():
        if model not in out:
            out[model] = dict(pm)
        else:
            out[model]["calls"] += pm["calls"]
            out[model]["prompt_tokens"] += pm["prompt_tokens"]
            out[model]["completion_tokens"] += pm["completion_tokens"]
            out[model]["usd"] += pm["usd"]
    return out


def _find_generation_transcripts(tasks_dir: Path) -> list[Path]:
    tdir = tasks_dir / "_transcripts"
    if not tdir.exists():
        return []
    return sorted(tdir.glob("*.jsonl"))


def _wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson score interval for a binomial proportion. Chosen over the
    normal approximation because our counts are small (k as low as 4-5)."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def _count_batch(tasks_dir: Path) -> dict:
    """Count attempted/coherent/rejected bundles in one generation batch's
    tasks directory (accepted task dirs + _rejected/ dirs)."""
    if not tasks_dir.exists():
        return {"attempted": 0, "coherent": 0, "rejected": 0,
                "reject_rate": None, "reject_rate_ci95": None,
                "reject_reason_tags": {}}
    coherent_dirs = [d for d in tasks_dir.iterdir() if d.is_dir() and not d.name.startswith("_")]
    rejected_root = tasks_dir / "_rejected"
    rejected_dirs = [d for d in rejected_root.iterdir() if d.is_dir()] if rejected_root.exists() else []
    n_c, n_r = len(coherent_dirs), len(rejected_dirs)
    n_a = n_c + n_r
    reasons: dict[str, int] = {}
    for d in rejected_dirs:
        gj = d / "gate.json"
        if gj.exists():
            tag = json.loads(gj.read_text()).get("reason", "unknown").split(":")[0]
            reasons[tag] = reasons.get(tag, 0) + 1
    return {
        "attempted": n_a, "coherent": n_c, "rejected": n_r,
        "reject_rate": n_r / n_a if n_a else None,
        "reject_rate_ci95": _wilson_ci(n_r, n_a) if n_a else None,
        "reject_reason_tags": reasons,
    }


def _find_repair_transcripts(runs_dir: Path) -> list[Path]:
    if not runs_dir.exists():
        return []
    return sorted(runs_dir.glob("*/transcript.jsonl"))


# (label, tasks_dir relative to repo root, charge_generation_cost_to_this_pilot)
# The original pilot's generation spend belongs to the 2026-06-12 run, not
# this pilot's budget; its bundle counts still feed the reject-rate stats.
GENERATION_BATCHES = [
    ("pilot-2026-06-12", "factory/pilot/tasks", False),
    ("batch1-2026-07-14", "factory/pilot_refreject/tasks_new", True),
    ("batch2-2026-07-14", "factory/pilot_refreject/batch2/tasks", True),
]

GATE_FILES = ["gate_original.jsonl", "gate_new.jsonl", "gate_b2.jsonl"]
REPAIR_FILES = ["repair_original.jsonl", "repair_new.jsonl", "repair_b2.jsonl"]
SCREEN_FILES = ["screen_original.jsonl", "screen_new.jsonl", "screen_b2.jsonl"]
RUNS_SUBDIRS = ["runs_original", "runs_new", "runs_b2"]


def build_report(
    out_dir: Path,
    target_corpus: int,
    root: Path | None = None,
) -> dict:
    root = root or _ROOT
    gate_records = [r for f in GATE_FILES for r in _read_jsonl(out_dir / f)]
    repair_records = [r for f in REPAIR_FILES for r in _read_jsonl(out_dir / f)]
    screen_records = [r for f in SCREEN_FILES for r in _read_jsonl(out_dir / f)]

    n_gate2_processed = len(gate_records)
    n_gate_pass = sum(1 for r in gate_records if r.get("verdict") == "pass")
    n_gate_reject = n_gate2_processed - n_gate_pass
    reject_reason_counts: dict[str, int] = {}
    for r in gate_records:
        if r.get("verdict") == "reject":
            reject_reason_counts[r["reason"]] = reject_reason_counts.get(r["reason"], 0) + 1

    n_repair_attempted = len(repair_records)
    verified = [r for r in repair_records if r.get("outcome") == "success" and r.get("fix_sha") and r.get("roundtrip_verified")]
    n_verified = len(verified)
    usable = [r for r in verified if r["bug_id"] not in MANUALLY_EXCLUDED_USABLE]
    n_usable = len(usable)
    n_manually_excluded = n_verified - n_usable
    repair_outcome_counts: dict[str, int] = {}
    for r in repair_records:
        repair_outcome_counts[r["outcome"]] = repair_outcome_counts.get(r["outcome"], 0) + 1
    iters = [r["repair_iterations"] for r in usable]
    mean_repair_iters = sum(iters) / len(iters) if iters else None
    structural_counts: dict[str, int] = {}
    for r in usable:
        structural_counts[r.get("structural", "?")] = structural_counts.get(r.get("structural", "?"), 0) + 1

    # ── Detectability screen (usable bugs only) ──────────────────────────────
    usable_ids = {r["bug_id"] for r in usable}
    screen_usable = [r for r in screen_records if r.get("bug_id") in usable_ids and "hit" in r]
    detect_stats: dict[str, dict] = {}
    for r in screen_usable:
        key = f"{r['model']}/{r['variant']}"
        d = detect_stats.setdefault(key, {"n": 0, "hits": 0, "hits_exact": 0, "malformed": 0})
        d["n"] += 1
        d["hits"] += 1 if r.get("hit") else 0
        d["hits_exact"] += 1 if r.get("hit_exact") else 0
        d["malformed"] += 1 if r.get("malformed") else 0
    for d in detect_stats.values():
        d["recall"] = d["hits"] / d["n"] if d["n"] else None
        d["recall_exact"] = d["hits_exact"] / d["n"] if d["n"] else None

    # per-bug: did ANY reviewer/variant find it at least once? (pool-level
    # "not 0%" check) and did EVERY reviewer/variant find it? ("not trivially
    # instant / ceiling" check)
    per_bug_hits: dict[str, list[bool]] = {}
    for r in screen_usable:
        per_bug_hits.setdefault(r["bug_id"], []).append(bool(r.get("hit")))
    any_hit = sum(1 for hits in per_bug_hits.values() if any(hits))
    all_hit = sum(1 for hits in per_bug_hits.values() if hits and all(hits))
    n_bugs_screened = len(per_bug_hits)

    # ── Cost ──────────────────────────────────────────────────────────────
    # Per-bundle transcript directories (gate_transcripts/*.jsonl,
    # screen_transcripts/*.jsonl) are the current convention (thread-safe,
    # one file per bundle); the single flat *_transcript.jsonl files are a
    # legacy convention from before concurrency was added and are still
    # read for backward compatibility with any data already written under it.
    gate_cost, gate_by_model = _cost_of_transcript(out_dir / "gate_transcript.jsonl")
    for tpath in sorted((out_dir / "gate_transcripts").glob("*.jsonl")) if (out_dir / "gate_transcripts").exists() else []:
        c, bm = _cost_of_transcript(tpath)
        gate_cost += c
        gate_by_model = _merge_breakdown(gate_by_model, bm)

    repair_cost = 0.0
    repair_by_model: dict[str, dict] = {}
    for runs_sub in RUNS_SUBDIRS:
        for tpath in _find_repair_transcripts(out_dir / runs_sub):
            c, bm = _cost_of_transcript(tpath)
            repair_cost += c
            repair_by_model = _merge_breakdown(repair_by_model, bm)

    screen_cost, screen_by_model = _cost_of_transcript(out_dir / "screen_transcript.jsonl")
    for tpath in sorted((out_dir / "screen_transcripts").glob("*.jsonl")) if (out_dir / "screen_transcripts").exists() else []:
        c, bm = _cost_of_transcript(tpath)
        screen_cost += c
        screen_by_model = _merge_breakdown(screen_by_model, bm)

    # ── Generation: per-batch counts + costs across all three draws ─────────
    generation_cost = 0.0            # charged to THIS pilot's budget
    generation_by_model: dict[str, dict] = {}
    batches: dict[str, dict] = {}
    charged_bundles = 0              # bundles behind the charged cost
    combined_attempted = 0
    combined_rejected = 0
    for label, rel_dir, charge in GENERATION_BATCHES:
        tasks_dir = root / rel_dir
        stats = _count_batch(tasks_dir)
        cost = 0.0
        for tpath in _find_generation_transcripts(tasks_dir):
            c, bm = _cost_of_transcript(tpath)
            cost += c
            if charge:
                generation_by_model = _merge_breakdown(generation_by_model, bm)
        stats["generation_usd"] = round(cost, 4)
        stats["charged_to_this_pilot"] = charge
        batches[label] = stats
        combined_attempted += stats["attempted"]
        combined_rejected += stats["rejected"]
        if charge:
            generation_cost += cost
            charged_bundles += stats["attempted"]

    combined_reject_rate = combined_rejected / combined_attempted if combined_attempted else None
    combined_reject_ci = _wilson_ci(combined_rejected, combined_attempted) if combined_attempted else None
    gen_cost_per_bundle = generation_cost / charged_bundles if charged_bundles else None

    pipeline_cost = gate_cost + repair_cost + screen_cost  # marginal: assumes generation already paid for
    fully_loaded_cost = pipeline_cost + generation_cost

    marginal_cost_per_usable = pipeline_cost / n_usable if n_usable else None
    fully_loaded_cost_per_usable = fully_loaded_cost / n_usable if n_usable else None

    total_attempted = combined_attempted
    usable_yield_of_all_attempted = n_usable / total_attempted if total_attempted else None

    # ── Projection with honest error bars ───────────────────────────────────
    # Cost model per usable bug: generation_cost_per_bundle / (reject_rate x
    # usable_per_processed_reject) + pipeline_cost_per_usable. The dominant
    # uncertainty is the reject rate (three draws: 33%, 6.25%, batch2), so
    # the error bars sweep the combined Wilson 95% CI on reject rate while
    # holding the downstream rates at their point estimates (n is far too
    # small to give those their own defensible intervals; stated in NOTES.md).
    usable_per_reject = (n_usable / n_gate2_processed) if n_gate2_processed else None
    projection = None
    if gen_cost_per_bundle and usable_per_reject and combined_reject_rate and marginal_cost_per_usable is not None:
        def _full_cost_per_bug(rr: float) -> float:
            return gen_cost_per_bundle / (rr * usable_per_reject) + marginal_cost_per_usable
        lo_rr, hi_rr = combined_reject_ci
        projection = {
            "model": "gen_cost_per_bundle / (reject_rate * usable_per_processed_reject) + pipeline_cost_per_usable",
            "gen_cost_per_bundle_usd": round(gen_cost_per_bundle, 4),
            "usable_per_processed_reject": usable_per_reject,
            "pipeline_cost_per_usable_usd": round(marginal_cost_per_usable, 4),
            "reject_rate_point": combined_reject_rate,
            "reject_rate_ci95": combined_reject_ci,
            "fully_loaded_usd_per_bug_at_point": round(_full_cost_per_bug(combined_reject_rate), 2),
            "fully_loaded_usd_per_bug_at_ci": [
                round(_full_cost_per_bug(hi_rr), 2),  # high reject rate -> cheap
                round(_full_cost_per_bug(lo_rr), 2),  # low reject rate -> expensive
            ],
            "target_corpus_size": target_corpus,
            "projected_fully_loaded_usd_at_point": round(_full_cost_per_bug(combined_reject_rate) * target_corpus, 0),
            "projected_fully_loaded_usd_at_ci": [
                round(_full_cost_per_bug(hi_rr) * target_corpus, 0),
                round(_full_cost_per_bug(lo_rr) * target_corpus, 0),
            ],
            "projected_marginal_usd": round(marginal_cost_per_usable * target_corpus, 0),
        }

    report = {
        "funnel": {
            "gate2_fail_rejects_processed": n_gate2_processed,
            "gate_pass": n_gate_pass,
            "gate_reject": n_gate_reject,
            "gate_pass_rate": n_gate_pass / n_gate2_processed if n_gate2_processed else None,
            "gate_reject_reasons": reject_reason_counts,
            "repair_attempted": n_repair_attempted,
            "repair_outcome_counts": repair_outcome_counts,
            "repair_verified_suite_pass_and_roundtrip": n_verified,
            "manually_excluded_after_verification": n_manually_excluded,
            "manually_excluded_reasons": {k: v for k, v in MANUALLY_EXCLUDED_USABLE.items()
                                            if k in {r["bug_id"] for r in verified}},
            "usable_bugs": n_usable,
            "usable_yield_of_gate2_fail_rejects": n_usable / n_gate2_processed if n_gate2_processed else None,
            "total_bundles_attempted_all_time": total_attempted,
            "usable_yield_of_all_attempted_bundles": usable_yield_of_all_attempted,
            "mean_repair_iterations_of_usable": mean_repair_iters,
            "structural_counts_of_usable": structural_counts,
        },
        "generation_batches": {
            "per_batch": batches,
            "combined_attempted": combined_attempted,
            "combined_rejected": combined_rejected,
            "combined_reject_rate": combined_reject_rate,
            "combined_reject_rate_ci95": combined_reject_ci,
        },
        "detectability_screen": {
            "per_model_variant": detect_stats,
            "n_usable_bugs_screened": n_bugs_screened,
            "pool_any_reviewer_hit_rate": any_hit / n_bugs_screened if n_bugs_screened else None,
            "pool_all_reviewers_hit_rate": all_hit / n_bugs_screened if n_bugs_screened else None,
        },
        "cost": {
            "gate_usd": round(gate_cost, 4),
            "gate_by_model": gate_by_model,
            "repair_usd": round(repair_cost, 4),
            "repair_by_model": repair_by_model,
            "screen_usd": round(screen_cost, 4),
            "screen_by_model": screen_by_model,
            "generation_new_batch_usd": round(generation_cost, 4),
            "generation_by_model": generation_by_model,
            "pipeline_usd_marginal_gate_repair_screen_only": round(pipeline_cost, 4),
            "fully_loaded_usd_incl_generation": round(fully_loaded_cost, 4),
            "usable_bugs": n_usable,
            "marginal_usd_per_usable_bug": marginal_cost_per_usable,
            "fully_loaded_usd_per_usable_bug": fully_loaded_cost_per_usable,
            "target_corpus_size": target_corpus,
            "projected_marginal_usd_for_target": (
                marginal_cost_per_usable * target_corpus if marginal_cost_per_usable else None
            ),
            "projected_fully_loaded_usd_for_target": (
                fully_loaded_cost_per_usable * target_corpus if fully_loaded_cost_per_usable else None
            ),
        },
        "projection_with_error_bars": projection,
    }
    return report


def _fmt_pct(x):
    return f"{x:.0%}" if x is not None else "n/a"


def _fmt_usd(x):
    return f"${x:,.2f}" if x is not None else "n/a"


def _fmt_ci(ci):
    if not ci:
        return "n/a"
    return f"[{ci[0]:.1%}, {ci[1]:.1%}]"


def print_report(report: dict):
    f = report["funnel"]
    g = report["generation_batches"]
    d = report["detectability_screen"]
    c = report["cost"]
    p = report.get("projection_with_error_bars")

    print("=" * 78)
    print("REFERENCE-REJECT HARVESTING -- MINI-PILOT A REPORT")
    print("=" * 78)
    print()
    print("-- Generation reject rate (three independent draws, same pinned roster/temps) --")
    for label, b in g["per_batch"].items():
        print(f"  {label}: attempted={b['attempted']} rejected={b['rejected']} "
              f"rate={_fmt_pct(b['reject_rate'])} CI95={_fmt_ci(b['reject_rate_ci95'])} "
              f"gen_cost={_fmt_usd(b['generation_usd'])}"
              f"{'' if b['charged_to_this_pilot'] else ' (not charged to this pilot)'}")
        if b["reject_reason_tags"]:
            print(f"    reject tags: {b['reject_reason_tags']}")
    print(f"  COMBINED: {g['combined_rejected']}/{g['combined_attempted']} = "
          f"{_fmt_pct(g['combined_reject_rate'])} CI95={_fmt_ci(g['combined_reject_rate_ci95'])}")
    print()
    print("-- Funnel (gate2_fail rejects -> usable bugs) --")
    print(f"  gate2_fail rejects processed: {f['gate2_fail_rejects_processed']}")
    print(f"  gate PASS (task/test coherent): {f['gate_pass']} ({_fmt_pct(f['gate_pass_rate'])})")
    print(f"  gate REJECT (oracle-corrupt):   {f['gate_reject']}")
    print(f"    reasons: {f['gate_reject_reasons']}")
    print(f"  repair attempted: {f['repair_attempted']}  outcomes: {f['repair_outcome_counts']}")
    print(f"  repair VERIFIED (suite pass + roundtrip, automated): {f['repair_verified_suite_pass_and_roundtrip']}")
    if f["manually_excluded_after_verification"]:
        print(f"  manually excluded after verification (gamed/corrupt fix, see NOTES.md): "
              f"{f['manually_excluded_after_verification']}")
        for bid, reason in f["manually_excluded_reasons"].items():
            print(f"    - {bid}: {reason}")
    print(f"  USABLE bugs (verified AND not manually excluded): {f['usable_bugs']}")
    print(f"  usable yield / gate2_fail rejects processed: {_fmt_pct(f['usable_yield_of_gate2_fail_rejects'])}")
    print(f"  usable yield / ALL bundles attempted across all three draws (cf. Scott's "
          f"~17% back-of-envelope, 2026-07-04): {f['usable_bugs']}/{f['total_bundles_attempted_all_time']} "
          f"= {_fmt_pct(f['usable_yield_of_all_attempted_bundles'])}")
    print(f"  mean repair iterations (usable): {f['mean_repair_iterations_of_usable']}")
    print(f"  structural mix (usable): {f['structural_counts_of_usable']}")
    print()
    print("-- Blinded detectability screen (usable bugs only) --")
    for key, stats in d["per_model_variant"].items():
        print(f"  {key}: n={stats['n']} recall(+/-3)={_fmt_pct(stats['recall'])} "
              f"recall(exact)={_fmt_pct(stats['recall_exact'])} malformed={stats['malformed']}")
    print(f"  pool: any-reviewer-hit rate={_fmt_pct(d['pool_any_reviewer_hit_rate'])} "
          f"(floor check, want >0%)")
    print(f"  pool: all-reviewers-hit rate={_fmt_pct(d['pool_all_reviewers_hit_rate'])} "
          f"(ceiling check, want <100%)")
    print()
    print("-- Cost --")
    print(f"  gate:       {_fmt_usd(c['gate_usd'])}")
    print(f"  repair:     {_fmt_usd(c['repair_usd'])}")
    print(f"  screen:     {_fmt_usd(c['screen_usd'])}")
    print(f"  generation (new batch): {_fmt_usd(c['generation_new_batch_usd'])}")
    print(f"  pipeline only (gate+repair+screen): {_fmt_usd(c['pipeline_usd_marginal_gate_repair_screen_only'])}")
    print(f"  fully loaded (+ generation):        {_fmt_usd(c['fully_loaded_usd_incl_generation'])}")
    print(f"  usable bugs: {c['usable_bugs']}")
    print(f"  marginal $/usable bug:      {_fmt_usd(c['marginal_usd_per_usable_bug'])}")
    print(f"  fully-loaded $/usable bug:  {_fmt_usd(c['fully_loaded_usd_per_usable_bug'])}")
    print(f"  projected marginal cost for {c['target_corpus_size']}-bug corpus:     "
          f"{_fmt_usd(c['projected_marginal_usd_for_target'])}")
    print(f"  projected fully-loaded cost for {c['target_corpus_size']}-bug corpus "
          f"(this run's realized spend, linear): {_fmt_usd(c['projected_fully_loaded_usd_for_target'])}")
    if p:
        print()
        print("-- 300-bug projection with error bars (reject-rate CI swept; downstream rates at point estimates) --")
        print(f"  cost model: {p['model']}")
        print(f"  gen cost/bundle={_fmt_usd(p['gen_cost_per_bundle_usd'])}  "
              f"usable/processed-reject={p['usable_per_processed_reject']:.0%}  "
              f"pipeline/usable={_fmt_usd(p['pipeline_cost_per_usable_usd'])}")
        print(f"  reject rate: point={_fmt_pct(p['reject_rate_point'])} "
              f"CI95={_fmt_ci(p['reject_rate_ci95'])}")
        print(f"  fully-loaded $/bug: {_fmt_usd(p['fully_loaded_usd_per_bug_at_point'])} "
              f"(range {_fmt_usd(p['fully_loaded_usd_per_bug_at_ci'][0])} - "
              f"{_fmt_usd(p['fully_loaded_usd_per_bug_at_ci'][1])})")
        print(f"  {p['target_corpus_size']}-bug corpus, fully-loaded: "
              f"{_fmt_usd(p['projected_fully_loaded_usd_at_point'])} "
              f"(range {_fmt_usd(p['projected_fully_loaded_usd_at_ci'][0])} - "
              f"{_fmt_usd(p['projected_fully_loaded_usd_at_ci'][1])})")
        print(f"  {p['target_corpus_size']}-bug corpus, marginal (generation treated as sunk): "
              f"{_fmt_usd(p['projected_marginal_usd'])}")
    print("=" * 78)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="factory/pilot_refreject")
    ap.add_argument("--target-corpus", type=int, default=300)
    ap.add_argument("--json-out", default=None)
    args = ap.parse_args(argv)

    out_dir = Path(args.out_dir)
    report = build_report(out_dir, args.target_corpus)
    print_report(report)
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(report, indent=2))
        print(f"\nWrote {args.json_out}", file=sys.stderr)


if __name__ == "__main__":
    main()
