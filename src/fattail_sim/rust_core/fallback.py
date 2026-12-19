"""Pure-Python fallback with exact algorithmic parity to Pure Safe Rust fat_tail_core."""

from __future__ import annotations

import math
from typing import Any

_MASK64 = 0xFFFF_FFFF_FFFF_FFFF


class _SplitMix64:
    def __init__(self, seed: int) -> None:
        self.state = seed & _MASK64

    def next_u64(self) -> int:
        self.state = (self.state + 0x9E37_79B9_7F4A_7C15) & _MASK64
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58_476D_1CE4_E5B9) & _MASK64
        z = ((z ^ (z >> 27)) * 0x94D0_49BB_1331_11EB) & _MASK64
        return z ^ (z >> 31)

    def next_f64(self) -> float:
        return (self.next_u64() >> 11) / 9007199254740992.0


def _round4(v: float) -> float:
    if v >= 0.0:
        return math.floor(v * 10000.0 + 0.5) / 10000.0
    return -(math.floor((-v) * 10000.0 + 0.5) / 10000.0)


def ping() -> dict[str, Any]:
    return {"worker": "python-fallback", "version": "1.0.2", "forbid_unsafe": True}


def simulate_fatail_runway(
    cash_reserve: float,
    monthly_burn: float,
    *,
    months: int = 12,
    simulations: int = 500,
    pareto_alpha: float = 1.5,
    shock_scale: float = 0.25,
    barbell_safe_ratio: float = 0.85,
    seed: int = 42,
) -> dict[str, Any]:
    """Run SplitMix64 Monte-Carlo simulation under Pareto fat-tail shocks."""
    safe_cash = max(0.0, float(cash_reserve))
    safe_burn = max(0.0, float(monthly_burn))
    n_months = max(1, min(120, int(months)))
    n_sims = max(1, min(10000, int(simulations)))
    alpha = max(0.5, min(10.0, float(pareto_alpha)))
    scale = max(0.0, min(5.0, float(shock_scale)))
    barbell = max(0.0, min(1.0, float(barbell_safe_ratio)))

    rng = _SplitMix64(max(0, int(seed)))
    outcomes: list[float] = []
    survived = 0

    for _ in range(n_sims):
        cash = safe_cash
        for _ in range(n_months):
            u = max(1e-12, rng.next_f64())
            pareto = min(20.0, (u ** (-1.0 / alpha)) - 1.0)
            shock = scale * safe_burn * pareto * (1.0 - barbell * 0.6)
            cash -= safe_burn + shock
        if cash > 0.0:
            survived += 1
        outcomes.append(cash)

    outcomes.sort()
    survival_probability = _round4(survived / float(n_sims))
    p05_idx = min(n_sims - 1, math.floor(n_sims * 0.05))
    var_95_cash = _round4(outcomes[p05_idx])
    loss_var_95 = _round4(max(0.0, safe_cash - var_95_cash))
    tail_k = min(n_sims, max(1, math.floor(n_sims * 0.01)))
    cvar_99_cash = _round4(sum(outcomes[:tail_k]) / float(tail_k))
    median_cash = _round4(outcomes[n_sims // 2])
    barbell_resilience_score = _round4(min(1.0, survival_probability * (0.5 + 0.5 * barbell)))
    if survival_probability >= 0.85:
        status = "resilient"
    elif survival_probability >= 0.50:
        status = "fragile"
    else:
        status = "ruin_risk"

    return {
        "simulations": n_sims,
        "months": n_months,
        "survival_probability": survival_probability,
        "median_final_cash": median_cash,
        "var_95_cash": var_95_cash,
        "loss_var_95": loss_var_95,
        "cvar_99_cash": cvar_99_cash,
        "barbell_resilience_score": barbell_resilience_score,
        "status": status,
    }


def compute_roche_org_limit(
    headcount: int,
    *,
    management_layers: int = 2,
    avg_span_of_control: float = 6.0,
    coupling_density: float = 0.35,
) -> dict[str, Any]:
    """Compute astrophysical Roche-Limit team-size threshold and velocity retention."""
    n = max(1, int(headcount))
    layers = max(1, min(12, int(management_layers)))
    span = max(2.0, min(25.0, float(avg_span_of_control)))
    coupling = max(0.05, min(1.0, float(coupling_density)))

    comm_channels = ((n * (n - 1)) // 2) * coupling
    tidal_stress = _round4(layers * (n / span) * coupling)
    raw_limit = math.floor(span * (2.4 / coupling) / max(1.0, 0.5 * layers) + 0.5)
    roche_limit = max(5, raw_limit)
    tidal_ratio = _round4(n / float(roche_limit))
    velocity_retention = _round4(max(0.05, 1.0 / (1.0 + tidal_ratio * tidal_ratio * 0.65)))
    if tidal_ratio <= 0.75:
        status = "coherent"
    elif tidal_ratio <= 1.0:
        status = "tidal_strain"
    else:
        status = "roche_disruption"

    return {
        "headcount": n,
        "management_layers": layers,
        "roche_headcount_limit": roche_limit,
        "effective_comm_channels": _round4(comm_channels),
        "bureaucratic_tidal_stress": tidal_stress,
        "tidal_ratio": tidal_ratio,
        "velocity_retention": velocity_retention,
        "status": status,
    }
