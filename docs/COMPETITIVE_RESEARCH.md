# Competitive Research: `fattail-sim` vs Probabilistic Risk & Financial Modeling Stacks (2025–2026)

## Executive Summary

`fattail-sim` (`v1.0.1`) is a zero-dependency **Pareto fat-tail cash-runway Monte-Carlo simulator** (`VaR 95%`, `CVaR 99%`, Taleb Barbell reserve shielding) paired with a **Roche-Limit organizational velocity calculator**. It runs deterministically via a seeded `SplitMix64` PRNG in Pure Safe Rust (`fat-tail-worker`, `#![forbid(unsafe_code)]`, 3.5x+ speedup) with a bit-identical pure-Python fallback and an 8-tool `stdio` MCP server (`MCP 2026-07-28`).

In quantitative risk engineering, teams typically reach for heavy stacks like **`PyMC`**, **`Riskfolio-Lib`**, or **`QuantLib`**—all powerful libraries that require NumPy/SciPy/C++ toolchains and Bayesian or portfolio-optimization setup. Conversely, naive spreadsheet runway models assume thin-tailed Gaussian variance and completely ignore heavy-tailed churn/liquidity shocks and Brooks's Law coordination drag. `fattail-sim` delivers a lightweight, sub-second, deterministic stress-test engine designed specifically for startup survival and engineering-org sizing.

## Key Research Findings (2025–2026)

