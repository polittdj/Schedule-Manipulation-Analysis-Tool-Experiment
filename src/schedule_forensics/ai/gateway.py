"""ApprovedGatewayBackend — a REMOTE model server inside an accredited boundary (Law 1, revised).

This is the first backend in POLARIS that deliberately sends schedule facts **off the machine**.
It is permitted only because the destination is pinned, in code, to an
:data:`~schedule_forensics.net_guard.APPROVED_GATEWAY_HOSTS` entry — an endpoint whose
accreditation covers the data POLARIS handles. Everything else about Law 1 is unchanged: no
cloud SDK enters the runtime (stdlib ``urllib`` only, so ``net_guard.assert_local_only`` still
passes), redirects are refused so a 3xx cannot bounce a payload to an unapproved host, and an
endpoint that is not on the allowlist raises :class:`CUIEgressError` at construction.

**Configuration is environment-only, by design.** The endpoint, model and credential are read
from the process environment, never from the settings form and never from a persisted config
file — so an operator cannot type an arbitrary URL into the UI and cannot leave a gateway
credential sitting in POLARIS's saved state.

    POLARIS_GATEWAY_ENDPOINT   https://<allowlisted host>      (required)
    POLARIS_GATEWAY_MODEL      the model id the gateway serves (required)
    POLARIS_GATEWAY_API_KEY    bearer token                    (required)

The gateway speaks the OpenAI ``/v1`` REST dialect (``GET /v1/models``,
``POST /v1/chat/completions``), the same shapes
:class:`~schedule_forensics.ai.openai_compat.OpenAICompatBackend` already uses.

**What this backend does NOT do.** It does not verify the accreditation of the host it talks
to. The allowlist is an *assertion maintained by whoever edits it*, and it must be backed by a
written authorization naming the data classifications, retention policy and models the endpoint
is approved for. Adding a host to that list is a security decision, not a convenience.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

from schedule_forensics.ai.backend import DETERMINISTIC_SEED, DETERMINISTIC_TEMPERATURE
from schedule_forensics.ai.ollama import probe_error_text
from schedule_forensics.net_guard import (
    GATEWAY_API_KEY_ENV,
    GATEWAY_ENDPOINT_ENV,
    GATEWAY_MODEL_ENV,
    CUIEgressError,
    approved_gateway_accreditations,
    is_approved_gateway_endpoint,
)

#: Signature of the injectable HTTP opener (url, body, timeout, bearer) -> response text.
GatewayOpener = Any


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Refuse every redirect (fail closed).

    The allowlist check runs once, against the configured endpoint. urllib would otherwise
    follow a 3xx ``Location`` — including one naming a host that is NOT on the allowlist — and
    re-send the request body there. Returning ``None`` surfaces the 3xx as an error instead.
    """

    def redirect_request(self, *_args: Any, **_kwargs: Any) -> None:
        return None


_NO_REDIRECT_OPENER = urllib.request.build_opener(_NoRedirect)


def _https_opener(url: str, data: bytes | None, timeout: float, bearer: str) -> str:
    """stdlib-only HTTPS request with bearer auth and no redirects.

    nosec note: :class:`ApprovedGatewayBackend` validates the endpoint against the compiled-in
    allowlist before this is ever reached, so the URL is an https URL on an approved host.
    """
    method = "POST" if data is not None else "GET"
    request = urllib.request.Request(url, data=data, method=method)  # nosec B310
    request.add_header("Content-Type", "application/json")
    request.add_header("Authorization", f"Bearer {bearer}")
    with _NO_REDIRECT_OPENER.open(request, timeout=timeout) as response:  # nosec B310
        body: bytes = response.read()
    return body.decode("utf-8")


def gateway_config_from_env() -> tuple[str, str, str]:
    """``(endpoint, model, api_key)`` from the environment; empty strings when unset."""
    return (
        (os.environ.get(GATEWAY_ENDPOINT_ENV) or "").strip(),
        (os.environ.get(GATEWAY_MODEL_ENV) or "").strip(),
        (os.environ.get(GATEWAY_API_KEY_ENV) or "").strip(),
    )


