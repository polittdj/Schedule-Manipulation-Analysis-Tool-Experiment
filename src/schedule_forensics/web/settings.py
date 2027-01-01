"""The /settings page family: AI configuration, its diagnostics, and the local-backend
constructors the page configures.

Monolith split, phase 4 slice 25 (ADR-0390), extracted VERBATIM from ``web/app.py``: every
definition moves byte-for-byte — docstrings, comments and HTML f-strings unchanged — and only the
module boundary is new. It was the LAST page family to leave ``app.py``; the /groups page is in
``web/routes_schedule.py`` (ADR-0604).

The seam is the AST transitive closure of the family's entry points, seeded on the EXACT route
list — ``GET/POST /settings``, ``GET /api/ai/models``, ``POST /settings/ai-off``. **Twelve names,
not seven.** Seven are the page family proper (``_settings_body``, the explainer, and the status /
runtime notes it renders). The other five are the AI-backend closure the family unavoidably drags
with it, and it takes TWO rounds to reach: ``_ai_status_note`` and ``_settings_body`` call
``_ollama_or_none`` / ``_openai_or_none``, ``_settings_body`` calls ``_second_backend`` — and
``_second_backend`` in turn needs ``_UseMarking`` and ``_BACKEND_PROBE_TTL``. A cut priced at the
first round would have left the module unimportable.

**Zero forced descents.** ADR-0351's rule is that a symbol an extracted module needs must live AT
OR BELOW that module's layer, and there are two ways to satisfy it: descend into ``components.py``,
or move here. Only a referrer inside another EXTRACTED module can force the first, because such a
module cannot import sideways or up — and an AST scan over every extracted view module finds no
reference to any of the five. ``_active_backend`` and ``_ask_response`` stayed with the routes
(``web/routes_ai.py`` today), which import all five from here. ``components.py`` was rejected on its own
charter rather than on layering: its membership was MEASURED at three-or-more page families of
shared *presentation* primitives, and AI-backend construction is neither shared that widely nor
presentation.

One consequence of the boundary is named here rather than hidden: ``_UseMarking``'s exception-path
debug call is ``logging.getLogger(__name__)``, so its logger name follows the module —
``schedule_forensics.web.app`` becomes ``schedule_forensics.web.settings``. The line's TEXT is
byte-identical; ``__name__`` is not text. Nothing observes it (it fires only when a caller's
``record_use`` hook raises, and no test or render asserts that logger), and rewriting it to a
string literal would trade a verbatim move for a hard-coded lie.

Layering: ``app`` -> ``settings`` -> ``components`` -> ``chrome`` -> ``state`` -> engine/ai/model.
Nothing here imports ``web.app``.
"""

from __future__ import annotations

import logging
import os
import time
from collections.abc import Callable

from schedule_forensics.ai import (
    AIBackend,
    AIConfig,
    NullBackend,
    factory,
    route_backend,
    txlog,
)
from schedule_forensics.ai.completion import MAX_ANSWER_TOKENS, MIN_ANSWER_TOKENS
from schedule_forensics.ai.ollama import MAX_NUM_CTX, MIN_NUM_CTX, is_auth_refusal
from schedule_forensics.ai.refusal import expired_key_details
from schedule_forensics.net_guard import APPROVED_GATEWAY_ENDPOINTS
from schedule_forensics.web.chrome import _ASSET_VERSION, _e, _observed_banner
from schedule_forensics.web.components import _user_tip
from schedule_forensics.web.state import SessionState, _SettingsReceipt

# The construction bodies moved DOWN to ``ai/factory.py`` (DoD 001b) so the observed-banner
# derivation can build the same candidates the router uses. These module-global re-binds keep
# the historic names: callers here and in ``routes_ai.py`` look the names up on their own module,
# so the tests that monkeypatch ``settings._ollama_or_none`` / ``routes_ai._ollama_or_none``
# intercept exactly the call sites they name. ``_gateway_or_none`` (ADR-0402) follows
# the same convention from birth.
_ollama_or_none = factory.ollama_or_none
_openai_or_none = factory.openai_or_none
_gateway_or_none = factory.gateway_or_none


class _UseMarking:
    """Transparent :class:`AIBackend` wrapper reporting a SUCCESSFUL generate to the desktop
    launcher's ``record_use`` hook (ADR-0315). Marking rides the generation only — probes,
    model lists, and the settings render never mark (nothing but a generation loads a model
    into VRAM) — so shutdown's used-but-never-engaged GPU-release tier fires exactly when the
    session really used the AI. Model/endpoint are captured from the CONFIG at wrap time, not
    read off the inner backend, so a test fake without those attributes records real values."""

    def __init__(
        self, inner: AIBackend, hook: Callable[[str, str], None], model: str, endpoint: str
    ) -> None:
        self._inner = inner
        self._hook = hook
        self._model = model
        self._endpoint = endpoint
        self.name = inner.name
        self.is_local = inner.is_local

    @property
    def last_stats(self) -> object | None:
        """The wrapped backend's last generation measurement (OR-11c).

        Without this the wrapper SWALLOWS it: `_active_backend` wraps every routed Ollama,
        so the truncation disclosure would be silently absent in exactly the deployed
        configuration it exists for, and present only in tests.
        """
        return getattr(self._inner, "last_stats", None)

    @property
    def last_completion(self) -> object | None:
        """The wrapped backend's last completion evidence (ADR-0486) — the same swallow the
        property above prevents, for the cut / empty-answer disclosures. Only a routed Ollama
        is wrapped today (ADR-0315), and Ollama has no ``last_completion``; this exists so an
        extension of the wrapping to the OpenAI-compatible backends cannot silently hide the
        disclosure — its unit test pins the forwarding on the wrapper itself."""
        return getattr(self._inner, "last_completion", None)

    def is_available(self) -> bool:
        return self._inner.is_available()

    def list_models(self) -> tuple[str, ...]:
        return self._inner.list_models()

    def pull_model(self, model: str) -> None:
        self._inner.pull_model(model)

    def generate(self, prompt: str) -> str:
        text = self._inner.generate(prompt)
        try:  # marking must never break an answer
            self._hook(self._model, self._endpoint)
        except Exception:  # pragma: no cover - defensive; the hook is already best-effort
            logging.getLogger(__name__).debug("could not record AI model use", exc_info=True)
        return text


