"""Process definitions anchor the process link (CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R007)."""

from __future__ import annotations

from pathlib import Path

import pytest
from link_sync_support import served_edges, sync_records
from scion_sdk.ingest import load_declaration
from scion_sdk.links import get_contract, normalize_key
from scion_sdk.links.contracts import declaration_problem

CONTRACT = "process-instance-link"
SOURCE = "camunda-process-definitions"
ONTOLOGY = (
    Path(__file__).resolve().parents[1] / "camunda_mcp" / "ontology" / "camunda.ttl"
).read_text(encoding="utf-8")


@pytest.mark.spec("CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R007")
def test_the_definitions_source_declares_one_anchor_edge_the_contract_accepts() -> None:
    source = load_declaration("camunda_mcp").source(SOURCE)
    (edge,) = source.edges
    assert (edge.contract, edge.role, edge.relationship, edge.target_field) == (
        CONTRACT,
        "anchor",
        "hasLinkKey",
        "key",
    )
    assert (
        declaration_problem(CONTRACT, edge.role, source.record_type, edge.relationship)
        is None
    )


@pytest.mark.spec("CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R007")
def test_the_definitions_source_maps_the_deployment_onto_the_deployed_property() -> (
    None
):
    declaration = load_declaration("camunda_mcp")
    mapping = declaration.mapping_for(declaration.source(SOURCE))
    assert mapping.ontology_class == "BusinessProcess"
    assert mapping.fields["deploymentId"] == "deployed"
    assert "\n:deployed a owl:DatatypeProperty" in ONTOLOGY


@pytest.mark.spec("CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R007")
async def test_definitions_of_one_key_share_the_process_key_node() -> None:
    records = [
        {"id": "Invoice:1:a1", "key": "Invoice", "version": 1, "deploymentId": "d-1"},
        {"id": "Invoice:2:b2", "key": "invoice", "version": 2, "deploymentId": "d-2"},
        {"id": "order_flow:1:c3", "key": "Order_Flow", "version": 1},
    ]
    report, entities, relationships = await sync_records("camunda_mcp", SOURCE, records)
    assert report.state == "completed" and report.link_refusals == 0
    contract = get_contract(CONTRACT)
    invoice = f"linkkey:{CONTRACT}:{normalize_key(contract, 'Invoice')}"
    flow = f"linkkey:{CONTRACT}:process:order_flow"
    assert invoice.endswith(":process:invoice")
    assert {(r.source.id, r.relationship, r.target) for r in relationships} == {
        ("Invoice:1:a1", "hasLinkKey", invoice),
        ("Invoice:2:b2", "hasLinkKey", invoice),
        ("order_flow:1:c3", "hasLinkKey", flow),
    }
    nodes = {e.id: e.properties for e in entities if e.node_type == "LinkKey"}
    assert nodes[invoice] == {"contract": CONTRACT, "key": "process:invoice"}
    carried = {e.id: e.properties.get("deploymentId") for e in entities}
    assert carried["Invoice:2:b2"] == "d-2"


@pytest.mark.spec("CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R007")
async def test_an_unusable_definition_key_refuses_its_edge_not_the_run() -> None:
    records = [
        {"id": "x:1:z", "key": "not a key!", "version": 1},
        {"id": "ok:1:y", "key": "ok", "version": 1},
    ]
    report, _entities, relationships = await sync_records(
        "camunda_mcp", SOURCE, records
    )
    assert report.state == "completed" and report.submitted == 2
    assert report.link_refusals == 1
    (sample,) = report.link_refusal_samples
    assert (sample.record_id, sample.code, sample.contract) == (
        "x:1:z",
        "LINK_KEY_INVALID",
        CONTRACT,
    )
    assert [r.source.id for r in relationships] == ["ok:1:y"]


@pytest.mark.spec("CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R007")
async def test_the_served_resources_declaration_carries_the_edges() -> None:
    edges = await served_edges("camunda_mcp", "camunda-process-definitions")
    assert {(e.contract, e.role, e.relationship) for e in edges} == {
        ("process-instance-link", "anchor", "hasLinkKey")
    }
