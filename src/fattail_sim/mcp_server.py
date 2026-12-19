"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28) for fattail-sim."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from .crisis_engine import audit_crisis_posture, compare_crisis_scenarios, run_barbell_sweep
from .license_guard import verify_license_token
from .rust_core import (
    benchmark_backends,
    compute_roche_org_limit_raw,
    simulate_fatail_runway_raw,
)

SERVER_NAME = "fattail-sim-mcp"
SERVER_VERSION = "1.0.2"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "fatail_simulate_runway",
        "description": "Run SplitMix64 Pareto fat-tail runway Monte-Carlo simulation.",
        "inputSchema": {
            "type": "object",
            "required": ["cash_reserve", "monthly_burn"],
            "properties": {
                "cash_reserve": {"type": "number"},
                "monthly_burn": {"type": "number"},
                "months": {"type": "integer"},
                "simulations": {"type": "integer"},
                "pareto_alpha": {"type": "number"},
                "shock_scale": {"type": "number"},
                "barbell_safe_ratio": {"type": "number"},
                "seed": {"type": "integer"},
            },
        },
    },
    {
        "name": "fatail_roche_limit",
        "description": "Compute astrophysical Roche-Limit team-size and velocity retention.",
        "inputSchema": {
            "type": "object",
            "required": ["headcount"],
            "properties": {
                "headcount": {"type": "integer"},
                "management_layers": {"type": "integer"},
                "avg_span_of_control": {"type": "number"},
                "coupling_density": {"type": "number"},
            },
        },
    },
    {
        "name": "fatail_barbell_sweep",
        "description": "Sweep Taleb Barbell safe-reserve ratios across survival probability and CVaR 99%.",
        "inputSchema": {
            "type": "object",
            "required": ["cash_reserve", "monthly_burn"],
            "properties": {
                "cash_reserve": {"type": "number"},
                "monthly_burn": {"type": "number"},
                "months": {"type": "integer"},
            },
        },
    },
    {
        "name": "fatail_stress_report",
        "description": "Run stress-test simulation from scenario parameters.",
        "inputSchema": {
            "type": "object",
            "required": ["cash_reserve", "monthly_burn"],
            "properties": {
                "cash_reserve": {"type": "number"},
                "monthly_burn": {"type": "number"},
                "months": {"type": "integer"},
            },
        },
    },
    {
        "name": "fatail_compare_scenarios",
        "description": "Compare survival probability between two runway scenarios.",
        "inputSchema": {
            "type": "object",
            "required": ["scenario_a", "scenario_b"],
            "properties": {"scenario_a": {"type": "object"}, "scenario_b": {"type": "object"}},
        },
    },
    {
        "name": "fatail_audit_crisis",
        "description": "Run joint financial fat-tail runway and Roche-Limit organizational stress audit.",
        "inputSchema": {
            "type": "object",
            "required": ["cash_reserve", "monthly_burn", "headcount"],
            "properties": {
                "cash_reserve": {"type": "number"},
                "monthly_burn": {"type": "number"},
                "headcount": {"type": "integer"},
                "management_layers": {"type": "integer"},
            },
        },
    },
    {
        "name": "fatail_verify_license",
        "description": "Verify Community Seed or commercial license token.",
        "inputSchema": {"type": "object", "properties": {"token": {"type": "string"}}},
    },
    {
        "name": "fatail_benchmark",
        "description": "Benchmark Python fallback vs Pure Safe Rust worker.",
        "inputSchema": {"type": "object", "properties": {"iterations": {"type": "integer"}}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "fatail_simulate_runway":
        return simulate_fatail_runway_raw(
            float(args["cash_reserve"]),
            float(args["monthly_burn"]),
            months=int(args.get("months", 12)),
            simulations=int(args.get("simulations", 500)),
            pareto_alpha=float(args.get("pareto_alpha", 1.5)),
            shock_scale=float(args.get("shock_scale", 0.25)),
            barbell_safe_ratio=float(args.get("barbell_safe_ratio", 0.85)),
            seed=int(args.get("seed", 42)),
        )
    if name == "fatail_roche_limit":
        return compute_roche_org_limit_raw(
            int(args["headcount"]),
            management_layers=int(args.get("management_layers", 2)),
            avg_span_of_control=float(args.get("avg_span_of_control", 6.0)),
            coupling_density=float(args.get("coupling_density", 0.35)),
        )
    if name == "fatail_barbell_sweep":
        return run_barbell_sweep(
            float(args["cash_reserve"]),
            float(args["monthly_burn"]),
            months=int(args.get("months", 12)),
        )
    if name == "fatail_stress_report":
        return simulate_fatail_runway_raw(
            float(args["cash_reserve"]),
            float(args["monthly_burn"]),
            months=int(args.get("months", 12)),
        )
    if name == "fatail_compare_scenarios":
        return compare_crisis_scenarios(dict(args["scenario_a"]), dict(args["scenario_b"]))
    if name == "fatail_audit_crisis":
        return audit_crisis_posture(
            cash_reserve=float(args["cash_reserve"]),
            monthly_burn=float(args["monthly_burn"]),
            headcount=int(args["headcount"]),
            management_layers=int(args.get("management_layers", 2)),
        )
    if name == "fatail_verify_license":
        return verify_license_token(args.get("token"))
    if name == "fatail_benchmark":
        return benchmark_backends(int(args.get("iterations", 200)))
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload)}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(exc)},
                }
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()
