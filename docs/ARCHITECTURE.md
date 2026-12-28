# `fattail-sim` Architecture (`v1.0.1`)

`fattail-sim` is a zero-dependency **Pareto fat-tail cash-runway Monte-Carlo simulator** and **Roche-Limit organizational velocity calculator**. It pairs a seeded `SplitMix64` PRNG and inverse-CDF Pareto Type-I shock generator with Taleb Barbell safe-reserve protection, reporting `survival_probability`, `median_final_cash`, `var_95_cash`, `loss_var_95`, `cvar_99_cash`, and `roche_headcount_limit` via a Pure Safe Rust worker (`fat-tail-worker`, `#![forbid(unsafe_code)]`) with bit-identical Python fallback.

## 1. Dual-Model Simulation Pipeline

```text
  Financial & Org Parameters (cash, burn, months, alpha, shock_scale, headcount, layers)
        |
        v  1. Dispatch (Pure Safe Rust `fat-tail-worker --worker` OR Python fallback)
  +-------------------------------------------------------------------+
  |  A. Pareto Fat-Tail Runway Engine (SplitMix64 PRNG)               |
  |     - Inverse-CDF Pareto Type-I shocks (pareto_alpha, shock_scale)|
  |     - Taleb Barbell reserve shield (barbell_safe_ratio)           |
  |     - Outputs: VaR 95%, CVaR 99%, survival_probability            |
  |                                                                   |
  |  B. Roche-Limit Org Velocity Calculator                           |
  |     - Brooks's Law channel scaling: n(n-1)/2                      |
  |     - Outputs: roche_headcount_limit, tidal_ratio, velocity_ret   |
  +-------------------------------------------------------------------+
        |
        v  2. Crisis Audit & Barbell Sweep
  audit_crisis_posture()  |  run_barbell_sweep()
        |
        v  3. Output Surfaces
  fattail-sim CLI  |  Python API  |  fattail-sim-mcp (8 tools, MCP 2026-07-28)
```

## 2. Core Components & Real API Surface

| Surface | Symbol / Binary | Purpose | Invariant |
| :--- | :--- | :--- | :--- |
| **Runway Engine** | `fattail_sim.simulate_fatail_runway_raw()` | Seeded Pareto Type-I Monte-Carlo simulation | Deterministic under `seed` |
| **Roche-Limit Model** | `fattail_sim.compute_roche_org_limit_raw()` | Organizational tidal stress & velocity retention | Exact formula from headcount/layers |
| **Barbell Sweep** | `fattail_sim.run_barbell_sweep()` | Sweeps `barbell_safe_ratio` across tail shocks | Quantifies convexity & survival |
| **Crisis Audit** | `fattail_sim.audit_crisis_posture()` | Joint runway + org velocity verdict | Single actionable status |
| **Rust Core** | `rust/src/lib.rs` (`fat-tail-worker`) | `#![forbid(unsafe_code)]`, 3.5x+ speedup | Bit-identical parity w/ Python |
| **Python Fallback** | `src/fattail_sim/rust_core/fallback.py` | Pure-stdlib `SplitMix64` implementation | Zero runtime deps |
| **CLI Binary** | `fattail-sim` | `simulate-runway`, `roche-limit`, `barbell-sweep`, `audit-crisis` | JSON-friendly CI output |
| **MCP Server** | `fattail-sim-mcp` (`stdio`) | 8 tools (`MCP 2026-07-28`) | Local-only zero-egress |

## 3. Why `SplitMix64` + Pareto Type-I?

1. **Deterministic cross-language PRNG:** Standard `random.Random` (Mersenne Twister) differs between Python and Rust. `SplitMix64` uses 64-bit integer mixing that reproduces **exact** bit-identical shock streams across `rust/src/lib.rs` and `fallback.py`.
2. **Fat tails dominate survival:** Under Gaussian burn assumptions, a 5-sigma liquidity or churn event looks virtually impossible. Under Pareto Type-I (`pareto_alpha = 1.5`), extreme single-month shocks drive `cvar_99_cash` and insolvency risk.
3. **Organizational Roche Limit:** Adding headcount multiplies pairwise communication channels (`n(n-1)/2`). Beyond `roche_headcount_limit`, coordination drag exceeds added output.

## 4. AIAG-VDA FMEA Controls

