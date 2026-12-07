# fat-tail-crisis-sim

[![CI](https://github.com/skupriienko/fat-tail-crisis-sim/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/fat-tail-crisis-sim/actions/workflows/ci.yml) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg) ![Safe Rust](https://img.shields.io/badge/rust-%23!%5Bforbid(unsafe__code)%5D-orange.svg) ![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-brightgreen.svg) ![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

Zero-dependency SplitMix64 Pareto fat-tail runway Monte-Carlo simulator (VaR 95%, CVaR 99%, Taleb Barbell) and Roche-Limit organizational velocity calculator.

## Why It Exists

Gaussian runway models fail catastrophically during liquidity crunches and black-swan shocks. `fat-tail-crisis-sim` models heavy-tailed Pareto shocks deterministically in Pure Safe Rust and Python.

## First-Principles Architecture

- **SplitMix64 Pareto Runway Simulator (`rust_core` / `fat_tail_core`)**: Runs deterministic Monte-Carlo simulations (`simulate_fatail_runway_raw`) reporting VaR 95%, CVaR 99%, and ruin probability (`RunwaySimulationReport`).
- **Taleb Barbell Sweeper (`crisis_engine.py`)**: Sweeps safe-vs-convex allocation ratios (`run_barbell_sweep`) and compares crisis scenarios (`compare_crisis_scenarios`).
- **Roche-Limit Organizational Velocity Calculator**: Computes coordination-overhead thresholds (`compute_roche_org_limit_raw`) where team scaling turns net-negative (`RocheOrgLimitReport`).
- **Crisis Posture Auditor & Commercial Guard**: Audits end-to-end resilience (`audit_crisis_posture`) with optional HMAC-SHA256 commercial licensing.

## Installation

```bash
pip install "git+https://github.com/skupriienko/fat-tail-crisis-sim.git"

# Optional: build the Pure Safe Rust acceleration worker
cargo build --release --manifest-path rust/Cargo.toml
```

## CLI Quickstart

Available subcommands: `audit-crisis`, `barbell-sweep`, `benchmark`, `compare-scenarios`, `mcp`, `roche-limit`, `simulate-runway`, `stress-report`, `verify-license`

```bash
fat-tail-crisis-sim --help
fat-tail-crisis-sim simulate-runway --help
```

## Python API Quickstart

```python
from fat_tail_crisis_sim import simulate_fatail_runway_raw

report = simulate_fatail_runway_raw({"cash": 500000, "monthly_burn": 25000, "trials": 1000, "seed": 42})
print(report)
```

## MCP Server Configuration

Expose this toolkit over stdio JSON-RPC 2.0 (`MCP 2026-07-28`) via `fat-tail-crisis-sim-mcp`.

Available MCP tools: `fatail_simulate_runway`, `fatail_roche_limit`, `fatail_barbell_sweep`, `fatail_compare_scenarios`, `fatail_audit_crisis`, `fatail_stress_report`, `fatail_benchmark`

```json
{
  "mcpServers": {
    "fat-tail-crisis-sim": {
      "command": "fat-tail-crisis-sim-mcp",
      "args": []
    }
  }
}
```

## License

Licensed under **Apache-2.0** for open-source and Community Seed use (free for organizations with `<200` employees and `<$10M` annual revenue). See [LICENSE](LICENSE) and [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md) for commercial SLA and enterprise licensing terms.
