"""Pre-collection power simulation for corpus sizing.

Run before any data collection to decide corpus size (PLAN.md phase 1) and
to fix the claim structure. No API calls; pure Monte Carlo. Seeded and
committed so the result is reproducible provenance for the writeup.

Hypotheses use the post's numbering:
  H2 = diversity bonus (panel of k models vs. k samples of the best model).
  H3 = point-don't-explain (weak-tier prompt effect; main effect + the
       prompt x tier interaction).
(H1, author-reviewer independence, has no data path until the factory arm
exists and is not simulated here.)

Generative models
-----------------
PROMPT effect (H3) — per-review detection is Bernoulli on a logit scale
with crossed random effects:

    logit P(catch) = mu[tier, prompt] + u_bug + v_model
    u_bug   ~ N(0, sigma_bug^2)     bug difficulty (shared -> within-bug corr)
    v_model ~ N(0, sigma_model^2)   per-model skill within a tier

Intercepts mu are calibrated numerically so the *marginal* recall of each
(tier, prompt) cell matches the scenario target; effect sizes are in
percentage points of marginal recall.

PANEL effect (H2) — we do not model where diversity comes from; we posit
the joint behavior the McNemar test consumes. Per bug, the panel (k
distinct models, unioned) and the self-ensemble (k samples of the best
model, unioned) find the bug via a Gaussian copula with exact marginals
p_panel, p_self and a tunable LATENT correlation rho:

    u, e_panel, e_self ~ N(0, 1)
    panel finds iff  sqrt(rho)*u + sqrt(1-rho)*e_panel > t_panel
    self  finds iff  sqrt(rho)*u + sqrt(1-rho)*e_self  > t_self
    t set so P(find) = p_panel, p_self exactly (no calibration needed).

rho is the correlation of the latent scores (a copula / tetrachoric
parameter), NOT the observed binary correlation of the find outcomes,
which differs and depends on the marginals. What McNemar actually consumes
is the discordance: Pr(panel-only) + Pr(self-only). The copula maps rho to
that discordance; we therefore also report the discordance directly (see
panel_discordance) so the rho rows can be read in observable terms.

rho is the dial. rho->1: the panel's advantage is *structured* — it
covers what the self-ensemble misses (panel approaches a superset), so
disagreement favors the panel; detection then improves but still needs
enough discordant bugs (power approaches the superset limit, reaching 1
only as N*gap grows, not from rho alone). rho->0: the advantage is
noise-like, disagreement near-symmetric, hard to detect. The marginals
leave rho free; the result hinges on the resulting discordance; the pilot
estimates the discordance directly.

Tests (proxies for the planned mixed-effects analysis)
------------------------------------------------------
H3 main effect: per bug, d[b] = mean over weak-tier models of
(Y_point - Y_explain); one-sample t-test of d against 0.
H3 interaction: x[b] = d_weak[b] - d_strong[b]; t-test against 0.
H2: exact McNemar (binomial on discordant pairs) for panel vs. self.

Usage: python analysis/power_sim.py [--sims N] [--seed S]
                                    [--sigma-bug X] [--sigma-model Y]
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

# H3 (prompt) scenarios: (label, weak explain recall, weak point delta pp,
#                         strong explain recall, strong point delta pp)
PROMPT_SCENARIOS = [
    ("null (no prompt effect)", 0.25, 0.00, 0.65, 0.00),
    ("full interaction, +10pp", 0.25, 0.10, 0.65, 0.00),
    ("full interaction, +15pp", 0.25, 0.15, 0.65, 0.00),
    ("full interaction, +20pp", 0.25, 0.20, 0.65, 0.00),
    ("half interaction, +15pp weak / +7.5pp strong", 0.25, 0.15, 0.65, 0.075),
    ("half interaction, +20pp weak / +10pp strong", 0.25, 0.20, 0.65, 0.10),
]

# H2 (panel) scenarios: (label, self-ensemble recall, panel recall)
PANEL_SCENARIOS = [
    ("null (+0pp)", 0.60, 0.60),
    ("+10pp", 0.60, 0.70),
    ("+15pp", 0.60, 0.75),
]
# rho = how structured the panel advantage is (0 = noise-like, 1 = superset)
RHO_GRID = [0.0, 0.3, 0.6, 0.9]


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


def prompt_power(n_bugs, scenario, n_sims, rng, calib_rng):
    """H3: weak-tier main effect and prompt x tier interaction."""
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


def panel_power(n_bugs, p_self, p_panel, rho, n_sims, rng):
    """H2: McNemar power for panel vs. self-ensemble under a Gaussian copula
    with exact marginals (p_self, p_panel) and correlation rho."""
    t_self = stats.norm.ppf(1.0 - p_self)
    t_panel = stats.norm.ppf(1.0 - p_panel)
    shared = np.sqrt(rho) * rng.standard_normal((n_sims, n_bugs))
    indep = np.sqrt(1.0 - rho)
    self_find = (shared + indep * rng.standard_normal((n_sims, n_bugs))) > t_self
    panel_find = (shared + indep * rng.standard_normal((n_sims, n_bugs))) > t_panel
    b = (panel_find & ~self_find).sum(axis=1)   # panel-only
    c = (~panel_find & self_find).sum(axis=1)   # self-only
    n_disc = b + c
    # Exact McNemar: two-sided binomial on discordant pairs.
    p = np.minimum(1.0, 2.0 * stats.binom.cdf(np.minimum(b, c), n_disc, 0.5))
    p = np.where(n_disc == 0, 1.0, p)
    return float((p < ALPHA).mean())


def panel_discordance(p_self, p_panel, rho, rng, n=2_000_000):
    """Per-bug discordance the McNemar test actually consumes, given the
    copula (p_self, p_panel, latent rho). Returns (panel_only, self_only,
    total) as probabilities — N-independent, observable, unlike rho."""
    t_self = stats.norm.ppf(1.0 - p_self)
    t_panel = stats.norm.ppf(1.0 - p_panel)
    shared = np.sqrt(rho) * rng.standard_normal(n)
    indep = np.sqrt(1.0 - rho)
    self_find = (shared + indep * rng.standard_normal(n)) > t_self
    panel_find = (shared + indep * rng.standard_normal(n)) > t_panel
    panel_only = float((panel_find & ~self_find).mean())
    self_only = float((~panel_find & self_find).mean())
    return panel_only, self_only, panel_only + self_only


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
            "models_per_tier": MODELS_PER_TIER, "rho_grid": RHO_GRID,
        },
        "h3_prompt": [], "h2_panel": [],
    }

    print(f"# Power simulation ({args.sims} sims/cell, alpha={ALPHA}, "
          f"sigma_bug={SIGMA_BUG}, sigma_model={SIGMA_MODEL})\n")

    print("## H3 — prompt effect (2x2 prompt x tier; weak base 25%, strong 65%)\n")
    print("| scenario | metric | " + " | ".join(f"N={n}" for n in N_GRID) + " |")
    print("|---|---|" + "---|" * len(N_GRID))
    for sc in PROMPT_SCENARIOS:
        rows = {"interaction": [], "weak_main": []}
        for n in N_GRID:
            r = prompt_power(n, sc, args.sims, rng, calib_rng)
            rows["interaction"].append(r["interaction"])
            rows["weak_main"].append(r["weak_main"])
            results["h3_prompt"].append({"scenario": sc[0], "n_bugs": n, **r})
        for metric, vals in rows.items():
            cells = " | ".join(f"{v:.2f}" for v in vals)
            print(f"| {sc[0]} | {metric} | {cells} |")
    print()

    print("## H2 — diversity / panel effect (McNemar; sweeping latent rho)\n")
    print("rho = latent copula correlation (NOT observed binary correlation).")
    print("disc = per-bug discordance Pr(panel-only)+Pr(self-only), what McNemar uses.\n")
    print("| gap | rho | disc | " + " | ".join(f"N={n}" for n in N_GRID) + " |")
    print("|---|---|---|" + "---|" * len(N_GRID))
    for label, p_self, p_panel in PANEL_SCENARIOS:
        for rho in RHO_GRID:
            panel_only, self_only, disc = panel_discordance(
                p_self, p_panel, rho, rng)
            vals = []
            for n in N_GRID:
                pw = panel_power(n, p_self, p_panel, rho, args.sims, rng)
                vals.append(pw)
                results["h2_panel"].append({
                    "scenario": label, "rho": rho, "n_bugs": n, "power": pw,
                    "discordance": disc, "panel_only": panel_only,
                    "self_only": self_only,
                })
            print(f"| {label} | {rho:.1f} | {disc:.2f} | "
                  + " | ".join(f"{v:.2f}" for v in vals) + " |")

    out = Path(__file__).parent / "power_sim_results.json"
    out.write_text(json.dumps(results, indent=2) + "\n")
    print(f"\nResults written to {out}")


if __name__ == "__main__":
    main()
