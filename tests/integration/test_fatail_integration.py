"""Integration tests for fattail-sim CLI, MCP server, and 0-Cyrillic purity."""

from __future__ import annotations

import io
import json
import re
from pathlib import Path

from fattail_sim.cli import main as cli_main
from fattail_sim.mcp_server import PROTOCOL_VERSION, TOOLS, run_stdio_server


def test_cli_and_mcp_roundtrip(tmp_path: Path) -> None:
    s1 = tmp_path / "s1.json"
    s2 = tmp_path / "s2.json"
    s1.write_text(
        json.dumps({"cash_reserve": 60_000.0, "monthly_burn": 5_000.0, "months": 12}),
        encoding="utf-8",
    )
    s2.write_text(
        json.dumps({"cash_reserve": 180_000.0, "monthly_burn": 5_000.0, "months": 12}),
        encoding="utf-8",
    )

    assert (
        cli_main(["simulate-runway", "--cash", "150000", "--burn", "5000", "--simulations", "50"])
        == 0
    )
    assert cli_main(["roche-limit", "--headcount", "12", "--layers", "2"]) == 0
    assert cli_main(["barbell-sweep", "--cash", "150000", "--burn", "5000"]) == 0
    assert cli_main(["stress-report", str(s2)]) == 0
    assert cli_main(["compare-scenarios", str(s1), str(s2)]) == 0
    assert (
        cli_main(["audit-crisis", "--cash", "150000", "--burn", "5000", "--headcount", "12"]) == 0
    )
    assert cli_main(["verify-license"]) == 0
    assert cli_main(["benchmark", "--iterations", "10"]) == 0

    reqs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "fatail_verify_license", "arguments": {}},
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in reqs) + "\n")
    stdout = io.StringIO()
    run_stdio_server(stdin, stdout)
    resps = [json.loads(line) for line in stdout.getvalue().strip().splitlines()]
    assert len(resps) == 3
    assert resps[0]["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert len(resps[1]["result"]["tools"]) == len(TOOLS) == 8
    assert resps[2]["result"]["isError"] is False


def test_zero_cyrillic_and_no_forbidden_substring_in_repo() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    cyrillic = re.compile(r"[\u0400-\u04FF]")
    for p in repo_root.rglob("*"):
        if not p.is_file() or ".git" in p.parts or "target" in p.parts or "__pycache__" in p.parts:
            continue
        if p.suffix in {".py", ".rs", ".md", ".toml"}:
            text = p.read_text(encoding="utf-8")
            assert not cyrillic.search(text), f"Cyrillic found in {p}"
            if p.suffix == ".py":
                assert ("shell" + "=") not in text, f"Forbidden substring found in {p}"
