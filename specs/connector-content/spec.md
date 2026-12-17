# CONN-CAMUNDA-MCP-CONNECTOR-CONTENT — The connector serves its packaged content

Part: conn.business.camunda-mcp — camunda-mcp

Owner: camunda-mcp. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `camunda-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Why a new spec

The specs of this repository were read; none owns this capability. This spec states it for this connector only.

## Scope and interfaces

In scope: the rows of [requirements.md](requirements.md). Out of scope: the SDK modules and the engine, which own the shared capabilities.

## Cross-connector use cases

### CQ-1 — Which modelled applications run on a deployed process definition?

Classes: `BusinessProcess` here, `ApplicationService` from `archimate-mcp`, `FactSheet` from `leanix-agent`.

- Join keys: the process key `process:<definition key>` of the `process-instance-link` contract, and the application key `app:<name>` on the model side.
- OWL: this connector's anchor edge `hasLinkKey` and the other side's edge meet at one key node; the engine derives `loadsProcess` over it, and every range is a declared core class.
- SHACL: a key node carries one `contract` and one `key`; a definition record carries at most one deployment.
- UQL: match each process definition with its key node and the application elements on the same node, and return the definition, its `deployed` value and the application.

### CQ-2 — Which process definitions have no model element?

Classes: `BusinessProcess` here, `ApplicationLayerElement` from `archimate-mcp`, `ITComponent` from `leanix-agent`.

- Join keys: the process key `process:<definition key>`.
- OWL: `hasLinkKey` on the definition; the absence of a counterpart on the same key node is the answer.
- SHACL: every definition with a usable key has one `hasLinkKey` edge.
- UQL: match definitions whose key node has no model-side record and return the key, the version and the deployment.

### CQ-3 — Which scheduled events concern a deployed process?

Classes: `BusinessProcess` here, `Calendar` from `microsoft-agent`, `CalendarEvent` from `nextcloud-agent`.

- Join keys: the process key `process:<definition key>` read from the event category.
- OWL: `loadsProcess` derived over the key node joins the event to the definition; the range is a declared core class.
- SHACL: an event names at most one process key per category value.
- UQL: match the key node, collect the events that reference it and return each with its start time and the definition it concerns.

## User Scenarios & Testing

### User Story 1 - The connector serves its packaged content (Priority: P1)

The `camunda-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** the behaviour of row `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R001` (default content) is exercised, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt.
2. **Given** the connector is configured, **When** the behaviour of row `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R002` (declare access contracts for the competency reads of camunda-mcp) is exercised, **Then** declare access contracts for the competency reads of camunda-mcp.

### User Story 2 - The engine syncs this system as a federated secondary (Priority: P2)

The engine reads this system's documents through the connector and sends governed changes back.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** the behaviour of row `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R003` is exercised, **Then** its rollup test passes.
4. **Given** the connector is configured, **When** the behaviour of row `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R005` (pack extends only the core ontology) is exercised, **Then** no core class or property is redeclared and no retired IRI base remains. Test: `tests/test_pack_extends_core.py::test_pack_declares_no_core_term`.

### Edge Cases

- If `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R001` is not met, its proving test fails: default content.
- If `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R002` is not met, its proving test fails: declare access contracts for the competency reads of camunda-mcp.
- If `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R005` is not met, its proving test fails: pack extends only the core ontology.

## Requirements

- **FR-001**: Default content. Rows: `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R001`.
- **FR-002**: Declare access contracts for the competency reads of camunda-mcp. Rows: `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R002`.
- **FR-003**: Process and decision definition documents as federated pack sources. Rows: `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R003`.
- **FR-004**: The instance and user task machines are described in the ontology (rollup). Rows: `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R004`, `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R004.1`, `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R004.2`, `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R004.3`.
- **FR-005**: Pack extends only the core ontology. Rows: `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R005`.
- **FR-006**: Business process designer agent: turn procedures and rules into deployed BPMN and DMN. Rows: `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R010`.
- **FR-007**: Human task worker agent: work the approval and review queue without overdue tasks. Rows: `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R011`.
- **FR-008**: Process operator agent: keep business process instances moving and incidents recovered. Rows: `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R012`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R001`.
- **SC-002**: Declare access contracts for the competency reads of camunda-mcp. Rows: `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R002`.
- **SC-005**: No pack term redeclares a core term and no retired IRI base remains. Rows: `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R005`.
- **SC-006**: The prompt `camunda-business-process-designer` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R010`.
- **SC-007**: The prompt `camunda-human-task-worker` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R011`.
- **SC-008**: The prompt `camunda-process-operator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R012`.

## Assumptions

- The external system is reachable with operator-supplied credentials.
- The SDK and engine contracts the rows cite are at the floors declared in `pyproject.toml`.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R001` | [plan.md](plan.md) | T-001 | [test-spec.md](test-spec.md) |
| FR-002 | `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R002` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R004`, `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R004.1`, `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R004.2`, `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R004.3` | [plan.md](plan.md) | T-004 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R005` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-006 | `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R010` | [plan.md](plan.md) | T-003 | [test-spec.md](test-spec.md) |
| FR-007 | `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R011` | [plan.md](plan.md) | T-004 | [test-spec.md](test-spec.md) |
| FR-008 | `CONN-CAMUNDA-MCP-CONNECTOR-CONTENT-R012` | [plan.md](plan.md) | T-005 | [test-spec.md](test-spec.md) |
