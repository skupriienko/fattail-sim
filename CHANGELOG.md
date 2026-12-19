# Changelog

All notable changes to `fattail-sim` are documented in this file.

## [1.0.2] - 2026-12-12

### Changed
- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.

## [1.0.1] - 2026-12-08

### Changed
- Renamed repository and distribution package from `fat-tail-crisis-sim` to `fattail-sim` (`fattail_sim` Python package, `fattail-sim` and `fattail-sim-mcp` CLI entry points).
- Updated `pyproject.toml` description and `README.md` with pain-first framing, verified quickstart examples, technical architecture reference, `When NOT to Use`, and maintainer metadata.

### Added
- Added runnable `examples/quickstart.py` covering runway simulation, Roche-Limit velocity, Taleb Barbell sweep, and crisis posture audit.
- Added `docs/spec.md` documenting SplitMix64 Pareto runway, Roche-Limit, Rust-first subprocess dispatch, CLI, and MCP contracts.

## [1.0.0] - 2026-12-07

### Added
- Initial release of SplitMix64 Pareto fat-tail runway simulator, Roche-Limit organizational velocity calculator, Pure Safe Rust worker (`#![forbid(unsafe_code)]`), CLI, and MCP server (`2026-07-28`).
