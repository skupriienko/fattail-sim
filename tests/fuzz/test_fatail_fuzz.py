"""Fuzz tests for fattail-sim."""

from __future__ import annotations

import io

from fattail_sim import (
    compute_roche_org_limit_raw,
    simulate_fatail_runway_raw,
)
from fattail_sim.mcp_server import MAX_STDIN_LINE_BYTES, run_stdio_server


def test_fuzz_extreme_parameters() -> None:
    res = simulate_fatail_runway_raw(
        0.0, 0.0, months=0, simulations=0, pareto_alpha=0.1, barbell_safe_ratio=2.0
    )
    assert res["simulations"] == 1
    assert res["months"] == 1
    roche = compute_roche_org_limit_raw(
        0, management_layers=0, avg_span_of_control=0.1, coupling_density=0.0
    )
    assert roche["headcount"] == 1
    assert roche["management_layers"] == 1


def test_fuzz_mcp_4mib_guard() -> None:
    oversized = "y" * (MAX_STDIN_LINE_BYTES + 10) + "\n"
    stdin = io.StringIO(oversized + "{broken\n")
    stdout = io.StringIO()
    run_stdio_server(stdin, stdout)
    lines = stdout.getvalue().strip().splitlines()
    assert len(lines) == 2
    assert "4 MiB" in lines[0]
    assert "-32700" in lines[1]
