# fattail-sim

![Version 1.0.1](https://img.shields.io/badge/version-1.0.1-blue.svg) [![CI](https://github.com/skupriienko/fattail-sim/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/fattail-sim/actions/workflows/ci.yml) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg) ![Safe Rust](https://img.shields.io/badge/rust-%23!%5Bforbid(unsafe__code)%5D-orange.svg) ![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-brightgreen.svg) ![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

**Stop Gaussian runway models from blinding you to black-swan ruin and coordination collapse.** `fattail-sim` is a zero-dependency SplitMix64 Pareto fat-tail runway Monte-Carlo simulator (VaR 95%, CVaR 99%, Taleb Barbell) and Roche-Limit organizational velocity calculator with a Pure Safe Rust core, CLI, and MCP server.

## The Problem: Gaussian Runway Blindness & Roche-Limit Collapse

Standard cash-runway spreadsheets assume thin-tailed, Gaussian variance. In reality, liquidity crunches, customer churn spikes, and macro shocks follow heavy-tailed Pareto distributions where a single extreme month dominates survival. At the same time, scaling headcount without accounting for management layers and cross-team coupling pushes organizations past their **Roche Limit**, turning extra hires into net-negative velocity. `fattail-sim` quantifies both failure modes deterministically.

## Installation

```bash
pip install "git+https://github.com/skupriienko/fattail-sim.git"

# Optional: build the Pure Safe Rust acceleration worker (3.5x+ speedup)
cargo build --release --manifest-path rust/Cargo.toml
```

## Quickstart

Available subcommands: `simulate-runway`, `roche-limit`, `barbell-sweep`, `stress-report`, `compare-scenarios`, `audit-crisis`, `verify-license`, `benchmark`, `mcp`.

```bash
fattail-sim --help
fattail-sim simulate-runway --cash 120000 --burn 5000 --simulations 100
fattail-sim roche-limit --headcount 18 --layers 2
fattail-sim audit-crisis --cash 500000 --burn 25000 --headcount 24 --layers 2
```

## Python API Quickstart

Verified runnable example (also in [`examples/quickstart.py`](examples/quickstart.py)):

```python
from fattail_sim import (
    audit_crisis_posture,
    compute_roche_org_limit_raw,
    run_barbell_sweep,
    simulate_fatail_runway_raw,
)

runway = simulate_fatail_runway_raw(
    500_000.0,
    25_000.0,
    months=18,
    simulations=1_000,
    pareto_alpha=1.5,
    shock_scale=0.25,
    barbell_safe_ratio=0.85,
    seed=42,
)
print(runway["status"], runway["survival_probability"], runway["cvar_99_cash"])

roche = compute_roche_org_limit_raw(
    24, management_layers=2, avg_span_of_control=6.0, coupling_density=0.35
)
print(roche["status"], roche["roche_headcount_limit"], roche["velocity_retention"])

sweep = run_barbell_sweep(500_000.0, 25_000.0, months=18, simulations=200)
audit = audit_crisis_posture(
    cash_reserve=500_000.0, monthly_burn=25_000.0, headcount=24, management_layers=2
)
print(audit["verdict"])
```

## MCP Server Configuration

Expose all 8 tools over stdio JSON-RPC 2.0 (`MCP 2026-07-28`) via `fattail-sim-mcp` (or `fattail-sim mcp`):

`fatail_simulate_runway`, `fatail_roche_limit`, `fatail_barbell_sweep`, `fatail_compare_scenarios`, `fatail_audit_crisis`, `fatail_stress_report`, `fatail_verify_license`, `fatail_benchmark`.

```json
{
  "mcpServers": {
    "fattail-sim": {
      "command": "fattail-sim-mcp",
      "args": []
    }
  }
}
```

## Technical Architecture & Specialist Reference

- **SplitMix64 Pareto Runway Engine (`rust/src/lib.rs`, `src/fattail_sim/rust_core/fallback.py`)**: Uses a deterministic 64-bit `SplitMix64` PRNG with inverse-CDF Pareto Type-I shocks (`pareto_alpha`, `shock_scale`) and Taleb Barbell safe-reserve protection (`barbell_safe_ratio`). Reports `survival_probability`, `median_final_cash`, `var_95_cash`, `loss_var_95`, `cvar_99_cash`, and `barbell_resilience_score`.
- **Roche-Limit Org Velocity Model (`compute_roche_org_limit_raw`)**: Computes `roche_headcount_limit`, `effective_comm_channels`, `bureaucratic_tidal_stress`, `tidal_ratio`, and `velocity_retention` from `headcount`, `management_layers`, `avg_span_of_control`, and `coupling_density`.
- **Rust-First Subprocess Dispatch (`src/fattail_sim/rust_core/worker.py`)**: Streams line-delimited JSON to `fat-tail-worker --worker` compiled with `#![forbid(unsafe_code)]`, falling back transparently to bit-identical pure Python when the binary is absent.
- **Specification**: See [`docs/spec.md`](docs/spec.md) for full data contracts and invariants.

## Competitive Comparison Matrix

| Capability | `fattail-sim` (`v1.0.1`) | `PyMC` | `Riskfolio-Lib` | `QuantLib` |
| :--- | :--- | :--- | :--- | :--- |
| Primary focus | Fat-tail runway + org Roche limit | Bayesian inference | Portfolio optimization | Derivatives & treasury |
| Runtime dependencies | **0 (Python + Safe Rust)** | NumPy/PyTensor/SciPy | NumPy/SciPy/CVXPY | C++ / SWIG |
| Pareto Type-I `CVaR 99%` | **Yes** (built-in) | Custom model | **Yes** (CVaR opt) | Custom MC |
| Exact cross-lang PRNG | **Yes** (`SplitMix64`) | NumPy/JAX | NumPy | Sobol/MT |
| Native `stdio` MCP | **Yes** (8 tools) | No | No | No |


## When NOT to Use

- **Accounting or GAAP ledger reconciliation**: `fattail-sim` is a stochastic stress-testing and tail-risk model, not a bookkeeping, tax, or cash-flow ERP system.
- **High-frequency market microstructure / tick-level trading**: This simulator models monthly burn, runway survival, and organizational coordination—not order-book latency or stochastic volatility surfaces.
- **Teams seeking normal-distribution confidence intervals only**: If your domain genuinely has bounded, thin-tailed variance without liquidity or tail shocks, a closed-form Gaussian model is simpler.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Licensed under **Apache-2.0** for open-source and Community Seed use (free for organizations with `<200` employees and `<$10M` annual revenue). See [LICENSE](LICENSE) and [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md) for commercial SLA and enterprise licensing terms.
