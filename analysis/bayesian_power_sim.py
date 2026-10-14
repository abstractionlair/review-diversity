"""Design simulation for the H3 (point-don't-explain) conditional Bayesian
analysis: how precisely a corpus of N bugs pins down the prompt effect.

Revised 2026-10-14. The earlier version (git history before this date) used
a Normal(0, 1) prior evaluated on a grid and hand-set world spreads
(sigma_bug 1.2, sigma_model 0.5); it reported "0.87 at N=50" for a scenario
whose true per-cell odds ratio was about 2.46. This version:

  * uses the standard LOGISTIC prior on delta (= uniform on sigma(delta), the
    probability that point wins a split), which is conjugate: the posterior
    on sigma(delta) is Beta(w+1, n-w+1) and the posterior on delta is its
    logit, with closed-form mean psi(w+1) - psi(n-w+1) and standard deviation
    sqrt(psi'(w+1) + psi'(n-w+1));
  * takes the world spreads from the elicitation of 2026-10-14 ("strong
    model 3x weak, easy bug 10x hard", representative points at +/-2 sd, so
    sd = ln(ratio)/4): sigma_model 0.275, sigma_bug 0.576;
  * reports posterior standard deviation and 95% interval width alongside
    the declaration-rule powers, because the width is the design quantity
    (it depends almost only on the number of split cells);
  * runs TWO effect scenarios, because which one the design targets is an
    open decision: (A) a true per-cell odds ratio of exactly 2, and (B) the
    plan's "+15pp of marginal recall" (25% explain -> 40% point), which under
    the world model is a per-cell odds ratio above 2.

The world model (the same as analysis/power_sim.py's H3 model)
--------------------------------------------------------------
    catch ~ Bernoulli( sigmoid( mu[prompt] - difficulty[bug] + skill[model] ) )
    difficulty[bug]  ~ Normal(0, sigma_bug^2)
    skill[model]     ~ Normal(0, sigma_model^2)
    mu[point] = mu[explain] + delta
mu[explain] is calibrated so the marginal explain recall equals `base`.

The analysis (conditional; see docs/notes/h3-bayesian.md)
----------------------------------------------------------
Only cells where the two prompts disagree carry information about delta
without a model of the baselines. With n such cells and w point-wins,
    w ~ Binomial(n, sigma(delta)),
and under the logistic prior the posterior is as above. The baselines are
conditioned away, not integrated away (the 2026-10-01 check showed that a
flat-prior marginalization neither converges nor reproduces this rule).

Declaration rules reported (for continuity with the post-2 draft; still an
open choice): "direction" = the 95% central credible interval for e^delta
excludes 1; "effect" = posterior median e^delta >= 2; "and" = both. The
"effect" rule sits at its own boundary in scenario A and so stays near 0.5
however large N grows; that is a property of the rule, not a defect of the
data.

Usage: python3 analysis/bayesian_power_sim.py [--sims N] [--seed S]
         [--prior logistic|normal] [--prior-sd S] [--sigma-bug X]
         [--sigma-model Y] [--n-models K] [--base P] [--true-or R]
         [--point-recall P]
`--prior normal --prior-sd 1.0 --sigma-bug 1.2 --sigma-model 0.5`
reproduces the pre-2026-10-14 scenario-B numbers.
Writes analysis/bayesian_power_sim_results.json and prints markdown tables.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.special import digamma, log_expit, polygamma
from scipy.stats import beta as beta_dist

from power_sim import sigmoid, calibrate_mu

N_GRID = [30, 50, 80, 100, 150, 200]
BASE_RECALL = 0.25
POINT_RECALL = 0.40    # scenario B: +15pp of marginal recall
TRUE_OR = 2.0          # scenario A: true per-cell odds ratio
SIGMA_BUG = 0.576      # elicited: easy bug 10x hard, +/-2 sd -> ln(10)/4
SIGMA_MODEL = 0.275    # elicited: strong model 3x weak, +/-2 sd -> ln(3)/4
N_MODELS = 3
BIG_ENOUGH_OR = 2.0
CI_MASS = 0.95
PRIOR_SD_DEFAULT = 1.0           # only for --prior normal
GRID = np.linspace(-9.0, 9.0, 3601)   # only for --prior normal
BATCH = 500


def simulate_cells(n_bugs, n_sims, rng, calib_rng, sigma_bug, sigma_model,
                   n_models, base, delta=None, point=None):
    """Draw n_sims corpora. Exactly one of `delta` (true per-cell log-odds
    effect) or `point` (target marginal point recall) must be given.
    Returns (n, w, true_delta): split counts, point-win counts, and the
    per-cell log-odds effect actually simulated."""
    if (delta is None) == (point is None):
        raise ValueError("give exactly one of delta or point")
    noise_sd = np.hypot(sigma_bug, sigma_model)
    mu0 = calibrate_mu(base, noise_sd, calib_rng)
    mu1 = mu0 + delta if delta is not None else calibrate_mu(point, noise_sd, calib_rng)
    difficulty = rng.standard_normal((n_sims, n_bugs, 1)) * sigma_bug
    skill = rng.standard_normal((n_sims, 1, n_models)) * sigma_model
    y0 = rng.random((n_sims, n_bugs, n_models)) < sigmoid(mu0 - difficulty + skill)
    y1 = rng.random((n_sims, n_bugs, n_models)) < sigmoid(mu1 - difficulty + skill)
    split = y0 != y1
    n = split.sum(axis=(1, 2))
    w = (split & y1).sum(axis=(1, 2))
    return n, w, float(mu1 - mu0)


def posterior_logistic(n, w):
    """Posterior of delta under the standard logistic prior (uniform on
    sigma(delta)): logit of Beta(w+1, n-w+1). Returns lo, med, hi (95%
    central interval and median, on the log-odds scale), mean, sd."""
    n = np.asarray(n, dtype=float)
    w = np.asarray(w, dtype=float)
    a, b = w + 1.0, n - w + 1.0
    q = (1.0 - CI_MASS) / 2.0
    lo_p, med_p, hi_p = (beta_dist.ppf(x, a, b) for x in (q, 0.5, 1.0 - q))
    logit = lambda p: np.log(p) - np.log1p(-p)
    mean = digamma(a) - digamma(b)
    sd = np.sqrt(polygamma(1, a) + polygamma(1, b))
    return logit(lo_p), logit(med_p), logit(hi_p), mean, sd


def posterior_normal(n, w, prior_sd):
    """Grid posterior under a Normal(0, prior_sd^2) prior (pre-2026-10-14
    analysis), kept for reproducibility. Same return shape as above."""
    n = np.asarray(n)
    w = np.asarray(w)
    log_prior = -0.5 * (GRID / prior_sd) ** 2
    log_sig = log_expit(GRID)
    log_1msig = log_expit(-GRID)
    out = [np.empty(len(n)) for _ in range(5)]
    q = (1.0 - CI_MASS) / 2.0
    for start in range(0, len(n), BATCH):
        end = min(start + BATCH, len(n))
        nb, wb = n[start:end], w[start:end]
        log_post = (log_prior[None, :] + wb[:, None] * log_sig[None, :]
                    + (nb - wb)[:, None] * log_1msig[None, :])
        log_post -= log_post.max(axis=1, keepdims=True)
        post = np.exp(log_post)
        post /= post.sum(axis=1, keepdims=True)
        cdf = np.cumsum(post, axis=1)
        out[0][start:end] = GRID[(cdf >= q).argmax(axis=1)]
        out[1][start:end] = GRID[(cdf >= 0.5).argmax(axis=1)]
        out[2][start:end] = GRID[(cdf >= 1.0 - q).argmax(axis=1)]
        mean = (post * GRID[None, :]).sum(axis=1)
        out[3][start:end] = mean
        out[4][start:end] = np.sqrt((post * (GRID[None, :] - mean[:, None]) ** 2).sum(axis=1))
    return tuple(out)


def summarize(n, w, true_delta, prior, prior_sd):
    if prior == "logistic":
        lo, med, hi, mean, sd = posterior_logistic(n, w)
    else:
        lo, med, hi, mean, sd = posterior_normal(n, w, prior_sd)
    direction = (lo > 0.0) | (hi < 0.0)
    big_enough = np.exp(med) >= BIG_ENOUGH_OR
    return {
        "power_direction": float(direction.mean()),
        "power_effect": float(big_enough.mean()),
        "power_and": float((direction & big_enough).mean()),
        "mean_n_split": float(np.mean(n)),
        "mean_w": float(np.mean(w)),
        "true_delta": true_delta,
        "true_or": float(np.exp(true_delta)),
        "post_sd_median": float(np.median(sd)),
        "post_mean_median": float(np.median(mean)),
        "ci_width_median": float(np.median(hi - lo)),
        "effect_in_sd_units": float(true_delta / np.median(sd)) if np.median(sd) > 0 else float("nan"),
    }


def run_scenario(args, rng, calib_rng, **effect):
    rows = []
    for n_bugs in N_GRID:
        n, w, true_delta = simulate_cells(
            n_bugs, args.sims, rng, calib_rng, args.sigma_bug, args.sigma_model,
            args.n_models, args.base, **effect)
        rows.append({"n_bugs": n_bugs, **summarize(n, w, true_delta, args.prior, args.prior_sd)})
    return rows


def print_table(title, rows):
    print(f"## {title}\n")
    print("| N | split cells | posterior sd of delta | 95% width (log-odds) "
          "| effect / sd | power_direction | power_effect (median>=2) | power_AND | true OR |")
    print("|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['n_bugs']} | {r['mean_n_split']:.0f} | {r['post_sd_median']:.3f} "
              f"| {r['ci_width_median']:.2f} | {r['effect_in_sd_units']:.1f} "
              f"| {r['power_direction']:.3f} | {r['power_effect']:.3f} "
              f"| {r['power_and']:.3f} | {r['true_or']:.2f} |")
    print()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sims", type=int, default=4000)
    ap.add_argument("--seed", type=int, default=20260610)
    ap.add_argument("--prior", choices=["logistic", "normal"], default="logistic")
    ap.add_argument("--prior-sd", type=float, default=PRIOR_SD_DEFAULT,
                    help="only used with --prior normal")
    ap.add_argument("--sigma-bug", type=float, default=SIGMA_BUG)
    ap.add_argument("--sigma-model", type=float, default=SIGMA_MODEL)
    ap.add_argument("--n-models", type=int, default=N_MODELS)
    ap.add_argument("--base", type=float, default=BASE_RECALL)
    ap.add_argument("--true-or", type=float, default=TRUE_OR)
    ap.add_argument("--point-recall", type=float, default=POINT_RECALL)
    args = ap.parse_args()

    rng = np.random.default_rng(args.seed)
    calib_rng = np.random.default_rng(args.seed + 1)

    prior_desc = ("standard logistic (uniform on sigma(delta))" if args.prior == "logistic"
                  else f"Normal(0, {args.prior_sd}^2) on delta")
    print(f"# H3 conditional Bayesian design simulation\n")
    print(f"{args.sims} sims/cell, seed {args.seed}; prior {prior_desc}; world: "
          f"sigma_bug {args.sigma_bug}, sigma_model {args.sigma_model}, "
          f"{args.n_models} models, explain recall {args.base}\n")

    n, w, td = simulate_cells(50, args.sims, rng, calib_rng, args.sigma_bug,
                              args.sigma_model, args.n_models, args.base, delta=0.0)
    null = summarize(n, w, td, args.prior, args.prior_sd)
    print(f"Null check (delta=0, N=50): power_direction={null['power_direction']:.3f} "
          f"(expect ~0.05 for a symmetric 95% interval)\n")

    scen_a = run_scenario(args, rng, calib_rng, delta=float(np.log(args.true_or)))
    print_table(f"Scenario A: true per-cell odds ratio {args.true_or}", scen_a)
    scen_b = run_scenario(args, rng, calib_rng, point=args.point_recall)
    print_table(f"Scenario B: marginal recall {args.base:.0%} -> {args.point_recall:.0%}", scen_b)

    results = {
        "params": {
            "sims": args.sims, "seed": args.seed, "prior": args.prior,
            "prior_sd": args.prior_sd if args.prior == "normal" else None,
            "sigma_bug": args.sigma_bug, "sigma_model": args.sigma_model,
            "n_models": args.n_models, "base_recall": args.base,
            "true_or_scenario_a": args.true_or, "point_recall_scenario_b": args.point_recall,
            "big_enough_or": BIG_ENOUGH_OR, "ci_mass": CI_MASS,
        },
        "null_check": null,
        "scenario_a_per_cell_or": scen_a,
        "scenario_b_marginal_recall": scen_b,
    }
    out = Path(__file__).parent / "bayesian_power_sim_results.json"
    out.write_text(json.dumps(results, indent=2) + "\n")
    print(f"Results written to {out}")


if __name__ == "__main__":
    main()
