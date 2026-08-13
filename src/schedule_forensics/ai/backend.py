"""AI backend interface + egress-honest routing (§6.F local AI, §6.G/§0 data locality).

A small :class:`AIBackend` protocol (rephrase prose, list/pull/select models) with a default
:class:`~schedule_forensics.ai.null.NullBackend`, the local
:class:`~schedule_forensics.ai.ollama.OllamaBackend` /
:class:`~schedule_forensics.ai.openai_compat.OpenAICompatBackend`, and the remote
:class:`~schedule_forensics.ai.gateway.ApprovedGatewayBackend`.

**Law 1, revised (approved-boundary-only).** Schedule data never crosses a boundary the
operator has not been shown and the accreditation does not cover. Offline and local profiles
transmit nothing. The ``gateway`` profile may transmit — but only to a host pinned in
:data:`~schedule_forensics.net_guard.APPROVED_GATEWAY_HOSTS`, and only behind a banner that
names the endpoint.

**Banner honesty (design-doc finding F1).** :func:`banner_for` no longer asserts
"nothing leaves this machine" for every non-cloud backend. That claim was false whenever the
configured OpenAI-compatible loopback port was a proxy to a remote model, and POLARIS cannot
tell the difference — a genuine local server and a forwarding proxy are both ``127.0.0.1``.
The banner now states, per backend, exactly what the configuration *declares* and explicitly
marks what POLARIS cannot verify. Honest labeling, not proof.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol, runtime_checkable
from urllib.parse import urlparse

#: Deterministic decoding parameters every LOCAL backend sends, so the SAME prompt yields the SAME
#: answer run-to-run (forensic consistency). ``temperature 0`` is greedy decoding; a fixed ``seed``
#: pins any residual sampling. A forensic tool must not give two analysts different prose for one
#: question — the engine is already deterministic; this removes the model as a variability source.
#: These are sent to the gateway too, but a hosted model does NOT guarantee reproducibility — see
#: ``ApprovedGatewayBackend.generate``.
DETERMINISTIC_TEMPERATURE = 0.0
DETERMINISTIC_SEED = 0
DETERMINISTIC_TOP_P = 1.0


class Classification(StrEnum):
    """Project data classification — drives which egress destinations are permitted."""

    CLASSIFIED = "CLASSIFIED"  # default — CUI; local, or an accredited approved gateway
    UNCLASSIFIED = "UNCLASSIFIED"  # operator-asserted non-CUI; unaccredited cloud allowed


class EgressClass(StrEnum):
    """Where a resolved backend actually sends the prompt."""

    NONE = "none"  # no socket is opened, ever
    LOOPBACK = "loopback"  # 127.0.0.1 — but POLARIS cannot see what the peer does with it
    APPROVED = "approved"  # allowlisted, accredited remote endpoint
    UNAPPROVED = "unapproved"  # anything else — never permitted with controlled data


@runtime_checkable
class AIBackend(Protocol):
    """A pluggable AI backend. ``is_local`` False means this backend transmits off the box."""

    name: str
    is_local: bool

    def is_available(self) -> bool: ...
    def list_models(self) -> tuple[str, ...]: ...
    def pull_model(self, model: str) -> None: ...
    def generate(self, prompt: str) -> str: ...


@dataclass(frozen=True)
class AIConfig:
    """AI settings. Defaults are the safe ones: CLASSIFIED + local Ollama.

    The approved-gateway endpoint, model and credential are deliberately NOT fields here —
    they come from the process environment (see ``ai.gateway``), so an operator cannot type an
    arbitrary URL into the settings form and no gateway credential is ever persisted in
    POLARIS's saved state.
    """

    classification: Classification = Classification.CLASSIFIED
    backend: str = "ollama"  # "null" | "ollama" | "openai" | "gateway" | "cloud"
    model: str = "qwen2.5:7b-instruct"
    endpoint: str = "http://127.0.0.1:11434"
    qa_mode: str = "annotate"  # "annotate" | "strict" | "interpretive"
    openai_endpoint: str = "http://127.0.0.1:1234"
    second_backend: str = "none"  # "none" | "ollama" | "openai"
    second_model: str = ""
    gen_timeout: float = 3600.0


@dataclass(frozen=True)
class Banner:
    """The persistent UI banner state.

    ``cloud_active`` drives the warning styling in ``web.chrome`` and is True for ANY backend
    that transmits off the machine — including the approved gateway. Data leaving is data
    leaving; the text explains whether the destination is accredited.
    """

    cloud_active: bool
    endpoint: str | None
    text: str
    egress: EgressClass = EgressClass.NONE
    verified: bool = True  # False = POLARIS is repeating a declaration it cannot check


def _host(endpoint: str) -> str:
    return urlparse((endpoint or "").strip()).hostname or endpoint or "(unset)"


def banner_for(config: AIConfig) -> Banner:
    """The persistent UI banner for a config's declared egress.

    Truthfulness rules:

    * ``null`` — no model and no socket. The only case where "nothing leaves" is provable.
    * ``ollama`` — POLARIS starts and supervises this server itself, so a local claim is
      defensible.
    * ``openai`` — a loopback OpenAI-compatible endpoint. POLARIS **cannot verify** what that
      peer does with the bytes; a forwarding proxy is indistinguishable from a local model
      server. The banner says so instead of promising locality.
    * ``gateway`` — an allowlisted accredited endpoint. Data leaves, and the banner names where.
    * ``cloud`` — unaccredited remote. Unchanged: UNCLASSIFIED only, loud warning.
    """
    if config.backend == "gateway":
        # The endpoint lives in the environment; import lazily so this module has no hard
        # dependency on the gateway backend being importable.
        try:
            from schedule_forensics.ai.gateway import gateway_config_from_env

            endpoint, _model, _key = gateway_config_from_env()
        except Exception:  # pragma: no cover - defensive
            endpoint = ""
        host = _host(endpoint)
        return Banner(
            cloud_active=True,
            endpoint=endpoint or None,
            text=(
                f"{config.classification.value} — AI via APPROVED GATEWAY {host}. "
                "Schedule facts LEAVE this machine to that endpoint. The host is allowlisted "
                "in code; its accreditation is an organizational assertion, not verified here."
            ),
            egress=EgressClass.APPROVED,
            verified=False,
        )

    if config.backend == "cloud":
        if config.classification is Classification.UNCLASSIFIED:
            return Banner(
                cloud_active=True,
                endpoint=config.endpoint,
                text=(
                    f"UNCLASSIFIED MODE — AI may send to external endpoint {config.endpoint}. "
                    "Do not use with CUI."
                ),
                egress=EgressClass.UNAPPROVED,
                verified=False,
            )
        return Banner(
            cloud_active=False,
            endpoint=None,
            text="Cloud backend refused while CLASSIFIED — falling closed to the offline model.",
            egress=EgressClass.NONE,
        )

    if config.backend == "openai":
        return Banner(
            cloud_active=False,
            endpoint=config.openai_endpoint,
            text=(
                f"AI via OpenAI-compatible server at {config.openai_endpoint}. POLARIS cannot "
                "verify what a loopback server does with the data — a forwarding proxy looks "
                "identical to a local model. Confirm the peer is a genuine local model server "
                "before using controlled data."
            ),
            egress=EgressClass.LOOPBACK,
            verified=False,
        )

    if config.backend == "ollama":
        return Banner(
            cloud_active=False,
            endpoint=config.endpoint,
            text=f"Local Ollama at {config.endpoint} — no data leaves this machine.",
            egress=EgressClass.LOOPBACK,
        )

    return Banner(
        cloud_active=False,
        endpoint=None,
        text="Offline (no model) — no data leaves this machine.",
        egress=EgressClass.NONE,
    )


#: The banner shown whenever routing falls closed to the Null backend. Provable: no model was
#: resolved, so no socket is opened and nothing can leave.
OFFLINE_BANNER = Banner(
    cloud_active=False,
    endpoint=None,
    text="Offline (no model reachable) — no data leaves this machine.",
    egress=EgressClass.NONE,
)


def route_backend(
    config: AIConfig,
    *,
    null_backend: AIBackend,
    ollama_backend: AIBackend | None = None,
    openai_backend: AIBackend | None = None,
    cloud_backend: AIBackend | None = None,
    gateway_backend: AIBackend | None = None,
) -> tuple[AIBackend, Banner]:
    """Select the backend, failing closed — never auto-escalating egress (§0.2).

    * ``gateway``: permitted under **either** classification, because the destination is pinned
      to the compiled-in approved allowlist — that allowlist *is* the authorization. If the
      backend could not be constructed (endpoint not allowlisted, no credential, unreachable),
      routing falls closed to Null rather than silently serving a different model.
    * ``cloud``: UNCLASSIFIED only, and only when a cloud backend is actually supplied.
    * ``ollama`` / ``openai``: local servers, used when reachable.
    * anything else: Null.

    The banner returned always describes the backend that was ACTUALLY resolved — a config that
    asked for egress but fell closed reports the offline banner, never the egress one.
    """
    if config.backend == "gateway":
        if gateway_backend is not None and gateway_backend.is_available():
            return gateway_backend, banner_for(config)
        # Do NOT fall back to a different model — an operator who selected the accredited path
        # must not be silently served by something else.
        return null_backend, OFFLINE_BANNER

    if config.backend == "cloud":
        if config.classification is Classification.UNCLASSIFIED and cloud_backend is not None:
            return cloud_backend, banner_for(config)
        return null_backend, OFFLINE_BANNER

    if config.backend == "ollama" and ollama_backend is not None and ollama_backend.is_available():
        return ollama_backend, banner_for(config)
    if config.backend == "openai" and openai_backend is not None and openai_backend.is_available():
        return openai_backend, banner_for(config)

    return null_backend, OFFLINE_BANNER
