"""Deterministic mutation tests for fat-tail-crisis-sim."""
from __future__ import annotations

from fat_tail_crisis_sim import (
    compute_roche_org_limit_raw,
    simulate_fatail_runway_raw,
)


def test_mutation_low_cash_triggers_ruin_risk() -> None:
    safe = simulate_fatail_runway_raw(200_000.0, 5_000.0, months=12, simulations=100, seed=7)
    ruin = simulate_fatail_runway_raw(20_000.0, 5_000.0, months=12, simulations=100, seed=7)
    assert safe["survival_probability"] > ruin["survival_probability"]
    assert ruin["status"] == "ruin_risk"


def test_mutation_excess_headcount_triggers_roche_disruption() -> None:
    small = compute_roche_org_limit_raw(10, management_layers=2, coupling_density=0.35)
    bloated = compute_roche_org_limit_raw(120, management_layers=6, coupling_density=0.7)
    assert small["status"] == "coherent"
    assert bloated["status"] == "roche_disruption"
