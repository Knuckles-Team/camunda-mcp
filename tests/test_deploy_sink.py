"""CONN-CAMUNDA-MCP-R008: the governed deploy sink executes released change sets."""

import asyncio
import hashlib
import json

import pytest
import requests
from scion_sdk.writeback_sinks import core, get_sink, runner
from scion_sdk.writeback_sinks.release import ReleasedChangeSet, fetch_release

from camunda_mcp.api.api_client_camunda7 import Camunda7Api
from camunda_mcp.writeback_sink import (
    CHANGE_SET_NOT_RELEASED,
    PAYLOAD_DIGEST_MISMATCH,
    CamundaDeploySink,
    DeployRefused,
)

BPMN = '<definitions xmlns="http://www.omg.org/spec/BPMN/20100524/MODEL" id="a"/>'
DMN = '<definitions xmlns="https://www.omg.org/spec/DMN/20191111/MODEL/" id="b"/>'


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def _proposal(n, document, digest=None):
    return {
        "id": f"wp:{n}",
        "external_id": f"ext:{n}",
        "model_id": f"model-{n}",
        "document": document,
        "digest": digest or _digest(document),
    }


class _Transport:
    def __init__(self, proposals):
        self.proposals = proposals

    async def log(self, op):
        queue = op["computation"]["queue_id"]
        return {
            "result": "released",
            "change_set": {
                "change_set_id": f"changeset:{queue}",
                "proposals": self.proposals,
                "approvals": [{"approver": "someone"}],
            },
        }


class _Response:
    status_code = 200
    headers = {"Content-Type": "application/json"}
    encoding = "utf-8"

    def __init__(self, body):
        self._body = json.dumps(body).encode()

    def iter_content(self, chunk_size=0):
        yield self._body

    def close(self):
        pass


class _Client:
    """Recorded engine: one deployment per distinct resource set."""

    def __init__(self, monkeypatch):
        self.calls = []
        self.versions = {}
        monkeypatch.setenv("CAMUNDA7_URL", "http://engine.test/engine-rest")
        monkeypatch.setattr(
            requests.Session,
            "request",
            lambda session, method, url, **kw: self._request(method, url, **kw),
        )
        self.v7 = Camunda7Api(base_url="http://engine.test/engine-rest")

    def _request(self, method, url, **kwargs):
        self.calls.append((method, url))
        name = kwargs["data"]["deployment-name"]
        known = self.versions.setdefault(name, 1)
        return _Response(
            {
                "id": f"dep-{name}",
                "deployedProcessDefinitions": {
                    f"def:{name}:{known}": {
                        "id": f"def:{name}:{known}",
                        "key": name,
                        "version": known,
                    }
                },
            }
        )


@pytest.fixture
def governed(monkeypatch, tmp_path):
    monkeypatch.setattr(runner, "setting", lambda k, d=None, cast=None: True)
    monkeypatch.setattr(
        "scion_sdk.writeback_sinks.governed.ledger_root", lambda: tmp_path / "ledger"
    )


def _release(proposals):
    return asyncio.run(
        fetch_release(_Transport(proposals), "changeset:q1", tenant_id="t")
    )


@pytest.mark.spec("CONN-CAMUNDA-MCP-R008")
@pytest.mark.spec("CONN-CAMUNDA-MCP-R008.1")
def test_released_change_set_deploys_once(monkeypatch):
    client = _Client(monkeypatch)
    release = _release([_proposal(1, BPMN), _proposal(2, DMN)])
    rows = CamundaDeploySink().execute(release, client=client)
    assert [r["model_id"] for r in rows] == ["model-1", "model-2"]
    assert all(r["deployment_id"] and r["definitions"] for r in rows)
    assert len(client.calls) == 2


@pytest.mark.spec("CONN-CAMUNDA-MCP-R008.2")
def test_unreleased_or_mismatched_change_set_refuses_without_calls(monkeypatch):
    client = _Client(monkeypatch)
    sink = CamundaDeploySink()
    with pytest.raises(DeployRefused) as err:
        sink.execute(object(), client=client)
    assert err.value.code == CHANGE_SET_NOT_RELEASED
    bad = _release([_proposal(1, BPMN), _proposal(2, DMN, digest=_digest("other"))])
    with pytest.raises(DeployRefused) as err:
        sink.execute(bad, client=client)
    assert err.value.code == PAYLOAD_DIGEST_MISMATCH
    assert client.calls == []


@pytest.mark.spec("CONN-CAMUNDA-MCP-R008.3")
def test_registered_sink_is_idempotent_on_rerelease(monkeypatch, governed):
    assert isinstance(get_sink("camunda_deploy"), CamundaDeploySink)
    client = _Client(monkeypatch)
    proposals = [_proposal(1, BPMN)]
    outs = []
    for _ in range(2):
        outs.append(
            asyncio.run(
                runner.run_released_writeback(
                    _Transport(proposals),
                    "camunda_deploy",
                    tenant_id="t",
                    change_set_id="changeset:q1",
                    dry_run=False,
                    client=client,
                )
            )
        )
    first, second = (o["proposals"][0] for o in outs)
    assert first["definitions"] == second["definitions"]
    assert {d["version"] for d in second["definitions"]} == {1}
    assert core.get_sink("camunda_deploy") is not None
