# fattail-sim Specification

## 1. Purpose
`fattail-sim` provides deterministic Monte-Carlo cash-runway simulation under heavy-tailed Pareto shocks and organizational coordination-overhead analysis via the Roche-Limit velocity model.

## 2. Core Models

### 2.1 SplitMix64 Pareto Fat-Tail Runway Simulator
- **PRNG**: Deterministic 64-bit `SplitMix64` state transitions shared identically between Rust (`fat_tail_core`) and Python (`fattail_sim.rust_core.fallback`).
- **Shock Distribution**: Pareto Type-I tail shocks parameterized by `pareto_alpha` (tail index) and `shock_scale`.
- **Taleb Barbell Allocation**: Splits `cash_reserve` into a protected safe reserve (`barbell_safe_ratio`) and a convex/at-risk tranche.
- **Outputs**: `survival_probability`, `median_final_cash`, `var_95_cash`, `loss_var_95`, `cvar_99_cash`, `barbell_resilience_score`, and `status` (`resilient` / `fragile` / `critical`).

### 2.2 Roche-Limit Organizational Velocity Calculator
- **Inputs**: `headcount`, `management_layers`, `avg_span_of_control`, `coupling_density`.
- **Outputs**: `roche_headcount_limit`, `effective_comm_channels`, `bureaucratic_tidal_stress`, `tidal_ratio`, `velocity_retention`, and `status` (`coherent` / `strained` / `disintegrating`).

### 2.3 Composite Crisis Engine
- `run_barbell_sweep`: Evaluates `barbell_safe_ratio` across `[0.2, 0.5, 0.75, 0.85, 0.95]`.
- `compare_crisis_scenarios`: Compares survival probability and tail risk between two scenario payloads.
- `audit_crisis_posture`: Jointly evaluates financial runway and organizational Roche-Limit health.

## 3. Execution Architecture
- **Pure Safe Rust Core**: `rust/src/lib.rs` (`#![forbid(unsafe_code)]`) + `fat-tail-worker --worker` stdio JSON-line subprocess.
- **Pure-Python Parity Fallback**: `src/fattail_sim/rust_core/fallback.py` provides bit-for-bit algorithmic parity when the compiled Rust binary is absent.
- **CLI**: `fattail-sim` exposes 9 subcommands (`simulate-runway`, `roche-limit`, `barbell-sweep`, `stress-report`, `compare-scenarios`, `audit-crisis`, `verify-license`, `benchmark`, `mcp`).
- **MCP Server**: `fattail-sim-mcp` (or `fattail-sim mcp`) speaks stdio JSON-RPC 2.0 (`protocolVersion: "2026-07-28"`) with 8 tools.
