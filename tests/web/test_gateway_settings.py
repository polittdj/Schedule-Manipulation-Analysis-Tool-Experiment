"""The approved-gateway settings flow (ADR-0402): the option the operator was missing.

The operator's report — verbatim, and the red state this module was proven against: *"when I
double click on the desktop icon to open the program I don't get the option to use the NASA
approved AI models that are itar approved."* Before ADR-0402 the settings page offered only a
dead ``Cloud (UNCLASSIFIED only)`` option that silently fell to Null (plan doc §3). Pinned
here: the option exists, arming takes three explicit steps, every unapproved input is refused
at the form boundary, the armed session is bannered on every page, and the web path records
its transmissions.

Monkeypatch discipline (the phase-2 trap): patches go to the module whose code CALLS the
name — ``settings._gateway_or_none`` for the page body/diagnostics, ``app._gateway_or_none``
for the routed backend, ``ai.factory.gateway_or_none`` for the observed-banner derivation.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import schedule_forensics.ai.factory as factory
import schedule_forensics.web.app as app_module
import schedule_forensics.web.settings as settings_module
from schedule_forensics.ai.gateway import GatewayBackend
from schedule_forensics.web.app import SessionState, create_app

ENDPOINT = "https://proxy.fast.luna.nasa.gov"
LOCAL_LITERAL = "Local-only — no data leaves this machine."


def _up(url: str, data: bytes | None, timeout: float, headers: dict[str, str]) -> str:
    if url.endswith("/v1/models"):
        return json.dumps({"data": [{"id": "claude-opus-4.8-thinking-itar"}]})
    return json.dumps({"choices": [{"message": {"content": "ANSWER"}}]})


@pytest.fixture
def state() -> SessionState:
    return SessionState()


@pytest.fixture
def client(state: SessionState) -> TestClient:
    return TestClient(create_app(state))


def _arm(client: TestClient, ack: str = "1", endpoint: str = ENDPOINT, key: str = "") -> None:
    data = {
        "classification": "CLASSIFIED",
        "backend": "gateway",
        "model": "claude-opus-4.8-thinking-itar",
        "gateway_endpoint": endpoint,
    }
    if ack:
        data["gateway_approved"] = ack
    if key:
        data["gateway_api_key"] = key
    client.post("/settings", data=data)


def _fake_gateway(tmp_path: Path) -> GatewayBackend:
    return GatewayBackend(
        ENDPOINT,
        model="claude-opus-4.8-thinking-itar",
        classification="CLASSIFIED",
        opener=_up,
        log_path=tmp_path / "tx.jsonl",
    )


def _patch_all_call_sites(monkeypatch: pytest.MonkeyPatch, backend: GatewayBackend | None) -> None:
    monkeypatch.setattr(settings_module, "_gateway_or_none", lambda cfg: backend)
    monkeypatch.setattr(app_module, "_gateway_or_none", lambda cfg: backend)
    monkeypatch.setattr(factory, "gateway_or_none", lambda cfg: backend)


# --- the option exists (the operator's complaint, inverted) -------------------------------


def test_settings_offers_the_approved_gateway_option(client: TestClient) -> None:
    page = client.get("/settings").text
    assert "value=gateway" in page and "Approved AI gateway" in page
    # the endpoint picker is a SELECT over the committed allowlist — never free text
    assert "<select name=gateway_endpoint" in page and ENDPOINT in page
    assert "name=gateway_approved" in page and "cannot verify the approval" in page
    # the acknowledgment starts UNCHECKED — consent is never presumed
    assert "checked" not in page.split("name=gateway_approved", 1)[1].split(">", 1)[0]
    # and the dead cloud trap the plan doc documented is gone
    assert "value=cloud" not in page


def test_the_endpoint_picker_offers_only_allowlisted_endpoints(client: TestClient) -> None:
    from schedule_forensics.net_guard import APPROVED_GATEWAY_ENDPOINTS

    page = client.get("/settings").text
    select = page.split("<select name=gateway_endpoint", 1)[1].split("</select>", 1)[0]
    offered = {opt.split('"')[0] for opt in select.split('value="')[1:] if opt.split('"')[0]}
    assert offered == set(APPROVED_GATEWAY_ENDPOINTS)


# --- arming: three explicit steps, sanitized at the boundary ------------------------------


def test_arming_records_endpoint_and_acknowledgment(
    client: TestClient, state: SessionState
) -> None:
    _arm(client)
    cfg = state.ai_config
    assert cfg.backend == "gateway"
    assert cfg.gateway_endpoint == ENDPOINT and cfg.gateway_approved is True


def test_an_unapproved_endpoint_is_cleared_not_stored(
    client: TestClient, state: SessionState
) -> None:
    """A destination off the allowlist must never even LOOK accepted in the config."""
    _arm(client, endpoint="https://evil.example.com")
    assert state.ai_config.gateway_endpoint == ""
    page = client.get("/settings").text
    assert "evil.example.com" not in page


def test_the_acknowledgment_defaults_off_and_only_the_literal_value_arms(
    client: TestClient, state: SessionState
) -> None:
    _arm(client, ack="")  # checkbox absent from the POST
    assert state.ai_config.gateway_approved is False
    _arm(client, ack="yes-please")  # anything but the checkbox's literal value
    assert state.ai_config.gateway_approved is False
    _arm(client, ack="1")
    assert state.ai_config.gateway_approved is True


def test_second_backend_gateway_is_sanitized_to_none(
    client: TestClient, state: SessionState
) -> None:
    client.post(
        "/settings",
        data={"backend": "null", "model": "x", "second_backend": "gateway"},
    )
    assert state.ai_config.second_backend == "none"


def test_ai_off_and_wipe_disarm_the_gateway(client: TestClient, state: SessionState) -> None:
    _arm(client)
    client.post("/settings/ai-off")
    cfg = state.ai_config
    assert cfg.backend == "null" and cfg.gateway_approved is False and cfg.gateway_endpoint == ""
    _arm(client)
    client.post("/session/wipe")
    cfg = state.ai_config
    assert cfg.backend == "null" and cfg.gateway_approved is False


# --- diagnostics: every non-serving state says why; the serving state says what leaves ----


def test_unarmed_states_explain_the_next_step(client: TestClient) -> None:
    _arm(client, ack="")  # endpoint chosen, acknowledgment missing
    page = client.get("/settings").text
    assert "Approved-gateway AI is OFF" in page and "acknowledgment" in page
    client.post(  # gateway chosen, no endpoint
        "/settings", data={"backend": "gateway", "model": "x"}
    )
    page = client.get("/settings").text
    assert "Approved-gateway AI is OFF" in page and "no gateway endpoint is selected" in page


def test_the_armed_reachable_state_discloses_egress_and_the_log(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _patch_all_call_sites(monkeypatch, _fake_gateway(tmp_path))
    _arm(client)
    page = client.get("/settings").text
    assert "Approved-gateway AI is ON" in page
    assert "LEAVE this machine" in page and "ai-transactions.jsonl" in page
    assert "/settings/ai-off" in page  # the one-click off switch exists for the gateway too
    # the settings render probed the gateway — and the web path RECORDED that probe
    kinds = [json.loads(ln)["kind"] for ln in (tmp_path / "tx.jsonl").read_text().splitlines()]
    assert "probe.sent" in kinds


# --- the armed session is bannered on every page (the ADR-0396 chain, live) ---------------


def test_the_armed_session_banners_every_page_and_withdraws_every_assurance(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _patch_all_call_sites(monkeypatch, _fake_gateway(tmp_path))
    _arm(client)
    for path in ("/", "/settings"):
        body = client.get(path).text
        assert "APPROVED GATEWAY" in body and ENDPOINT in body, path
        assert LOCAL_LITERAL not in body, path
        assert "no schedule content ever leaves this machine" not in body, path
    # the CUI drawer states the split honestly
    assert "schedule content sent to the AI leaves this machine" in client.get("/").text


def test_the_unarmed_gateway_intent_still_warns_on_the_page(client: TestClient) -> None:
    _arm(client, ack="")  # intent without consent: nothing can send, the warning stands
    body = client.get("/").text
    assert "GATEWAY MODE" in body and LOCAL_LITERAL not in body


def test_a_local_session_still_shows_the_local_assurance(client: TestClient) -> None:
    """The true-positive twin: the default session keeps the exact local literal."""
    assert LOCAL_LITERAL in client.get("/").text


# --- the live model-catalog probe ---------------------------------------------------------


def test_ai_models_gateway_kind_refuses_anything_off_the_allowlist(
    client: TestClient,
) -> None:
    for endpoint in ("http://127.0.0.1:11434", "https://evil.com", ""):
        body = client.get("/api/ai/models", params={"kind": "gateway", "endpoint": endpoint}).json()
        assert body["reachable"] is False and body["models"] == []
        assert "approved" in body["reason"].lower()


def test_the_models_probe_refuses_before_constructing_the_backend(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Layer pin, not just outcome pin (the M14 battery lesson): the backend constructor
    ALSO refuses off-list endpoints, and its error text mentions 'approved' — so a mutation
    dropping the route's own check was invisible to the outcome assertion above. This bomb
    proves the ROUTE refuses first: an off-allowlist endpoint must never even reach the
    constructor."""

    class _Bomb:
        def __init__(self, *a: object, **k: object) -> None:
            raise AssertionError("an off-allowlist endpoint reached the backend constructor")

    monkeypatch.setattr(app_module, "GatewayBackend", _Bomb)
    for endpoint in ("https://evil.com", "http://127.0.0.1:11434"):
        body = client.get("/api/ai/models", params={"kind": "gateway", "endpoint": endpoint}).json()
        assert body["reachable"] is False and "approved" in body["reason"].lower()
    # the control (ADR-0599): the bomb is where the route would build its backend, so an APPROVED
    # endpoint does set it off — else the two refusals above would prove nothing
    body = client.get("/api/ai/models", params={"kind": "gateway", "endpoint": ENDPOINT}).json()
    assert "reached the backend constructor" in body["reason"]


