# Camunda

Connects to Camunda 7 so you can complete user tasks, add comments and attachments, deploy process definitions, and create users.

**Ask your agent**

- Which tasks are still open for my team?
- Can you deploy the updated loan approval process?
- Who is missing from the finance group?

**Use it through Arbora.** Connect your assistant once with `arbora plugin install --harness <your harness>`,
then ask in plain words, or look for its tools with `find(intent="Camunda tools")`. [How to use Arbora](/use/).

**Install it on its own**

```
pip install camunda-mcp
```

**What needs your approval.** Anything that changes data asks first, for example `camunda7_create_task`, `camunda7_complete`, `camunda7_claim`, `camunda7_delegate_task`.

## Overview

`camunda-mcp` wraps the Camunda process automation APIs with thin, deterministic MCP
tools, supporting both platforms from a single server. It provides:

- **`Api`** — a facade (`camunda_mcp.api_client`) holding both the Camunda 7 Engine
  REST client (`Camunda7Api`) and the Camunda 8 Zeebe / Operate / Tasklist client
  (`Camunda8Api`), each constructed lazily so a server configured for one platform
  never needs the other's URLs or credentials.
- **MCP tools** — one tool per API operation, `camunda7_<operation>` (386, the whole Operaton / Camunda 7 engine REST API) and
  `camunda8_<operation>` (24), plus `camunda_ingest_processes`.
  capability through a Pydantic-AI graph agent for agent-to-agent orchestration.

## Explore the documentation

<div class="grid cards" markdown>

- :material-rocket-start: **[Installation](installation.md)** — pip, source, extras, and the prebuilt Docker image.
- :material-server-network: **[Deployment](deployment.md)** — run the MCP and agent servers, Docker Compose, Caddy + Technitium.
- :material-console: **[Usage](usage.md)** — the MCP tools, the `Api` client, and the CLI.
- :material-database-cog: **[Backing Platform](platform.md)** — deploy Camunda with Docker.
- :material-text-box-outline: **[Overview](overview.md)** — the Camunda 7 / Camunda 8 surface.
- :material-tag-multiple: **[Concepts](concepts.md)** — the `CONCEPT:CAMUNDA-*` registry.

</div>

## Quick start

```bash
pip install "camunda-mcp[mcp]"
camunda-mcp                       # stdio MCP server (default transport)
```

Connect it to a Camunda platform:

```bash
export CAMUNDA_PLATFORM=7
export CAMUNDA7_URL=http://your-camunda:8080/engine-rest
camunda-mcp --transport streamable-http --host 0.0.0.0 --port 8000
```

See **[Installation](installation.md)** and **[Deployment](deployment.md)** for the
full matrix (PyPI extras, Docker image, all transports, the agent server, reverse
proxy, DNS).

## Spec delivery

[Spec delivery dashboard](spec-delivery/). No owned specs are recorded yet.
Missing requirement and code mappings remain unknown.
