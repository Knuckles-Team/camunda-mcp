"""What Camunda provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
    DashboardCard,
)

DECLARATION = ConnectorDeclaration.provides_nothing(
    title="Camunda",
    dashboard=DashboardCard(widget_type="camunda", name="Camunda", category="Business", icon="workflow", env_prefix="CAMUNDA"),
)