def _model_installed(model: str, installed: tuple[str, ...]) -> bool:
    """Tolerant match of a configured model name against an Ollama install list.

    Ollama tags models ``name:tag`` (``llama3.1:8b``); a config of ``llama3.1`` should match
    ``llama3.1:8b`` (and vice-versa) so the diagnostic doesn't cry "not installed" over a tag.
    """
    m = model.strip().lower()
    if not m:
        return True
    base = m.split(":")[0]
    return any(n.strip().lower() == m or n.strip().lower().split(":")[0] == base for n in installed)


def _gateway_status_note(cfg: AIConfig) -> str:
    """The approved-gateway equivalent of :func:`_ai_status_note` (ADR-0402): why the gateway
    is or is not serving, with the concrete next step — and, when it IS serving, an honest
    statement that prompts leave the machine plus where the transaction record lives.
    Every state that cannot transmit is reported as AI OFF (routing falls closed to Null)."""
    if not cfg.gateway_endpoint:
        return (
            '<div class="notice err">Approved-gateway AI is OFF — no gateway endpoint is '
            "selected. <b>Pick your organization&rsquo;s approved endpoint from the Approved "
            "gateway endpoint list below and Save.</b></div>"
        )
    if not cfg.gateway_approved:
        return (
            '<div class="notice err">Approved-gateway AI is OFF — the approval acknowledgment '
            "is required. <b>Check the acknowledgment box below and Save</b> to record that "
            "your organization has approved this endpoint for this session&rsquo;s data. The "
            "gateway never arms without it.</div>"
        )
    probe = _gateway_or_none(cfg)
    if probe is None:  # construction refused the endpoint — the allowlist is the law here
        return (
            '<div class="notice err">Approved-gateway AI is OFF — the configured endpoint '
            f"<code>{_e(cfg.gateway_endpoint)}</code> is not on the approved gateway list, so "
            "the tool refuses to send anything to it (Law 1).</div>"
        )
    reason = probe.unavailable_reason()
    if reason is not None:
        # HTTP 401/403 mean the NETWORK path works and the gateway answered — the request
        # lacked (or presented an unaccepted) credential. Say what to DO, not just the code
        # (field report, ADR-0403: the operator photographed exactly this state). Since OR-16
        # (ADR-0488) the refusal is detected by the word-bounded test, never a substring
        # (ADR-0485's residual: "HTTP 4013" contains "401"), the note states WHICH credential
        # was sent — the saved key or the environment variable, and how long it is; never its
        # characters (ADR-0403) — so a cut paste, a rotated key and a missing key each read
        # differently, and the gateway's own reason, when it gave one, rides inside ``reason``.
        if is_auth_refusal(reason):
            key = factory.resolve_gateway_api_key(cfg)
            if not key:
                hint = (
                    " The gateway answered but <b>requires authentication</b>, and the tool "
                    "holds NO key: paste your organization-issued key (e.g. from the NASA AI "
                    "Hub) into the <b>Gateway API key</b> field below and Save."
                )
            else:
                source = (
                    "the saved key"
                    if cfg.gateway_api_key
                    else "the <code>SF_GATEWAY_API_KEY</code> environment variable"
                )
                expired = expired_key_details(reason)
                if expired is not None:
                    # OR-19 (ADR-0496): the gateway's own words name an EXPIRED credential —
                    # lead with the verdict, the date and the one remedy; the generic guess
                    # ("has usually expired or been rotated") yields to the fact
                    when = f" on {_e(expired.expiry_text)}" if expired.expiry_text else ""
                    ago = (
                        f" &mdash; {_e(expired.expired_for)} before this request"
                        if expired.expired_for
                        else ""
                    )
                    hint = (
                        f" The gateway answered and <b>refused the credential the tool sent</b> "
                        f"&mdash; {source}, {len(key)} characters &mdash; because it has "
                        f'<b data-sf-key-expired="{_e(expired.expiry_text or "yes")}">EXPIRED'
                        f"{when}</b>{ago}. Nothing in this tool can renew a key: "
                        "<b>generate a NEW key at the AI Hub</b>, then paste the CURRENT key from "
                        "the Hub into the <b>Gateway API key</b> field below and Save (re-pasting "
                        "the expired key changes nothing; what you paste replaces the saved key, "
                        "blank keeps it)."
                    )
                else:
                    hint = (
                        f" The gateway answered and <b>refused the credential the tool sent</b> "
                        f"&mdash; {source}, {len(key)} characters. A key that worked before and is "
                        "refused now has usually expired or been rotated at the AI Hub, or is not "
                        "entitled to this gateway: paste the CURRENT key from the Hub into the "
                        "<b>Gateway API key</b> field below and Save (what you paste replaces the "
                        "saved key; blank keeps it). Compare that length with the key the Hub "
                        "shows &mdash; a shorter saved key is a cut paste."
                    )
            lead = (
                f"<code>{_e(cfg.gateway_endpoint)}</code> answered but refused the request: "
                f"{_e(reason)}."
            )
        else:
            hint = (
                " The gateway is only reachable from networks your organization connects to "
                "it; check your network, then reload this page."
            )
            lead = f"could not reach <code>{_e(cfg.gateway_endpoint)}</code>: {_e(reason)}."
        return (
            f'<div class="notice err">Approved-gateway AI is OFF — {lead}{hint} Until it '
            "answers, answers fall back to the offline deterministic engine (nothing is "
            "sent).</div>"
        )
    return (
        '<div class="notice ok">Approved-gateway AI is ON — '
        f"<code>{_e(cfg.gateway_endpoint)}</code> is reachable and serving its approved model "
        "catalog. <b>Prompts (schedule content) LEAVE this machine to this endpoint</b>; every "
        "transmission is recorded in the AI transaction log at "
        f"<code>{_e(txlog.default_log_path())}</code> (append-only; retained until you delete "
        "it — nothing in the tool purges it). Each record carries a format version and a random "
        "id for the run that wrote it — no names, no paths.</div>"
    )