| Failure Mode | Potential Effect | Severity | Detection / Control | Mitigation |
| :--- | :--- | :-: | :--- | :--- |
| Gaussian assumption on churn/burn | Unexpected black-swan insolvency | Critical | Pareto Type-I `alpha` + `CVaR 99%` | Stress-test `alpha <= 1.8` |
| Non-reproducible Monte-Carlo run | Unauditable board metrics | Medium | Seeded `SplitMix64` PRNG | Require explicit `--seed` |
| Rust vs Python float divergence | Inconsistent cross-platform VaR | High | Dual-kernel parity test suite | Identical `SplitMix64` + IEEE-754 |
| Over-hiring past Roche Limit | Net-negative team velocity | High | `tidal_ratio` & `velocity_retention` | Flag `roche_headcount_limit` breach |
| Missing `fat-tail-worker` binary | Aborted simulation | Low | Automatic `fallback.py` dispatch | Zero-dependency execution |
| Extreme `pareto_alpha <= 0` | NaN / division by zero | Medium | Parameter bounds validation | Fail loudly on invalid input |
| Zero reserve protection | Total wipeout on 1 tail shock | High | `barbell_safe_ratio` sweep | Quantify optimal reserve ratio |
| External leakage of cash metrics | Confidential finance exposure | High | 100% local offline execution | Zero network egress |

## 5. Design Trade-Offs

- **Why `SplitMix64` instead of NumPy/SciPy?** Eliminates hundreds of megabytes of scientific dependencies and enables exact parity with a zero-crate `#![forbid(unsafe_code)]` Rust worker.
- **Why combine runway risk and org scaling?** Startups facing cash stress frequently respond either by cutting too late or hiring past their coordination limit; `audit_crisis_posture()` surfaces both together.
- **Why `barbell_safe_ratio`?** Directly operationalizes Taleb's barbell principle by protecting a core cash buffer from shock exposure.

## 6. Operational Checklist

- Run `fattail-sim simulate-runway --cash 120000 --burn 5000 --simulations 100` for fast sanity checks.
- Build `rust/Cargo.toml` in `--release` mode for 3.5x+ acceleration on `10,000+` simulation sweeps.
- Always pass an explicit `seed` in board or CI stress-test reports.
- Compare `var_95_cash` and `cvar_99_cash` alongside `median_final_cash` to avoid Gaussian optimism bias.
- Keep `roche-limit` coupling density grounded in actual cross-team dependency graphs.
- Never commit confidential corporate cash reserves inside repository fixtures.
- Re-run parity tests whenever modifying `rust/src/lib.rs` or `fallback.py`.
- Keep `fattail-sim-mcp` strictly on local `stdio` transport.

## 7. Packaging & Verification Layout

- `pyproject.toml`: Python `>= 3.10` package configuration and `fattail-sim` / `fattail-sim-mcp` entrypoints.
- `rust/Cargo.toml`: Optional `#![forbid(unsafe_code)]` Rust crate building `fat-tail-worker`.
- `src/fattail_sim/rust_core/{worker.py,fallback.py}`: Subprocess JSON bridge and exact Python fallback.
- `examples/quickstart.py`: Runnable end-to-end simulation and crisis-audit example.
- `docs/spec.md`: Formal data contracts and mathematical invariants.

## 8. Related Documentation

- [README.md](../README.md) — Quickstart, CLI, Python API, and MCP tools.
- [COMPETITIVE_RESEARCH.md](COMPETITIVE_RESEARCH.md) — Comparison vs `PyMC`, `Riskfolio-Lib`, `QuantLib`, and Taleb fat-tail frameworks.

## 9. Extension Boundaries

- Do **not** use `fattail-sim` for GAAP accounting, tax filings, or ledger reconciliation.
- Do **not** use it for tick-level order-book trading or Black-Scholes derivatives pricing.
- Keep all Monte-Carlo sampling strictly deterministic given an explicit `seed`.
- Maintain zero third-party runtime dependencies in `pyproject.toml`.
- Keep `rust/src/lib.rs` strictly `#![forbid(unsafe_code)]`.
- Preserve `MCP 2026-07-28` compliance inside `fattail-sim-mcp`.
- Verify all CLI flags stay synced with `README.md` before each release.
- Treat `cvar_99_cash` shortfalls as primary tail-risk indicators over mean cash trajectories.
- Document any new shock distribution parameters clearly inside `docs/spec.md`.
- Keep cold CLI startup fast for interactive planning sessions.
- Never introduce hidden network calls or telemetry.
- Re-verify Rust/Python parity whenever updating PRNG or inverse-CDF math.
- Note that `roche_headcount_limit` is a structural coordination model inspired by Brooks's Law and astrophysical tidal limits, not a rigid HR cap.
- Archive stress-test receipts cleanly with the exact `(seed, alpha, shock_scale)` tuple.

## Additional Verification Notes

- Verify `simulate-runway` returns reproducible quantiles for identical `(cash, burn, seed)`.
- Verify `roche-limit` scales monotonically as `management_layers` and `coupling_density` rise.
- Verify `barbell-sweep` identifies reserve ratios minimizing `cvar_99_cash` ruin risk.
- Maintain zero external crates in `rust/Cargo.toml` and zero PyPI runtime deps.
- Run `cargo test` inside `rust/` after modifying `SplitMix64` or inverse-CDF math.
- Keep `fattail-sim-mcp` schemas strictly aligned with Python API signatures.
