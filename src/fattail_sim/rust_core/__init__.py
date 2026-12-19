"""Rust-first dispatch layer with exact pure-Python fallback parity."""

from __future__ import annotations

import time
from typing import Any

from . import fallback
from .worker import call_worker, find_worker_binary


def using_rust_backend() -> bool:
    return find_worker_binary() is not None


def _dispatch(op: str, payload: dict[str, Any], backend: str) -> dict[str, Any] | None:
    if backend == "python":
        return None
    if backend in ("auto", "rust"):
        res = call_worker(op, payload)
        if res is not None:
            return res
        if backend == "rust":
            raise RuntimeError("Rust worker binary 'fat-tail-worker' is unavailable")
        return None
    raise ValueError(f"Unknown backend {backend!r}")


def ping_raw(*, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("ping", {}, backend)
    return res if res is not None else fallback.ping()


def simulate_fatail_runway_raw(
    cash_reserve: float,
    monthly_burn: float,
    *,
    months: int = 12,
    simulations: int = 500,
    pareto_alpha: float = 1.5,
    shock_scale: float = 0.25,
    barbell_safe_ratio: float = 0.85,
    seed: int = 42,
    backend: str = "auto",
) -> dict[str, Any]:
    res = _dispatch(
        "simulate_fatail_runway",
        {
            "cash_reserve": cash_reserve,
            "monthly_burn": monthly_burn,
            "months": months,
            "simulations": simulations,
            "pareto_alpha": pareto_alpha,
            "shock_scale": shock_scale,
            "barbell_safe_ratio": barbell_safe_ratio,
            "seed": seed,
        },
        backend,
    )
    return (
        res
        if res is not None
        else fallback.simulate_fatail_runway(
            cash_reserve,
            monthly_burn,
            months=months,
            simulations=simulations,
            pareto_alpha=pareto_alpha,
            shock_scale=shock_scale,
            barbell_safe_ratio=barbell_safe_ratio,
            seed=seed,
        )
    )


def compute_roche_org_limit_raw(
    headcount: int,
    *,
    management_layers: int = 2,
    avg_span_of_control: float = 6.0,
    coupling_density: float = 0.35,
    backend: str = "auto",
) -> dict[str, Any]:
    res = _dispatch(
        "compute_roche_org_limit",
        {
            "headcount": headcount,
            "management_layers": management_layers,
            "avg_span_of_control": avg_span_of_control,
            "coupling_density": coupling_density,
        },
        backend,
    )
    return (
        res
        if res is not None
        else fallback.compute_roche_org_limit(
            headcount,
            management_layers=management_layers,
            avg_span_of_control=avg_span_of_control,
            coupling_density=coupling_density,
        )
    )


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    iters = max(1, min(int(iterations), 5000))
    t0 = time.perf_counter()
    for _ in range(iters):
        fallback.simulate_fatail_runway(120_000.0, 5_000.0, months=12, simulations=100)
        fallback.compute_roche_org_limit(24, management_layers=3)
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_avail = using_rust_backend()
    rust_us: float | None = None
    if rust_avail:
        r_iters = min(iters, 100)
        t1 = time.perf_counter()
        for _ in range(r_iters):
            simulate_fatail_runway_raw(
                120_000.0, 5_000.0, months=12, simulations=100, backend="rust"
            )
            compute_roche_org_limit_raw(24, management_layers=3, backend="rust")
        rust_us = ((time.perf_counter() - t1) / r_iters) * 1_000_000.0

    speedup = round(py_us / rust_us, 2) if (rust_us is not None and rust_us > 0) else None
    return {
        "ok": True,
        "iterations": iters,
        "rust_available": rust_avail,
        "rust_forbid_unsafe": True,
        "backend_active": "rust" if rust_avail else "python",
        "python_us_per_call": round(py_us, 2),
        "rust_us_per_call": round(rust_us, 2) if rust_us is not None else None,
        "speedup": speedup,
    }
