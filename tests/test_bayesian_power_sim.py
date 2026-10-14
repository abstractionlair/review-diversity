"""Checks for analysis/bayesian_power_sim.py: the closed-form posterior under
the logistic prior, and the simulator's bookkeeping."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))

import bayesian_power_sim as bps  # noqa: E402


def test_logistic_posterior_matches_monte_carlo():
    """Posterior of delta = logit of Beta(w+1, n-w+1): closed-form mean, sd
    and quantiles agree with a large Monte Carlo draw."""
    n, w = 62, 41
    rng = np.random.default_rng(0)
    p = rng.beta(w + 1, n - w + 1, size=2_000_000)
    d = np.log(p) - np.log1p(-p)
    lo, med, hi, mean, sd = bps.posterior_logistic(np.array([n]), np.array([w]))
    assert abs(mean[0] - d.mean()) < 3e-3
    assert abs(sd[0] - d.std()) < 3e-3
    assert abs(lo[0] - np.quantile(d, 0.025)) < 5e-3
    assert abs(med[0] - np.median(d)) < 3e-3
    assert abs(hi[0] - np.quantile(d, 0.975)) < 5e-3


def test_logistic_posterior_sd_approximation():
    """sd ~= sqrt(1/w + 1/(n-w)) for moderate counts."""
    _, _, _, _, sd = bps.posterior_logistic(np.array([124]), np.array([83]))
    assert abs(sd[0] - math.sqrt(1 / 83 + 1 / 41)) < 0.01


def test_normal_prior_grid_agrees_with_logistic_for_wide_prior():
    """With a very wide normal prior the grid posterior and the closed form
    should nearly coincide."""
    n, w = np.array([99]), np.array([66])
    lo_l, med_l, hi_l, mean_l, sd_l = bps.posterior_logistic(n, w)
    lo_n, med_n, hi_n, mean_n, sd_n = bps.posterior_normal(n, w, prior_sd=50.0)
    assert abs(med_l[0] - med_n[0]) < 0.02
    assert abs(sd_l[0] - sd_n[0]) < 0.02
    assert abs((hi_l[0] - lo_l[0]) - (hi_n[0] - lo_n[0])) < 0.05


def test_simulate_cells_bookkeeping():
    rng = np.random.default_rng(1)
    calib = np.random.default_rng(2)
    n, w, td = bps.simulate_cells(40, 200, rng, calib, 0.576, 0.275, 3, 0.25,
                                  delta=math.log(2))
    assert n.shape == (200,) and w.shape == (200,)
    assert np.all(w <= n) and np.all(n <= 40 * 3)
    assert abs(td - math.log(2)) < 1e-12
    # point should win about sigma(ln 2) = 2/3 of splits
    assert abs(w.sum() / n.sum() - 2 / 3) < 0.05


def test_simulate_cells_requires_exactly_one_effect_spec():
    rng = np.random.default_rng(1)
    calib = np.random.default_rng(2)
    with pytest.raises(ValueError):
        bps.simulate_cells(10, 5, rng, calib, 0.5, 0.3, 3, 0.25)
    with pytest.raises(ValueError):
        bps.simulate_cells(10, 5, rng, calib, 0.5, 0.3, 3, 0.25, delta=0.1, point=0.4)


def test_null_effect_direction_rate_is_near_five_percent():
    rng = np.random.default_rng(3)
    calib = np.random.default_rng(4)
    n, w, td = bps.simulate_cells(50, 3000, rng, calib, 0.576, 0.275, 3, 0.25, delta=0.0)
    r = bps.summarize(n, w, td, "logistic", None)
    assert 0.02 < r["power_direction"] < 0.09
