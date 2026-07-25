"""Power simulation for the H3 Bayesian counting rule (post 2 of the planned
series; draft kept in private working notes).

The frequentist power sim (analysis/power_sim.py) reports 0.87 at N=50 for
a paired t-test on the +15pp scenario. Post 2 carries that number over for
the Bayesian counting rule too, flagged as unverified:

    [FLAG] the 0.87-at-N=50 figure is carried over from the verified
    frequentist sim (analysis/power_sim.py, +15pp row); the Bayesian
    counting-rule version has NOT been separately simulated yet.

This script runs that simulation. It reuses the exact H3 generative model
from power_sim.py (same sigma_bug, sigma_model, N_MODELS, same calibrated
marginal recalls) so the comparison is apples to apples -- only the test
statistic changes, from a paired t-test on per-bug contrasts to the
counting rule the post series derives (derivation in private working notes):

    p(delta_bar | D) ~ p(delta_bar) * sigma(delta_bar)^w * (1-sigma(delta_bar))^(n-w)

where n is the number of (model, bug) cells that "split" (the two prompts
disagreed) and w is how many of those splits point-only won. Prior on
delta_bar is Normal(0, 1), the post's stated width.

Declaration rule, from the post's [FLAG]-marked precommitment block
("What I'm precommitting to"):

  - "direction established": the 95% central credible interval for
    e^delta_bar lies entirely above 1 (or entirely below).
  - "big enough to matter": the posterior median of e^delta_bar is >= 2.

The post states these as two separate bright lines, not one combined
criterion -- it is not decided whether "the precommitted criterion" in the
power paragraph means one, the other, or their conjunction. This script
reports all three: power_direction (CI excludes 1 alone), power_effect
(median >= 2 alone), and power_and (both at once -- the literal analogue
of "reject null AND meets the minimum effect size", the reading used for
the single headline number).

Asymmetry worth knowing about: power_effect evaluated at a true odds ratio
sitting exactly on the "big enough" line behaves nothing like a
significance test. A CI-excludes-1 criterion has power -> 1 as N grows for
any nonzero true effect. A fixed-threshold criterion (median >= 2)
evaluated AT that threshold does not: as N grows the posterior
concentrates on the true value and the median clears 2 only about half the
time, however large the corpus. A diagnostic walkthrough (private working notes) confirms this
(power_effect pinned near ~0.47-0.50
from N=50 out to N=2000 when the true per-cell OR is pinned exactly at 2).

Homogeneous-effect note: power_sim.py's H3 generative model already gives
every (model, bug) cell the same log-odds difference between prompts (mu1
- mu0; the difficulty and skill terms are additive nuisance that cancel in
the difference). That matches the "simplest" counting rule exactly -- no
beta_m / gamma_b heterogeneity needs to be simulated for this existence
proof, consistent with both the frequentist sim and the post's own
"assume an odds ratio of 2" framing for the power paragraph.

Usage: python3 analysis/bayesian_power_sim.py [--sims N] [--seed S]
                                              [--prior-sd S]
Writes analysis/bayesian_power_sim_results.json and prints markdown tables.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.special import log_expit

from power_sim import sigmoid, calibrate_mu, SIGMA_BUG, SIGMA_MODEL, N_MODELS

N_GRID = [30, 50, 80, 100]
BASE_RECALL = 0.25
POINT_RECALL = 0.40   # +15pp; odds(0.40)/odds(0.25) = (2/3)/(1/3) = 2.0 exactly
                       # -- the post's own arithmetic for the OR-2 threshold.
                       # NOTE: this is the *marginal-probability* odds ratio;
                       # the per-cell log-odds effect actually simulated
                       # (mu1 - mu0) comes out somewhat larger once the
                       # sigma_bug/sigma_model noise convolution is accounted
                       # for -- see the printed "true OR" column.
BIG_ENOUGH_OR = 2.0
CI_MASS = 0.95
PRIOR_SD_DEFAULT = 1.0
GRID = np.linspace(-9.0, 9.0, 3601)   # delta_bar evaluation grid, step 0.005
BATCH = 500                            # sims per batch, bounds memory


def simulate_cells(n_bugs, base, point, n_sims, rng, calib_rng):
    """Draw n_sims replicate corpora under the H3 generative model (same
    structure as power_sim.prompt_power: one read per prompt per (model,
    bug) cell). Returns (n, w, true_delta): split counts, point-win
    counts, and the per-cell log-odds effect actually simulated."""
    noise_sd = np.hypot(SIGMA_BUG, SIGMA_MODEL)
    mu0 = calibrate_mu(base, noise_sd, calib_rng)
    mu1 = calibrate_mu(point, noise_sd, calib_rng)
    difficulty = rng.standard_normal((n_sims, n_bugs, 1)) * SIGMA_BUG
    skill = rng.standard_normal((n_sims, 1, N_MODELS)) * SIGMA_MODEL
    logit0 = mu0 - difficulty + skill
    logit1 = mu1 - difficulty + skill
    y0 = rng.random(logit0.shape) < sigmoid(logit0)
    y1 = rng.random(logit1.shape) < sigmoid(logit1)
    split = y0 != y1
    n = split.sum(axis=(1, 2))
    w = (split & y1).sum(axis=(1, 2))
    return n, w, mu1 - mu0


def posterior_or_quantiles(n, w, prior_sd):
    """Grid posterior for delta_bar under the counting-rule likelihood with
    a Normal(0, prior_sd^2) prior; returns e^delta_bar at the 2.5/50/97.5
    percentiles, batched to bound memory."""
    n = np.asarray(n)
    w = np.asarray(w)
    log_prior = -0.5 * (GRID / prior_sd) ** 2
    log_sig = log_expit(GRID)
    log_1msig = log_expit(-GRID)

    n_sims = len(n)
    lo = np.empty(n_sims)
    med = np.empty(n_sims)
    hi = np.empty(n_sims)
    for start in range(0, n_sims, BATCH):
        end = min(start + BATCH, n_sims)
        nb, wb = n[start:end], w[start:end]
        log_lik = wb[:, None] * log_sig[None, :] + (nb - wb)[:, None] * log_1msig[None, :]
        log_post = log_prior[None, :] + log_lik
        log_post -= log_post.max(axis=1, keepdims=True)
        post = np.exp(log_post)
        post /= post.sum(axis=1, keepdims=True)
        cdf = np.cumsum(post, axis=1)
        lo[start:end] = GRID[(cdf >= 0.025).argmax(axis=1)]
        med[start:end] = GRID[(cdf >= 0.5).argmax(axis=1)]
        hi[start:end] = GRID[(cdf >= 0.975).argmax(axis=1)]
    return np.exp(lo), np.exp(med), np.exp(hi)


def bayesian_power(n_bugs, base, point, n_sims, rng, calib_rng, prior_sd):
    n, w, true_delta = simulate_cells(n_bugs, base, point, n_sims, rng, calib_rng)
    or_lo, or_med, or_hi = posterior_or_quantiles(n, w, prior_sd)
    direction = (or_lo > 1.0) | (or_hi < 1.0)
    big_enough = or_med >= BIG_ENOUGH_OR
    both = direction & big_enough
    return {
        "power_direction": float(direction.mean()),
        "power_effect": float(big_enough.mean()),
        "power_and": float(both.mean()),
        "mean_n_split": float(n.mean()),
        "mean_w": float(w.mean()),
        "true_delta": float(true_delta),
        "true_or": float(np.exp(true_delta)),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sims", type=int, default=4000)
    ap.add_argument("--seed", type=int, default=20260610)
    ap.add_argument("--prior-sd", type=float, default=PRIOR_SD_DEFAULT)
    args = ap.parse_args()

    rng = np.random.default_rng(args.seed)
    calib_rng = np.random.default_rng(args.seed + 1)

    print(f"# Bayesian counting-rule power simulation "
          f"({args.sims} sims/cell, prior sd={args.prior_sd})\n")

    # Type-I sanity check: null effect should send power_direction to ~alpha
    # analogue (~0.05), mirroring the exercise-1 check in
    # the frequentist sim's walkthrough (private working notes).
    null = bayesian_power(50, BASE_RECALL, BASE_RECALL, args.sims, rng,
                           calib_rng, args.prior_sd)
    print(f"Null check (delta=0, N=50): power_direction="
          f"{null['power_direction']:.3f} (expect ~0.025-0.05 for a "
          f"symmetric 95% CI criterion under the null)\n")

    results = {
        "params": {
            "sims": args.sims, "seed": args.seed, "prior_sd": args.prior_sd,
            "base_recall": BASE_RECALL, "point_recall": POINT_RECALL,
            "big_enough_or": BIG_ENOUGH_OR, "ci_mass": CI_MASS,
            "sigma_bug": SIGMA_BUG, "sigma_model": SIGMA_MODEL,
            "n_models": N_MODELS,
        },
        "null_check": null,
        "h3_bayesian": [],
    }

    print("## H3 -- Bayesian counting rule (point-only vs. explain, "
          "+15pp / OR=2 scenario)\n")
    print("| N | power_direction (CI excl. 1) | power_effect (median>=2) "
          "| power_AND (declare success) | mean split cells | mean true OR |")
    print("|---|---|---|---|---|---|")
    for n_bugs in N_GRID:
        r = bayesian_power(n_bugs, BASE_RECALL, POINT_RECALL, args.sims,
                            rng, calib_rng, args.prior_sd)
        results["h3_bayesian"].append({"n_bugs": n_bugs, **r})
        print(f"| {n_bugs} | {r['power_direction']:.3f} | "
              f"{r['power_effect']:.3f} | {r['power_and']:.3f} | "
              f"{r['mean_n_split']:.1f} | {r['true_or']:.3f} |")

    out = Path(__file__).parent / "bayesian_power_sim_results.json"
    out.write_text(json.dumps(results, indent=2) + "\n")
    print(f"\nResults written to {out}")


if __name__ == "__main__":
    main()
