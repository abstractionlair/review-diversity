"""Pre-collection power simulation for corpus sizing.

Run before any data collection to decide corpus size (PLAN.md phase 1) and
whether the H2 interaction can be a headline claim or must be exploratory.
No API calls; pure Monte Carlo. Seeded and committed so the result is
reproducible provenance for the writeup.

Data-generating model
---------------------
Per-review detection is Bernoulli on a logit scale with crossed random
effects:

    logit P(catch) = mu[tier, prompt] + u_bug + v_model
    u_bug   ~ N(0, sigma_bug^2)     bug difficulty (shared across all
                                    conditions -> within-bug correlation)
    v_model ~ N(0, sigma_model^2)   per-model skill within a tier

Intercepts mu are calibrated numerically so the *marginal* recall of each
(tier, prompt) cell matches the scenario's target rate; effect sizes are
therefore specified in percentage points of marginal recall, the unit the
writeup would report.

Tests (matching the planned analysis)
-------------------------------------
H2 interaction: per bug b and tier t, d[b,t] = mean over the tier's models
of (Y_point - Y_explain); per-bug contrast x[b] = d[b,weak] - d[b,strong];
two-sided one-sample t-test of x against 0.
H2 weak-tier main effect: t-test of d[b,weak] against 0.
H1: per bug, union catch of diverse panel vs union catch of self-ensemble
(shared bug effect), exact McNemar (binomial test on discordant pairs).

Usage: python analysis/power_sim.py [--sims 2000] [--seed 20260610]
Writes analysis/power_sim_results.json and prints markdown tables.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy import stats

ALPHA = 0.05
N_GRID = [30, 50, 80, 100, 150]
SIGMA_BUG = 1.2     # logit-scale SD of bug difficulty (override: --sigma-bug)
SIGMA_MODEL = 0.5   # logit-scale SD of model skill within a tier (--sigma-model)
MODELS_PER_TIER = 3

# H2 scenarios: (label, weak explain recall, weak point delta pp,
#                strong explain recall, strong point delta pp)
H2_SCENARIOS = [
    ("null (no prompt effect)", 0.25, 0.00, 0.65, 0.00),
    ("full interaction, +10pp", 0.25, 0.10, 0.65, 0.00),
    ("full interaction, +15pp", 0.25, 0.15, 0.65, 0.00),
    ("full interaction, +20pp", 0.25, 0.20, 0.65, 0.00),
    ("half interaction, +15pp weak / +7.5pp strong", 0.25, 0.15, 0.65, 0.075),
    ("half interaction, +20pp weak / +10pp strong", 0.25, 0.20, 0.65, 0.10),
]

# H1 scenarios: (label, self-ensemble union recall, panel union recall)
H1_SCENARIOS = [
    ("null (no panel advantage)", 0.60, 0.60),
    ("panel +10pp union recall", 0.60, 0.70),
    ("panel +15pp union recall", 0.60, 0.75),
]


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def calibrate_mu(target, noise_sd, rng, n=400_000):
    """Find mu such that E[sigmoid(mu + N(0, noise_sd^2))] == target."""
    z = rng.standard_normal(n) * noise_sd
    lo, hi = -12.0, 12.0
    for _ in range(60):
        mid = (lo + hi) / 2.0
        if sigmoid(mid + z).mean() < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def h2_power(n_bugs, scenario, n_sims, rng, calib_rng):
    _, base_w, pp_w, base_s, pp_s = scenario
    noise_sd = np.hypot(SIGMA_BUG, SIGMA_MODEL)
    # mu[tier, prompt]; tier 0 = weak, 1 = strong; prompt 0 = explain, 1 = point
    mu = np.array([
        [calibrate_mu(base_w, noise_sd, calib_rng),
         calibrate_mu(base_w + pp_w, noise_sd, calib_rng)],
        [calibrate_mu(base_s, noise_sd, calib_rng),
         calibrate_mu(base_s + pp_s, noise_sd, calib_rng)],
    ])
    u = rng.standard_normal((n_sims, n_bugs, 1, 1, 1)) * SIGMA_BUG
    v = rng.standard_normal((n_sims, 1, 2, MODELS_PER_TIER, 1)) * SIGMA_MODEL
    logit = mu[None, None, :, None, :] + u + v
    y = rng.random(logit.shape) < sigmoid(logit)
    # d: (sims, bugs, tier) — per-bug point-minus-explain, averaged over models
    d = (y[..., 1].astype(float) - y[..., 0]).mean(axis=3)

    def t_power(x):
        m = x.mean(axis=1)
        sd = x.std(axis=1, ddof=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            t = m / (sd / np.sqrt(n_bugs))
        p = 2.0 * stats.t.sf(np.abs(t), df=n_bugs - 1)
        p = np.where(np.isfinite(p), p, 1.0)
        return float((p < ALPHA).mean())

    return {
        "interaction": t_power(d[:, :, 0] - d[:, :, 1]),
        "weak_main": t_power(d[:, :, 0]),
    }


def h1_power(n_bugs, scenario, n_sims, rng, calib_rng):
    _, p_self, p_panel = scenario
    mu_self = calibrate_mu(p_self, SIGMA_BUG, calib_rng)
    mu_panel = calibrate_mu(p_panel, SIGMA_BUG, calib_rng)
    u = rng.standard_normal((n_sims, n_bugs)) * SIGMA_BUG
    y_self = rng.random((n_sims, n_bugs)) < sigmoid(mu_self + u)
    y_panel = rng.random((n_sims, n_bugs)) < sigmoid(mu_panel + u)
    b = (y_panel & ~y_self).sum(axis=1)   # panel-only catches
    c = (~y_panel & y_self).sum(axis=1)   # self-only catches
    n_disc = b + c
    # Exact McNemar: two-sided binomial test on discordant pairs.
    p = np.minimum(1.0, 2.0 * stats.binom.cdf(np.minimum(b, c), n_disc, 0.5))
    p = np.where(n_disc == 0, 1.0, p)
    return float((p < ALPHA).mean())


def main():
    global SIGMA_BUG, SIGMA_MODEL
    ap = argparse.ArgumentParser()
    ap.add_argument("--sims", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=20260610)
    ap.add_argument("--sigma-bug", type=float, default=SIGMA_BUG,
                    help="logit-scale SD of bug difficulty (sensitivity knob)")
    ap.add_argument("--sigma-model", type=float, default=SIGMA_MODEL,
                    help="logit-scale SD of within-tier model skill")
    args = ap.parse_args()
    SIGMA_BUG = args.sigma_bug
    SIGMA_MODEL = args.sigma_model

    rng = np.random.default_rng(args.seed)
    calib_rng = np.random.default_rng(args.seed + 1)

    results = {
        "params": {
            "alpha": ALPHA, "sims": args.sims, "seed": args.seed,
            "sigma_bug": SIGMA_BUG, "sigma_model": SIGMA_MODEL,
            "models_per_tier": MODELS_PER_TIER,
        },
        "h2": [], "h1": [],
    }

    print(f"# Power simulation ({args.sims} sims/cell, alpha={ALPHA}, "
          f"sigma_bug={SIGMA_BUG}, sigma_model={SIGMA_MODEL})\n")

    print("## H2 (2x2 prompt x tier; weak explain base = 25%, strong = 65%)\n")
    print("| scenario | metric | " + " | ".join(f"N={n}" for n in N_GRID) + " |")
    print("|---|---|" + "---|" * len(N_GRID))
    for sc in H2_SCENARIOS:
        rows = {"interaction": [], "weak_main": []}
        for n in N_GRID:
            r = h2_power(n, sc, args.sims, rng, calib_rng)
            rows["interaction"].append(r["interaction"])
            rows["weak_main"].append(r["weak_main"])
            results["h2"].append({"scenario": sc[0], "n_bugs": n, **r})
        for metric, vals in rows.items():
            cells = " | ".join(f"{v:.2f}" for v in vals)
            print(f"| {sc[0]} | {metric} | {cells} |")
    print()

    print("## H1 (panel vs self-ensemble union recall, McNemar)\n")
    print("| scenario | " + " | ".join(f"N={n}" for n in N_GRID) + " |")
    print("|---|" + "---|" * len(N_GRID))
    for sc in H1_SCENARIOS:
        vals = []
        for n in N_GRID:
            pw = h1_power(n, sc, args.sims, rng, calib_rng)
            vals.append(pw)
            results["h1"].append({"scenario": sc[0], "n_bugs": n, "power": pw})
        print(f"| {sc[0]} | " + " | ".join(f"{v:.2f}" for v in vals) + " |")

    out = Path(__file__).parent / "power_sim_results.json"
    out.write_text(json.dumps(results, indent=2) + "\n")
    print(f"\nResults written to {out}")


if __name__ == "__main__":
    main()