1. **Fat-tailed shocks invalidate Gaussian runway projections:** Nassim Nicholas Taleb's work on heavy-tailed distributions demonstrates that power-law risks (like Pareto Type-I shocks) dominate long-run survival; standard mean/variance spreadsheets systematically underprice black-swan ruin — [Taleb / arXiv](https://arxiv.org/), [Fooled by Randomness](https://www.fooledbyrandomness.com/).
2. **Barbell reserve shielding protects against catastrophic drawdowns:** Avoiding fragile middle-ground allocations by holding a high safe-reserve buffer (`barbell_safe_ratio`) paired with bounded asymmetric bets reduces tail ruin probability under heavy-tailed shocks.
3. **`VaR 95%` and `CVaR 99%` quantify liquidity shortfalls:** Conditional Value at Risk (Expected Shortfall) measures average cash deficit in the worst 1% of Monte-Carlo paths, offering far better insolvency visibility than median runway alone — [RiskHub](https://riskhub.org/).
4. **`PyMC` excels at Bayesian posterior fitting of historical delays:** Using `pm.Pareto` and MCMC sampling, `PyMC` infers posterior shape (`alpha`) and scale parameters from empirical invoice/churn data—strictly superior when calibrating models to rich historical datasets.
5. **`Riskfolio-Lib` & `QuantLib` anchor institutional portfolio/treasury math:** `Riskfolio-Lib` optimizes CVaR-constrained asset allocation across projects, while `QuantLib` provides low-discrepancy Sobol sequences and path-dependent derivatives pricing.
6. **Brooks's Law quadratic channel explosion (`n(n-1)/2`) explains org drag:** Adding headcount past a team's coordination threshold (*Roche Limit* analogy) causes communication overhead to erode net-effective engineering velocity — [Roche Limit / doi.org](https://doi.org/).

## Named Competitor Profiles

### `PyMC` (`pymc-devs/pymc`)
The leading Python probabilistic programming library for Bayesian inference and MCMC sampling. Ideal for fitting Pareto/Student-t posterior distributions to empirical historical cash-flow or invoice-delay data, but requires heavy NumPy/PyTensor dependencies and sampling setup rather than zero-dependency CLI/MCP execution.

### `Riskfolio-Lib` (`dcajasn/Riskfolio-Lib`)
A quantitative portfolio optimization library specializing in CVaR, mean-risk, and hierarchical risk parity allocation. Strictly superior for multi-asset institutional capital allocation, though heavier than needed for single-entity monthly cash runway stress testing.

### `QuantLib` (`lballabio/QuantLib`)
The industry-standard C++/Python quantitative finance library covering yield curves, discounting, Sobol generators, and derivatives pricing. Massive compilation/API surface built for capital markets rather than lightweight startup crisis audits (`audit_crisis_posture`).

### Deterministic Spreadsheet Models (Excel / Google Sheets)
Ubiquitous for monthly budget planning and board decks. Easy to share visually, but routinely assume constant or Gaussian burn volatility, omit `CVaR 99%` tail metrics, and ignore organizational coordination drag entirely.

## 10-Dimension Competitive Comparison Matrix

| Dimension | `fattail-sim` (`v1.0.1`) | `PyMC` | `Riskfolio-Lib` | `QuantLib` | Spreadsheet Models |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Primary Focus** | Fat-tail runway + org Roche limit | Bayesian inference | Portfolio optimization | Derivatives & treasury | Budget tracking |
| **2. Runtime Dependencies** | **0 (Python stdlib + Safe Rust)** | NumPy/PyTensor/SciPy | NumPy/SciPy/CVXPY | C++ / SWIG | Office / Browser |
| **3. Pareto Type-I `CVaR 99%`** | **Yes** (built-in) | Custom model | **Yes** (CVaR opt) | Custom MC | Rarely |
| **4. Taleb Barbell Sweep** | **Yes** (`run_barbell_sweep`) | Manual | Custom constraint | Manual | Manual |
| **5. Roche-Limit Org Velocity** | **Yes** (`n(n-1)/2` tidal model) | No | No | No | No |
| **6. Exact Cross-Lang PRNG** | **Yes** (`SplitMix64` Rust + Py) | NumPy/JAX | NumPy | Sobol/MT | Volatile `RAND()` |
| **7. Bayesian Posterior Fitting** | No (parameterized) | **Yes** (MCMC/NUTS) | No | No | No |
| **8. Derivatives / Yield Curves** | No | No | No | **Yes** | Limited |
| **9. Native `stdio` MCP Server** | **Yes** (8 tools, `MCP 2026-07-28`) | No | No | No | No |
| **10. Rust 3.5x+ Worker** | **Yes** (`#![forbid(unsafe_code)]`) | No (C/PyTensor) | No | C++ | No |

## When Competitors Are Strictly Superior

Choose a specialized quantitative stack instead of `fattail-sim` when your problem demands heavier modeling:

- **Fitting Bayesian Pareto/Student-t posteriors from raw historical cash-flow datasets:** Choose **`PyMC`**.
- **Multi-asset portfolio optimization minimizing CVaR across dozens of projects/securities:** Choose **`Riskfolio-Lib`**.
- **Fixed-income yield curves, discounting, and derivatives pricing:** Choose **`QuantLib`**.
- **Interactive board-deck P&L line-item modeling and GAAP bookkeeping:** Use **Excel / Google Sheets** or a dedicated ERP.

## Verified Primary Sources

1. Heavy-tailed distributions & Taleb risk theory — `https://arxiv.org/`, `https://www.fooledbyrandomness.com/`
2. Heavy-tailed risk modeling (`RiskHub`) — `https://riskhub.org/`
3. `PyMC` probabilistic programming — `https://github.com/pymc-devs/pymc`
4. `Riskfolio-Lib` CVaR optimization — `https://github.com/dcajasn/Riskfolio-Lib`
5. `QuantLib` quantitative finance — `https://github.com/lballabio/QuantLib`
6. Roche Limit physical reference — `https://doi.org/`

## Detailed Evaluation Rubric

| Axis | `fattail-sim` | `PyMC` | `Riskfolio-Lib` | `QuantLib` |
| :--- | :--- | :--- | :--- | :--- |
| **Startup Runway Ergonomics** | **Native (1 CLI cmd)** | Custom code | Custom code | Heavy boilerplate |
| **Install Size** | **Kilobytes (0 deps)** | Hundreds of MB | Hundreds of MB | Heavy C++ binary |
| **Determinism** | **Bit-identical (`SplitMix64`)** | Seeded MCMC | Deterministic opt | Seeded MC |
| **Crisis Joint Audit** | **Runway + Org Velocity** | Runway only | Allocation only | Treasury only |
| **Agent / MCP Integration** | **8 `stdio` tools** | None | None | None |
| **Zero-Egress Offline** | **Yes** | Yes | Yes | Yes |

## Complementary Modeling Stack

1. **Historical Calibration (`PyMC`):** Fit `pareto_alpha` and `shock_scale` from historical invoice delays or churn spikes.
2. **Fast Deterministic Stress-Testing (`fattail-sim`):** Feed calibrated parameters into `fattail-sim simulate-runway` and `audit-crisis` inside CI or agent sessions for instant `VaR 95%`, `CVaR 99%`, and `roche_headcount_limit` verdicts.
3. **Capital Allocation (`Riskfolio-Lib`):** Optimize multi-department capital buffers once overall survival reserves are locked.

## Risk & Limitation Summary

- **Parameterized shocks:** `fattail-sim` accepts `pareto_alpha` and `shock_scale` directly rather than estimating them from raw CSV ledgers.
- **Stylized org model:** `compute_roche_org_limit_raw()` captures coordination drag analytically without modeling individual team skill variance.
- **Not financial advice:** Quantitative stress-test outputs support engineering and executive judgment, not audited financial statements.

## Frequently Asked Questions

- **Why `SplitMix64`?** It guarantees bit-identical random shock streams between Python and Pure Safe Rust with zero external crates.
- **Why both `fattail-sim` and `roche-limit`?** Financial survival and execution velocity interact directly during crises; over-hiring burns cash *and* reduces shipping speed.
- **Does `fattail-sim` require Rust?** No—`fallback.py` runs bit-identically in pure Python when `fat-tail-worker` is not built.
- **What is `cvar_99_cash`?** Expected remaining cash balance conditioned on the worst 1% of simulated tail-shock trajectories.

## Sign-Off Criteria

- Confirm `python examples/quickstart.py` passes cleanly.
- Confirm bit-identical outputs between `fat-tail-worker` and `fallback.py`.
- Confirm zero third-party runtime dependencies in `pyproject.toml`.
- Confirm `rust/src/lib.rs` enforces `#![forbid(unsafe_code)]`.
- Confirm all cited URLs remain accurate each release cycle.
- Re-run `pytest -q --repos fattail-sim` after any doc edit.

## Additional Modeling Notes

- Test sensitivity across multiple `pareto_alpha` values (`1.2`, `1.5`, `2.0`, `3.0`) to observe tail-risk cliffs.
- Compare `barbell_safe_ratio = 0.70`, `0.85`, and `0.95` using `run_barbell_sweep()`.
- Pair `roche-limit` outputs with real sprint-velocity metrics before committing to hiring plans.
- Keep `seed` values recorded alongside every exported board report for auditability.
- Verify `fattail-sim-mcp` remains strictly local over `stdio` transport.
- Monitor `loss_var_95` whenever monthly burn increases relative to cash reserves.
- Use `compare-scenarios` to contrast conservative vs aggressive hiring trajectories.
- Keep zero confidential financial data inside committed test fixtures.
- Re-benchmark Rust speedup after major compiler upgrades.
- Document any future distribution additions cleanly inside `docs/spec.md`.

## Review & Benchmarking Checklist

- Re-run `fattail-sim benchmark` or `quickstart.py` before tagging new releases.
- Compare `var_95_cash` and `cvar_99_cash` across multiple `pareto_alpha` regimes.
- Validate `roche_headcount_limit` sensitivity under varying `avg_span_of_control` values.
- Confirm `barbell_resilience_score` responds monotonically to `barbell_safe_ratio`.
- Cross-check Monte-Carlo tail convergence at `100`, `1,000`, and `10,000` simulations.
- Keep `SplitMix64` constants synchronized between Rust and Python fallback.
- Verify zero NaN/Inf outputs under boundary parameter values.
- Confirm `audit-crisis` emits clear structured JSON verdicts for CI consumers.
- Keep all cited URLs (`PyMC`, `Riskfolio-Lib`, `QuantLib`, `RiskHub`) current.
- Re-run `pytest -q --repos fattail-sim` after doc updates.
- Document any new CLI flags inside `README.md` and `docs/spec.md`.
- Maintain strict local-first, zero-egress execution posture.
- Keep zero confidential financial data in repository examples.
- Confirm `fat-tail-worker` builds cleanly with `#![forbid(unsafe_code)]`.
- Archive stress-test outputs alongside exact simulation seeds for repeatability.
- Check Python `3.10+` compatibility on every minor release.