def _ai_status_note(cfg: AIConfig) -> str:
    """An actionable settings line when a configured LOCAL backend isn't actually serving.

    Turns the silent 'Active backend: null' into a concrete reason + fix (the operator could
    not see why the AI was off): server down / wrong port / model not pulled. Empty for the
    Null backend (no server expected) and for cloud (handled by the banner); the approved
    gateway has its own diagnostic (:func:`_gateway_status_note`, ADR-0402)."""
    if cfg.backend == "gateway":
        return _gateway_status_note(cfg)
    if cfg.backend not in ("ollama", "openai"):
        return ""
    probe = _ollama_or_none(cfg) if cfg.backend == "ollama" else _openai_or_none(cfg)
    if probe is None:  # construction refused a non-loopback endpoint — field validation handles it
        return ""
    is_ollama = cfg.backend == "ollama"
    label = "Ollama" if is_ollama else "the OpenAI-compatible server"
    endpoint = cfg.endpoint if is_ollama else cfg.openai_endpoint
    # unavailable_reason() is on the concrete local backends (not the AIBackend protocol); fall
    # back to is_available() for any other backend object (e.g. a test/cloud stand-in).
    reason_fn = getattr(probe, "unavailable_reason", None)
    reason = (
        reason_fn() if callable(reason_fn) else (None if probe.is_available() else "not reachable")
    )
    if reason is not None:
        if is_ollama:
            hint = (
                "The tool tries to start Ollama for you when it launches, so if this still shows "
                "OFF it is probably still starting — <b>wait a few seconds and reload this page</b>. "
                "If it never connects, Ollama may not be installed, or it is on a different port: "
                f"start it manually (the Ollama app, or <code>ollama serve</code>) and confirm the "
                f"port matches <code>{_e(endpoint)}</code>. On a work laptop the local model still "
                "works — the tool talks to it directly and never via a proxy."
            )
        elif is_auth_refusal(reason):
            # the server ANSWERED and refused the request (ADR-0485): "start your server" is
            # exactly the wrong advice. The tool cannot see whether its authentication is on,
            # so the hint names the token field AND the other cause.
            held = (
                "a token is saved &mdash; if it still gets this, the token may be wrong or revoked"
                if cfg.openai_api_key
                else "no token is saved"
            )
            hint = (
                "The server answered but <b>refused the request</b>. If it requires "
                "authentication (LM Studio: Developer &rarr; Server Settings &rarr; Require "
                "Authentication, then Manage Tokens), paste its API token into the <b>Local server "
                f"API token</b> field below and Save ({held}). If authentication is off, the "
                "refusal came from the server itself or from something in front of it on this "
                "machine (a proxy or endpoint-security agent) &mdash; check the server&rsquo;s log."
            )
        else:
            hint = (
                "Start your local server (LM Studio / llamafile / vLLM), load a model, and confirm "
                f"the port matches <code>{_e(endpoint)}</code>."
            )
        return (
            f'<div class="notice err">Local AI is OFF — could not reach {label} at '
            f"<code>{_e(endpoint)}</code>: {_e(reason)}. {hint}</div>"
        )
    if is_ollama and cfg.model:  # reachable — is the chosen model actually pulled?
        try:
            installed = probe.list_models()
        except Exception:  # diagnostics only, never sink the page
            installed = ()
        if installed and not _model_installed(cfg.model, installed):
            return (
                f'<div class="notice err">Ollama is reachable but the selected model '
                f"<code>{_e(cfg.model)}</code> isn't installed — <b>pick an installed model from "
                f"the Model dropdown below</b> and Save (installed: {_e(', '.join(installed))}), or "
                f"run <code>ollama pull {_e(cfg.model)}</code> to fetch it.</div>"
            )
    return (
        f'<div class="notice ok">Local AI is ON — {label} reachable at '
        f"<code>{_e(endpoint)}</code>; answers are interpreted by the local model.</div>"
    )


#: The Ollama-server tuning environment the tool REPORTS but never changes (ADR-0315, audit
#: F-10): a spawned `ollama serve` inherits this user scope wholesale, so e.g.
#: OLLAMA_KEEP_ALIVE=-1 silently means "the model never idle-unloads from GPU memory".
_OLLAMA_ENV_VARS = (
    ("OLLAMA_KEEP_ALIVE", "how long a model stays in GPU memory after a request; -1 = forever"),
    ("OLLAMA_CONTEXT_LENGTH", "context window the server allocates per loaded model"),
    ("OLLAMA_MAX_LOADED_MODELS", "how many models the server keeps resident at once"),
    ("OLLAMA_NUM_PARALLEL", "parallel requests per model (multiplies the KV-cache allocation)"),
)

#: Operator-readable meanings for `OllamaLauncher.status` — previously written to a field
#: nothing rendered (audit F-16: `no-binary` was a silent capability downgrade).
_RUNTIME_STATUS_NOTES = {
    "no-binary": (
        "err",
        "Ollama executable not found — the tool cannot start or stop Ollama itself; "
        "Ask-the-AI stays offline unless a server is already running.",
    ),
    "unload-incomplete": (
        "err",
        "the last cleanup left model(s) resident — GPU memory may still be held.",
    ),
    "orphan-suspected": (
        "err",
        "a prior session engaged the local AI but its server is gone; a leftover model-runner "
        "process (e.g. llama-server) may still hold GPU memory — end it from Task Manager.",
    ),
    "failed": ("err", "the tool tried to start Ollama and the spawn failed — see the log."),
    "started": ("info", "the tool started the local Ollama and will stop it on exit."),
    "already-running": (
        "info",
        "using an Ollama that was already running (it is stopped on close per ADR-0122).",
    ),
    "starting": ("info", "the tool started Ollama; it was still coming up at the last check."),
}


