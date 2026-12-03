"""Shared, bounded HTTP client for the Camunda API wrapper."""

import base64
import json as jsonlib
import math
from typing import Any
from urllib.parse import quote, urljoin, urlsplit

import requests
from scion_sdk.tls.profile import ResolvedTLSProfile
from scion_sdk.tls.resolve import resolve_tls_profile

DEFAULT_TIMEOUT_SECONDS = 30.0
DEFAULT_MAX_RESPONSE_BYTES = 8 * 1024 * 1024


def resource_files(resources: dict[str, str] | None) -> dict[str, Any]:
    """Multipart parts of a deployment: one part per file name and text content."""
    return {
        name: (name, str(content).encode("utf-8"), "application/octet-stream")
        for name, content in (resources or {}).items()
    }


def upload_part(
    field: str, content: str | None, filename: str | None
) -> dict[str, Any] | None:
    """One uploaded multipart part (binary variable data, attachment content)."""
    if content is None:
        return None
    return {field: (filename or field, str(content).encode("utf-8"))}


class ApiClientBase:
    """Thin requests.Session wrapper with token / basic-auth support.

    Camunda speaks several content types (JSON for the engine REST and the
    Camunda 8 REST APIs, ``multipart/form-data`` for deployments). Callers pass
    an explicit ``content_type``/``accept`` so this base never forces JSON on a
    payload that needs otherwise.
    """

    @staticmethod
    def _masked_token(token: str) -> str:
        """Return a masked version of the token for safe logging/display."""
        if len(token) <= 8:
            return "***"
        return token[:4] + "..." + token[-4:]

    def __init__(
        self,
        base_url: str,
        token: str | None = None,
        username: str | None = None,
        password: str | None = None,
        tls_profile: ResolvedTLSProfile | None = None,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
        max_response_bytes: int = DEFAULT_MAX_RESPONSE_BYTES,
    ):
        self.base_url = self._validated_url(base_url).rstrip("/") + "/"
        self.token = token
        self.username = username
        self.password = password
        self.last_etag: str | None = None
        self.timeout_seconds = float(timeout_seconds)
        self.max_response_bytes = int(max_response_bytes)
        if not math.isfinite(self.timeout_seconds) or self.timeout_seconds <= 0:
            raise ValueError("Camunda timeout must be a finite positive number")
        if not 1 <= self.max_response_bytes <= 64 * 1024 * 1024:
            raise ValueError("Camunda response limit is outside the allowed range")

        self._allowed_origins = {self._origin(self.base_url)}
        self._session = requests.Session()
        self.tls_profile = tls_profile or resolve_tls_profile("camunda")
        self.tls_profile.configure_requests_session(self._session)

        if token:
            self._session.headers.update({"Authorization": f"Bearer {token}"})
        elif username and password:
            self._session.auth = (username, password)

    @staticmethod
    def _validated_url(url: str) -> str:
        candidate = str(url).strip()
        parsed = urlsplit(candidate)
        if (
            parsed.scheme.lower() not in {"http", "https"}
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.fragment
        ):
            raise ValueError("Camunda endpoint URL is invalid")
        return candidate

    @classmethod
    def _origin(cls, url: str) -> tuple[str, str, int]:
        parsed = urlsplit(cls._validated_url(url))
        scheme = parsed.scheme.lower()
        return (
            scheme,
            str(parsed.hostname).lower().rstrip("."),
            int(parsed.port or (443 if scheme == "https" else 80)),
        )

    def allow_origin(self, url: str | None) -> None:
        """Register one configured Camunda surface as an outbound capability."""

        if url:
            self._allowed_origins.add(self._origin(url))

    def _resolve_target_url(self, endpoint: str) -> str:
        if urlsplit(endpoint).scheme:
            url = self._validated_url(endpoint)
        else:
            url = urljoin(self.base_url, endpoint.lstrip("/"))
        if self._origin(url) not in self._allowed_origins:
            raise ValueError("Camunda request origin was not configured")
        return url

    @staticmethod
    def _build_request_headers(
        content_type: str | None,
        accept: str | None,
        headers: dict[str, str] | None,
    ) -> dict[str, str]:
        req_headers: dict[str, str] = {}
        if content_type:
            req_headers["Content-Type"] = content_type
        if accept:
            req_headers["Accept"] = accept
        if headers:
            req_headers.update(headers)
        return req_headers

    def _check_declared_length(self, response: requests.Response) -> None:
        declared_length = response.headers.get("Content-Length")
        if not declared_length:
            return
        try:
            if int(declared_length) > self.max_response_bytes:
                raise RuntimeError("Camunda response exceeded its size limit")
        except ValueError as exc:
            raise RuntimeError("Camunda response length was invalid") from exc

    def _read_bounded_body(self, response: requests.Response) -> bytearray:
        self._check_declared_length(response)
        body = bytearray()
        for chunk in response.iter_content(chunk_size=64 * 1024):
            body.extend(chunk)
            if len(body) > self.max_response_bytes:
                raise RuntimeError("Camunda response exceeded its size limit")
        return body

    @staticmethod
    def _wire_value(value: Any) -> Any:
        if isinstance(value, bool):
            return "true" if value else "false"
        if isinstance(value, (list, tuple, set)):
            return ",".join(str(ApiClientBase._wire_value(v)) for v in value)
        return value

    @classmethod
    def _wire_params(cls, params: dict[str, Any] | None) -> dict[str, Any] | None:
        """Query parameters as the engine parses them.

        Java's ``Boolean.parseBoolean`` expects lowercase ``true``/``false`` (Python
        would send ``True``), list filters (``...In``) are comma-separated, and
        unset (``None``) parameters are dropped.
        """
        if not params:
            return None
        return {
            key: cls._wire_value(value)
            for key, value in params.items()
            if value is not None
        }

    @staticmethod
    def _decode_body(body: bytearray, response: requests.Response) -> Any:
        ctype = response.headers.get("Content-Type", "").lower()
        if "json" in ctype:
            try:
                return jsonlib.loads(body.decode(response.encoding or "utf-8"))
            except (UnicodeDecodeError, jsonlib.JSONDecodeError) as exc:
                raise RuntimeError("Camunda returned invalid JSON") from exc
        if ctype and not ctype.startswith("text/") and "xml" not in ctype:
            return {
                "status": "success",
                "content_type": ctype,
                "base64": base64.b64encode(bytes(body)).decode("ascii"),
            }
        return {
            "status": "success",
            "text": body.decode(response.encoding or "utf-8", errors="replace"),
        }

    def _engine_error(self, response: requests.Response) -> str:
        """The engine's own ``type: message`` for a failed call, bounded."""
        try:
            body = self._read_bounded_body(response)
            detail = jsonlib.loads(body.decode(response.encoding or "utf-8"))
        except (RuntimeError, UnicodeDecodeError, ValueError):
            return ""
        if not isinstance(detail, dict) or not detail.get("message"):
            return ""
        text = f"{detail.get('type') or 'Error'}: {detail['message']}"
        return ": " + text[:500]

    def _parse_response(self, response: requests.Response) -> Any:
        self.last_etag = response.headers.get("ETag")
        if response.status_code >= 300:
            raise RuntimeError(
                f"Camunda API returned HTTP {response.status_code}"
                + self._engine_error(response)
            )
        if response.status_code == 204:
            return {"status": "success"}

        body = self._read_bounded_body(response)
        if not body.strip():
            return {"status": "success"}
        return self._decode_body(body, response)

    def _call(
        self,
        method: str,
        template: str,
        *,
        path: dict[str, str] | None = None,
        params: dict[str, Any] | None = None,
        body: Any = None,
        form: dict[str, Any] | None = None,
        files: dict[str, Any] | None = None,
        accept: str = "application/json",
    ) -> Any:
        """One engine REST operation: fill the path, send query, body or form."""
        endpoint = template
        for name, value in (path or {}).items():
            endpoint = endpoint.replace("{" + name + "}", quote(str(value), safe=""))
        json_body = body
        if json_body is None and method in ("POST", "PUT") and form is None:
            json_body = {}
        return self.request(
            method,
            endpoint.lstrip("/"),
            params=params,
            json=json_body if form is None and not files else None,
            data=self._wire_params(form) if form is not None or files else None,
            files=files or None,
            content_type="application/json" if form is None and not files else None,
            accept=accept,
        )

    def request(
        self,
        method: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
        data: Any | None = None,
        json: Any | None = None,
        files: Any | None = None,
        content_type: str | None = None,
        accept: str | None = None,
        headers: dict[str, str] | None = None,
    ) -> Any:
        """Perform an HTTP request and return parsed JSON, or raw text.

        Returns a dict when the response is JSON, otherwise
        ``{"status": "success", "text": <body>}``. Raises on HTTP >= 400.
        """
        url = self._resolve_target_url(endpoint)
        req_headers = self._build_request_headers(content_type, accept, headers)

        response = self._session.request(
            method=method,
            url=url,
            headers=req_headers or None,
            params=self._wire_params(params),
            data=data,
            json=json,
            files=files,
            timeout=self.timeout_seconds,
            allow_redirects=False,
            stream=True,
        )
        try:
            return self._parse_response(response)
        finally:
            response.close()
