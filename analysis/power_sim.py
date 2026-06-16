"""Pre-collection power simulation for corpus sizing.

Run before any data collection to decide corpus size (PLAN.md phase 1) and
to fix the claim structure. No API calls; pure Monte Carlo. Seeded and
committed so the result is reproducible provenance for the writeup.

Hypotheses use the post's numbering:
  H2 = diversity bonus (panel of k models vs. k samples of one model).
  H3 = point-don't-explain (weak-tier prompt effect; main effect + the
       prompt x tier interaction kept only as an optional bonus).
(H1, author-reviewer independence, has no data path until the factory arm
exists and is not simulated here.)

Both simulations are existence proofs: they show there is a plausible state
of the world in which the planned experiment detects the effect at a
feasible corpus size, and they name the one assumption that, if the real
world is worse on that axis, breaks it. They are not robustness studies.

Generative models
-----------------
PROMPT effect (H3) — per-review detection is Bernoulli on a logit scale
with crossed random effects:

    logit P(catch) = mu[tier, prompt] - u_bug + v_model
    u_bug   ~ N(0, sigma_bug^2)     bug difficulty (shared -> within-bug corr;
                                    higher = harder, so it enters negatively)
    v_model ~ N(0, sigma_model^2)   per-model skill within a tier

Intercepts mu are calibrated numerically so the *marginal* recall of each
(tier, prompt) cell matches the scenario target; effect sizes are in
percentage points of marginal recall.

PANEL effect (H2) — a mechanistic diversity model. There are N_TYPES
classes of bug (equally frequent). Each model gets a random profile over
types, p[m, t] = its chance of catching a type-t bug in one review. The
profile is then RESCALED so every model has the same unconditional
single-review recall q = mean_t p[m, t]. That normalization is the whole
point: all models are equally *capable*, they just differ in *what* they
are good at, so any panel advantage is pure diversity, not capability.

    a[m, t] ~ N(0, dispersion^2)            raw affinity for type t
    p[m, t] = sigmoid(offset[m] + a[m, t])  offset solved per model so
                                            mean_t p[m, t] == q exactly

- Self-ensemble: model 0, run k times (k independent reviews of each bug).
- Panel: the k pooled models, one review each.
Both spend the same compute (k reviews); both have the same per-review
recall q. A bug of type t is found if any review in the setup finds it:

    P_self(t)  = 1 - (1 - p[0, t])^k          repetition of one profile
    P_panel(t) = 1 - prod_m (1 - p[m, t])     union of k distinct profiles

dispersion is the dial. dispersion->0: flat profiles, every model equally
good at everything, panel == self, no diversity bonus. dispersion large:
spiky profiles, each model good at a few types and blind elsewhere; the
panel covers the union while the self-ensemble wastes its repeats on its
own blind spots. The diversity gap p_panel - p_self is therefore an
*output* of how specialized the roster is, not a number we dial in. We
sweep dispersion and report the induced gap and discordance.

Two assumptions lean conservative for H2: repeated reviews of one model are
drawn independently given its profile (real repeats share blind spots, so
the self-ensemble would be weaker, the gap larger), and distinct models'
profiles are drawn independently (if real models share blind spots the
effective dispersion is lower -- which is exactly the low end of the
sweep). The real experiment's control is the *best* model, carrying a
capability edge this model normalizes away; the sim isolates the diversity
term.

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

# H2 (panel) model parameters.
N_TYPES = 8         # classes of bug (equally frequent)
Q_SINGLE = 0.20     # uniform single-review recall every model is rescaled to
PANEL_K = 4         # panel members = self-ensemble samples (matched compute)
POOL_M = 4          # model pool; panel = whole pool, self = model 0
# dispersion = logit-scale SD of per-model affinity across bug types; the one
# diversity dial (0 = no specialization -> no bonus; large = spiky profiles).
DISPERSION_GRID = [0.0, 1.0, 2.0, 3.0]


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
    difficulty = rng.standard_normal((n_sims, n_bugs, 1, 1, 1)) * SIGMA_BUG
    skill = rng.standard_normal((n_sims, 1, 2, MODELS_PER_TIER, 1)) * SIGMA_MODEL
    # difficulty lowers the catch probability; skill raises it (both mean-zero,
    # so the sign on difficulty is cosmetic for the result but reads correctly)
    logit = mu[None, None, :, None, :] - difficulty + skill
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


def make_profiles(n_sims, dispersion, rng, n_types=N_TYPES, pool=POOL_M,
                  q=Q_SINGLE):
    """Per-model affinity profiles, each rescaled to single-review recall q.

    Returns p of shape (n_sims, pool, n_types), values in [0, 1] with
    mean over types == q for every (sim, model). offset is solved by
    vectorized bisection so the normalization is exact and capability is
    held equal across models — only the *shape* of competence varies."""
    a = rng.standard_normal((n_sims, pool, n_types)) * dispersion
    lo = np.full((n_sims, pool), -20.0)
    hi = np.full((n_sims, pool), 20.0)
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        too_low = sigmoid(mid[..., None] + a).mean(axis=2) < q
        lo = np.where(too_low, mid, lo)
        hi = np.where(too_low, hi, mid)
    offset = 0.5 * (lo + hi)
    return sigmoid(offset[..., None] + a)


def panel_power(n_bugs, dispersion, n_sims, rng, n_types=N_TYPES,
                pool=POOL_M, k=PANEL_K, q=Q_SINGLE):
    """H2: McNemar power for a k-model panel vs. one model run k times, with
    capability normalized away so the gap is pure diversity."""
    p = make_profiles(n_sims, dispersion, rng, n_types, pool, q)
    types = rng.integers(0, n_types, size=(n_sims, n_bugs))
    sim = np.arange(n_sims)[:, None]
    # self-ensemble: model 0, k independent reviews of each bug
    p_self_bug = p[sim, 0, types]                          # (n_sims, n_bugs)
    self_find = (rng.random((n_sims, k, n_bugs))
                 < p_self_bug[:, None, :]).any(axis=1)
    # panel: models 0..k-1, one review each
    members = np.arange(k)
    p_panel_bug = p[sim[:, :, None], members[None, :, None],
                    types[:, None, :]]                     # (n_sims, k, n_bugs)
    panel_find = (rng.random((n_sims, k, n_bugs)) < p_panel_bug).any(axis=1)
    b = (panel_find & ~self_find).sum(axis=1)   # panel-only
    c = (~panel_find & self_find).sum(axis=1)   # self-only
    n_disc = b + c
    # Exact McNemar: two-sided binomial on discordant pairs.
    p_val = np.minimum(1.0, 2.0 * stats.binom.cdf(np.minimum(b, c), n_disc, 0.5))
    p_val = np.where(n_disc == 0, 1.0, p_val)
    return float((p_val < ALPHA).mean())


def panel_summary(dispersion, rng, n_sims=200_000, n_types=N_TYPES,
                  pool=POOL_M, k=PANEL_K, q=Q_SINGLE):
    """Induced quantities for a dispersion level: ensemble recalls, the
    diversity gap, and the per-bug discordance McNemar consumes. All are
    averages over the random profile draws; N-independent and observable."""
    p = make_profiles(n_sims, dispersion, rng, n_types, pool, q)
    P_self = 1.0 - (1.0 - p[:, 0, :]) ** k                # (n_sims, n_types)
    P_panel = 1.0 - np.prod(1.0 - p[:, :k, :], axis=1)    # (n_sims, n_types)
    p_self = float(P_self.mean())
    p_panel = float(P_panel.mean())
    # given profile + type, panel and self outcomes are independent draws
    panel_only = float((P_panel * (1.0 - P_self)).mean())
    self_only = float(((1.0 - P_panel) * P_self).mean())
    return {
        "p_self": p_self, "p_panel": p_panel, "gap": p_panel - p_self,
        "panel_only": panel_only, "self_only": self_only,
        "discordance": panel_only + self_only,
    }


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
            "n_types": N_TYPES, "q_single": Q_SINGLE, "panel_k": PANEL_K,
            "pool_m": POOL_M, "dispersion_grid": DISPERSION_GRID,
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

    print(f"## H2 — diversity / panel effect (McNemar; {POOL_M} models, "
          f"k={PANEL_K}, {N_TYPES} bug types, single-review recall "
          f"q={Q_SINGLE})\n")
    print("dispersion = how specialized each model is (the one diversity dial);")
    print("gap = induced p_panel - p_self; disc = per-bug discordance "
          "Pr(panel-only)+Pr(self-only), what McNemar uses.\n")
    print("| dispersion | p_self | p_panel | gap | disc | "
          + " | ".join(f"N={n}" for n in N_GRID) + " |")
    print("|---|---|---|---|---|" + "---|" * len(N_GRID))
    for disp in DISPERSION_GRID:
        s = panel_summary(disp, rng)
        vals = []
        for n in N_GRID:
            pw = panel_power(n, disp, args.sims, rng)
            vals.append(pw)
            results["h2_panel"].append({
                "dispersion": disp, "n_bugs": n, "power": pw, **s,
            })
        print(f"| {disp:.1f} | {s['p_self']:.2f} | {s['p_panel']:.2f} | "
              f"{s['gap']:+.2f} | {s['discordance']:.2f} | "
              + " | ".join(f"{v:.2f}" for v in vals) + " |")

    out = Path(__file__).parent / "power_sim_results.json"
    out.write_text(json.dumps(results, indent=2) + "\n")
    print(f"\nResults written to {out}")


if __name__ == "__main__":
    main()