def _num_ctx_cost_note(cfg: AIConfig) -> str:
    """What raising the Ollama context window COSTS, stated beside the field that raises it.

    ADR-0480 refused to raise ``num_ctx`` automatically on evidence: the KV cache scales with
    the window, and ollama/ollama#14073 reports a machine with 52 GB of VRAM going
    unresponsive once v0.15.5's larger VRAM-tiered default spilled out of GPU memory. ADR-0481 gives the
    operator the lever anyway — the truncation disclosure was otherwise naming a remedy the
    tool could not perform — so the evidence behind that refusal has to travel WITH the lever
    or the refusal's reasoning is simply discarded.

    What is stated is only what is sourced: the mechanism, the ``OLLAMA_NUM_PARALLEL``
    multiplier, Ollama's own tier defaults as a calibration, and the reported incident,
    attributed. **No GB-per-token figure is given** — that depends on the model's layer and
    KV-head geometry and its cache dtype, none of which this tool reads, and a fabricated
    number on a page an operator sizes hardware from would be worse than no number.
    """
    tiers = (
        "Ollama&rsquo;s own defaults, by machine VRAM, are "
        "<b>4,096</b> under 24&nbsp;GiB &middot; <b>32,768</b> at 24&ndash;48&nbsp;GiB &middot; "
        f"<b>{MAX_NUM_CTX:,}</b> at 48&nbsp;GiB and above (ollama/ollama#14073) &mdash; use them "
        "to calibrate."
    )
    if cfg.num_ctx:
        state = (
            f"<b>In force: this tool asks for {cfg.num_ctx:,} tokens</b> on every generation "
            "(primary and cross-check model alike). Asking is not allocating &mdash; the server "
            "decides, and it may refuse or cap it."
        )
    else:
        state = (
            "<b>In force: nothing.</b> The tool sends no window, so your server&rsquo;s own "
            "setting (<code>OLLAMA_CONTEXT_LENGTH</code>, else its VRAM tier) applies "
            "unchanged."
        )
    return (
        '<p class=muted style="margin:-4px 0 10px">'
        f"{state} Raising the window raises <b>memory</b>: the KV cache grows with it and is "
        "multiplied by <code>OLLAMA_NUM_PARALLEL</code>. A window your GPU cannot hold spills "
        "to system RAM &mdash; issue&nbsp;#14073 reports a machine with 52&nbsp;GB of VRAM "
        "becoming "
        f"unresponsive that way. {tiers} Raise it only as far as your prompts actually need; "
        "an evidence warning under an answer tells you when they needed more."
        "</p>"
    )


def _ai_runtime_note(manager: object) -> str:
    """AI-runtime diagnostics for the settings page (ADR-0315).

    Renders the desktop launcher-manager's lifecycle status — previously written to a field
    nothing read — plus any ``OLLAMA_*`` tuning environment the local server would inherit
    from this user (reported, never overridden). Empty when there is nothing to say (no
    manager, idle status, no env set), so plain/test apps render unchanged."""
    parts: list[str] = []
    status = getattr(manager, "status", None)
    if isinstance(status, str):
        note = _RUNTIME_STATUS_NOTES.get(status)
        if note is not None:
            cls, text = note
            parts.append(f'<div class="notice {cls}">AI runtime: {_e(text)}</div>')
    env_bits = [
        f"<code>{name}={_e(val)}</code> <span class=muted>({_e(meaning)})</span>"
        for name, meaning in _OLLAMA_ENV_VARS
        if (val := os.environ.get(name))
    ]
    if env_bits:
        parts.append(
            '<div class="notice info">Ollama environment this machine sets (the tool reports '
            "these, never changes them): " + " &middot; ".join(env_bits) + "</div>"
        )
    return "".join(parts)


def _second_backend(state: SessionState) -> AIBackend | None:
    """The configured cross-check model, probed + cached like the primary (or ``None``).

    Only the two LOCAL backend kinds are constructible here — a cloud second model does
    not exist by design. Unreachable/missing servers cache as ``None`` (cross-check off)
    so a down second server costs one probe per TTL, not one per question.
    """
    cfg = state.ai_config
    if cfg.second_backend not in ("ollama", "openai"):
        return None
    cached = state.second_cache
    now = time.monotonic()
    if cached is not None and cached[0] == cfg and now - cached[1] < _BACKEND_PROBE_TTL:
        return cached[2]
    # construction (loopback-validated, networkless) lives in ai/factory (DoD 001b); this
    # function keeps what the banner derivation must NOT consult: probe, cache, use-marking.
    backend: AIBackend | None = factory.second_or_none(cfg)
    if backend is not None and not backend.is_available():
        backend = None
    hook = state.ai_use_hook
    if backend is not None and hook is not None and cfg.second_backend == "ollama":
        # ADR-0315: cross-check generations mark use too (same session, same VRAM).
        backend = _UseMarking(backend, hook, cfg.second_model or cfg.model, cfg.endpoint)
    state.second_cache = (cfg, now, backend)
    return backend


#: How long a routed-backend probe result is trusted before re-probing (seconds). Keeps
#: report renders from paying the Ollama availability probe on every page view, while an
#: Ollama started mid-session is still picked up promptly.
_BACKEND_PROBE_TTL = 15.0