def test_ai_models_gateway_kind_lists_the_approved_catalog(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    class _Served:
        def __init__(self, *a: object, **k: object) -> None: ...

        def unavailable_reason(self) -> None:
            return None

        def list_models(self) -> tuple[str, ...]:
            return ("claude-opus-4.8-thinking-itar", "claude-sonnet-4.6-itar")

    monkeypatch.setattr(app_module, "GatewayBackend", _Served)
    body = client.get("/api/ai/models", params={"kind": "gateway", "endpoint": ENDPOINT}).json()
    assert body["reachable"] is True
    assert body["models"] == ["claude-opus-4.8-thinking-itar", "claude-sonnet-4.6-itar"]


def test_settings_js_wires_the_gateway_kind(client: TestClient) -> None:
    js = client.get("/static/settings.js").text
    assert 'v === "gateway"' in js and "gateway_endpoint" in js


# --- the gateway API key (ADR-0403: the field-reported HTTP 401) --------------------------


def test_the_key_field_is_masked_and_never_echoes_the_stored_key(
    client: TestClient, state: SessionState
) -> None:
    """The key is a credential: the input is type=password, and the STORED key is never
    rendered back into the page (an armed session's settings HTML must not carry it)."""
    page = client.get("/settings").text
    tags = [chunk.split(">", 1)[0] for chunk in page.split("<input")[1:]]
    key_tags = [t for t in tags if "name=gateway_api_key" in t]
    assert len(key_tags) == 1, "exactly one gateway key input"
    assert "type=password" in key_tags[0] and 'value=""' in key_tags[0]
    _arm(client, key="sk-nasa-hub-KEY")
    assert state.ai_config.gateway_api_key == "sk-nasa-hub-KEY"
    page = client.get("/settings").text
    assert "sk-nasa-hub-KEY" not in page


def test_a_blank_key_keeps_the_stored_one_and_a_new_key_replaces_it(
    client: TestClient, state: SessionState
) -> None:
    """Every ordinary re-save posts the key field blank (the form never echoes it back), so
    blank must mean KEEP — otherwise saving any other setting silently de-authenticates the
    gateway mid-session."""
    _arm(client, key="sk-first")
    _arm(client)  # ordinary re-save, key field blank
    assert state.ai_config.gateway_api_key == "sk-first"
    _arm(client, key="sk-second")
    assert state.ai_config.gateway_api_key == "sk-second"


def test_ai_off_forgets_the_key(client: TestClient, state: SessionState) -> None:
    _arm(client, key="sk-first")
    client.post("/settings/ai-off")
    assert state.ai_config.gateway_api_key == ""


def test_the_models_probe_uses_the_session_key(
    client: TestClient, state: SessionState, monkeypatch: pytest.MonkeyPatch
) -> None:
    """/api/ai/models?kind=gateway authenticates with the SAVED session key — the key never
    travels in the probe URL (a credential in a GET query string is a log-leak shape)."""
    seen: dict[str, str] = {}

    class _KeyEcho:
        def __init__(self, *a: object, api_key: str = "", **k: object) -> None:
            seen["key"] = api_key

        def unavailable_reason(self) -> None:
            return None

        def list_models(self) -> tuple[str, ...]:
            return ("claude-opus-4.8-thinking-itar",)

    monkeypatch.setattr(app_module, "GatewayBackend", _KeyEcho)
    _arm(client, key="sk-nasa-hub-KEY")
    body = client.get("/api/ai/models", params={"kind": "gateway", "endpoint": ENDPOINT}).json()
    assert body["reachable"] is True and seen["key"] == "sk-nasa-hub-KEY"


# --- persistence across launches (ADR-0404: "it works when I click the desktop icon") ----


def test_saving_settings_persists_and_a_fresh_launch_comes_up_armed(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """THE operator acceptance test: arm once (endpoint + acknowledgment + key + model),
    quit, double-click the icon — the fresh process loads the persisted config and routes
    to the gateway with no re-entry. Simulated as two independent app instances sharing
    only the settings file, exactly what two launches share."""
    monkeypatch.setenv("SF_SETTINGS_DIR", str(tmp_path))
    state1 = SessionState()
    client1 = TestClient(create_app(state1))
    _arm(client1, key="sk-nasa-hub-KEY")
    assert (tmp_path / "ai-settings.json").exists()

    # "quit" = the first process is gone; the desktop icon starts a NEW one with NO state
    # injected (the launcher path) — create_app must load the persisted config itself
    client2 = TestClient(create_app())
    st2 = client2.app.state.session  # type: ignore[attr-defined]
    cfg = st2.ai_config
    assert cfg.backend == "gateway" and cfg.gateway_endpoint == ENDPOINT
    assert cfg.gateway_approved is True and cfg.gateway_api_key == "sk-nasa-hub-KEY"
    assert cfg.model == "claude-opus-4.8-thinking-itar"
    # and the page renders armed — the acknowledgment box is CHECKED from the stored config
    page = client2.get("/settings").text
    assert "APPROVED GATEWAY" in page  # the banner, from the persisted arming
    assert "a key is saved" in page  # the placeholder discloses the held key, value absent
    assert "sk-nasa-hub-KEY" not in page


def test_an_injected_state_is_never_overridden_by_the_disk_config(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Tests and embedders that pass an explicit SessionState keep it untouched — only the
    launcher path (state=None) loads from disk."""
    monkeypatch.setenv("SF_SETTINGS_DIR", str(tmp_path))
    config_store_path = tmp_path / "ai-settings.json"
    from schedule_forensics.ai import config_store
    from schedule_forensics.ai.backend import AIConfig

    config_store.save_ai_config(
        AIConfig(backend="gateway", gateway_endpoint=ENDPOINT, gateway_approved=True),
        config_store_path,
    )
    st = SessionState()
    TestClient(create_app(st))
    assert st.ai_config == AIConfig()  # injected state untouched


def test_ai_off_persists_the_off_state(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Turning the AI off is a setting too: the next launch must come up OFF (and keyless),
    not re-armed from a stale file."""
    monkeypatch.setenv("SF_SETTINGS_DIR", str(tmp_path))
    client1 = TestClient(create_app(SessionState()))
    _arm(client1, key="sk-nasa-hub-KEY")
    client1.post("/settings/ai-off")
    client2 = TestClient(create_app())
    cfg = client2.app.state.session.ai_config  # type: ignore[attr-defined]
    assert cfg.backend == "null" and cfg.gateway_approved is False
    assert cfg.gateway_api_key == ""
    assert "sk-nasa-hub-KEY" not in (tmp_path / "ai-settings.json").read_text(encoding="utf-8")


def test_the_401_state_names_the_missing_credential(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The exact state the operator photographed: armed, reachable network, HTTP 401. The
    diagnostic must say what to DO — enter the gateway API key — not just repeat the code."""

    class _Unauthorized(GatewayBackend):
        def unavailable_reason(self) -> str:
            return "server returned HTTP 401"

    be = _Unauthorized(
        ENDPOINT, model="m", classification="CLASSIFIED", opener=_up, log_path=tmp_path / "t.jsonl"
    )
    monkeypatch.setattr(settings_module, "_gateway_or_none", lambda cfg: be)
    _arm(client)
    page = client.get("/settings").text
    assert "HTTP 401" in page
    assert "Gateway API key" in page and "requires authentication" in page


# --- OR-16: the refusal names the credential the tool sent, and the gateway's own reason ------


def _gateway_banner(page: str) -> str:
    """The gateway status notice alone — the page also carries the local server's field
    titles ("requires authentication"), so a page-wide substring cannot fail honestly."""
    start = page.index('<div class="notice err">Approved-gateway AI is OFF')
    return page[start : page.index("</div>", start)]


def _refusing(reason: str, tmp_path: Path) -> GatewayBackend:
    class _Refused(GatewayBackend):
        def unavailable_reason(self) -> str:
            return reason

    return _Refused(
        ENDPOINT, model="m", classification="CLASSIFIED", opener=_up, log_path=tmp_path / "t.jsonl"
    )


def test_a_refused_saved_key_is_named_with_its_length_and_the_gateways_reason(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The 2026-09-12 field state: a key IS saved and the probe still gets 401. "Paste your
    key" is the wrong advice; the note must say which credential was sent (its source and
    length — never its characters, ADR-0403), carry the gateway's own words, and send the
    operator for the CURRENT key."""
    monkeypatch.delenv("SF_GATEWAY_API_KEY", raising=False)
    be = _refusing('server returned HTTP 401 (its reason: "The access token expired")', tmp_path)
    monkeypatch.setattr(settings_module, "_gateway_or_none", lambda cfg: be)
    _arm(client, key="k" * 25)
    page = client.get("/settings").text
    banner = _gateway_banner(page)
    assert "refused the credential the tool sent" in banner
    assert "the saved key, 25 characters" in banner
    assert "The access token expired" in banner
    assert "paste the CURRENT key" in banner and "Gateway API key" in banner
    assert "requires authentication" not in banner  # that is the NO-key wording
    assert "could not reach" not in banner  # it WAS reached: the gateway answered
    assert "k" * 25 not in page


def test_an_environment_key_is_named_as_the_credential_sent(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("SF_GATEWAY_API_KEY", "e" * 40)
    be = _refusing("server returned HTTP 403", tmp_path)
    monkeypatch.setattr(settings_module, "_gateway_or_none", lambda cfg: be)
    _arm(client)  # no key in the form: the environment variable is what routing resolves
    page = client.get("/settings").text
    banner = _gateway_banner(page)
    assert "SF_GATEWAY_API_KEY" in banner and "40 characters" in banner
    assert "refused the credential the tool sent" in banner
    assert "e" * 40 not in page


def test_a_status_that_merely_contains_401_is_not_a_refusal(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """ADR-0485's registered residual: the note detected a refusal by substring, so a
    (hypothetical) "HTTP 4013" read as one. Word-bounded now, like every other consumer."""
    monkeypatch.delenv("SF_GATEWAY_API_KEY", raising=False)
    be = _refusing("server returned HTTP 4013", tmp_path)
    monkeypatch.setattr(settings_module, "_gateway_or_none", lambda cfg: be)
    _arm(client, key="k" * 25)
    banner = _gateway_banner(client.get("/settings").text)
    assert "could not reach" in banner and "HTTP 4013" in banner
    assert "refused the credential" not in banner and "requires authentication" not in banner


def test_the_key_placeholder_states_the_saved_keys_length(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A cut paste is invisible behind a masked field; its LENGTH is not a secret and is the
    one thing the operator can compare against the key the Hub shows."""
    monkeypatch.delenv("SF_GATEWAY_API_KEY", raising=False)
    be = _refusing("server returned HTTP 401", tmp_path)
    monkeypatch.setattr(settings_module, "_gateway_or_none", lambda cfg: be)
    _arm(client, key="k" * 25)
    page = client.get("/settings").text
    assert "a key is saved — 25 characters" in page


# --- OR-17 (ADR-0493): a Save says what it did with each credential; the page names its build ---


def _receipts(page: str) -> list[str]:
    """The one-shot receipt notices, text only (the key must never be among the characters)."""
    import re

    return [
        re.sub(r"<[^>]+>", "", chunk)
        for chunk in re.findall(r'<div class="notice [a-z]+" data-receipt>(.*?)</div>', page, re.S)
    ]


def _post(client: TestClient, **fields: str) -> None:
    data = {
        "classification": "CLASSIFIED",
        "backend": "gateway",
        "model": "claude-opus-4.8-thinking-itar",
        "gateway_endpoint": ENDPOINT,
        "gateway_approved": "1",
    }
    data.update(fields)
    client.post("/settings", data=data, follow_redirects=False)


def test_a_save_states_what_happened_to_each_credential_exactly_once(
    client: TestClient, state: SessionState
) -> None:
    """Both credential fields are masked and never echoed, so the page after a save could not
    say whether a paste landed; the receipt on the redirect's GET says replaced / kept and the
    length now held, and the NEXT render carries nothing (one-shot, like the import flash)."""
    _post(client, gateway_api_key="k" * 25)
    receipts = _receipts(client.get("/settings").text)
    assert len(receipts) == 1
    assert "Gateway API key: replaced" in receipts[0] and "25 characters now held" in receipts[0]
    assert "Local server API token: none held" in receipts[0]
    assert _receipts(client.get("/settings").text) == []  # consumed
    _post(client)  # an ordinary re-save: both fields blank
    receipts = _receipts(client.get("/settings").text)
    assert "Gateway API key: kept" in receipts[0] and "25 characters held" in receipts[0]
    assert state.ai_config.gateway_api_key == "k" * 25


def test_a_key_pasted_into_the_local_token_field_is_named_as_misplaced(
    client: TestClient, state: SessionState
) -> None:
    """THE 2026-09-15 failure shape on the installed build (v1.0.255/256): two look-alike masked
    fields, the local server's token directly above the gateway key. A fresh key pasted into
    the wrong one leaves the OLD key in force — the page reads "a key is saved" and the gateway
    keeps refusing, and nothing said where the paste went. Now the receipt does."""
    _post(client, gateway_api_key="OLD-EXPIRED-KEY-0123456789")
    client.get("/settings")  # consume that receipt
    _post(client, openai_api_key="FRESH-KEY-FROM-THE-HUB-01")
    page = client.get("/settings").text
    receipts = _receipts(page)
    assert len(receipts) == 2, receipts
    assert "Gateway API key: kept" in receipts[0]
    assert "Local server API token: replaced" in receipts[0]
    warn = receipts[1]
    assert "pasted into Local server API token" in warn
    assert "the Approved AI gateway never sends it" in warn
    assert "paste it into the Gateway API key field" in warn
    assert "kept" in warn  # what happened to the key it was meant for
    assert state.ai_config.gateway_api_key == "OLD-EXPIRED-KEY-0123456789"
    assert state.ai_config.openai_api_key == "FRESH-KEY-FROM-THE-HUB-01"
    assert "FRESH-KEY" not in page and "OLD-EXPIRED" not in page


def test_a_key_pasted_for_an_unselected_gateway_is_named_as_misplaced(client: TestClient) -> None:
    client.post(
        "/settings",
        data={"backend": "ollama", "model": "x", "gateway_api_key": "k" * 25},
        follow_redirects=False,
    )
    receipts = _receipts(client.get("/settings").text)
    assert len(receipts) == 2
    assert "Gateway API key: replaced" in receipts[0]
    assert "not the selected backend" in receipts[1] and "Approved AI gateway" in receipts[1]


def test_a_token_for_the_cross_check_server_is_not_misplaced(client: TestClient) -> None:
    """The cross-check backend counts as in use (ADR-0488's disclosure rule): a token posted
    for it under a gateway primary is exactly where it belongs — no warning."""
    _post(client, second_backend="openai", openai_api_key="lm-token")
    receipts = _receipts(client.get("/settings").text)
    assert len(receipts) == 1 and "Local server API token: replaced" in receipts[0]


def test_the_local_token_label_names_the_backend_that_uses_it_and_the_one_that_never_does(
    client: TestClient,
) -> None:
    page = client.get("/settings").text
    row = page.split("name=openai_api_key", 1)[0]
    label = row[row.rindex("<p>") :]
    assert "used ONLY by the <b>OpenAI-compatible (local)</b> backend" in label
    assert "the Approved AI gateway never sends it" in label
    assert "Gateway API key field" in label


def test_the_settings_page_states_the_installed_version(client: TestClient) -> None:
    """A screenshot of AI Settings could not pin the build (OR-17: the version lived only in
    static-asset URLs), so which diagnostics the operator had was UNVERIFIED. The status line
    now carries the installed package version, never a literal."""
    from importlib.metadata import version

    page = client.get("/settings").text
    chip = page.split("<b data-tool-version>", 1)[1].split("</b>", 1)[0]
    assert chip == version("schedule-forensics")
    assert "tool version:" in page


def test_an_expired_key_verdict_leads_the_banner_with_the_expiry_and_the_only_remedy(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The 2026-09-15 v1.0.262 screenshot (OR-19, ADR-0496): the gateway's own words said the
    saved key EXPIRED on 2026-09-12 and the operator still asked the tool to be fixed. When the
    reason names an expiry the banner must lead with it — the date, how long before the request,
    and the one remedy (a NEW key from the Hub; re-pasting the expired one changes nothing) —
    instead of the generic "has usually expired or been rotated" guess."""
    monkeypatch.delenv("SF_GATEWAY_API_KEY", raising=False)
    be = _refusing(
        'server returned HTTP 401 (its reason: "Authentication Error - Expired Key. Key Expiry '
        "time 2026-09-12 20:36:47.844000+00:00 and current time 2026-09-15 "
        '17:05:33.767685+00:00")',
        tmp_path,
    )
    monkeypatch.setattr(settings_module, "_gateway_or_none", lambda cfg: be)
    _arm(client, key="k" * 25)
    page = client.get("/settings").text
    banner = _gateway_banner(page)
    assert 'data-sf-key-expired="2026-09-12 20:36 UTC"' in banner
    assert "EXPIRED on 2026-09-12 20:36 UTC" in banner
    assert "2 days 20 hours before this request" in banner
    assert "generate a NEW key at the AI Hub" in banner
    assert "re-pasting the expired key changes nothing" in banner
    assert "the saved key, 25 characters" in banner  # the credential sent is still named
    assert "Expired Key" in banner  # the gateway's own words still ride the banner
    assert "has usually expired" not in banner  # the guess yields to the verdict
    assert "k" * 25 not in page


def test_re_pasting_the_identical_credential_is_named_as_such_never_as_replaced(
    client: TestClient, state: SessionState
) -> None:
    """The operator's "I input the API code as I always have" (OR-17 → OR-19): the key the
    tool already held was re-pasted and the receipt read "replaced", which implied something
    changed. A paste identical to the held credential is named as a re-paste — with the
    consequence, that a refused key re-pasted stays refused — and a different key of the same
    length is still a replacement. The local token (posted for the cross-check server, where it
    is in use) follows the same rule. Never the characters."""
    _post(client, gateway_api_key="k" * 25, second_backend="openai", openai_api_key="t" * 40)
    client.get("/settings")  # consume the first receipt
    _post(client, gateway_api_key="k" * 25, second_backend="openai", openai_api_key="t" * 40)
    receipts = _receipts(client.get("/settings").text)
    assert len(receipts) == 1
    assert "Gateway API key: re-pasted" in receipts[0]
    assert "identical to the key already held" in receipts[0]
    assert "25 characters" in receipts[0]
    assert "changes nothing" in receipts[0] and "NEW key" in receipts[0]
    assert "Local server API token: re-pasted" in receipts[0]
    assert "replaced" not in receipts[0]
    assert "k" * 25 not in receipts[0] and "t" * 40 not in receipts[0]
    _post(client, gateway_api_key="n" * 25, second_backend="openai")  # same length, new key
    receipts = _receipts(client.get("/settings").text)
    assert "Gateway API key: replaced" in receipts[0] and "25 characters now held" in receipts[0]
    assert "Local server API token: kept" in receipts[0]
    assert state.ai_config.gateway_api_key == "n" * 25
