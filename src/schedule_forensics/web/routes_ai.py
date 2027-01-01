"""What the local AI is asked and how it is set up: Ask, the brief, the settings.

Moved out of ``create_app()`` word for word (ADR-0599): :func:`register_ai` holds the routes
as closures over the app and the shared kit, as ``create_app()`` did.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Sequence
from typing import cast

from fastapi import FastAPI, Form, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response

from schedule_forensics.ai import (
    AIBackend,
    AIConfig,
    Classification,
    GatewayBackend,
    NullBackend,
    OllamaBackend,
    OpenAICompatBackend,
    reattach,
    route_backend,
    txlog,
)
from schedule_forensics.ai.brief import brief_blocks, build_brief
from schedule_forensics.ai.briefing import briefing_blocks, build_briefing
from schedule_forensics.ai.citations import CitedStatement, Narrative, preserves_figures
from schedule_forensics.ai.completion import (
    DEFAULT_ANSWER_TOKENS,
    CompletionStats,
    answer_cut_warning,
    clamp_answer_tokens,
)
from schedule_forensics.ai.config_store import save_ai_config
from schedule_forensics.ai.driving_facts import (
    driving_path_facts,
    driving_path_series,
    driving_path_series_facts,
    driving_path_summary,
)
from schedule_forensics.ai.factory import resolve_gateway_api_key
from schedule_forensics.ai.narrative import clean_polish, polish_prompt
from schedule_forensics.ai.ollama import (
    GenerationStats,
    clamp_num_ctx,
    is_auth_refusal,
    truncation_warning,
)
from schedule_forensics.ai.pair_facts import pairwise_comparison_facts
from schedule_forensics.ai.qa import (
    DISCARDED_UNSOURCED,
    EMPTY_ANSWER,
    GENERATION_FAILED,
    NoAnswer,
    answer_question,
    answer_question_detail,
    build_fact_sheet,
    build_workbook_fact_sheet,
    figure_agreement,
    manipulation_forensics_facts,
)
from schedule_forensics.engine.cpm import CPMError
from schedule_forensics.engine.forecast import compute_finish_forecasts
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.net_guard import is_approved_gateway_endpoint, is_local_http_endpoint
from schedule_forensics.reports.docx import Block, render_document
from schedule_forensics.reports.tables import Cell, Table, TableSet
from schedule_forensics.web import i18n
from schedule_forensics.web.brief import _brief_body
from schedule_forensics.web.briefing import _briefing_body, _the_briefing_header
from schedule_forensics.web.chrome import _e, _observed_banner, _page, _utility_takeaway
from schedule_forensics.web.components import _export_bar, _series_prov_chip
from schedule_forensics.web.routekit import RouteKit, _decimal_digits, logger
from schedule_forensics.web.settings import (
    _BACKEND_PROBE_TTL,
    _ai_runtime_note,
    _gateway_or_none,
    _model_installed,
    _ollama_or_none,
    _openai_or_none,
    _second_backend,
    _settings_body,
    _settings_receipt,
    _UseMarking,
)
from schedule_forensics.web.state import SessionState, _Analysis, _AskFact, _AskRecord


def _active_backend(state: SessionState) -> AIBackend:
    """The session's routed AI backend (fail-closed local — `route_backend`).

    The routing result is cached for ``_BACKEND_PROBE_TTL`` seconds per config value; a
    settings save resets the cache so changes take effect immediately.
    """
    cached = state.backend_cache
    now = time.monotonic()
    if cached is not None and cached[0] == state.ai_config and now - cached[1] < _BACKEND_PROBE_TTL:
        return cached[2]
    backend, _banner = route_backend(
        state.ai_config,
        null_backend=NullBackend(),
        ollama_backend=_ollama_or_none(state.ai_config),
        openai_backend=_openai_or_none(state.ai_config),
        gateway_backend=_gateway_or_none(state.ai_config),
    )
    hook = state.ai_use_hook
    if hook is not None and backend.name == "ollama":
        # ADR-0315: a successful generate marks REAL model use for the shutdown tiers.
        backend = _UseMarking(backend, hook, state.ai_config.model, state.ai_config.endpoint)
    state.backend_cache = (state.ai_config, now, backend)
    return backend


def _probe_reason(probe: AIBackend) -> str | None:
    """Why a constructed local backend is not answering, or ``None`` if it is.

    ``unavailable_reason`` is on the concrete local backends, not on the ``AIBackend``
    protocol; fall back to ``is_available`` for any other object (a test/cloud stand-in).
    Mirrors ``settings._ai_status_note``'s probe, deliberately — one vocabulary, two pages.
    """
    reason_fn = getattr(probe, "unavailable_reason", None)
    if callable(reason_fn):
        text: str | None = reason_fn()
        return text
    return None if probe.is_available() else "not reachable"


def _installed_models(cfg: AIConfig) -> tuple[str, ...]:
    """The models this Ollama actually has, or ``()`` — diagnostics only, never fatal."""
    probe = _ollama_or_none(cfg)
    if probe is None:
        return ()
    try:
        return probe.list_models()
    except Exception:  # a failed list must never replace the real reason with an error
        return ()


def _no_model_note(cfg: AIConfig) -> str:
    """Why routing fell closed to the offline Null backend — the settings-page diagnosis,
    delivered at the place the operator actually hit the failure."""
    if cfg.backend == "null":
        return "AI answering is switched OFF in AI Settings (backend: none), so no model was asked."
    if cfg.backend == "cloud":
        return (
            "Cloud AI is refused while this project is CLASSIFIED (Law 1), so routing fell closed "
            "to the offline engine. Select a local model in AI Settings."
        )
    if cfg.backend == "gateway":
        if not cfg.gateway_endpoint:
            return "No approved gateway endpoint is selected in AI Settings, so nothing was asked."
        if not cfg.gateway_approved:
            return (
                "The approved gateway is not armed - its approval acknowledgment is not recorded "
                "in AI Settings - so routing fell closed to the offline engine."
            )
        probe = _gateway_or_none(cfg)
        if probe is None:
            return (
                f"The configured gateway {cfg.gateway_endpoint} is not on the approved list, so "
                "the tool refuses to send anything to it (Law 1)."
            )
        return (
            f"The approved gateway {cfg.gateway_endpoint} did not answer: "
            f"{_probe_reason(probe) or 'not reachable'}."
        )
    is_ollama = cfg.backend == "ollama"
    label = "Ollama" if is_ollama else "the OpenAI-compatible server"
    endpoint = cfg.endpoint if is_ollama else cfg.openai_endpoint
    local = _ollama_or_none(cfg) if is_ollama else _openai_or_none(cfg)
    if local is None:
        return (
            f"The configured endpoint {endpoint} is not a loopback address, so the tool refuses "
            "to send schedule data to it (Law 1). Correct it in AI Settings."
        )
    reason = _probe_reason(local)
    if reason is not None:
        if not is_ollama and is_auth_refusal(reason):
            # the server ANSWERED the availability probe and refused it (a catalog behind LM
            # Studio's "Require Authentication"): "start it" is the wrong advice - name the field
            # and the cause the tool cannot see (ADR-0485)
            held = (
                "a token is saved - if it still gets this, the token may be wrong or revoked"
                if cfg.openai_api_key
                else "no token is saved"
            )
            return (
                f"No model answered - {label} at {endpoint} refused its availability probe: "
                f"{reason}. If it requires authentication (LM Studio: Developer > Server Settings > "
                "Require Authentication, then Manage Tokens), paste its API token into the Local "
                f"server API token field in AI Settings and Save ({held}). If authentication is "
                "off, the refusal came from the server itself or from something in front of it on "
                "this machine - check the server's log."
            )
        return (
            f"No model answered - could not reach {label} at {endpoint}: {reason}. Start it (or "
            "correct the port in AI Settings) and ask again."
        )
    return (
        f"{label} at {endpoint} answered its availability probe, but no model was routed for this "
        "question. Open AI Settings, confirm the backend, and ask again."
    )


def _generation_failed_note(cfg: AIConfig, detail: str) -> str:
    """A generation the model server REFUSED or abandoned - never "no local model is active"."""
    is_ollama = cfg.backend == "ollama"
    is_gateway = cfg.backend == "gateway"
    label = (
        "Ollama" if is_ollama else ("the approved gateway" if is_gateway else "the model server")
    )
    # each backend's OWN endpoint - before ADR-0485 a gateway failure was reported at the local
    # server's address
    endpoint = (
        cfg.endpoint if is_ollama else (cfg.gateway_endpoint if is_gateway else cfg.openai_endpoint)
    )
    if is_ollama and "404" in detail and cfg.model:
        # An Ollama that is UP answers /api/tags (so it routes) and 404s a generation whose model
        # was never pulled. The availability probe cannot see this; the install list can.
        installed = _installed_models(cfg)
        if installed and not _model_installed(cfg.model, installed):
            return (
                f"{label} is reachable at {endpoint}, but the selected model '{cfg.model}' is not "
                f"installed there (installed: {', '.join(installed)}). Pick an installed model in "
                f"AI Settings, or run: ollama pull {cfg.model}"
            )
    if "timed out" in detail.lower() or "timeout" in detail.lower():
        return (
            f"The model at {endpoint} TIMED OUT - it did not finish within the "
            f"{cfg.gen_timeout:g}s generation timeout, so the answer was abandoned. Raise the "
            "generation timeout in AI Settings, "
            "or choose a smaller/faster model - a long forensic question over many versions is "
            "the slowest thing this tool asks of a local model."
        )
    if is_auth_refusal(detail):
        # The server ANSWERED the generation and refused its credentials (HTTP 401/403): the
        # availability probe passed, so "AI Settings shows its live status" sends the operator
        # to a page that reads ON. Name the credential field (ADR-0403 for the gateway,
        # ADR-0485 for the local server). The tool cannot see whether the local server's
        # authentication is on, so the other cause is stated, never hidden.
        if is_gateway:
            if resolve_gateway_api_key(cfg):
                # the catalog served, so the key WORKS; "paste your key" is the wrong advice.
                # Name what a valid key can still be refused for, and where the evidence is.
                return (
                    f"{label} at {endpoint} accepted your key for its model catalog but refused "
                    f"this generation ({detail}). Common causes: the selected model "
                    f"'{cfg.model}' is not authorized for your key, or a gateway policy refused "
                    "the request - an over-large prompt is a frequent one (Unrestricted answer "
                    "mode sends the full per-activity table; try Annotate). The AI transaction "
                    f"log at {txlog.default_log_path()} records each refusal with the prompt's "
                    "size."
                )
            return (
                f"{label} at {endpoint} answered the generation with {detail}: it requires "
                "authentication. Paste your organization-issued key into the Gateway API key "
                "field in AI Settings and Save; if a saved key still gets this, it may be "
                "expired or not entitled to this gateway."
            )
        if not is_ollama:
            held = (
                "a token is saved - if it still gets this, the token may be wrong or revoked"
                if cfg.openai_api_key
                else "no token is saved"
            )
            return (
                f"{label} at {endpoint} answered the generation with {detail} - it refused the "
                "request, not the connection. If your server requires authentication (LM Studio: "
                "Developer > Server Settings > Require Authentication, then Manage Tokens), paste "
                "its API token into the Local server API token field in AI Settings and Save "
                f"({held}). If authentication is off, the refusal came from the server itself or "
                "from something in front of it on this machine (a proxy or endpoint-security "
                "agent) - check the server's log."
            )
    return (
        f"{label} at {endpoint} was reachable, but the generation itself failed: {detail}. "
        "AI Settings shows its live status."
    )


def _no_answer_note(cfg: AIConfig, why: NoAnswer) -> str:
    """The Ask panel's one-sentence WHY, plus the operator's next action (ADR-0478).

    Composed on the SERVER because every actionable half of it is configuration - which
    endpoint, which model, which timeout, which answer mode - and no client-side string can
    know that. The panel previously carried ONE hard-coded sentence for five materially
    different causes; it named "no local model is active" first (the cause an operator whose
    AI Settings show a configured model can see is false), and offered a strict-mode discard
    even in annotate/interpretive/unrestricted mode, where a discard cannot happen.

    Local diagnostics only: an endpoint, a model name, a transport reason, and figures the
    panel is already showing in the cited facts beside it. No schedule content is added.
    """
    if why.code == GENERATION_FAILED:
        return _generation_failed_note(cfg, why.detail)
    if why.code == EMPTY_ANSWER:
        if why.detail:
            # measured (ADR-0486): the server said WHY there is no text — a thinking model that
            # spent its whole answer budget reasoning is not "select a different model"
            return (
                f"The model ran but produced no answer text: {why.detail}. Raise the Answer length "
                "limit in AI Settings if it is below the maximum, switch AI answer mode to Annotate "
                "(a much smaller prompt), or choose a non-thinking model - the cited facts below "
                "are the engine's own and are unaffected."
            )
        return (
            "The local model ran but returned no text, so there was nothing to show - nothing was "
            "discarded. Ask again, or select a different model in AI Settings."
        )
    if why.code == DISCARDED_UNSOURCED:
        return (
            f"STRICT answer mode discarded the model's answer: it contained {why.detail}. The "
            "cited facts below are the engine's own and are unaffected. Set AI answer mode to "
            '"annotate" in AI Settings to keep such an answer with those figures flagged '
            "instead of dropped."
        )
    return _no_model_note(cfg)


def _evidence_warning(backend: AIBackend) -> str | None:
    """Whether the model demonstrably did not read the whole prompt (OR-11c).

    Read from the backend's OWN record of the generation that just ran — the server's
    ``prompt_eval_count`` against the prompt we sent — never from configuration, which cannot
    know the operator's context window. ``getattr`` because the protocol does not carry it: a
    test stand-in, the Null backend and an OpenAI-compatible server all legitimately lack it,
    and an absent measurement is UNKNOWN, which is not a warning.
    """
    stats = getattr(backend, "last_stats", None)
    if isinstance(stats, GenerationStats):
        return truncation_warning(stats)
    # the OpenAI-compatible backends measure the OUTPUT side instead (ADR-0486): a server that
    # stopped the answer at an output limit reports finish_reason=length, and an answer that
    # ends mid-sentence with no caveat is a caveat nobody can read
    completion = getattr(backend, "last_completion", None)
    if isinstance(completion, CompletionStats):
        return answer_cut_warning(completion)
    return None


def _ai_translate(texts: list[str], lang: str, backend: AIBackend) -> dict[str, str]:
    """Translate ``texts`` with the configured model; return only the ones it produced.

    Numbered, tab-delimited round-trip so partial/garbled output degrades gracefully (the caller
    keeps the source text for anything not returned). The Null backend (no model) returns nothing —
    the catalog already covers the fixed UI, and dynamic content stays in the source language."""
    if backend.name == "null" or not texts:
        return {}
    target = i18n.LANGUAGES.get(lang, lang)
    prompt = (
        f"Translate each numbered line into {target}. These are short UI labels and "
        "schedule-activity names from a project-management tool. Output ONLY the translations, one "
        "per line, each prefixed with its number and a tab, in the same order. Keep numbers, dates, "
        "codes and IDs unchanged.\n\n" + "\n".join(f"{i}\t{t}" for i, t in enumerate(texts))
    )
    try:
        raw = backend.generate(prompt)
    except Exception:
        return {}
    out: dict[str, str] = {}
    for line in raw.splitlines():
        num, sep, es = line.partition("\t")
        if sep and _decimal_digits(num.strip()) and int(num.strip()) < len(texts) and es.strip():
            source = texts[int(num.strip())]
            # Law 2 (audit H1): a translation that drops, invents, or alters ANY numeric figure
            # of its source line is discarded — the caller then keeps the source text verbatim.
            # This was the one AI emission without a figure gate; now every .generate() output
            # that reaches the operator passes the same preserves_figures check.
            if not preserves_figures(source, es.strip()):
                continue
            out[source] = es.strip()
    return out


def _translate_batch(texts: list[str], lang: str, state: SessionState) -> dict[str, str]:
    """Translations for ``texts``: catalog → session cache → AI model. Source text for the rest."""
    cat = i18n.catalog_for(lang)
    out: dict[str, str] = {}
    need: list[str] = []
    for raw in texts:
        key = raw.strip()
        if not key:
            continue
        if key in cat:
            out[raw] = cat[key]
        elif (lang, key) in state.translations:
            out[raw] = state.translations[(lang, key)]
        elif raw not in need:
            need.append(raw)
    for raw, translated in _ai_translate(need, lang, _active_backend(state)).items():
        state.translations[(lang, raw.strip())] = translated
        out[raw] = translated
    return out


def _polished_narrative(
    state: SessionState, key: str, sch: Schedule, analysis: _Analysis
) -> Narrative:
    """The report narrative, rephrased by the session-selected backend when one is active.

    The Null backend (the default, and the fail-closed route) returns the cached
    deterministic narrative at zero cost. A real backend rephrases each statement once per
    (schedule, backend, model) — `reattach` re-verifies citations AND figures, so polish can
    never drop a citation or alter a number — and any generation failure falls back to the
    deterministic narrative (a dying model server must never 500 the report)."""
    backend = _active_backend(state)
    if backend.name == "null":
        return analysis.narrative
    stamp = f"{backend.name}/{getattr(backend, 'model', '')}"
    # ADR-0261 P1: epoch-keyed like the peer caches — a filter/target change switches the key,
    # so a narrative polished against one population can never serve another (the entry was
    # reattached/figure-verified against THAT epoch's analysis statements).
    key = state._cache_key(key, state.scope_signature())
    # the polished cache is guarded by the same _lock as its peer caches (audit ADR-0250): take it
    # for each atomic get/put — NOT across the slow backend.generate below, which would serialize
    # every narrative request — so a concurrent clear() (ai_off / wipe) can never race the
    # multi-step get_lru/put (the D18 KeyError hazard).
    with state._lock:
        cached = state.polished.get_lru(key)
    if cached is not None and cached[0] is sch and cached[1] == stamp:
        return cached[2]
    sources = analysis.narrative.statements
    try:
        polished = tuple(clean_polish(backend.generate(polish_prompt(s.text))) for s in sources)
    except Exception:
        logger.warning("AI narrative generation failed; serving the deterministic narrative")
        return analysis.narrative
    narrative = Narrative(title=analysis.narrative.title, statements=reattach(polished, sources))
    with state._lock:
        state.polished.put(key, (sch, stamp, narrative))
    return narrative


def register_ai(app: FastAPI, kit: RouteKit) -> None:
    """Add this family's routes to ``app``."""
    session = kit.session
    _solvable_versions = kit.solvable_versions
    _pair_versions = kit.pair_versions
    _skipped_notice = kit.skipped_notice
    _EXPORT_MEDIA = kit.export_media
    _export_response = kit.export_response
    _bad_format = kit.bad_format

    _UNRESTRICTED_MAX_ROWS = 400

    def _unrestricted_data_block(st: SessionState, name: str, sch: Schedule) -> str | None:
        """The bounded per-activity data table the UNRESTRICTED mode feeds the model
        (ADR-0361) — the raw material for "calculate new data". Engine-computed rows, one
        line per activity, truncation disclosed IN the block so the model can say so."""
        try:
            rows = st.analysis_for(name, sch).activity_rows
        except CPMError:
            return None
        head = (
            "UID|Name|WBS|Dur(d)|Rem(d)|%Complete|Start|Finish|TotalFloat(d)|Critical|"
            "Constraint|Resources"
        )
        lines = [head]
        for r in rows[:_UNRESTRICTED_MAX_ROWS]:
            if r.get("is_summary"):
                continue
            lines.append(
                "|".join(
                    str(v if v is not None else "—")
                    for v in (
                        r.get("unique_id"),
                        r.get("name"),
                        r.get("wbs"),
                        r.get("duration_days"),
                        r.get("remaining_duration_days"),
                        r.get("percent_complete"),
                        r.get("start"),
                        r.get("finish"),
                        r.get("total_float_days"),
                        r.get("is_critical"),
                        r.get("constraint_type"),
                        r.get("resource_names"),
                    )
                )
            )
        if len(rows) > _UNRESTRICTED_MAX_ROWS:
            lines.append(
                f"(first {_UNRESTRICTED_MAX_ROWS} of {len(rows)} activities by schedule "
                "order — say so if the question needs the rest)"
            )
        return "\n".join(lines)

    def _record_ask(
        st: SessionState,
        *,
        question: str,
        scope: str,
        facts: Sequence[CitedStatement],
        mode: str = "",
        model: str = "",
        answer: str | None = None,
        second_model: str | None = None,
        second_answer: str | None = None,
        agreement: str | None = None,
        kind: str = "AI answer",
    ) -> None:
        """Hold this exchange on the session so ``/export/{fmt}/ask`` can render it (ADR-0392).

        The answer arrives on a POST that streams straight into the panel, so nothing survived the
        response for a GET export route to read. Stores exactly what the analyst was shown."""
        st.last_ask = _AskRecord(
            question=question,
            scope=scope,
            mode=mode,
            model=model,
            answer=answer,
            facts=tuple(
                _AskFact(
                    f.text,
                    tuple((c.source_file, c.unique_id, c.task_name) for c in f.citations),
                )
                for f in facts
            ),
            second_model=second_model or "",
            second_answer=second_answer,
            agreement=agreement or "",
            kind=kind,
        )

    def _ask_response(
        st: SessionState,
        facts: tuple[CitedStatement, ...],
        text: str,
        data_block: str | None = None,
        scope: str = "",
    ) -> JSONResponse:
        """Shared Q&A response: route the backend(s), answer in the configured mode.

        With a cross-check second model configured and reachable, BOTH models answer
        independently and a deterministic figure-agreement note is computed — the
        engine compares, never a third model."""
        mode = st.ai_config.qa_mode
        backend = _active_backend(st)
        answer, used, why = answer_question_detail(
            backend, facts, text, mode=mode, data_block=data_block
        )
        second_answer: str | None = None
        second_model: str | None = None
        agreement: str | None = None
        second = _second_backend(st)
        if second is not None:
            second_answer, _ = answer_question(
                second, facts, text, mode=mode, data_block=data_block
            )
            second_model = f"{second.name}/{getattr(second, 'model', '') or 'default'}"
            if answer and second_answer:
                agreement = figure_agreement(answer, second_answer)
        _record_ask(
            st,
            question=text,
            scope=scope,
            facts=used,
            mode=mode,
            model=(
                f"{backend.name}/{getattr(backend, 'model', '') or 'default'}"
                if answer is not None
                else ""
            ),
            answer=answer,
            second_model=second_model,
            second_answer=second_answer,
            agreement=agreement,
        )
        return JSONResponse(
            {
                "answer": answer,  # null => see "no_answer" for WHICH of the five causes
                # OR-11c: an answer can ARRIVE and still rest on a prompt the model only
                # partly read (Ollama drops what exceeds its context window rather than
                # erroring). Measured from the server's own prompt_eval_count.
                "evidence_warning": _evidence_warning(backend) if answer is not None else None,
                # The diagnosis, not a guess: five materially different failures used to share
                # one hard-coded panel sentence (ADR-0478). Null when an answer was produced.
                "no_answer": (
                    {"code": why.code, "text": _no_answer_note(st.ai_config, why)}
                    if why is not None
                    else None
                ),
                "mode": mode,
                "second_answer": second_answer,
                "second_model": second_model,
                "agreement": agreement,
                "facts": [
                    {
                        "text": f.text,
                        "citations": [
                            {"file": c.source_file, "uid": c.unique_id, "task": c.task_name}
                            for c in f.citations[:3]
                        ],
                    }
                    for f in used
                ],
            }
        )

    def _schedule_facts(st: SessionState, name: str, sch: Schedule) -> tuple[CitedStatement, ...]:
        analysis = st.analysis_for(name, sch)
        # the fact sheet is what the AI is allowed to cite, so it must describe the same
        # population every page shows (mixed-population class, audit 2026-08-16).
        pop = analysis.scoped
        return build_fact_sheet(
            pop,
            analysis.cpm,
            analysis.audit,
            analysis.findings,
            analysis.float_bands,
            analysis.completion,
            compute_finish_forecasts(pop, analysis.cpm),
        )

    @app.post("/api/ask/{name}")
    def ask(name: str, question: str = Form("")) -> JSONResponse:
        """Grounded Q&A on ONE schedule: engine facts; the configured mode governs prose."""
        st = session()
        sch = st.schedules.get(name)
        if sch is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        # ADR-0392: NO length cap. The former ``[:500]`` truncated a long forensic question
        # mid-sentence, silently — the model then answered the fragment and the analyst had no
        # way to see that half the question never arrived. Silent truncation is the defect class
        # this whole ADR closes; a local, loopback-only tool has no reason to cap its operator.
        text = question.strip()
        if not text:
            return JSONResponse({"error": "ask a question"}, status_code=422)
        try:
            analysis = st.analysis_for(name, sch)
            facts = _schedule_facts(st, name, sch)
            # ADR-0263: the driving-path engine call must receive the population its CPM was
            # solved FROM. Pairing the raw schedule with the scoped ``analysis.cpm`` made
            # ``compute_driving_slack`` raise KeyError on a filtered-out task, which
            # ``driving_path_summary`` swallows — so every engine driving-path fact vanished
            # silently under a filter and the model was left to traverse the network itself.
            facts += driving_path_facts(analysis.scoped, analysis.cpm, text)
            # PAIR versions (operator 2026-08-08): the manipulation facts diff a version pair,
            # so the target must anchor the measurement, never truncate the populations.
            pair_schedules, pair_cpms, _pskipped = _pair_versions()
            if len(pair_schedules) >= 2:
                # ADR-0424: scoping the Ask panel to ONE file does not make the other versions
                # stop existing — a question asked here still gets the whole consecutive-pair
                # comparison series, so "is this a pattern?" is answerable from every page.
                facts += pairwise_comparison_facts(pair_schedules, pair_cpms)
                facts += manipulation_forensics_facts(
                    pair_schedules, pair_cpms, target_uid=st.target_uid
                )
        except CPMError as exc:
            return JSONResponse({"error": str(exc)}, status_code=422)
        block = (
            _unrestricted_data_block(st, name, sch)
            if st.ai_config.qa_mode == "unrestricted"
            else None
        )
        return _ask_response(st, facts, text, data_block=block, scope=name)

    @app.post("/api/ask")
    def ask_workbook(question: str = Form("")) -> JSONResponse:
        """Grounded Q&A across EVERY loaded version (the multi-version pages' panel)."""
        st = session()
        if not st.schedules:
            return JSONResponse({"error": "not found"}, status_code=404)
        text = question.strip()  # ADR-0392: no length cap — see /api/ask/{name}
        if not text:
            return JSONResponse({"error": "ask a question"}, status_code=422)
        unrestricted = st.ai_config.qa_mode == "unrestricted"
        if len(st.schedules) == 1:
            key, sch = next(iter(st.schedules.items()))
            try:
                analysis = st.analysis_for(key, sch)
                facts = _schedule_facts(st, key, sch)
                # ADR-0263: the driving-path engine call must receive the population its CPM was
                # solved FROM. Pairing the raw schedule with the scoped ``analysis.cpm`` made
                # ``compute_driving_slack`` raise KeyError on a filtered-out task, which
                # ``driving_path_summary`` swallows — so every engine driving-path fact vanished
                # silently under a filter and the model was left to traverse the network itself.
                facts += driving_path_facts(analysis.scoped, analysis.cpm, text)
            except CPMError as exc:
                return JSONResponse({"error": str(exc)}, status_code=422)
            block = _unrestricted_data_block(st, key, sch) if unrestricted else None
            return _ask_response(st, facts, text, data_block=block, scope=key)
        schedules, cpms, _skipped = _solvable_versions()
        if not schedules:
            return JSONResponse({"error": "no analyzable versions loaded"}, status_code=422)
        # PAIR versions (operator 2026-08-08 / ADR-0371) are resolved FIRST: the consecutive-pair
        # comparison series inside the fact sheet runs the manipulation DIFF detector, which must
        # never see a target-truncated population (ADR-0424 — it invents deleted tasks out of cone
        # membership). The S-curve/finish series still read the scoped population.
        pair_schedules, pair_cpms, _pskipped = _pair_versions()
        # driving-path questions resolve against the newest analyzable version
        facts = build_workbook_fact_sheet(
            schedules, cpms, pair_schedules=pair_schedules, pair_cpms=pair_cpms
        )
        facts += driving_path_facts(schedules[-1], cpms[-1], text)
        # OR-11a: the line above answers for the NEWEST version only, which on a 32-version
        # workbook is 1 of 32 — measured, with the focus UID named: one driving-path fact
        # citing one file. "the driving path for UID X for each version" was unanswerable
        # from the evidence, whatever the model. The series recomputes it on every version's
        # own network (pinned, so neither selector's cap can rank the frame out).
        facts += driving_path_series_facts(schedules, cpms, text)
        # cross-version manipulation forensics (ADR-0150): duration cuts on the driving/
        # critical path, the reverted-changes counterfactual, the focus's baseline variance —
        # so "what was shortened to keep UID X from slipping?" is answerable with citations.
        # PAIR versions (operator 2026-08-08): the facts diff a version pair, so the target
        # must anchor the measurement, never truncate the populations being diffed.
        if len(pair_schedules) >= 2:
            facts += manipulation_forensics_facts(
                pair_schedules, pair_cpms, target_uid=st.target_uid
            )
        # unrestricted mode (ADR-0361) feeds the newest version's activity table as raw data
        block = None
        if unrestricted:
            # Resolve the newest ANALYZABLE version by KEY, never by name. Successive updates of
            # one project share a ``Schedule.name`` — that is what makes them versions of it — so
            # a name match returned the FIRST (oldest) file while the facts above come from the
            # newest. Unrestricted mode is deliberately ungated (ADR-0361), so nothing downstream
            # could catch a figure the model computed off that stale table.
            for version_key, version_sch in reversed(st.ordered_versions()):
                block = _unrestricted_data_block(st, version_key, version_sch)
                if block is not None:
                    break
        return _ask_response(st, facts, text, data_block=block)

    @app.get("/api/driving-path")
    def driving_path_answer(uid: int = Query(...), scope: str = Query("")) -> JSONResponse:
        """One-click DETERMINISTIC driving-path answer for a UID — engine only, NO AI. The Ask
        panel's "Driving path" button calls this so the operator never depends on the model for
        path/slack (the model kept getting it wrong); the figures come straight from the engine."""
        st = session()
        if not st.schedules:
            return JSONResponse({"error": "no schedule loaded"}, status_code=400)
        key = scope.strip()
        series: tuple[CitedStatement, ...] = ()
        if key and key in st.schedules:
            raw = st.schedules[key]
            try:
                a = st.analysis_for(key, raw)
            except CPMError as exc:
                return JSONResponse({"error": str(exc)}, status_code=422)
            cpm = a.cpm
            sch = a.scoped  # the exact schedule the cpm was computed from (ADR-0263)
        else:
            schedules, cpms, _skipped = _solvable_versions()
            if not schedules:
                return JSONResponse({"error": "no analyzable schedule loaded"}, status_code=422)
            sch, cpm = schedules[-1], cpms[-1]
            # OR-11a: no scope means "the workbook", so the engine-only answer must cover the
            # workbook. Naming a scope still means that one file exactly — unchanged.
            series = driving_path_series(schedules, cpms, uid)
        facts = series + driving_path_summary(sch, cpm, uid)
        question = f"Driving path to UID {uid}"
        if not facts:
            missing = f"UID {uid} is not a scheduled activity in this file."
            _record_ask(
                st,
                question=question,
                scope=key,
                facts=(),
                answer=missing,
                kind="Driving path (engine, no AI)",
            )
            return JSONResponse({"uid": uid, "answer": missing, "facts": []})
        answer = " ".join(f.text for f in facts)
        # the panel's other result kind is exportable too — one output box, one export button
        _record_ask(
            st,
            question=question,
            scope=key,
            facts=facts,
            answer=answer,
            kind="Driving path (engine, no AI)",
        )
        return JSONResponse(
            {
                "uid": uid,
                "answer": answer,
                "facts": [
                    {
                        "text": f.text,
                        "citations": [
                            {"file": c.source_file, "uid": c.unique_id, "task": c.task_name}
                            for c in f.citations[:12]
                        ],
                    }
                    for f in facts
                ],
            }
        )

    @app.get("/export/{fmt}/ask")
    def export_ask(fmt: str) -> Response:
        """The latest Ask-the-AI exchange as a workbook (ADR-0392).

        Three sheets, and the split is the point: **Answer** is what the model wrote, **Cited
        facts** is what the engine computed and handed it, and **Citations** resolves every fact
        to file + UniqueID + activity name so a reader can verify each one in MS Project. An AI
        answer that leaves this tool must travel with its evidence, or it is an assertion.
        """
        if (bad := _bad_format(fmt)) is not None:
            return bad
        rec = session().last_ask
        if rec is None:
            return JSONResponse(
                {"error": "ask a question first — there is no answer to export"}, status_code=422
            )
        answer_rows: list[tuple[Cell, ...]] = [
            ("Result type", rec.kind),
            ("Question", rec.question),
            ("Scope", rec.scope or "Workbook — all loaded versions"),
            ("AI answer mode", rec.mode or "n/a (engine result, no AI)"),
            ("Model", rec.model or "none — no live model answered"),
            # Law 2 at the export boundary: no answer is an EMPTY cell with a stated reason,
            # never a blank that reads as "the model said nothing of note".
            (
                "Answer",
                rec.answer
                or "— no model answer (no live model active, or the figure gate discarded it); "
                "the cited facts sheet is the engine's own answer",
            ),
        ]
        if rec.second_answer:
            answer_rows.append(("Second model", rec.second_model or "second"))
            answer_rows.append(("Second answer", rec.second_answer))
        if rec.agreement:
            answer_rows.append(("Cross-check", rec.agreement))
        answer_rows.append(
            (
                "Standing disclaimer",
                "AI can err — verify every figure against the cited facts and the source "
                "schedule. Figures in the cited facts are engine-computed.",
            )
        )
        fact_rows = tuple(
            (
                i,
                f.text,
                "; ".join(f"{name} (UID {uid})" for _file, uid, name in f.citations) or "—",
            )
            for i, f in enumerate(rec.facts, start=1)
        )
        citation_rows = tuple(
            (i, file or "—", uid, name)
            for i, f in enumerate(rec.facts, start=1)
            for file, uid, name in f.citations
        )
        tableset = TableSet(
            "POLARIS² — Ask the AI",
            (
                Table("Answer", ("Field", "Value"), tuple(answer_rows)),
                Table("Cited facts", ("#", "Engine-computed fact", "Cited activities"), fact_rows),
                Table("Citations", ("Fact #", "File", "UniqueID", "Activity"), citation_rows),
            ),
        )
        return _export_response(fmt, tableset, "ask-the-ai")

    @app.get("/brief", response_class=HTMLResponse)
    def brief_view() -> HTMLResponse:
        st = session()
        schedules, cpms, skipped = _solvable_versions()
        if not schedules:
            return _page(
                st,
                "Diagnostic Brief",
                _skipped_notice(skipped)
                + "<div class=panel>Load at least one analyzable schedule to build the "
                "diagnostic brief.</div>",
            )
        # PAIR versions for the brief's version-pair questions (ADR-0371): the manipulation
        # and remaining-cut questions diff version pairs; the single-version sections keep
        # the focused scope (ADR-0268).
        pair_schedules, pair_cpms, _pskipped = _pair_versions()
        brief = build_brief(schedules, cpms, pair_schedules=pair_schedules, pair_cpms=pair_cpms)
        # ADR-0337 (chapter 12, DoD): the takeaway h1 + context line every page owes, stated as a
        # FINDING with a number in it. Both figures are rendered again in the panels below — the
        # section count and the cited-statement count — so the reader can verify the headline by
        # reading on, and neither is newly computed here.
        cited = sum(len(s.paragraphs) for s in brief.sections)
        versions = len(schedules)
        takeaway = _utility_takeaway(
            f"{cited} cited statement{'s' if cited != 1 else ''} across "
            f"{len(brief.sections)} sections — every one traceable to a schedule, a UID and an "
            "activity.",
            f"The forensic narrative built from {versions} loaded version"
            f"{'s' if versions != 1 else ''}: what the schedule says, in prose, with the citation "
            "for each claim beside it.",
        )
        return _page(
            st,
            "Diagnostic Brief",
            takeaway
            + _export_bar("brief")
            + _skipped_notice(skipped)
            + _brief_body(brief, prov=_series_prov_chip(schedules))
            + '<script src="/static/panelkit.js"></script>',
        )

    @app.get("/export/{fmt}/brief")
    def export_brief(fmt: str) -> Response:
        st = session()
        if (bad := _bad_format(fmt)) is not None:
            return bad
        schedules, cpms, _skipped = _solvable_versions()
        if not schedules:
            return JSONResponse({"error": "need at least one analyzable schedule"}, status_code=400)
        # PAIR versions for the version-pair questions (ADR-0371) — same basis as /brief.
        pair_schedules, pair_cpms, _pskipped = _pair_versions()
        brief = build_brief(schedules, cpms, pair_schedules=pair_schedules, pair_cpms=pair_cpms)
        if fmt == "docx":
            # the exported exhibit's locality sentence follows the OBSERVED banner (DoD 001b)
            blocks = cast(
                "list[Block]",
                brief_blocks(brief, ai_is_local=not _observed_banner(st).cloud_active),
            )
            return Response(
                content=render_document(blocks),
                media_type=_EXPORT_MEDIA["docx"][0],
                headers={"Content-Disposition": 'attachment; filename="diagnostic-brief.docx"'},
            )
        tables = tuple(s.table for s in brief.sections if s.table is not None)
        questions = Table(
            "Questions the data raises",
            ("#", "Question (cited)"),
            tuple(
                (i + 1, stmt.rendered())
                for i, stmt in enumerate(p for s in brief.sections for p in s.paragraphs)
            ),
        )
        return _export_response(
            fmt, TableSet(brief.title, (*tables, questions)), "diagnostic-brief"
        )

    @app.get("/export/{fmt}/briefing")
    def export_briefing(fmt: str) -> Response:
        """The leadership Executive Briefing as a Word (.docx) or Excel (.xlsx) hand-out — the
        same cited content the /briefing page renders (ADR-0121)."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        schedules, cpms, _skipped = _solvable_versions()
        if not schedules:
            return JSONResponse({"error": "need at least one analyzable schedule"}, status_code=400)
        # PAIR versions for section 3.1's entered/left (ADR-0371) — same basis as /briefing.
        pair_schedules, pair_cpms, _pskipped = _pair_versions()
        briefing = st.briefing_for(
            schedules, cpms, pair_schedules=pair_schedules, pair_cpms=pair_cpms
        )
        if fmt == "docx":
            blocks = cast("list[Block]", briefing_blocks(briefing))
            return Response(
                content=render_document(blocks),
                media_type=_EXPORT_MEDIA["docx"][0],
                headers={"Content-Disposition": 'attachment; filename="executive-briefing.docx"'},
            )
        tables = tuple(
            Table(s.heading, s.table.headers or ("Field", "Value"), s.table.rows)
            for s in briefing.sections
            if s.table is not None and s.table.rows
        )
        return _export_response(fmt, TableSet(briefing.title, tables), "executive-briefing")

    @app.get("/briefing", response_class=HTMLResponse)
    def briefing_view() -> HTMLResponse:
        st = session()
        schedules, cpms, skipped = _solvable_versions()
        if not schedules:
            return _page(
                st,
                "Executive Briefing",
                _skipped_notice(skipped)
                + "<div class=panel>Load at least one analyzable schedule to build the briefing.</div>",
            )
        # Render the DETERMINISTIC briefing immediately so the page opens instantly. The
        # synchronous per-section AI polish on page load made this page hang (effectively "won't
        # open") on big workbooks with a slow local model. ai_polish.js fetches /api/ai/briefing in
        # the background and swaps in the local-AI-polished version when a model is active.
        # PAIR versions for section 3.1's entered/left (ADR-0371): the diff never truncates.
        pair_schedules, pair_cpms, _pskipped = _pair_versions()
        briefing = st.briefing_for(
            schedules, cpms, pair_schedules=pair_schedules, pair_cpms=pair_cpms
        )
        body = (
            _the_briefing_header(
                briefing,
                schedules[-1],
                cpms[-1],
                acumen_parity=st.dcma_acumen_parity,
            )
            + _skipped_notice(skipped)
            + '<div id=briefingBody data-ai-endpoint="/api/ai/briefing">'
            + _briefing_body(briefing, prov=_series_prov_chip(schedules))
            + '</div><script src="/static/ai_polish.js"></script>'
            # ADR-0337: panelkit.js drives the head strip's ⤓ / ⛶. It is loaded ONCE per page and
            # binds a delegated listener on `document`, so it keeps driving the briefing after
            # ai_polish.js swaps `#briefingBody`'s innerHTML out from under it.
            + '<script src="/static/panelkit.js"></script>'
        )
        return _page(st, "Executive Briefing", body)

    @app.get("/api/ai/narrative")
    def api_ai_narrative(key: str = "") -> JSONResponse:
        """Local-AI-polished Risks narrative for one schedule (fetched off the page-load path).

        Runs the (possibly slow) model here instead of during the page render, wrapping the whole
        AI path so it can never hang or 500 the page: ``{"polished": false}`` when no model is
        active or anything fails (the client keeps the engine read), else the polished list HTML."""
        st = session()
        raw = st.schedules.get(key)
        if raw is None:
            return JSONResponse({"polished": False})
        try:
            analysis = st.analysis_for(key, raw)
            narrative = _polished_narrative(st, key, analysis.scoped, analysis)
            polished = narrative is not analysis.narrative  # a real backend produced new prose
            html = "".join(f"<li>{_e(s.rendered())}</li>" for s in narrative.statements)
        except Exception:
            logger.warning("AI narrative endpoint failed; client keeps the deterministic read")
            return JSONResponse({"polished": False})
        return JSONResponse({"polished": polished, "html": html})

    @app.get("/api/ai/briefing")
    def api_ai_briefing() -> JSONResponse:
        """Local-AI-polished Executive Briefing (fetched off the page-load path).

        Same contract as :func:`api_ai_narrative`: never blocks or 500s the page —
        ``{"polished": false}`` when no model is active or generation fails, else the polished
        briefing body HTML for the client to swap in."""
        st = session()
        schedules, cpms, _skipped = _solvable_versions()
        if not schedules:
            return JSONResponse({"polished": False})
        backend = _active_backend(st)
        if backend.name == "null":
            return JSONResponse({"polished": False})
        # PAIR versions for section 3.1's entered/left (ADR-0371) — same basis as /briefing.
        pair_schedules, pair_cpms, _pskipped = _pair_versions()
        try:
            briefing = build_briefing(
                schedules,
                cpms=cpms,
                backend=backend,
                acumen_parity=st.dcma_acumen_parity,
                pair_schedules=pair_schedules,
                pair_cpms=pair_cpms,
            )
            # ADR-0337: the SAME provenance chip the server-rendered body carries. ai_polish.js
            # replaces the whole of `#briefingBody`, so omitting it here would make the chip
            # disappear the moment a local model polished the briefing.
            html = _briefing_body(briefing, prov=_series_prov_chip(schedules))
        except Exception:
            logger.warning("AI briefing endpoint failed; client keeps the deterministic briefing")
            return JSONResponse({"polished": False})
        return JSONResponse({"polished": True, "html": html})

    @app.get("/settings", response_class=HTMLResponse)
    def settings() -> HTMLResponse:
        st = session()
        note = _ai_runtime_note(getattr(app.state, "ollama", None))
        receipt = st.settings_receipt
        st.settings_receipt = None  # one-shot: the save's receipt is shown exactly once
        return _page(st, "AI Settings", _settings_body(st, runtime_note=note, receipt=receipt))

    @app.post("/settings")
    def update_settings(
        classification: str = Form("CLASSIFIED"),
        classification_was: str = Form(""),
        backend: str = Form("ollama"),
        model: str = Form("qwen2.5:7b-instruct"),
        qa_mode: str = Form("annotate"),
        endpoint: str = Form("http://127.0.0.1:11434"),
        openai_endpoint: str = Form("http://127.0.0.1:1234"),
        second_backend: str = Form("none"),
        second_model: str = Form(""),
        gen_timeout: float = Form(3600.0),
        num_ctx: int = Form(0),
        gateway_endpoint: str = Form(""),
        gateway_approved: str = Form(""),
        gateway_api_key: str = Form(""),
        openai_api_key: str = Form(""),
        answer_max_tokens: int = Form(DEFAULT_ANSWER_TOKENS),
    ) -> RedirectResponse:
        st = session()
        try:
            cls = Classification(classification)
        except ValueError:
            cls = Classification.CLASSIFIED  # unknown -> safe default
        if cls is Classification.UNCLASSIFIED and classification_was == classification:
            # ADR-0612 (Law 1): the page was opened while the session was Unclassified and nobody
            # touched the choice; if the session was marked CUI since (another tab, a CUI slide
            # opened in Marco), saving some OTHER setting here must not lower it again
            cls = st.ai_config.classification
        if qa_mode not in ("annotate", "strict", "interpretive", "unrestricted"):
            qa_mode = "annotate"
        if second_backend not in ("none", "ollama", "openai"):
            second_backend = "none"
        # generation timeout: clamp to a sane window (30s … 1h) so a big slow model can finish
        # but a wedged one can't hang a request forever
        gen_timeout = min(3600.0, max(30.0, gen_timeout))
        # Ollama context window (ADR-0481): 0 = request none, which is the default and leaves
        # the server's own default in force. A non-zero value is bounded to Ollama's own
        # smallest-useful/largest-tier range — the backend and the settings file clamp too,
        # because each is separately reachable. The 303 re-renders the form from the SAVED
        # config, so a clamp is visible rather than a silent disagreement with what was typed.
        num_ctx = clamp_num_ctx(num_ctx)
        # the answer budget (ADR-0486): bounded at the form boundary like the window; an absent
        # field reads as the maximum (the default), never as off
        answer_max_tokens = clamp_answer_tokens(answer_max_tokens)
        # the backend constructor enforces loopback too (Law 1) — this just keeps a typo'd
        # remote host from sitting in the config looking accepted
        if not is_local_http_endpoint(endpoint.strip()):
            endpoint = "http://127.0.0.1:11434"
        if not is_local_http_endpoint(openai_endpoint.strip()):
            openai_endpoint = "http://127.0.0.1:1234"
        # the approved gateway (ADR-0402): only an exact allowlisted endpoint may sit in the
        # config — anything else clears to "" (gateway off). The constructor re-refuses too;
        # this keeps an unapproved URL from ever LOOKING accepted on the settings page.
        gateway_endpoint = gateway_endpoint.strip()
        if gateway_endpoint and not is_approved_gateway_endpoint(gateway_endpoint):
            gateway_endpoint = ""
        # the key field is masked and never echoed back, so every ordinary re-save posts it
        # BLANK — blank means KEEP the held key (a save of any other setting must not
        # silently de-authenticate the gateway); a non-blank value replaces it (ADR-0403)
        posted_gateway_key = gateway_api_key.strip()
        previous_gateway_key = st.ai_config.gateway_api_key
        gateway_api_key = posted_gateway_key or previous_gateway_key
        # the local server's API token (ADR-0485) follows the same rule: blank keeps, a value
        # replaces; Turn-the-AI-off and a wipe rebuild the config and so forget it
        posted_local_token = openai_api_key.strip()
        previous_local_token = st.ai_config.openai_api_key
        openai_api_key = posted_local_token or previous_local_token
        st.ai_config = AIConfig(
            classification=cls,
            backend=backend,
            model=model,
            endpoint=endpoint.strip(),
            qa_mode=qa_mode,
            openai_endpoint=openai_endpoint.strip(),
            second_backend=second_backend,
            second_model=second_model.strip(),
            gen_timeout=gen_timeout,
            num_ctx=num_ctx,
            answer_max_tokens=answer_max_tokens,
            gateway_endpoint=gateway_endpoint,
            # an absent checkbox posts nothing — only the literal checked value records the
            # operator's approval assertion; anything else is False (fail closed)
            gateway_approved=gateway_approved == "1",
            gateway_api_key=gateway_api_key,
            openai_api_key=openai_api_key,
        )
        st.backend_cache = None  # re-route immediately — a settings change must take effect now
        st.second_cache = None
        # OR-17 (ADR-0493): both credential fields are masked and never echoed, so the page
        # after a save cannot show WHERE a paste landed — the receipt says, once, what this
        # save did with each credential (replaced / kept, the length held, a paste into a
        # field no selected backend uses). Never the characters.
        st.settings_receipt = _settings_receipt(
            backend,
            second_backend,
            posted_gateway_key=posted_gateway_key,
            posted_local_token=posted_local_token,
            held_gateway_key=gateway_api_key,
            previous_gateway_key=previous_gateway_key,
            previous_local_token=previous_local_token,
            held_local_token=openai_api_key,
        )
        try:  # ADR-0404: settings survive the quit — the next launch comes up as configured
            save_ai_config(st.ai_config)
        except Exception:
            logger.warning("could not persist AI settings; they will not survive this session")
        # Lazy Ollama lifecycle (ADR-0122): the desktop launcher's manager starts `ollama serve`
        # only when the operator turns the Ollama backend on — never at tool launch — and stops it
        # again the moment they switch the AI off it (to Null/OpenAI/Cloud), so the local model is
        # never left consuming RAM/CPU once it is no longer the chosen backend. Both run off-thread
        # so the redirect never waits on the server coming up or shutting down.
        manager = getattr(app.state, "ollama", None)
        if manager is not None:
            if "ollama" in (backend, second_backend):
                threading.Thread(target=manager.ensure_running, daemon=True).start()
            else:
                threading.Thread(target=manager.shutdown, daemon=True).start()
        return RedirectResponse(url="/settings", status_code=303)

    @app.get("/api/ai/models")
    def ai_models(kind: str = Query("ollama"), endpoint: str = Query("")) -> JSONResponse:
        """Probe a model server for the model ids it currently serves.

        Feeds the live model dropdowns in AI Settings so the operator picks a real, valid id
        (especially for OpenAI-compatible servers, where the loaded model id must match exactly).
        Fail-closed on the destination: the two local kinds refuse any non-loopback endpoint and
        never reach out (Law 1); ``kind=gateway`` (ADR-0402) refuses anything but an EXACT
        approved-gateway endpoint, and its probe — like every gateway request — is recorded in
        the AI transaction log."""
        kind = kind if kind in ("ollama", "openai", "gateway") else "ollama"
        ep = endpoint.strip()
        if kind == "gateway":
            if not is_approved_gateway_endpoint(ep):
                return JSONResponse(
                    {
                        "reachable": False,
                        "models": [],
                        "reason": "endpoint must be an approved gateway "
                        "(select it from the approved list)",
                    }
                )
            try:
                # authenticate with the SESSION's resolved key (config, else env) — the
                # credential never travels in the probe URL (ADR-0403)
                be: AIBackend = GatewayBackend(
                    endpoint=ep,
                    model="",
                    classification=str(session().ai_config.classification),
                    api_key=resolve_gateway_api_key(session().ai_config),
                    timeout=8.0,
                )
            except Exception as exc:  # allowlist guard — report, never raise outward
                return JSONResponse({"reachable": False, "models": [], "reason": str(exc)})
        else:
            default = "http://127.0.0.1:11434" if kind == "ollama" else "http://127.0.0.1:1234"
            if ep and not is_local_http_endpoint(ep):
                return JSONResponse(
                    {"reachable": False, "models": [], "reason": "endpoint must be a loopback URL"}
                )
            try:
                be = (
                    OllamaBackend(endpoint=ep or default, model="", timeout=8.0)
                    if kind == "ollama"
                    else OpenAICompatBackend(
                        endpoint=ep or default,
                        model="",
                        timeout=8.0,
                        # the SESSION's saved token, never the probe URL (ADR-0485, as ADR-0403)
                        api_key=session().ai_config.openai_api_key,
                    )
                )
            except Exception as exc:  # loopback guard or bad URL — report, never raise outward
                return JSONResponse({"reachable": False, "models": [], "reason": str(exc)})
        reason: str | None
        try:
            reason = be.unavailable_reason()  # type: ignore[attr-defined]
        except Exception as exc:
            reason = str(exc)
        models: list[str] = []
        if reason is None:
            try:
                models = list(be.list_models())
            except Exception as exc:
                reason = str(exc)
        return JSONResponse({"reachable": reason is None, "models": models, "reason": reason or ""})

    @app.post("/settings/ai-off")
    def ai_off() -> RedirectResponse:
        """One click: turn the AI fully off — route back to the deterministic Null backend AND stop
        the local model. The operator asked for an explicit off switch once the AI is on; this also
        frees the RAM/CPU the local model was using without quitting the tool."""
        st = session()
        st.ai_config = AIConfig(classification=st.ai_config.classification, backend="null")
        st.backend_cache = None  # re-route to Null immediately
        st.second_cache = None
        try:  # ADR-0404: OFF is a setting too — the next launch must come up off and keyless
            save_ai_config(st.ai_config)
        except Exception:
            logger.warning("could not persist AI settings; they will not survive this session")
        with st._lock:  # guard the polished clear like its peer caches (audit ADR-0250)
            st.polished.clear()  # drop any model-polished narratives so pages show the engine read
        manager = getattr(app.state, "ollama", None)
        if manager is not None:
            threading.Thread(
                target=manager.shutdown, daemon=True
            ).start()  # unload + stop, off-thread
        return RedirectResponse(url="/settings", status_code=303)

    @app.post("/api/translate")
    async def translate_api(request: Request) -> JSONResponse:
        """Translate a batch of strings for the client (catalog → session cache → AI model).

        Covers what the catalog does not (imported names, AI prose). Falls back to the source text
        when no model is reachable, so the page is never broken — only less fully translated."""
        st = session()
        try:
            body = await request.json()
        except Exception:
            return JSONResponse({"translations": {}})
        lang = i18n.normalize(body.get("lang"))
        texts = body.get("texts")
        if lang == i18n.DEFAULT_LANGUAGE or not isinstance(texts, list):
            return JSONResponse({"translations": {}})
        wanted = [str(t) for t in texts][:400]
        return JSONResponse({"translations": _translate_batch(wanted, lang, st)})
