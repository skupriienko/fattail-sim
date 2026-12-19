"""Unit tests for fattail-sim."""

from __future__ import annotations

from fattail_sim import (
    audit_crisis_posture,
    compare_crisis_scenarios,
    compute_roche_org_limit_raw,
    issue_offline_token,
    ping_raw,
    run_barbell_sweep,
    simulate_fatail_runway_raw,
    using_rust_backend,
    verify_license_token,
)


def test_rust_parity_across_all_engines() -> None:
    assert using_rust_backend()
    assert ping_raw(backend="rust")["forbid_unsafe"] is True

    r_sim = simulate_fatail_runway_raw(
        120_000.0, 5_000.0, months=12, simulations=200, seed=42, backend="rust"
    )
    p_sim = simulate_fatail_runway_raw(
        120_000.0, 5_000.0, months=12, simulations=200, seed=42, backend="python"
    )
    assert r_sim == p_sim
    assert 0.0 <= r_sim["survival_probability"] <= 1.0
    assert r_sim["cvar_99_cash"] <= r_sim["var_95_cash"]

    r_roche = compute_roche_org_limit_raw(
        24, management_layers=3, avg_span_of_control=6.0, coupling_density=0.4, backend="rust"
    )
    p_roche = compute_roche_org_limit_raw(
        24, management_layers=3, avg_span_of_control=6.0, coupling_density=0.4, backend="python"
    )
    assert r_roche == p_roche


def test_barbell_scenarios_posture_and_license() -> None:
    sweep = run_barbell_sweep(120_000.0, 5_000.0, months=12, simulations=100)
    assert len(sweep["points"]) == 5

    cmp = compare_crisis_scenarios(
        {"cash_reserve": 60_000.0, "monthly_burn": 5_000.0},
        {"cash_reserve": 180_000.0, "monthly_burn": 5_000.0},
    )
    assert cmp["preferred"] == "scenario_b"

    posture = audit_crisis_posture(
        cash_reserve=150_000.0, monthly_burn=5_000.0, headcount=12, management_layers=2
    )
    assert posture["ok"] is True

    tok = issue_offline_token("acme", "org")
    assert verify_license_token(tok)["valid"] is True
