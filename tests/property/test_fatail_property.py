"""Hypothesis property tests for fattail-sim."""

from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st

from fattail_sim import (
    compute_roche_org_limit_raw,
    simulate_fatail_runway_raw,
)


@given(
    st.floats(min_value=10_000.0, max_value=500_000.0, allow_nan=False, allow_infinity=False),
    st.integers(min_value=1, max_value=50),
)
def test_simulation_tail_ordering_and_bounds(cash: float, seed: int) -> None:
    res = simulate_fatail_runway_raw(
        cash, 5_000.0, months=6, simulations=100, seed=seed, backend="python"
    )
    assert 0.0 <= res["survival_probability"] <= 1.0
    assert res["cvar_99_cash"] <= res["var_95_cash"] <= res["median_final_cash"]


@given(st.integers(min_value=1, max_value=200), st.integers(min_value=1, max_value=8))
def test_roche_velocity_retention_bounds(headcount: int, layers: int) -> None:
    res = compute_roche_org_limit_raw(headcount, management_layers=layers, backend="python")
    assert 0.05 <= res["velocity_retention"] <= 1.0
    assert res["roche_headcount_limit"] >= 5