class ApprovedGatewayBackend:
    """A remote, allowlisted, accredited model gateway reached over HTTPS, stdlib only."""

    name = "gateway"
    #: False — this backend transmits off the machine. Every consumer that branches on
    #: ``is_local`` must treat it as egress.
    is_local = False

    def __init__(
        self,
        endpoint: str = "",
        model: str = "",
        api_key: str = "",
        *,
        timeout: float = 600.0,
        probe_timeout: float = 8.0,
        opener: Any | None = None,
    ) -> None:
        env_endpoint, env_model, env_key = gateway_config_from_env()
        endpoint = (endpoint or env_endpoint).strip()
        model = (model or env_model).strip()
        api_key = (api_key or env_key).strip()

        if not is_approved_gateway_endpoint(endpoint):
            raise CUIEgressError(
                f"ApprovedGatewayBackend endpoint must be an https URL on an allowlisted "
                f"approved host, got {endpoint!r}. Set {GATEWAY_ENDPOINT_ENV} to an entry in "
                "net_guard.APPROVED_GATEWAY_HOSTS — an arbitrary endpoint is refused (Law 1)."
            )
        if not api_key:
            raise CUIEgressError(
                f"ApprovedGatewayBackend requires a credential in {GATEWAY_API_KEY_ENV}. "
                "Refusing to start an unauthenticated egress path (fail closed)."
            )

        self.endpoint = endpoint.rstrip("/")
        self.model = model
        self._api_key = api_key
        self._timeout = timeout
        self._probe_timeout = probe_timeout
        self._open = opener or _https_opener

    # -- introspection used by the banner and the settings diagnostics -------------------

    @property
    def host(self) -> str:
        from urllib.parse import urlparse

        return urlparse(self.endpoint).hostname or ""

    @property
    def accreditations(self) -> frozenset[str]:
        """Accreditation labels the allowlist records for this host (assertion, not proof)."""
        return approved_gateway_accreditations(self.host)

    # -- AIBackend protocol --------------------------------------------------------------

    def _get(self, path: str, *, timeout: float | None = None) -> Any:
        return json.loads(
            self._open(
                f"{self.endpoint}{path}",
                None,
                self._timeout if timeout is None else timeout,
                self._api_key,
            )
        )

    def _post(self, path: str, payload: dict[str, Any]) -> Any:
        data = json.dumps(payload).encode("utf-8")
        return json.loads(self._open(f"{self.endpoint}{path}", data, self._timeout, self._api_key))

    def is_available(self) -> bool:
        return self.unavailable_reason() is None

    def unavailable_reason(self) -> str | None:
        """``None`` when the gateway answers, else a short human reason."""
        try:
            self._get("/v1/models", timeout=self._probe_timeout)
        except Exception as exc:  # any failure means "not reachable" — report why
            return probe_error_text(exc)
        return None

    def list_models(self) -> tuple[str, ...]:
        payload = self._get("/v1/models", timeout=self._probe_timeout)
        data = payload.get("data", []) if isinstance(payload, dict) else []
        return tuple(str(m["id"]) for m in data if isinstance(m, dict) and "id" in m)

    def pull_model(self, model: str) -> None:
        raise RuntimeError(
            "An approved gateway serves a fixed catalog — select a model id it already offers "
            "instead of pulling."
        )

    def generate(self, prompt: str) -> str:
        """One non-streaming chat completion (``POST /v1/chat/completions``).

        NOTE ON DETERMINISM (design-doc finding F5): the deterministic decoding parameters below
        are sent for consistency with the local backends, but a hosted model — especially an
        extended-thinking one — does NOT guarantee run-to-run reproducibility, and a gateway may
        drop ``seed`` entirely. Treat gateway prose as reproducible *from record* (the persisted
        answer), never as deterministic.
        """
        payload = self._post(
            "/v1/chat/completions",
            {
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                "temperature": DETERMINISTIC_TEMPERATURE,
                "seed": DETERMINISTIC_SEED,
            },
        )
        try:
            content = payload["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            return ""
        return str(content)
