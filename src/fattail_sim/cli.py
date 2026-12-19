"""Command-line interface for fattail-sim (9 subcommands)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .crisis_engine import audit_crisis_posture, compare_crisis_scenarios, run_barbell_sweep
from .license_guard import verify_license_token
from .rust_core import (
    benchmark_backends,
    compute_roche_org_limit_raw,
    simulate_fatail_runway_raw,
)


def _emit(data: Any) -> None:
    print(json.dumps(data, indent=2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="fattail-sim",
        description="SplitMix64 Pareto fat-tail runway simulator and Roche-Limit org calculator.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_sim = sub.add_parser(
        "simulate-runway", help="Run SplitMix64 Pareto fat-tail runway simulation"
    )
    p_sim.add_argument("--cash", type=float, default=120_000.0)
    p_sim.add_argument("--burn", type=float, default=5_000.0)
    p_sim.add_argument("--months", type=int, default=12)
    p_sim.add_argument("--simulations", type=int, default=500)
    p_sim.add_argument("--alpha", type=float, default=1.5)
    p_sim.add_argument("--shock-scale", type=float, default=0.25)
    p_sim.add_argument("--barbell", type=float, default=0.85)
    p_sim.add_argument("--seed", type=int, default=42)

    p_roche = sub.add_parser(
        "roche-limit", help="Compute Roche-Limit team-size and velocity retention"
    )
    p_roche.add_argument("--headcount", type=int, default=18)
    p_roche.add_argument("--layers", type=int, default=2)
    p_roche.add_argument("--span", type=float, default=6.0)
    p_roche.add_argument("--coupling", type=float, default=0.35)

    p_bar = sub.add_parser("barbell-sweep", help="Sweep Taleb Barbell safe-reserve ratios")
    p_bar.add_argument("--cash", type=float, default=120_000.0)
    p_bar.add_argument("--burn", type=float, default=5_000.0)
    p_bar.add_argument("--months", type=int, default=12)

    p_rep = sub.add_parser("stress-report", help="Run simulation from scenario JSON file")
    p_rep.add_argument("input_json", type=Path)

    p_cmp = sub.add_parser("compare-scenarios", help="Compare two runway scenario JSON files")
    p_cmp.add_argument("scenario_a_json", type=Path)
    p_cmp.add_argument("scenario_b_json", type=Path)

    p_aud = sub.add_parser("audit-crisis", help="Run joint runway and Roche-Limit crisis audit")
    p_aud.add_argument("--cash", type=float, default=120_000.0)
    p_aud.add_argument("--burn", type=float, default=5_000.0)
    p_aud.add_argument("--headcount", type=int, default=18)
    p_aud.add_argument("--layers", type=int, default=2)

    p_lic = sub.add_parser(
        "verify-license", help="Verify Community Seed or commercial license token"
    )
    p_lic.add_argument("--token", default=None)

    p_bench = sub.add_parser("benchmark", help="Benchmark Python fallback vs Pure Safe Rust worker")
    p_bench.add_argument("--iterations", type=int, default=200)

    sub.add_parser("mcp", help="Run stdio JSON-RPC 2.0 MCP server (2026-07-28)")

    args = parser.parse_args(argv)
    if args.command == "simulate-runway":
        _emit(
            simulate_fatail_runway_raw(
                args.cash,
                args.burn,
                months=args.months,
                simulations=args.simulations,
                pareto_alpha=args.alpha,
                shock_scale=args.shock_scale,
                barbell_safe_ratio=args.barbell,
                seed=args.seed,
            )
        )
        return 0
    if args.command == "roche-limit":
        _emit(
            compute_roche_org_limit_raw(
                args.headcount,
                management_layers=args.layers,
                avg_span_of_control=args.span,
                coupling_density=args.coupling,
            )
        )
        return 0
    if args.command == "barbell-sweep":
        _emit(run_barbell_sweep(args.cash, args.burn, months=args.months))
        return 0
    if args.command == "stress-report":
        cfg = json.loads(args.input_json.read_text(encoding="utf-8"))
        _emit(
            simulate_fatail_runway_raw(
                float(cfg.get("cash_reserve", 100_000.0)),
                float(cfg.get("monthly_burn", 5_000.0)),
                months=int(cfg.get("months", 12)),
                simulations=int(cfg.get("simulations", 500)),
            )
        )
        return 0
    if args.command == "compare-scenarios":
        a = json.loads(args.scenario_a_json.read_text(encoding="utf-8"))
        b = json.loads(args.scenario_b_json.read_text(encoding="utf-8"))
        _emit(compare_crisis_scenarios(a, b))
        return 0
    if args.command == "audit-crisis":
        res = audit_crisis_posture(
            cash_reserve=args.cash,
            monthly_burn=args.burn,
            headcount=args.headcount,
            management_layers=args.layers,
        )
        _emit(res)
        return 0 if res["ok"] else 1
    if args.command == "verify-license":
        _emit(verify_license_token(args.token))
        return 0
    if args.command == "benchmark":
        _emit(benchmark_backends(args.iterations))
        return 0
    if args.command == "mcp":
        from .mcp_server import run_stdio_server

        run_stdio_server()
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
