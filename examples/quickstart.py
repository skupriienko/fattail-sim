"""Quickstart example for fattail-sim: runway simulation, barbell sweep, Roche limit, and crisis audit."""

from __future__ import annotations

import json

from fattail_sim import (
    audit_crisis_posture,
    compute_roche_org_limit_raw,
    run_barbell_sweep,
    simulate_fatail_runway_raw,
    using_rust_backend,
)


def main() -> None:
    runway = simulate_fatail_runway_raw(
        500_000.0,
        25_000.0,
        months=18,
        simulations=1_000,
        pareto_alpha=1.5,
        shock_scale=0.25,
        barbell_safe_ratio=0.85,
        seed=42,
    )
    assert 0.0 <= runway["survival_probability"] <= 1.0

    roche = compute_roche_org_limit_raw(
        24,
        management_layers=2,
        avg_span_of_control=6.0,
        coupling_density=0.35,
    )
    assert 0.0 <= roche["velocity_retention"] <= 1.0

    sweep = run_barbell_sweep(500_000.0, 25_000.0, months=18, simulations=200)
    assert len(sweep["points"]) == 5

    audit = audit_crisis_posture(
        cash_reserve=500_000.0,
        monthly_burn=25_000.0,
        headcount=24,
        management_layers=2,
        months=18,
    )
    assert "verdict" in audit

    print(
        json.dumps(
            {
                "rust_backend": using_rust_backend(),
                "runway_status": runway["status"],
                "survival_probability": runway["survival_probability"],
                "var_95_cash": runway["var_95_cash"],
                "cvar_99_cash": runway["cvar_99_cash"],
                "roche_status": roche["status"],
                "roche_headcount_limit": roche["roche_headcount_limit"],
                "velocity_retention": roche["velocity_retention"],
                "barbell_points": len(sweep["points"]),
                "verdict": audit["verdict"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
