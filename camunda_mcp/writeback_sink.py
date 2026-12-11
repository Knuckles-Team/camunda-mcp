"""Governed deploy sink: execute a released change set of process models.

The engine releases a change set only after arbora approval. Each proposal of the
set carries one BPMN 2.0 or DMN document, its SHA-256 digest and the model id.
The sink deploys the documents to the engine and reports the deployment id and
the deployed definition ids and versions per proposal.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping
from typing import Any

from scion_sdk.writeback_sinks.core import (
    WritebackContext,
    WritebackResult,
    register_sink,
)
from scion_sdk.writeback_sinks.release import ReleasedChangeSet

CHANGE_SET_NOT_RELEASED = "CHANGE_SET_NOT_RELEASED"
PAYLOAD_DIGEST_MISMATCH = "PAYLOAD_DIGEST_MISMATCH"

DOMAIN = "camunda_deploy"
ENABLE_FLAG = "CAMUNDA_ENABLE_WRITE"


class DeployRefused(RuntimeError):
    """The change set is refused before any engine call; ``code`` says why."""

    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        super().__init__(f"{code}: {detail}" if detail else code)


def _digest(document: str) -> str:
    return hashlib.sha256(document.encode("utf-8")).hexdigest()


def _file_name(proposal: Mapping[str, Any]) -> str:
    name = str(proposal.get("file_name") or "")
    if name:
        return name
    document = str(proposal.get("document") or "").lstrip()
    kind = "dmn" if "/DMN/" in document[:600] else "bpmn"
    return f"{proposal['model_id']}.{kind}"


def _definitions(response: Any) -> list[dict[str, Any]]:
    """Deployed definition ids and versions of a Camunda 7 or 8 response."""
    found: list[dict[str, Any]] = []
    if not isinstance(response, Mapping):
        return found
    for group in ("deployedProcessDefinitions", "deployedDecisionDefinitions"):
        entries = response.get(group) or {}
        values = entries.values() if isinstance(entries, Mapping) else entries
        for item in values:
            if isinstance(item, Mapping):
                found.append({"id": item.get("id"), "version": item.get("version")})
    for item in response.get("deployments") or []:
        for kind in ("processDefinition", "decisionDefinition"):
            definition = item.get(kind) if isinstance(item, Mapping) else None
            if isinstance(definition, Mapping):
                found.append(
                    {
                        "id": definition.get("processDefinitionId")
                        or definition.get("decisionDefinitionId"),
                        "version": definition.get("processDefinitionVersion")
                        or definition.get("decisionDefinitionVersion"),
                    }
                )
    return found


class CamundaDeploySink:
    """Write-back sink that deploys the models of a released change set."""

    domain = DOMAIN
    enable_flag = ENABLE_FLAG
    risk_tier = "high_stakes"

    def __init__(self, generation: int | str = 7) -> None:
        self.generation = str(generation)

    def execute(
        self, release: Any, *, client: Any, generation: int | str | None = None
    ) -> list[dict[str, Any]]:
        """Deploy every proposal of a released change set; return one row each."""
        if not isinstance(release, ReleasedChangeSet):
            raise DeployRefused(CHANGE_SET_NOT_RELEASED, "no released change set")
        proposals = list(release.proposals)
        for proposal in proposals:
            document = str(proposal.get("document") or "")
            if _digest(document) != str(proposal.get("digest") or "").lower():
                raise DeployRefused(
                    PAYLOAD_DIGEST_MISMATCH, str(proposal.get("external_id") or "")
                )
        gen = str(generation or self.generation)
        rows = []
        for proposal in proposals:
            rows.append(self._deploy(client, gen, proposal))
        return rows

    def _deploy(
        self, client: Any, generation: str, proposal: Mapping[str, Any]
    ) -> dict[str, Any]:
        model_id = str(proposal["model_id"])
        name = _file_name(proposal)
        document = str(proposal["document"])
        if generation == "8":
            response = client.v8.deploy_resources(
                {"resources": (name, document.encode("utf-8"), "text/xml")}
            )
            deployment_id = _deployment_key(response)
        else:
            response = client.v7.create_deployment(
                deployment_name=model_id,
                enable_duplicate_filtering=True,
                deploy_changed_only=True,
                resources={name: document},
            )
            deployment_id = (
                response.get("id") if isinstance(response, Mapping) else None
            )
        return {
            "external_id": proposal.get("external_id"),
            "model_id": model_id,
            "deployment_id": deployment_id,
            "definitions": _definitions(response),
        }

    def run(
        self, ctx: WritebackContext, ops: dict[str, Any], *, dry_run: bool
    ) -> WritebackResult:
        """Protocol entry point of the SDK sink runner."""
        result = WritebackResult(target=self.domain)
        release = ops.get("_release")
        if not isinstance(release, ReleasedChangeSet):
            result.errors += 1
            result.proposals.append({"code": CHANGE_SET_NOT_RELEASED})
            return result
        if dry_run:
            result.proposals.extend(
                {"op": "deploy", "external_id": p.get("external_id")}
                for p in release.proposals
            )
            return result
        client = ops.get("client")
        if client is None:
            from camunda_mcp.auth import get_client

            client = get_client()
        try:
            rows = self.execute(
                release, client=client, generation=ops.get("generation")
            )
        except DeployRefused as refusal:
            result.errors += 1
            result.proposals.append({"code": refusal.code, "reason": str(refusal)})
            return result
        result.created += len(rows)
        result.proposals.extend(rows)
        return result


def _deployment_key(response: Any) -> Any:
    if isinstance(response, Mapping):
        return response.get("deploymentKey") or response.get("id")
    return None


deploy_sink = register_sink(CamundaDeploySink())
