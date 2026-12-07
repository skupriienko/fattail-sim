"""Typed data models for fat-tail-crisis-sim."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RunwaySimulationReport:
    """SplitMix64 Pareto fat-tail runway Monte-Carlo simulation summary."""

    simulations: int
    months: int
    survival_probability: float
    median_final_cash: float
    var_95_cash: float
    loss_var_95: float
    cvar_99_cash: float
    barbell_resilience_score: float
    status: str


@dataclass(frozen=True)
class RocheOrgLimitReport:
    """Astrophysical Roche-Limit organizational velocity and tidal stress report."""

    headcount: int
    management_layers: int
    roche_headcount_limit: int
    effective_comm_channels: float
    bureaucratic_tidal_stress: float
    tidal_ratio: float
    velocity_retention: float
    status: str
