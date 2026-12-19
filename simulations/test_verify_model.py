"""Pytest suite verifying invariants and counterfactual dynamics of the grey-zone ABM."""

import numpy as np
import pytest

from verify_model import (
    COLLAPSE_THRESHOLD,
    POLICIES,
    SimParams,
    parameter_sweep,
    resolve_dilemma_deterministic,
    run_simulation,
)


def test_bounds_and_conservation():
    params = SimParams(info_shock=0.14, capture_rate=0.15, damping=0.06, ticks=80)
    out = run_simulation(params, POLICIES["baseline"])
    assert np.all((out["legitimacy"] >= 0.0) & (out["legitimacy"] <= 1.0))
    assert np.all((out["capture"] >= 0.0) & (out["capture"] <= 1.0))
    assert np.all((out["polarization"] >= 0.0) & (out["polarization"] <= 1.0))
    assert float(out["max_pool_error"][0]) < 1e-10


def test_determinism_replay():
    params = SimParams(info_shock=0.11, capture_rate=0.09, damping=0.08, seed=42)
    out1 = run_simulation(params, POLICIES["transparency_audit"])
    out2 = run_simulation(params, POLICIES["transparency_audit"])
    np.testing.assert_allclose(out1["legitimacy"], out2["legitimacy"])
    np.testing.assert_allclose(out1["polarization"], out2["polarization"])
    np.testing.assert_allclose(out1["capture"], out2["capture"])


def test_monotonicity_in_info_shock():
    low = run_simulation(SimParams(info_shock=0.04, capture_rate=0.10, damping=0.085), POLICIES["baseline"])
    high = run_simulation(SimParams(info_shock=0.18, capture_rate=0.10, damping=0.085), POLICIES["baseline"])
    assert float(np.mean(high["legitimacy"][-1])) <= float(np.mean(low["legitimacy"][-1]))
    assert float(np.mean(high["polarization"][-1])) >= float(np.mean(low["polarization"][-1]))


def test_combined_defense_improves_survival():
    info_grid = np.linspace(0.02, 0.20, 7)
    cap_grid = np.linspace(0.02, 0.20, 7)
    mat_base = parameter_sweep(info_grid, cap_grid, damping=0.085, policy=POLICIES["baseline"])
    mat_comb = parameter_sweep(info_grid, cap_grid, damping=0.085, policy=POLICIES["combined_defense"])
    assert float(np.mean(mat_comb >= COLLAPSE_THRESHOLD)) >= float(np.mean(mat_base >= COLLAPSE_THRESHOLD))
    assert float(np.mean(mat_comb)) > float(np.mean(mat_base))


def test_dilemma_resolver_tie_breaking():
    assert resolve_dilemma_deterministic([(5, 1.0), (2, 1.0), (9, 0.5)]) == (2, 1.0)
    assert resolve_dilemma_deterministic([(1, 0.5), (3, 2.0), (2, 2.0)]) == (2, 2.0)
    with pytest.raises(ValueError):
        resolve_dilemma_deterministic([])