def _ai_backend_explainer() -> str:
    """Collapsible "what each AI option does + how it handles CUI" guidance for AI Settings: where
    each model runs and therefore whether schedule data stays on this machine."""
    return """
<div class=panel><h2>What each AI option does &amp; how it handles your data (CUI)</h2>
<p class=muted>The AI only ever <b>polishes wording</b> over figures the engine already computed and
cites &mdash; it never invents numbers. What differs below is <b>where the model runs</b>, and
therefore whether your schedule data stays on this machine.</p>
<details class=explainer><summary><b>Ollama (local)</b> &mdash; recommended, CUI-safe</summary>
<p><b>What it is.</b> Runs an open model (Llama&nbsp;3.1, Qwen&nbsp;2.5, &hellip;) on THIS computer via a
local server on <code>127.0.0.1</code>.</p>
<p><b>CUI / data locality.</b> <b>Stays on the machine.</b> The tool talks to Ollama only over loopback
and a remote endpoint is refused, so no schedule content leaves the box. Safe for CUI.</p>
<p><b>Pros.</b> Easiest setup (one-line model pulls), broad model library, and the tool can start/stop
it for you. <b>Cons.</b> A separate install; large models need a lot of RAM/VRAM.</p></details>
<details class=explainer><summary><b>OpenAI-compatible (local)</b> &mdash; LM Studio / llamafile / vLLM, CUI-safe</summary>
<p><b>What it is.</b> A local server that speaks the OpenAI <code>/v1</code> API on a loopback address.
You load the model in that app; the tool calls it on <code>127.0.0.1</code>.</p>
<p><b>CUI / data locality.</b> <b>Stays on the machine</b> &mdash; the endpoint is loopback-validated
(a remote URL is refused, Law&nbsp;1). Safe for CUI.</p>
<p><b>Pros.</b> Use LM Studio's UI + model catalog and GPU offload; standard OpenAI-API tooling.
<b>Cons.</b> Load the model in that app first and select the <b>exact model id it serves</b> &mdash; use
the <i>Model</i> dropdown above, which lists what the server reports (click <b>Refresh models</b>).</p></details>
<details class=explainer><summary><b>Null (offline, deterministic)</b> &mdash; CUI-safe</summary>
<p><b>What it is.</b> No model at all &mdash; the answers are the engine's own <b>cited facts</b>, returned
verbatim.</p>
<p><b>CUI / data locality.</b> <b>Nothing can leave the machine</b> (no model, no network). Always safe.</p>
<p><b>Pros.</b> Zero setup, fully deterministic, instant. <b>Cons.</b> No written interpretation &mdash;
you get the facts, not prose.</p></details>
<details class=explainer><summary><b>Approved AI gateway (remote)</b> &mdash; organization-approved egress, always bannered</summary>
<p><b>What it is.</b> Sends the prompt to a <b>remote, organization-approved</b> OpenAI-compatible
gateway &mdash; e.g. a NASA-approved endpoint serving ITAR-authorized models (Claude and others your
organization has cleared). The endpoint must be on the tool&rsquo;s committed approved-gateway
allowlist; anything else is refused outright.</p>
<p><b>CUI / data locality.</b> <b>Data LEAVES this machine</b> to the named approved endpoint. Arming it
takes three explicit steps &mdash; select the backend, select the approved endpoint, and check the
approval acknowledgment &mdash; and while armed a persistent banner names the endpoint on every page,
exports disclose it, and <b>every transmission is recorded in a local AI transaction log</b> (what left,
when, to which endpoint, under which classification &mdash; as a content hash, never the content).
The approval is <u>your organization&rsquo;s assertion, recorded by the tool</u> &mdash; the tool cannot
verify an ATO and never claims to.</p>
<p><b>Pros.</b> The most capable approved models with no local hardware; usable with controlled data
<i>where your organization&rsquo;s approval covers it</i>. <b>Cons.</b> Data egress (bannered and logged),
needs the gateway network, and answers depend on a remote service.</p></details>
<details class=explainer><summary><b>Cross-check second model</b> &mdash; corroboration, CUI-safe</summary>
<p><b>What it is.</b> An optional second <b>local</b> model that answers every question independently; the
engine compares the two answers' figures deterministically (agreement is corroboration; the citations
remain the ground truth).</p>
<p><b>CUI / data locality.</b> Both models are <b>local</b> (Ollama or OpenAI-compatible) &mdash; a cloud
second model does not exist by design, so cross-checking never sends data off the machine.</p>
<p><b>Pros.</b> Catches a single model's mistakes; raises confidence. <b>Cons.</b> Runs two models, so each
answer uses more time and memory.</p></details>
</div>"""


#: Which backends send each credential field. A paste into a field that NO selected backend
#: (primary or cross-check) uses is the operator's most likely wrong-field paste (OR-17: the
#: local server's token field sat directly above the gateway key on the installed build).
_CREDENTIAL_USERS: dict[str, frozenset[str]] = {
    "gateway_key": frozenset({"gateway"}),
    "local_token": frozenset({"openai"}),
}


def _settings_receipt(
    backend: str,
    second_backend: str,
    *,
    posted_gateway_key: str,
    posted_local_token: str,
    held_gateway_key: str,
    held_local_token: str,
    previous_gateway_key: str = "",
    previous_local_token: str = "",
) -> _SettingsReceipt:
    """What a Save did with each credential (OR-17, ADR-0493) — computed at the POST from the
    POSTED values (already stripped), the values HELD after the blank-keeps rule, and the
    values held BEFORE the save.

    ``replaced`` when the field carried a value different from the one held before,
    ``unchanged`` when it carried exactly the value already held (a re-paste — OR-19: the
    operator "input the API code as I always have" and the receipt read "replaced", which
    implied something changed), ``kept`` when it was blank and a value was already held,
    ``none`` when nothing is held. A credential posted for a backend that is neither the
    primary nor the cross-check is reported as misplaced — the save still stores it (a token
    is a token), but the page must say the paste landed where nothing sends it.
    """
    in_use = {backend, second_backend}

    def _state(posted: str, held: str, previous: str) -> str:
        if posted:
            return "unchanged" if posted == previous else "replaced"
        return "kept" if held else "none"

    misplaced = tuple(
        name
        for name, posted in (
            ("gateway_key", posted_gateway_key),
            ("local_token", posted_local_token),
        )
        if posted and not (_CREDENTIAL_USERS[name] & in_use)
    )
    return _SettingsReceipt(
        gateway_key=_state(posted_gateway_key, held_gateway_key, previous_gateway_key),
        gateway_key_chars=len(held_gateway_key),
        local_token=_state(posted_local_token, held_local_token, previous_local_token),
        misplaced=misplaced,
    )


def _receipt_html(receipt: _SettingsReceipt | None) -> str:
    """The one-shot receipt notice: what the last Save did with each credential — never the
    characters, only replaced / kept / none and the gateway key's length (ADR-0403's rule,
    ADR-0488's disclosure). A misplaced paste gets its own warning naming the field it
    landed in, the field it belongs in, and what happened to the key it was meant for."""
    if receipt is None:
        return ""
    gateway_words = {
        "replaced": f"<b>replaced</b> &mdash; {receipt.gateway_key_chars} characters now held",
        "unchanged": (
            f"<b>re-pasted &mdash; identical to the key already held</b> "
            f"({receipt.gateway_key_chars} characters); if the gateway refuses this key, pasting "
            "it again changes nothing &mdash; get a NEW key from the AI Hub"
        ),
        "kept": f"<b>kept</b> (the field was blank; {receipt.gateway_key_chars} characters held)",
        "none": "<b>none held</b> (the field was blank and nothing was saved before)",
    }[receipt.gateway_key]
    local_words = {
        "replaced": "<b>replaced</b>",
        "unchanged": "<b>re-pasted &mdash; identical to the token already held</b>",
        "kept": "<b>kept</b> (the field was blank)",
        "none": "<b>none held</b>",
    }[receipt.local_token]
    # a re-paste of the very key the gateway is refusing is a warning, not a success
    tone = "warn" if receipt.gateway_key == "unchanged" else "ok"
    parts = [
        f'<div class="notice {tone}" data-receipt>Saved. Gateway API key: '
        f"{gateway_words}. Local server API token: {local_words}.</div>"
    ]
    if "local_token" in receipt.misplaced:
        parts.append(
            '<div class="notice warn" data-receipt>A token was pasted into <b>Local server API '
            "token</b> &mdash; a field only the OpenAI-compatible (local) backend uses; the "
            "Approved AI gateway never sends it. <b>If that was your gateway key, paste it into "
            "the Gateway API key field below and Save.</b> The Gateway API key itself was "
            f"{gateway_words}, so the gateway is still being sent the key it had before.</div>"
        )
    if "gateway_key" in receipt.misplaced:
        parts.append(
            '<div class="notice warn" data-receipt>A key was pasted into <b>Gateway API key</b>, '
            "but the Approved AI gateway is not the selected backend &mdash; nothing sends that "
            "key until you select <b>Approved AI gateway</b> as the Backend above and Save.</div>"
        )
    return "".join(parts)


