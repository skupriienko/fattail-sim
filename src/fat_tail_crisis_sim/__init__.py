"""fat-tail-crisis-sim: SplitMix64 Pareto fat-tail runway simulator and Roche-Limit org calculator."""
from __future__ import annotations

from .crisis_engine import audit_crisis_posture, compare_crisis_scenarios, run_barbell_sweep
from .license_guard import issue_offline_token, verify_license_token
from .models import RocheOrgLimitReport, RunwaySimulationReport
from .rust_core import (
    benchmark_backends,
    compute_roche_org_limit_raw,
    ping_raw,
    simulate_fatail_runway_raw,
    using_rust_backend,
)

__all__ = [
    "RocheOrgLimitReport",
    "RunwaySimulationReport",
    "audit_crisis_posture",
    "benchmark_backends",
    "compare_crisis_scenarios",
    "compute_roche_org_limit_raw",
    "issue_offline_token",
    "ping_raw",
    "run_barbell_sweep",
    "simulate_fatail_runway_raw",
    "using_rust_backend",
    "verify_license_token",
]

__version__ = "1.0.0"
