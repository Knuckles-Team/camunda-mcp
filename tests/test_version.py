"""CONN-CAMUNDA-MCP-R001: the connector reports its released version."""

import tomllib
from pathlib import Path

import pytest

import camunda_mcp.api_client as api_client

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.spec("CONN-CAMUNDA-MCP-R001")
def test_reported_version_matches_the_released_package():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    assert api_client.__version__ == project["version"]
