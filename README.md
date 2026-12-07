# fat-tail-crisis-sim

Zero-dependency SplitMix64 Pure Safe Rust Monte-Carlo simulator under Pareto fat-tail shock distributions (survival probability, VaR 95%, CVaR 99%, Taleb Barbell resilience) and astrophysical Roche-Limit team-size & management-layer calculator.

Built with a Pure Safe Rust worker (`fat-tail-worker`, `#![forbid(unsafe_code)]`, zero external crates), exact pure-Python fallback parity, a 9-command CLI, and an 8-tool MCP server (`protocolVersion 2026-07-28`).

## Features

1. **Fat-Tail Runway Simulator (`simulate_fatail_runway`)**: SplitMix64 Pareto Monte-Carlo simulator computing `survival_probability`, `var_95_cash`, `loss_var_95`, `cvar_99_cash`, and `barbell_resilience_score`.
2. **Roche-Limit Org Calculator (`compute_roche_org_limit`)**: Calculates `roche_headcount_limit`, `bureaucratic_tidal_stress`, `tidal_ratio`, and `velocity_retention`.

## CLI Commands (9)

- `fat-tail-crisis-sim simulate-runway [--cash 120000] [--burn 5000]`
- `fat-tail-crisis-sim roche-limit [--headcount 18] [--layers 2]`
- `fat-tail-crisis-sim barbell-sweep [--cash 120000] [--burn 5000]`
- `fat-tail-crisis-sim stress-report <input_json>`
- `fat-tail-crisis-sim compare-scenarios <scenario_a_json> <scenario_b_json>`
- `fat-tail-crisis-sim audit-crisis [--cash 120000] [--burn 5000] [--headcount 18]`
- `fat-tail-crisis-sim verify-license [--token ...]`
- `fat-tail-crisis-sim benchmark [--iterations 200]`
- `fat-tail-crisis-sim mcp`

## MCP Server (8 Tools)

Protocol version `2026-07-28` over stdio JSON-RPC 2.0 with a 4 MiB line guard:
`fatail_simulate_runway`, `fatail_roche_limit`, `fatail_barbell_sweep`, `fatail_stress_report`, `fatail_compare_scenarios`, `fatail_audit_crisis`, `fatail_verify_license`, `fatail_benchmark`.

## License

Open-Core Dual-Contour Model: `Apache-2.0` ([LICENSE](LICENSE), [NOTICE](NOTICE)) + Commercial Org (`$109.00/mo`, [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md)).
