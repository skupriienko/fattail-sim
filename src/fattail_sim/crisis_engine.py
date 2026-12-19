"""Composite fat-tail runway & Roche-Limit organizational crisis simulator."""

from __future__ import annotations

from typing import Any

from .rust_core import compute_roche_org_limit_raw, simulate_fatail_runway_raw


def run_barbell_sweep(
    cash_reserve: float,
    monthly_burn: float,
    *,
    months: int = 12,
    simulations: int = 300,
    seed: int = 42,
    backend: str = "auto",
) -> dict[str, Any]:
    """Sweep Taleb Barbell safe-reserve ratios from 0.2 to 0.95."""
    ratios = [0.2, 0.5, 0.75, 0.85, 0.95]
    points: list[dict[str, Any]] = []
    for ratio in ratios:
        sim = simulate_fatail_runway_raw(
            cash_reserve,
            monthly_burn,
            months=months,
            simulations=simulations,
            barbell_safe_ratio=ratio,
            seed=seed,
            backend=backend,
        )
        points.append(
            {
                "barbell_safe_ratio": ratio,
                "survival_probability": sim["survival_probability"],
                "cvar_99_cash": sim["cvar_99_cash"],
                "barbell_resilience_score": sim["barbell_resilience_score"],
            }
        )
    return {"points": points}


def compare_crisis_scenarios(
    scenario_a: dict[str, Any],
    scenario_b: dict[str, Any],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    """Compare survival probability and CVaR 99% between two runway scenarios."""
    res_a = simulate_fatail_runway_raw(
        float(scenario_a.get("cash_reserve", 100_000.0)),
        float(scenario_a.get("monthly_burn", 5_000.0)),
        months=int(scenario_a.get("months", 12)),
        simulations=int(scenario_a.get("simulations", 300)),
        barbell_safe_ratio=float(scenario_a.get("barbell_safe_ratio", 0.85)),
        backend=backend,
    )
    res_b = simulate_fatail_runway_raw(
        float(scenario_b.get("cash_reserve", 100_000.0)),
        float(scenario_b.get("monthly_burn", 5_000.0)),
        months=int(scenario_b.get("months", 12)),
        simulations=int(scenario_b.get("simulations", 300)),
        barbell_safe_ratio=float(scenario_b.get("barbell_safe_ratio", 0.85)),
        backend=backend,
    )
    delta_survival = round(
        float(res_b["survival_probability"]) - float(res_a["survival_probability"]), 4
    )
    return {
        "scenario_a": res_a,
        "scenario_b": res_b,
        "delta_survival_probability": delta_survival,
        "preferred": "scenario_b" if delta_survival > 0 else "scenario_a",
    }


def audit_crisis_posture(
    *,
    cash_reserve: float,
    monthly_burn: float,
    headcount: int,
    management_layers: int = 2,
    months: int = 12,
    backend: str = "auto",
) -> dict[str, Any]:
    """Run joint financial fat-tail runway and Roche-Limit organizational stress audit."""
    runway = simulate_fatail_runway_raw(cash_reserve, monthly_burn, months=months, backend=backend)
    roche = compute_roche_org_limit_raw(
        headcount, management_layers=management_layers, backend=backend
    )
    ok = float(runway["survival_probability"]) >= 0.70 and float(roche["tidal_ratio"]) <= 1.0
    return {
        "ok": ok,
        "verdict": "RESILIENT" if ok else "AT_RISK",
        "runway": runway,
        "roche_limit": roche,
    }