def _settings_body(
    state: SessionState, runtime_note: str = "", receipt: _SettingsReceipt | None = None
) -> str:
    cfg = state.ai_config
    backend, _banner = route_backend(
        cfg,
        null_backend=NullBackend(),
        ollama_backend=_ollama_or_none(cfg),
        openai_backend=_openai_or_none(cfg),
        gateway_backend=_gateway_or_none(cfg),
    )
    models: tuple[str, ...] = ()
    try:
        models = backend.list_models()
    except Exception:
        models = ()
    model_list = ", ".join(_e(m) for m in models) or "<span class=muted>none available</span>"
    second = _second_backend(state)
    second_status = (
        f"reachable ({_e(second.name)})"
        if second is not None
        else ("off" if cfg.second_backend == "none" else "configured but not reachable")
    )
    second_models: tuple[str, ...] = ()
    if second is not None:
        try:
            second_models = second.list_models()
        except Exception:
            second_models = ()
    status_note = _ai_status_note(cfg)

    def sel(value: str, current: str) -> str:
        return " selected" if value == current else ""

    # When a real backend is active and reporting served models, the Model field is a
    # dropdown of those models (one click to pick, e.g., a purpose-built model) instead of a
    # free-text box the operator must match exactly. The configured model is always kept as a
    # (selected) option — marked if it isn't installed — so a save never silently loses it.
    # The approved gateway counts (ADR-0402): its catalog populates the same dropdown and the
    # one-click AI-off switch must exist for it too.
    real_backend = backend.name in ("ollama", "openai-compat", "gateway")
    # The Model field is ALWAYS a <select> so settings.js can repopulate it live the instant the
    # operator switches backend/endpoint — no save+reload. This is what makes OpenAI-compatible work
    # in one flow: pick the exact model id the local server serves. A blank option = the server's
    # loaded default; the configured model is always kept (flagged if the server isn't serving it).
    model_opts = [
        f'<option value=""{" selected" if not cfg.model else ""}>'
        "(server default / loaded model)</option>"
    ]
    if cfg.model and not _model_installed(cfg.model, models):
        model_opts.append(
            f'<option value="{_e(cfg.model)}" selected>{_e(cfg.model)} &mdash; not installed</option>'
        )
    model_opts += [f'<option value="{_e(m)}"{sel(m, cfg.model)}>{_e(m)}</option>' for m in models]
    model_field = (
        "<select name=model id=primaryModel>" + "".join(model_opts) + "</select>"
        " <span id=primaryModelStatus class=muted aria-live=polite></span>"
        " <button type=button id=refreshModels class=linkbtn"
        ' title="Re-probe the selected backend for the models it currently serves">'
        "Refresh models</button>"
    )

    # The cross-check second model is a live <select> too (operator asked for a dropdown, not free
    # text) — populated from the chosen second backend's served models, refreshed by settings.js.
    second_opts = [
        f'<option value=""{" selected" if not cfg.second_model else ""}>'
        "(server default / loaded model)</option>"
    ]
    if cfg.second_model and not _model_installed(cfg.second_model, second_models):
        second_opts.append(
            f'<option value="{_e(cfg.second_model)}" selected>'
            f"{_e(cfg.second_model)} &mdash; not installed</option>"
        )
    second_opts += [
        f'<option value="{_e(m)}"{sel(m, cfg.second_model)}>{_e(m)}</option>' for m in second_models
    ]
    second_model_field = (
        "<select name=second_model id=secondModel>" + "".join(second_opts) + "</select>"
        " <span id=secondModelStatus class=muted aria-live=polite></span>"
    )

    # The credential is NEVER echoed back into the page (ADR-0403): the input renders empty
    # every time, and only the placeholder discloses whether a key is currently held —
    # resolved the same way routing resolves it (config first, then SF_GATEWAY_API_KEY).
    # its LENGTH is disclosed (OR-16): a cut paste is invisible behind a masked field, and the
    # length is the one thing the operator can compare against the key the Hub shows
    held_key = factory.resolve_gateway_api_key(cfg)
    gateway_key_placeholder = (
        f"(a key is saved — {len(held_key)} characters; leave blank to keep it, paste a new one "
        "to replace it)"
        if held_key
        else "(none set — paste your organization-issued key)"
    )
    # the local server's API token (ADR-0485) is a credential in the same sense: never echoed,
    # only the placeholder discloses whether one is held
    openai_key_placeholder = (
        "(a token is saved — leave blank to keep it)"
        if cfg.openai_api_key
        else "(none set — only needed if your server requires authentication)"
    )

    # The approved-gateway endpoint is a SELECT over the committed allowlist, never free text
    # (ADR-0402): the UI cannot even express an unapproved destination, the POST handler
    # re-sanitizes, and the backend constructor re-refuses — three layers, one source of truth
    # (net_guard.APPROVED_GATEWAY_ENDPOINTS). The empty option is the safe default.
    gateway_endpoint_opts = "".join(
        [
            f'<option value=""{" selected" if not cfg.gateway_endpoint else ""}>'
            "(none selected — gateway off)</option>"
        ]
        + [
            f'<option value="{_e(ep)}"{sel(ep, cfg.gateway_endpoint)}>{_e(ep)} &mdash; organization-approved AI gateway</option>'
            for ep in sorted(APPROVED_GATEWAY_ENDPOINTS)
        ]
    )

    # A one-click "off" switch, shown only while a real local model is active (the operator asked
    # for an explicit way to turn the AI off once it is on). It routes back to the deterministic Null
    # backend AND stops the local model, freeing its RAM/CPU without quitting the tool.
    ai_off_btn = (
        '<form action="/settings/ai-off" method=post style="margin:6px 0 2px">'
        '<button type=submit class=btn-danger title="Switch the AI back to offline deterministic '
        "mode and stop the local model now (frees its RAM and CPU). You can turn it back on here any "
        'time.">Turn the AI off &amp; stop the local model</button></form>'
        if real_backend
        else ""
    )

    # the tip's absolute assurance is conditioned on the OBSERVED derivation (DoD 001b) —
    # _observed_banner, not the route_backend result above, so a test-patched router can't
    # feed it, and a non-local backend in the session's routing cache still vetoes it.
    tip_text = (
        "The tool works fully offline with no AI. Turning on a local model only adds written narrative on top of the engine&rsquo;s already-computed, cited numbers &mdash; every AI figure is re-checked against those citations, and nothing ever leaves this machine."
        if not _observed_banner(state).cloud_active
        else "The tool works fully offline with no AI. Every AI figure is re-checked against the engine&rsquo;s cited numbers &mdash; but this session&rsquo;s AI is configured for a non-local endpoint, so prompts sent to the AI leave this machine."
    )
    return f"""
<div class=panel><h2>Local AI</h2>
{_user_tip(tip_text)}
<p>Active backend: <b>{_e(backend.name)}</b> &middot; installed models: {model_list}
&middot; cross-check model: <b>{second_status}</b> &middot; tool version: <b data-tool-version>{_e(_ASSET_VERSION)}</b></p>
{_receipt_html(receipt)}{status_note}<div data-backend-only="ollama">{runtime_note}</div>
<form action="/settings" method=post>
<input type=hidden name=classification_was value="{_e(cfg.classification)}">
<p>Classification:
<select name=classification>
<option value=CLASSIFIED{sel("CLASSIFIED", cfg.classification)}>CLASSIFIED (CUI — local only)</option>
<option value=UNCLASSIFIED{sel("UNCLASSIFIED", cfg.classification)}>UNCLASSIFIED (cloud allowed, banner shown)</option>
</select></p>
<p>Backend:
<select name=backend id=backendSel>
<option value=ollama{sel("ollama", cfg.backend)}>Ollama (local)</option>
<option value=openai{sel("openai", cfg.backend)}>OpenAI-compatible (local — LM Studio / llamafile / vLLM)</option>
<option value=null{sel("null", cfg.backend)}>Null (offline, deterministic)</option>
<option value=gateway{sel("gateway", cfg.backend)}>Approved AI gateway (remote — organization-approved, e.g. NASA ITAR-authorized models)</option>
</select></p>
<p>Model: {model_field}</p>
<p>Generation timeout (seconds):
<input name=gen_timeout type=number min=30 max=3600 step=10 value="{_e(int(cfg.gen_timeout))}"
 title="How long a single answer may take. Defaults to the maximum (3600 s = 1 hour) so a big, slow model (e.g. llama3.1:70b) can always finish; lower it if you prefer to cap it."> <span class=muted>(default = max, 3600 s)</span></p>
<div data-backend-only="openai gateway">
<p>Answer length limit (tokens, OpenAI-compatible and approved-gateway backends):
<input name=answer_max_tokens type=number min=0 max={MAX_ANSWER_TOKENS} step=256 value="{_e(int(cfg.answer_max_tokens))}"
 title="Sent as max_tokens on every generation to an OpenAI-compatible server or the approved gateway, so a long forensic answer is not cut short by the server&rsquo;s own default. A thinking model spends part of this budget reasoning before it writes. A server that rejects the value is asked once more without it, and the answer says so. 0 = send no limit."> <span class=muted>({MIN_ANSWER_TOKENS:,}&ndash;{MAX_ANSWER_TOKENS:,} tokens; <b>default = max</b>; 0 = leave it to the server)</span></p>
</div>
<div data-backend-only="ollama">
<p>Ollama context window (tokens, Ollama backend only):
<input name=num_ctx type=number min=0 max={MAX_NUM_CTX} step=1024 value="{_e(int(cfg.num_ctx))}"
 title="Sent as Ollama&rsquo;s num_ctx on every generation. 0 asks for nothing and leaves your server&rsquo;s own setting in charge. Raising it costs memory: the KV cache grows with the window and is multiplied by OLLAMA_NUM_PARALLEL, and a window your GPU cannot hold spills to system RAM and can make the machine crawl."> <span class=muted>({MIN_NUM_CTX:,}&ndash;{MAX_NUM_CTX:,} tokens; <b>0 = leave it to the server</b>)</span></p>
{_num_ctx_cost_note(cfg)}
<p>Ollama endpoint (loopback only):
<input name=endpoint size=28 value="{_e(cfg.endpoint)}"
 title="Ollama defaults to http://127.0.0.1:11434"></p>
</div>
<div data-backend-only="openai">
<p>OpenAI-compatible endpoint (loopback only):
<input name=openai_endpoint size=28 value="{_e(cfg.openai_endpoint)}"
 title="LM Studio defaults to http://127.0.0.1:1234; llamafile to http://127.0.0.1:8080"></p>
<p>Local server API token &mdash; used ONLY by the <b>OpenAI-compatible (local)</b> backend above (LM Studio&rsquo;s &ldquo;Require Authentication&rdquo; token); <b>the Approved AI gateway never sends it &mdash; the gateway&rsquo;s key goes in the Gateway API key field</b>. Sent only as the <code>Authorization</code> header to the loopback endpoint above; never logged, never shown again:
<input name=openai_api_key type=password size=36 value="" autocomplete=off
 placeholder="{openai_key_placeholder}"
 title="Only needed when your OpenAI-compatible server requires authentication (LM Studio: Developer &rarr; Server Settings &rarr; Require Authentication, then Manage Tokens). Saved with your settings on THIS machine (Windows-encrypted for your user account) so every launch comes up ready; leave blank on later saves to keep it. Turn the AI off (or a session wipe) clears it."></p>
</div>
<div data-backend-only="gateway">
<p>Approved gateway endpoint (organization-approved list only — used by the Approved AI gateway backend):
<select name=gateway_endpoint id=gatewayEndpoint
 title="Only endpoints on the tool&rsquo;s approved-gateway allowlist (ADR-0402) can be selected; anything else is refused.">
{gateway_endpoint_opts}
</select></p>
<p><label title="The gateway never arms without this acknowledgment; it is re-checked on every save and every route, and it stays set on this machine until you change it (ADR-0404)."><input type=checkbox name=gateway_approved value=1{" checked" if cfg.gateway_approved else ""}>
 I confirm this gateway endpoint is approved by my organization for this session&rsquo;s data
 classification (including ITAR/CUI where asserted). The tool records this assertion and logs every
 transmission &mdash; it cannot verify the approval itself.</label></p>
<p>Gateway API key (sent ONLY as the gateway&rsquo;s <code>Authorization</code> header &mdash; never logged, never shown again):
<input name=gateway_api_key type=password size=36 value="" autocomplete=off
 placeholder="{gateway_key_placeholder}"
 title="Issued by your organization (e.g. via the NASA AI Hub). Saved with your settings on THIS machine (Windows-encrypted for your user account) so every launch comes up ready; leave blank on later saves to keep it. Turn the AI off (or a session wipe) clears it. SF_GATEWAY_API_KEY also works as a per-machine alternative."></p>
</div>
<p>AI answer mode:
<select name=qa_mode>
<option value=annotate{sel("annotate", cfg.qa_mode)}>Annotate (default) — the model may analyze and
derive figures grounded in the cited facts, but any figure the engine did not compute is flagged as
AI-derived</option>
<option value=strict{sel("strict", cfg.qa_mode)}>Strict — any answer containing a figure the
engine never computed is discarded wholesale</option>
<option value=interpretive{sel("interpretive", cfg.qa_mode)}>Interpretive — the model's text is
shown verbatim, ungated (raw analysis; no sourced-figure guarantee — verify against the citations)</option>
<option value=unrestricted{sel("unrestricted", cfg.qa_mode)}>Unrestricted — full model power: the
model also receives the per-activity data table, may CALCULATE new figures and interpret without
restraint, verbatim and ungated. Still 100% local; no sourced-figure guarantee — verify anything
you rely on against the citations</option>
</select></p>
<p>Cross-check second model:
<select name=second_backend id=secondBackend>
<option value=none{sel("none", cfg.second_backend)}>Off</option>
<option value=ollama{sel("ollama", cfg.second_backend)}>Ollama (local)</option>
<option value=openai{sel("openai", cfg.second_backend)}>OpenAI-compatible (local)</option>
</select>
 model id: {second_model_field}</p>
<input type=submit value="Save"></form>
{ai_off_btn}
{_ai_backend_explainer()}
<p class=muted>The tool never sends schedule data off this machine except through the Approved AI
gateway backend &mdash; which requires the approved endpoint AND your recorded acknowledgment, shows a
persistent banner naming the endpoint, and logs every transmission. Every other backend is local or
offline. These AI settings persist on this machine across launches (arm once &mdash; every launch comes
up as configured; Turn the AI off or a wipe persists the off state). Either answer mode is prose-only:
the cited facts shown with each answer are always engine-computed.
With a cross-check model on, both local models answer every question independently and the engine
compares their figures deterministically — agreement is corroboration, the citations stay the
ground truth.</p>
<details class=setup-guide><summary>How to download &amp; set up a local model (Llama&nbsp;3.1:8b and others)</summary>
<ol>
<li><b>Install Ollama</b> (one time). In your browser, go to <code>ollama.com/download</code> and run
the installer — Windows, macOS, or Linux. This is the only step that uses the internet.</li>
<li><b>Download the standard model.</b> Open a terminal / command prompt and run:
<br><code>ollama pull qwen2.5:7b-instruct</code></li>
<li><b>Pick a model that fits your computer's memory (RAM):</b>
<ul>
<li>8&nbsp;GB &rarr; <code>ollama pull llama3.2:3b</code> (small, quick)</li>
<li>16&nbsp;GB &rarr; <code>ollama pull qwen2.5:7b-instruct</code> (the tool's default — balanced)</li>
<li>16&ndash;32&nbsp;GB &rarr; <code>ollama pull qwen2.5:14b</code> (noticeably smarter)</li>
<li>32&nbsp;GB+ &rarr; <code>ollama pull qwen2.5:32b</code> &middot; 64&nbsp;GB+ &rarr;
<code>ollama pull llama3.1:70b</code> (most powerful, slowest)</li>
</ul></li>
<li><b>Point the tool at it.</b> Set <i>Backend</i> = <i>Ollama (local)</i> above, choose the model
in <i>Model</i>, and click <b>Save</b>. The tool talks to Ollama only on
<code>127.0.0.1</code> — nothing leaves the machine.</li>
<li><b>(Optional) cross-check second model.</b> Pull a second model
(e.g. <code>ollama pull qwen2.5:14b</code>), set <i>Cross-check second model</i> to
<i>Ollama (local)</i> — the model id auto-fills with the primary; change it to the second model
so both answer every question and the engine compares their figures.</li>
<li><b>If a big model runs slowly,</b> the <i>Generation timeout</i> above already defaults to the
maximum (3600&nbsp;seconds = 1 hour) so it can finish; lower it only if you want to cap answer time.
The full walk-through lives in <code>docs/CONNECT-A-BIGGER-AI-MODEL.md</code>.</li>
</ol>
<p class=muted style="margin-top:10px"><b>About Ollama running:</b> this tool starts Ollama only
when you turn the <i>Ollama (local)</i> backend on here, and when you close the tool it unloads the
model and <b>stops the Ollama server</b> (even one that was already running). If you installed
Ollama on Windows, its desktop app (<code>ollama&nbsp;app.exe</code>) <b>auto-starts again at your
next login</b> and brings the server back. To make Ollama run <i>only</i> with the tool, turn that
auto-start off once: <b>right-click the Ollama icon in the system tray &rarr; Settings &rarr;
uncheck &ldquo;Run at login&rdquo;</b> (or Windows <b>Settings &rarr; Apps &rarr; Startup &rarr;</b>
switch <b>Ollama</b> off), then sign out and back in.</p>
</details></div>
<script src="/static/settings.js"></script>"""
