"""CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R001: packaged content is served by default."""

import asyncio
import tomllib
from pathlib import Path

import pytest
from fastmcp import Client
from scion_sdk.connector import build_server

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.spec("CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R001")
def test_default_content_surfaces():
    entry = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"][
        "entry-points"
    ]["scion_sdk.connector"]
    assert entry == {"camunda-mcp": "camunda_mcp:connector"}
    prompts = {p.stem for p in (ROOT / "camunda_mcp/prompts").glob("*.json")}

    async def listed():
        _, mcp = build_server("camunda_mcp", command_args=[])
        async with Client(mcp) as client:
            resources = {str(r.uri) for r in await client.list_resources()}
            names = {p.name for p in await client.list_prompts()}
            return resources, names

    resources, names = asyncio.run(listed())
    assert any(r.startswith("skill://") for r in resources)
    assert any(r.startswith("ontology://") for r in resources)
    assert prompts and prompts <= names
