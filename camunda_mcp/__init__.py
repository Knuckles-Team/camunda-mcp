"""camunda-mcp: Camunda (7 & 8) API + MCP Server + A2A Server."""

import importlib
import inspect
from typing import Any

__all__: list[str] = []

CORE_MODULES = ["camunda_mcp.api_client"]
OPTIONAL_MODULES = {
    "camunda_mcp.mcp_server": "mcp",
}


def _expose_members(module):
    for name, obj in inspect.getmembers(module):
        if (inspect.isclass(obj) or inspect.isfunction(obj)) and not name.startswith(
            "_"
        ):
            globals()[name] = obj
            if name not in __all__:
                __all__.append(name)


for module_name in CORE_MODULES:
    module = importlib.import_module(module_name)
    _expose_members(module)

_loaded_optional_modules: dict[str, Any] = {}


def _import_module_safely(module_name: str):
    try:
        return importlib.import_module(module_name)
    except ImportError:
        return None


def _optional_module_available(marker: str) -> bool:
    key = next((k for k in OPTIONAL_MODULES if marker in k), None)
    return _import_module_safely(key) is not None if key else False


def _availability_flag(name: str) -> bool | None:
    """Resolve a well-known ``_*_AVAILABLE`` flag, or ``None`` if ``name`` isn't one."""
    if name == "_MCP_AVAILABLE":
        return _optional_module_available("mcp_server")
    return None


def _ensure_optional_module_loaded(module_name: str) -> Any:
    if module_name not in _loaded_optional_modules:
        module = _import_module_safely(module_name)
        if module is not None:
            _loaded_optional_modules[module_name] = module
            _expose_members(module)
    return _loaded_optional_modules.get(module_name)


def _resolve_optional_attribute(name: str) -> Any:
    for module_name in OPTIONAL_MODULES:
        module = _ensure_optional_module_loaded(module_name)
        if module is not None and hasattr(module, name):
            return getattr(module, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __getattr__(name: str) -> Any:
    flag = _availability_flag(name)
    if flag is not None:
        return flag
    return _resolve_optional_attribute(name)


def __dir__() -> list[str]:
    return sorted(list(globals().keys()) + __all__)


from scion_sdk.connector import Connector

from camunda_mcp.api.api_client_camunda7 import Camunda7Api
from camunda_mcp.api.api_client_camunda8 import Camunda8Api
from camunda_mcp.auth import get_client
from camunda_mcp.writeback_sink import deploy_sink

# The SDK registers write-back sinks by domain (imported above); the connector
# exposes the deploy sink for the governed path.
WRITEBACK_SINKS = (deploy_sink,)

connector = Connector(
    tools="camunda_mcp.mcp_server",
    instructions="Camunda MCP Server - process automation for Camunda 7 (Engine REST) and Camunda 8 (Zeebe/Operate/Tasklist REST): process definitions, instances, user tasks, deployments, messaging, jobs and incidents.",
    verbose_targets=(
        {
            "client_cls": Camunda7Api,
            "get_client": lambda: get_client().v7,
            "prefix": "camunda7",
        },
        {
            "client_cls": Camunda8Api,
            "get_client": lambda: get_client().v8,
            "prefix": "camunda8",
        },
    ),
)
