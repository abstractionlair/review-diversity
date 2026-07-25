"""Compute mini-pilot C yield table and cost from runs/ + transcripts.

Usage:  python3 factory/pilot_algdepth/metrics.py [runs_subdir harvest_file]
        (default: runs harvest.jsonl)
Prints a markdown yield table per implementer tier, harvest counts, and
token/cost accounting from transcript.jsonl files (OpenRouter pricing
pinned below, 2026-07-14, same roster/prices as mini-pilots A/B).
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
RUNS = HERE / (sys.argv[1] if len(sys.argv) > 1 else "runs")
TASKS = HERE / "tasks"
HARVEST = HERE / (sys.argv[2] if len(sys.argv) > 2 else "harvest.jsonl")

# USD per token (OpenRouter, checked 2026-07-14) — same roster as pilots A/B
PRICING = {
    "anthropic/claude-sonnet-4.6": (3e-6, 15e-6),
    "openai/gpt-5.5": (5e-6, 30e-6),
    "anthropic/claude-haiku-4.5": (1e-6, 5e-6),
    "moonshotai/kimi-k2.5": (0.375e-6, 2.025e-6),
}
TIER = {
    "gpt-5.5": ("frontier", "openai/gpt-5.5"),
    "claude-haiku-4.5": ("mid", "anthropic/claude-haiku-4.5"),
    "kimi-k2.5": ("weak", "moonshotai/kimi-k2.5"),
}


def cost_of_transcript(path: Path, model_id: str) -> tuple[float, int, int]:
    if not path.exists():
        return 0.0, 0, 0
    pin, pout = PRICING.get(model_id, (0, 0))
    tin = tout = 0
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        tin += rec.get("prompt_tokens") or 0
        tout += rec.get("completion_tokens") or 0
    return tin * pin + tout * pout, tin, tout


def main():
    rows = []
    if RUNS.exists():
        for run_dir in sorted(RUNS.iterdir()):
            if not run_dir.is_dir():
                continue
            meta_path = run_dir / "meta.jsonl"
            if not meta_path.exists():
                continue
            iters, outcome = [], "unknown"
            for line in meta_path.read_text().splitlines():
                rec = json.loads(line)
                if "outcome" in rec and len(rec) == 1:
                    outcome = rec["outcome"]
                elif "event" in rec:
                    continue
                else:
                    iters.append(rec)
            impl_short = run_dir.name.split("__")[1]
            tier, model_id = TIER.get(impl_short, ("?", impl_short))
            cost, tin, tout = cost_of_transcript(run_dir / "transcript.jsonl", model_id)
            rows.append({
                "run": run_dir.name, "tier": tier, "model": model_id,
                "iters": len(iters), "outcome": outcome,
                "cost": cost, "tin": tin, "tout": tout,
            })

    by_tier = defaultdict(lambda: {"runs": 0, "oneshot": 0, "multi": 0, "nonsuccess": 0, "cost": 0.0})
    for r in rows:
        t = by_tier[r["tier"]]
        t["runs"] += 1
        t["cost"] += r["cost"]
        if r["outcome"] == "success" and r["iters"] == 1:
            t["oneshot"] += 1
        elif r["outcome"] == "success" and r["iters"] >= 2:
            t["multi"] += 1
        else:
            t["nonsuccess"] += 1

    print("| Implementer tier | runs | one-shot success | multi-commit (>=2, success) | non-success | multi-commit yield |")
    print("|---|---|---|---|---|---|")
    tot = {"runs": 0, "oneshot": 0, "multi": 0, "nonsuccess": 0, "cost": 0.0}
    for tier in ("frontier", "mid", "weak"):
        t = by_tier[tier]
        pct = 100 * t["multi"] / t["runs"] if t["runs"] else 0
        print(f"| {tier} | {t['runs']} | {t['oneshot']} | {t['multi']} | {t['nonsuccess']} | {pct:.0f}% |")
        for k in tot:
            tot[k] += t[k]
    pct = 100 * tot["multi"] / tot["runs"] if tot["runs"] else 0
    print(f"| **total** | **{tot['runs']}** | **{tot['oneshot']}** | **{tot['multi']}** | **{tot['nonsuccess']}** | **{pct:.0f}%** |")

    n_prim = n_probe = 0
    if HARVEST.exists():
        for line in HARVEST.read_text().splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            if rec.get("probe"):
                n_probe += 1
            else:
                n_prim += 1
    print(f"\nHarvest: {n_prim} primaries, {n_probe} probes")

    gen_cost = 0.0
    gt = TASKS / "_transcripts"
    if gt.exists():
        for tr in gt.glob("*.jsonl"):
            for line in tr.read_text().splitlines():
                rec = json.loads(line)
                m = rec.get("model")
                pin, pout = PRICING.get(m, (0, 0))
                gen_cost += (rec.get("prompt_tokens") or 0) * pin + (rec.get("completion_tokens") or 0) * pout
    impl_cost = tot["cost"]
    print(f"Cost: generation ${gen_cost:.2f}, trajectories ${impl_cost:.2f}, total ${gen_cost + impl_cost:.2f}")

    print("\nPer-run detail:")
    for r in rows:
        print(f"  {r['run']}: {r['outcome']} iters={r['iters']} cost=${r['cost']:.3f}")


if __name__ == "__main__":
    main()
