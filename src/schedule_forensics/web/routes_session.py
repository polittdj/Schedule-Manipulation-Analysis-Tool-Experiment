"""What is loaded and how it is looked at: intake, projects, target, role, language.

Moved out of ``create_app()`` word for word (ADR-0599): :func:`register_session` holds the routes
as closures over the app and the shared kit, as ``create_app()`` did.
"""

from __future__ import annotations

import json
import tempfile
import threading
from pathlib import Path
from urllib.parse import quote, urlparse

from fastapi import FastAPI, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response

from schedule_forensics.ai import AIConfig
from schedule_forensics.ai.config_store import save_ai_config
from schedule_forensics.engine.cache import content_hash, get_default_cache
from schedule_forensics.engine.cpm import CPMError, offset_to_datetime
from schedule_forensics.engine.memory import estimate_resident_bytes, format_bytes
from schedule_forensics.engine.metrics import compute_activity_makeup
from schedule_forensics.engine.metrics._common import non_summary
from schedule_forensics.engine.projects import Project
from schedule_forensics.importers import (
    ImporterError,
    decode_mspdi_bytes,
    decode_xer_bytes,
    load_schedule,
    parse_json,
    parse_json_text,
    parse_mspdi_text,
    parse_xer_text,
    supported_extensions,
    to_json_text,
)
from schedule_forensics.importers.loader import is_xer_content
from schedule_forensics.importers.mpp_mpxj import mpp_capability, mpxj_batch_session
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.web import i18n
from schedule_forensics.web.chrome import (
    _cui_marking,
    _e,
    _flash_html,
    _guide,
    _observed_banner,
    _page,
    _role_strip,
)
from schedule_forensics.web.components import _mdY
from schedule_forensics.web.help import METRIC_DICTIONARY, reliability_dimension
from schedule_forensics.web.launch import _launch_html
from schedule_forensics.web.routekit import (
    _MAX_UPLOAD_BYTES,
    RouteKit,
    _clean_key,
    _parse_uid,
    logger,
)
from schedule_forensics.web.state import _ROLE_BY_ID, SessionState, _Flash

#: Bundled, non-CUI sample schedule for the "Load example" button.
_EXAMPLE = Path(__file__).parent / "examples" / "house_build.json"


#: File types the open/import picker accepts.
_ACCEPT = ".json,.xml,.mspdi,.xer,.mpp,.mpt"


def _safe_filename(name: str) -> str:
    """Strip characters that could break out of the Content-Disposition filename (header hygiene)."""
    return name.translate({ord(c): None for c in '"\\\r\n'})


def _unique_key(base: str, existing: dict[str, Schedule]) -> str:
    """``base`` unless taken, else ``base (2)``, ``base (3)``, … so uploads never collide."""
    if base not in existing:
        return base
    counter = 2
    while f"{base} ({counter})" in existing:
        counter += 1
    return f"{base} ({counter})"


def _parse_upload_meta(file_meta: str) -> list[tuple[str | None, float | None]]:
    """Parse the client's per-file companion metadata into ``(top_folder | None, mtime | None)``.

    The browser POSTs a JSON array aligned to the upload order, each entry
    ``{"rel": webkitRelativePath, "mtime": lastModified_ms}``. A folder upload gives
    ``rel = "TopFolder/2023/x.mpp"`` → folder ``"TopFolder"``; a loose (individually picked) file
    gives an empty ``rel`` → folder ``None``. Malformed / absent input returns ``[]`` (every file is
    then treated as loose — a missing companion field is never an error, only a lost grouping hint).
    """
    if not file_meta:
        return []
    try:
        parsed = json.loads(file_meta)
    except (ValueError, TypeError):
        return []
    if not isinstance(parsed, list):
        return []
    out: list[tuple[str | None, float | None]] = []
    for entry in parsed:
        rel = (
            str(entry.get("rel") or "").replace("\\", "/").strip("/")
            if isinstance(entry, dict)
            else ""
        )
        folder = rel.split("/", 1)[0] if "/" in rel else None
        raw = entry.get("mtime") if isinstance(entry, dict) else None
        mtime = float(raw) if isinstance(raw, int | float) and not isinstance(raw, bool) else None
        out.append((folder, mtime))
    return out


def _parse_skipped_files(skipped_files: str) -> list[str]:
    """Parse the client's list of files it could not read into short ``"path (reason)"`` labels.

    ``home.js`` pre-reads each picked file and posts a JSON array of ``{"path", "reason"}`` for the
    ones whose read failed (an un-hydrated OneDrive placeholder, or a file open in MS Project — both
    surface as a browser ``NotReadableError``). Malformed / absent input returns ``[]``. Bounded so a
    huge selection can't flood the manifest; each label is escaped at render time by the caller."""
    if not skipped_files:
        return []
    try:
        parsed = json.loads(skipped_files)
    except (ValueError, TypeError):
        return []
    if not isinstance(parsed, list):
        return []
    out: list[str] = []
    for entry in parsed[:200]:
        if not isinstance(entry, dict):
            continue
        path = str(entry.get("path") or "").replace("\\", "/").strip() or "(unnamed file)"
        reason = str(entry.get("reason") or "").strip()
        out.append(f"{path} ({reason})" if reason else path)
    return out


def _grouping_notices(projects: tuple[Project, ...]) -> tuple[str, ...]:
    """One concise manifest line per Project that carries a grouping notice (disagreeing folder
    titles, a title-less needs-attention file, or a data-date tie broken by last-modified time),
    prefixed with the Project title. Deduplicated and capped so a large ingest can't flood the
    dashboard."""
    lines: list[str] = []
    for p in projects:
        for note in p.notices:
            line = f"{p.title}: {note}"
            if line not in lines:
                lines.append(line)
    cap = 8
    if len(lines) > cap:
        lines = [*lines[:cap], f"(+{len(lines) - cap} more grouping notices)"]
    return tuple(lines)


#: How much of a refused file's reason its upload row shows: the first line's first 160 characters.
_REFUSAL_SHOWN = 160


#: The most of a reason the row's "Show the full reason" disclosure carries (ADR-0562). The longest
#: refusal measured is 686 characters (the no-Java reason with its naming); this bounds a message
#: nothing else bounds, and counts what it leaves out.
_REFUSAL_DISCLOSED = 4000


#: ADR-0556's naming of the settings the Java lookup passed over opens with these words and runs to
#: the end of the reason's first line (``mpp_mpxj._no_java_reason``). The case and the colon are
#: part of it: other reasons say "never passed over" (an ``SF_JAVA`` that is not used).
_PASSED_OVER = "Passed over: "


def _refusal_parts(reason: str) -> tuple[str, str, str]:
    """What the upload page shows of one refused file's reason (ADR-0562): the text of the file's
    row; the naming of the settings the Java lookup passed over (ADR-0556), or ``""``; and the
    whole reason for the row's "Show the full reason" disclosure, or ``""`` when the row and the
    naming already show all of it.

    The row is the reason's first line up to that naming, at most :data:`_REFUSAL_SHOWN`
    characters of it, and ``…`` when it was cut: the cut is marked, never silent. The naming comes
    back whole and apart, because it describes the machine, not the file (the probe answers once
    per ingest, ADR-0293), so the page says it once per upload. It opens only after some text —
    a reason that is nothing but a naming is the row itself. The disclosure is the reason as the
    importer wrote it, every line, at most :data:`_REFUSAL_DISCLOSED` characters, and the count of
    the rest.
    """
    if not reason:
        return "unreadable file", "", ""
    lines = reason.splitlines()
    first = lines[0]
    body, marker, rest = first.partition(_PASSED_OVER)
    named = ""
    if marker and body.strip():
        first, named = body.rstrip(), marker + rest
    cut = len(first) > _REFUSAL_SHOWN
    if cut:
        first = first[:_REFUSAL_SHOWN] + "…"
    whole = ""
    if cut or any(line.strip() for line in lines[1:]):
        whole = reason[:_REFUSAL_DISCLOSED]
        left = len(reason) - _REFUSAL_DISCLOSED
        if left > 0:
            whole += f"… ({left:,} more character{'' if left == 1 else 's'})"
    return first, named, whole


def _parse_upload(name: str, data: bytes) -> Schedule:
    """Parse uploaded bytes by extension — text formats in memory, .mpp via a temp file."""
    # decode EXACTLY like the file-path importers so the same file can never parse
    # differently (or reject) depending on whether it was opened or uploaded — for MSPDI with
    # the importer's own decoder, the one every route uses (ADR-0558)
    suffix = Path(name).suffix.lower()
    if suffix in {".mpp", ".mpt"} and is_xer_content(data):
        # ADR-0559: an XER under a native name IS an XER -- read here, before the Java probe, never
        # by MPXJ's own reader (Windows-1252 assumed, U+FFFD substituted, another task list), and so
        # never cached as that reading for the same bytes named .xer.
        suffix = ".xer"
    if suffix == ".json":
        return parse_json_text(data.decode("utf-8-sig"))
    if suffix in {".xml", ".mspdi"}:
        return parse_mspdi_text(decode_mspdi_bytes(data))
    if suffix == ".xer":
        return parse_xer_text(decode_xer_bytes(data))
    # native .mpp / .mpt — needs the MPXJ runner + a JRE. ADR-0293: ask the ingest-scoped
    # capability probe FIRST. On a machine that cannot convert .mpp at all the answer is the same
    # for every file, so spilling each one to disk before finding out just writes (and discards) a
    # folder's worth of megabytes; the operator sees the identical message either way.
    capability = mpp_capability()
    if not capability.available:
        raise ImporterError(capability.reason)
    # Write into a temp *directory* and close the file before parsing: on Windows an open
    # NamedTemporaryFile handle blocks the MPXJ java subprocess from reading the path (the
    # upload would always fail on Windows).
    with tempfile.TemporaryDirectory(prefix="sf-upload-") as tmp:
        temp_path = Path(tmp) / f"upload{suffix or '.mpp'}"
        temp_path.write_bytes(data)
        return load_schedule(temp_path)


def _dashboard_data(st: SessionState) -> dict[str, object]:
    """Per-loaded-schedule health snapshot for the Dashboard cards: status mix, critical
    exposure, computed finish vs baseline, and the DCMA-14 verdicts. Reads the lightweight card
    tier (:meth:`SessionState.dashboard_core_for`, ADR-0281) — the three engine figures the card
    needs, never a full analysis — so a many-version portfolio renders (and refreshes) without
    LRU-thrashing the analysis cache; an unschedulable file degrades to a flagged card."""
    cards: list[dict[str, object]] = []
    gen = st.wipe_gen  # ADR-0291/0263: cards built for THIS epoch only (see dashboard_card_store)
    # the home dashboard is the session MANIFEST: one self-contained card per loaded file, every
    # Project, excluded versions included — nothing here blends files (ADR-0258)
    for key, sch in st.all_versions():  # earliest -> latest data date
        # ADR-0291: the whole per-version projection below is deterministic for a given
        # (key, scope-epoch), so a warm refresh serves it from the memo and re-derives NOTHING.
        # Previously `scope()` rebuilt a scoped Schedule and `non_summary()` / activity-makeup /
        # the status-UID partition ran again for every card on every refresh — ~3.6 ms per version
        # even with the ADR-0281 card tier fully warm (measured: 30 versions = 117 ms of pure
        # re-derivation). The cached value IS the finished card, so the payload is byte-identical.
        memo = st.dashboard_card_cached(key, sch)
        if memo is not None:
            cards.append(memo)
            continue
        scoped = st.scope(sch)  # the active filter applies to the dashboard cards too
        card: dict[str, object] = {
            "key": key,
            "name": sch.name,
            "source_file": sch.source_file,
            # OR-01 (ADR-0321): the two per-file fields the card was missing — Site / Company
            # (the source header, None when the source carried none) and the effective schedule
            # margin from the SAME cached summary tier the Portfolio row reads (st.summary_for —
            # cheap, memoised, never a full analysis; None when unsolvable or n/a, never 0).
            # Both ride the memoised card, so a warm refresh still re-derives nothing.
            "site": sch.company or None,
            "margin_days": st.summary_for(key, sch).effective_margin_days,
            "activities": len(non_summary(scoped)),
            "data_date": sch.status_date.date().isoformat() if sch.status_date else None,
        }
        try:
            core = st.dashboard_core_for(key, sch)
        except CPMError:
            card["solvable"] = False
            st.dashboard_card_store(key, sch, card, gen)  # unsolvable cards cache too
            cards.append(card)
            continue
        makeup = compute_activity_makeup(scoped)
        total = makeup.complete + makeup.in_progress + makeup.planned
        # ADR-0296: the card no longer ships the per-segment UID arrays (measured 87.6% of the
        # whole /api/dashboard payload — data only ever read on a click). The status bar marks
        # each segment with its NAME and the drill resolves the set on demand via `_drill_uid_set`
        # against THIS card's file (ADR-0295), using the same predicates `compute_activity_makeup`
        # used — so the drill rows are byte-identical, just no longer pre-shipped.
        # CPM-04 (ADR-0467): a network with no schedulable activity computes no finish — its
        # offset is 0 (the project start), which is not a finish and is not shipped as one
        has_network = bool(non_summary(scoped))
        cpm_finish = offset_to_datetime(
            scoped.project_start, core.project_finish, scoped.calendar
        ).date()
        baseline_dates = [
            t.baseline_finish for t in non_summary(scoped) if t.baseline_finish is not None
        ]
        baseline_finish = max(baseline_dates).date() if baseline_dates else None
        card.update(
            {
                "solvable": True,
                "status_mix": {
                    "complete": makeup.complete,
                    "in_progress": makeup.in_progress,
                    "planned": makeup.planned,
                },
                "percent_complete": round(100 * makeup.complete / total, 1) if total else 0.0,
                "critical_count": core.critical_count,
                "critical_pct": round(core.critical_pct, 1),
                "cpm_finish": cpm_finish.isoformat() if has_network else None,
                "baseline_finish": baseline_finish.isoformat() if baseline_finish else None,
                # positive = computed finish later than baseline (a slip)
                "finish_delta_days": (cpm_finish - baseline_finish).days
                if baseline_finish and has_network
                else None,
                "dcma": [
                    {"id": mid, "name": nm, "status": status} for mid, nm, status in core.dcma
                ],
            }
        )
        st.dashboard_card_store(key, sch, card, gen)
        cards.append(card)
    return {"cards": cards}


def register_session(app: FastAPI, kit: RouteKit) -> None:
    """Add this family's routes to ``app``."""
    session = kit.session

    @app.get("/launch", response_class=HTMLResponse)
    def launch_view() -> HTMLResponse:
        """The Boot Screen (ADR-0426) — the startup lightshow the launcher opens on.

        Deliberately outside the story chrome: no nav, no chapter, no Continue footer. The CUI
        marking bars are kept (design system §6 admits no exception) and come from the SAME
        derivation ``_page`` uses, so this page can never show a different marking than the rest
        of the session. Reads only in-memory session facts — no CPM pass.
        """
        st = session()
        cui_class, cui_text = _cui_marking(st)
        return HTMLResponse(_launch_html(st, cui_class=cui_class, cui_text=cui_text))

    @app.get("/", response_class=HTMLResponse)
    def home() -> HTMLResponse:
        st = session()
        flash = _flash_html(st.flash)
        st.flash = None  # one-shot: clear after rendering
        versions = st.all_versions()  # every loaded file (manifest), oldest first
        n_versions = len(versions)
        latest_name, latest_sch = versions[-1] if versions else ("", None)
        latest_file = (latest_sch.source_file or latest_name) if latest_sch is not None else ""
        latest_dd = (
            latest_sch.status_date.date().isoformat()
            if latest_sch is not None and latest_sch.status_date is not None
            else "—"
        )
        # Screen header (Mission Ops slice 1, prototype screen 'imp' / PROLOGUE · LOAD): kicker +
        # complete-sentence takeaway (the number lives IN the sentence) + muted lede. Presentation
        # only — every figure below is already computed by the session manifest.
        if n_versions:
            noun = "version" if n_versions == 1 else "versions"
            takeaway = (
                f"{n_versions} {noun} loaded from {_e(latest_file)} &mdash; every number in "
                "this report is computed, never typed."
            )
        else:
            # the assurance clause is conditioned on the OBSERVED AI locality (DoD 001b) —
            # it may not print while any constructible or routed AI candidate is non-local.
            takeaway = (
                "Load a schedule to begin &mdash; nothing you load ever leaves this machine."
                if not _observed_banner(st).cloud_active
                else "Load a schedule to begin."
            )
        screen_head = (
            "<div class=page-kicker data-no-i18n>PROLOGUE · LOAD</div>"
            f'<h1 class="page-takeaway" data-no-i18n>{takeaway}</h1>'
            '<p class="page-lede">Drop one project&rsquo;s versions &mdash; or several projects at '
            "once. Every file parses on this machine; nothing is uploaded, and the full forensic "
            "report is one click from every loaded version.</p>"
        )
        # OR-01 (ADR-0321): the manifest names, PER FILE, what each figure is — Site / Company,
        # data date, computed finish, effective margin, DCMA-14 — dates/margin via the same
        # cached engine summary tier the Portfolio ledger reads (st.summary_for, v4 Feature 2;
        # never a full analysis per row). The DCMA-14 cell counts the PARITY-AWARE card tier
        # (st.dashboard_core_for — the exact checks the health cards above it render), so one
        # page can never show two DCMA verdicts for one file; the summary tier is default-mode
        # only (ADR-0321 residual). An unsolvable file keeps "—" for engine figures, never a 0.
        row_parts: list[str] = []
        for name, sch in st.all_versions():  # every loaded file (manifest), oldest first
            s = st.summary_for(name, sch)
            site = _e(sch.company) if sch.company else "—"
            dd = _mdY(s.status_date_iso) if s.status_date_iso is not None else "—"
            fin = margin = dcma = "—"
            if not s.unsolvable:
                fin = _mdY(s.finish_iso)
                if s.effective_margin_days is not None:
                    margin = f"{s.effective_margin_days:g} d"
            try:
                core = st.dashboard_core_for(name, sch)
            except CPMError:
                core = None  # unsolvable: the DCMA cell stays "—"
            if core is not None:
                n_pass = sum(1 for _mid, _nm, status in core.dcma if status == "PASS")
                n_fail = sum(1 for _mid, _nm, status in core.dcma if status == "FAIL")
                dcma_cls = "rib-pass sf-pill p-ok" if n_fail == 0 else "rib-fail sf-pill p-bad"
                dcma = f'<span class="{dcma_cls}">{n_pass} pass / {n_fail} fail</span>'
            row_parts.append(
                f'<tr><td><a href="/analysis/{quote(name)}">{_e(name)}</a></td>'
                f"<td>{len(non_summary(sch))}</td><td class=muted>{_e(sch.source_file or '-')}</td>"
                f"<td>{site}</td><td>{dd}</td><td>{fin}</td><td>{margin}</td><td>{dcma}</td>"
                f'<td class=row-actions><a href="/analysis/{quote(name)}">Open report</a>'
                f' &middot; <a href="/card/{quote(name)}">Card</a>'
                f' &middot; <a href="/wbs/{quote(name)}">WBS</a>'
                f' &middot; <a href="/download/{quote(name)}.json">Save .json</a></td></tr>'
            )
        rows = "".join(row_parts)
        file_noun = "FILE" if n_versions == 1 else "FILES"
        prov_chip = (
            f"<span class=prov-chip data-no-i18n>SOURCE: {_e(latest_file)} · DD {latest_dd}</span>"
        )
        loaded = (
            "<div class=panel><h2>Schedule health</h2>"
            "<p class=muted>A health snapshot per loaded schedule &mdash; activity status mix, "
            "critical-path exposure, computed finish vs. baseline, and the DCMA-14 checks at a "
            "glance. Click any card to dive into its full report.</p>"
            "<div id=dashboardHealth class=dash-cards></div></div>"
            '<script src="/static/dashboard.js"></script>'
            # Panel shell (Mission Ops slice 1): headline strip + ⤓/⛶ tools + provenance chip.
            # ▦ DATA is deliberately omitted — the table below IS the data drawer. The ⤓ EXCEL
            # export reuses the existing quality-ribbon endpoint (one row per loaded file).
            '<div class=panel data-export="/export/xlsx/ribbon"><div class=panel-head>'
            f"<h2>LOADED VERSIONS &mdash; {n_versions} {file_noun}</h2>"
            "<div class=sf-tools data-noprint=1>"
            "<button type=button data-sf-excel "
            'title="Export the quality ribbon for every loaded file — opens in Excel" '
            'aria-label="Export the loaded versions to Excel">⤓ EXCEL</button>'
            "<button type=button data-sf-big aria-pressed=false "
            'aria-label="Enlarge this panel">⛶ ENLARGE</button>'
            f"</div>{prov_chip}</div>"
            "<table><tr><th scope=col>Schedule</th><th scope=col>Activities</th><th scope=col>Source</th>"
            "<th scope=col>Site / Company</th><th scope=col>Data date</th>"
            "<th scope=col>Computed finish</th><th scope=col>Effective margin</th>"
            "<th scope=col>DCMA-14</th><th scope=col></th></tr>"
            f"{rows}</table>"
            + (
                '<p style="margin-top:14px"><a class=btn-link href="/briefing">'
                "Executive briefing &rarr;</a>"
                + (
                    ' &middot; <a class=btn-link href="/trend">Trend across all versions &rarr;</a>'
                    ' &middot; <a class=btn-link href="/cei">Bow Wave / CEI &rarr;</a>'
                    ' &middot; <a class=btn-link href="/curves">Finish &amp; slippage curves &rarr;</a>'
                    ' &middot; <a class=btn-link href="/evolution">Critical-path evolution &rarr;</a>'
                    ' &middot; <a class=btn-link href="/compare">Compare two versions &rarr;</a>'
                    if len(st.schedules) >= 2
                    else ""
                )
                + "</p>"
            )
            + "</div>"
            if rows
            else ""
        )
        # The hero's absolute locality claims are conditioned on the SAME observed derivation
        # as the persistent banner (DoD 001b): with a non-local AI candidate constructible,
        # "entirely on your machine" / "nothing leaves this computer" may not print.
        if not _observed_banner(st).cloud_active:
            hero_h2 = "Forensic schedule analysis &mdash; entirely on your machine"
            hero_tail = "and a cited AI narrative &mdash; nothing leaves this computer."
        else:
            hero_h2 = "Forensic schedule analysis"
            hero_tail = (
                "and a cited AI narrative. Engine computations stay on this machine; the "
                "session&rsquo;s AI is configured for a non-local endpoint."
            )
        body = f"""
{flash}
{screen_head}
<section class=hero>
  <h2>{hero_h2}</h2>
  <p class=muted>Open or import a Microsoft&nbsp;Project / Primavera schedule to get a DCMA-14 audit,
  schedule-quality&nbsp;&amp;&nbsp;schedule-risk metrics, driving-path and manipulation-trend analysis,
  {hero_tail}</p>
</section>
{_role_strip(st)}
<div class=panel>
  <div id=dropzone class=dropzone>
    <div class=dz-icon>&#8682;</div>
    <p class=dz-title>Drop schedules here, or
      <button type=button class=linkbtn id=pickBtn title="Pick one file, or several &mdash; Ctrl-click / Shift-click selects more than one">choose files&hellip;</button>
      <span class=muted>&middot;</span>
      <button type=button class=linkbtn id=pickFolderBtn title="Pick ONE folder &mdash; it loads as one Project; to load several folders at once, drop them here together">choose one folder&hellip;</button></p>
    <p class=muted>Microsoft Project <code>.mpp</code> / <code>.mpt</code>, MS Project XML
      <code>.xml</code>, Primavera <code>.xer</code>, or the tool's own <code>.json</code> &mdash;
      each folder is its own Project and every schedule inside it (nested sub-folders and all) is a version.</p>
    <ul class=dz-how>
      <li><b>Several files</b> &mdash; <i>choose files&hellip;</i>, then Ctrl-click (&#8984;-click on a Mac) or Shift-click to select more than one; loose files group by their document Title.</li>
      <li><b>One folder</b> &mdash; <i>choose one folder&hellip;</i>; the dialog takes one folder per pick.</li>
      <li><b>Several Projects at once</b> &mdash; select the folders together in File Explorer or Finder and drop several folders at once anywhere on this page; each becomes its own Project. Picking one parent folder that holds several project folders asks you how to load it.</li>
    </ul>
    <div class=dz-actions>
      <form id=exampleForm action="/example" method=post><button type=submit class=btn>Load example</button></form>
      <span class=muted>or import your own above</span>
    </div>
  </div>
  <form id=uploadForm action="/upload" method=post enctype="multipart/form-data" hidden>
    <input id=fileInput type=file name=files multiple accept="{_ACCEPT}">
    <input id=folderInput type=file name=files multiple webkitdirectory>
    <input id=fileMeta type=hidden name=file_meta value="">
  </form>
  <div id=uploadNotice class="notice warn" hidden role=alert></div>
  <div id=dzAsk class="notice info dz-ask" hidden role=dialog aria-labelledby=dzAskTitle>
    <p id=dzAskTitle class=dz-ask-title></p>
    <ul id=dzAskList class=dz-ask-list></ul>
    <p id=dzAskNote class=muted hidden></p>
    <p class=muted>Sub-folders that are years or updates of one schedule are <b>one Project</b> with
      versions; sub-folders that are different programs are <b>one Project each</b>.
      The tool never guesses &mdash; you choose.</p>
    <div class=dz-actions>
      <button type=button class=btn id=dzAskSplit></button>
      <button type=button class=btn id=dzAskOne></button>
      <button type=button class=linkbtn id=dzAskCancel>Cancel</button>
    </div>
  </div>
</div>
<div id=loadOverlay class=load-overlay hidden role=status aria-live=assertive aria-hidden=true>
  <div class=load-card>
    <div class=load-orbit aria-hidden=true>
      <div class=load-spinner aria-hidden=true></div>
      <span class="orbit-dot orbit-a"></span>
      <span class="orbit-dot orbit-b"></span>
      <span class="orbit-dot orbit-c"></span>
    </div>
    <p class=load-title>Loading your project(s)&hellip;</p>
    <p class=muted>Importing and analyzing &mdash; large files can take a moment. The tool is
      working, not stuck.</p>
    <div class=load-audio>
      <button type=button id=humMute aria-pressed=false aria-label="Mute the loading hum">&#9834; HUM</button>
      <input id=humVol type=range min=0 max=100 step=5 value=40 aria-label="Loading hum volume">
    </div>
  </div>
</div>
{loaded}
<script src="/static/launch_audio.js"></script>
<script src="/static/home.js"></script>
<script src="/static/panelkit.js"></script>"""
        tip = _guide(
            "dash-start",
            "Load two or more versions of the same schedule to unlock the cross-version views "
            "(Trend, Compare, Critical-Path Evolution, manipulation signals). Every chart has a "
            "'What am I looking at?' explainer at the top, and every metric links to its "
            "definition in the Metric Dictionary.",
        )
        return _page(st, "Dashboard", tip + body)

    @app.get("/api/dashboard")
    def dashboard_json() -> JSONResponse:
        return JSONResponse(_dashboard_data(session()))

    @app.post("/example")
    def load_example() -> RedirectResponse:
        st = session()
        schedule = parse_json(_EXAMPLE).model_copy(update={"source_file": "house_build.json"})
        with st._lock:  # ADR-0263 (D18): key + store atomically vs concurrent locked readers
            key = _unique_key(_clean_key(schedule.name), st.schedules)
            st.schedules[key] = schedule
        logger.info("loaded bundled example schedule")
        return RedirectResponse(url=f"/analysis/{quote(key)}", status_code=303)

    @app.get("/download/{name}")
    def download_json(name: str) -> Response:
        st = session()
        key = name[:-5] if name.endswith(".json") else name
        sch = st.schedules.get(key)
        if sch is None:
            return Response("not found", status_code=404)
        filename = _safe_filename(f"{key}.json")
        return Response(
            to_json_text(sch),
            media_type="application/json",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    @app.post("/upload")
    def upload(
        request: Request,
        files: list[UploadFile],
        file_meta: str = Form(""),
        skipped_files: str = Form(""),
    ) -> Response:
        # sync on purpose: parsing runs in the threadpool, so the event loop keeps serving
        # heartbeats and pages while big native .mpp files import (Java subprocess each). No file
        # count cap (v4 grouped ingestion): a whole recursive folder of a project's versions loads
        # in one go. `file_meta` is the client's per-file companion JSON (webkitRelativePath +
        # last-modified), aligned to the upload order — the folder/version-order signal the raw
        # multipart cannot carry. `skipped_files` is the client's list of files it could NOT read
        # (an un-hydrated OneDrive placeholder / a file open in MS Project): home.js pre-reads each
        # file and drops the unreadable ones so one bad file no longer aborts the whole upload at the
        # browser network layer (Chrome ERR_ACCESS_DENIED) — they are reported here instead.
        st = session()
        cache = get_default_cache()  # content-hash keyed parse cache (v4 Feature 2; fails soft)
        accepted: list[str] = []
        errors: list[str] = []
        # ADR-0562: each distinct naming of the settings the Java lookup passed over, once per upload
        passed_over: dict[str, None] = {}
        # ADR-0562: (index into errors, the whole reason) where a file's row shows less than it
        disclosed: list[tuple[int, str]] = []
        duplicate_notes: list[str] = []  # byte-identical uploads collapsed loudly (ADR-0259)
        ignored = 0  # non-schedule files inside a folder upload (skipped, not errored)
        upload_exts = {e.lower() for e in supported_extensions()}
        meta = _parse_upload_meta(file_meta)  # per-file (top-folder or None, mtime or None)
        # one heap-capped JVM for every native .mpp in this ingest (v4 Feature 2) instead of a fresh
        # java process per file — one boot for a whole folder, not thousands. Harmless for text
        # formats (they never touch the JVM) and for a cache-hit re-upload (it never parses).
        # ADR-0263 (D18): every READ or WRITE of the shared session dicts happens under st._lock
        # in short windows (the slow parse stays outside), so a concurrent locked render can never
        # see a dict mutate mid-iteration; the wipe generation captured here makes a mid-upload
        # wipe final — nothing parsed before it is stored (in memory or on disk) after it.
        # ADR-0281: a reverse index (content-hash, folder-context) → first-loaded key, built ONCE
        # here so the per-file dedup is an O(1) lookup instead of rescanning the whole
        # ``content_hashes`` map for every file (the recorded O(M^2) upload cost). ``setdefault``
        # keeps the FIRST-loaded key on a collision — byte-identical to the old first-match scan —
        # and the batch keeps this local index in lockstep as it accepts files (below).
        with st._lock:
            upload_gen = st.wipe_gen
            dup_index: dict[tuple[str, str | None], str] = {}
            for k, h in st.content_hashes.items():
                dup_index.setdefault((h, st.file_meta.get(k, (None, None))[0]), k)
        wiped_midway = False
        with mpxj_batch_session():
            for i, upload_file in enumerate(files):
                name = upload_file.filename or "schedule"
                # a folder upload sweeps in every file; silently skip anything that isn't a schedule
                # (the operator cares only about the schedule files) — checked before any read
                if Path(name).suffix.lower() not in upload_exts:
                    ignored += 1
                    continue
                # read one byte past the cap: whole-file reads are memory-bound, so an oversized file
                # is rejected with a named reason instead of exhausting RAM (QC audit INFO; 500 MB
                # comfortably exceeds any real schedule export)
                data = upload_file.file.read(_MAX_UPLOAD_BYTES + 1)
                if len(data) > _MAX_UPLOAD_BYTES:
                    errors.append(
                        f"{name}: exceeds the {_MAX_UPLOAD_BYTES // (1024 * 1024)} MB per-file cap"
                    )
                    logger.warning("rejected oversized upload; ext=%s", Path(name).suffix)
                    continue
                # identical bytes under the same engine version skip the (possibly JVM-bound) parse:
                # a cache hit returns the exact same parsed model, so re-uploading a folder of a
                # project's versions is cheap. A cache miss / error just recomputes (fails soft).
                chash = content_hash(data)
                # ADR-0259 hash-first dedup: a byte-identical file in the SAME grouping context
                # (same top folder, or both loose) is the same version twice — load it once,
                # loudly (notice + log, nothing silent). Identical bytes in a DIFFERENT context
                # are kept: they can legitimately be a version of two different Projects.
                folder_ctx = meta[i][0] if i < len(meta) else None
                with st._lock:
                    if st.wipe_gen != upload_gen:
                        wiped_midway = True
                        break
                    dup_key = dup_index.get((chash, folder_ctx))  # O(1) — ADR-0281
                    kept = (
                        (st.schedules[dup_key].source_file or dup_key)
                        if dup_key is not None
                        else None
                    )
                if dup_key is not None:
                    duplicate_notes.append(
                        f"Skipped “{name}” — byte-identical to the already-loaded “{kept}” "
                        "(the same file twice; nothing was lost)."
                    )
                    logger.info("skipped byte-identical upload; kept key=%s", dup_key)
                    continue
                schedule = cache.get_schedule(chash)
                if schedule is None:
                    try:
                        schedule = _parse_upload(name, data)
                    except (ImporterError, ValueError, OSError) as exc:
                        reason, named, whole = _refusal_parts(str(exc))
                        if whole:  # the row shows less than the reason: its disclosure has it all
                            disclosed.append((len(errors), whole))
                        errors.append(f"{name}: {reason}")
                        if named:  # the machine's naming (ADR-0556), said once per upload
                            passed_over.setdefault(named)
                        logger.warning(
                            "rejected upload; ext=%s bytes=%d", Path(name).suffix, len(data)
                        )
                        continue
                    with st._lock:
                        if st.wipe_gen == upload_gen:  # never re-populate a wiped disk cache
                            cache.put_schedule(chash, schedule)
                with st._lock:
                    if st.wipe_gen != upload_gen:
                        wiped_midway = True
                        break
                    key = _unique_key(_clean_key(name), st.schedules)
                    st.schedules[key] = schedule.model_copy(update={"source_file": name})
                    st.file_meta[key] = meta[i] if i < len(meta) else (None, None)
                    # lets the Portfolio read this version's on-disk summary
                    st.content_hashes[key] = chash
                    # ADR-0281: keep the local dedup index in lockstep so a later byte-identical
                    # file in the SAME batch + context still collapses (first-loaded key wins).
                    dup_index.setdefault((chash, folder_ctx), key)
                accepted.append(key)
        if wiped_midway:
            errors.append(
                "Session was wiped while this upload was in flight — the remaining files were "
                "not loaded. Re-upload them if that was not intended."
            )
        notices: list[str] = []
        if accepted:
            with st._lock:
                pops = st.populations()
            if len(pops) > 1:
                # ADR-0258: the newest-loaded population becomes ACTIVE (auto-select — never
                # block, nag, or ask); every analysis page now shows exactly one Project (or the
                # pooled untitled files), and the banner offers the switch.
                landed = next((pop for pop in pops if accepted[-1] in pop[2]), None)
                if landed is not None:
                    st.set_active_project(landed[0])
                    others = len(pops) - 1
                    notices.append(
                        f"Now analyzing “{landed[1]}” ({len(landed[2])} "
                        f"version{'s' if len(landed[2]) != 1 else ''}). "
                        f"{others} other Project{'s' if others != 1 else ''} loaded — switch "
                        "from the banner on any page, or in Portfolio."
                    )
            notices.extend(_grouping_notices(st.projects()))
        notices.extend(duplicate_notes)
        if ignored:
            plural = "file" if ignored == 1 else "files"
            notices.append(f"Skipped {ignored} non-schedule {plural} in the selection.")
        # files the browser could not read (OneDrive cloud-only placeholder, or open in MS Project):
        # reported, not silently lost, with the concrete self-service fix
        client_skipped = _parse_skipped_files(skipped_files)
        if client_skipped:
            shown = ", ".join(client_skipped[:5])
            more = f" (+{len(client_skipped) - 5} more)" if len(client_skipped) > 5 else ""
            plural = "file" if len(client_skipped) == 1 else "files"
            notices.append(
                f"Could not read {len(client_skipped)} {plural}: {shown}{more}. "
                "This usually means the file is online-only in OneDrive or open in Microsoft "
                "Project. In File Explorer right-click it → 'Always keep on this device', close "
                "Microsoft Project, then re-add it."
            )
        # v4 Feature 2: a non-blocking RAM notice once the loaded set's estimate crosses the
        # operator's threshold — the tool keeps schedules resident for comparative analysis, so a
        # very large folder is worth flagging (never gating). Raise the threshold in Portfolio.
        if accepted:
            with st._lock:  # snapshot; never iterate the live dict unlocked (D18)
                est = estimate_resident_bytes(list(st.schedules.values()))
            if est > st.ram_warn_bytes:
                notices.append(
                    f"Loaded schedules use an estimated {format_bytes(est)} of memory "
                    f"(warn threshold {format_bytes(st.ram_warn_bytes)}). You can keep working; "
                    f"adjust the threshold on the Portfolio page if this is expected."
                )
        logger.info(
            "loaded %d schedule(s); %d rejected; %d non-schedule skipped; total now %d",
            len(accepted),
            len(errors),
            ignored,
            len(st.schedules),
        )
        st.flash = _Flash(
            accepted=tuple(accepted),
            errors=tuple(errors),
            notices=tuple(notices),
            passed_over=tuple(passed_over),
            disclosed=tuple(disclosed),
        )
        # a single clean open jumps straight to its report (one file is unambiguous — a title-less
        # loose file's needs-attention flag can wait for /portfolio); but a folder ingest that also
        # skipped non-schedule OR unreadable files goes to the dashboard so its manifest is seen.
        # v4 F4 (ADR-0255): a CLEAN ingest lands on the active role's primary page when one is
        # set (e.g. Auditor → /standards, PM → /portfolio); any errors/skips still land on the
        # dashboard so the ingest manifest is always seen — disclosure outranks the role landing.
        # Audit ROLES-1 (ADR-0256): advisory NOTICES (project-title grouping, the mtime
        # version-order tiebreak, the RAM warning) render only on the dashboard flash, so they
        # gate the role landing too — a noticed ingest is not "clean" for redirect purposes.
        # The no-role paths below are untouched (pre-F4 byte-compatibility preserved).
        clean = bool(accepted) and not errors and not ignored and not client_skipped
        role_landing = (
            _ROLE_BY_ID[st.role].landing if st.role is not None and st.role in _ROLE_BY_ID else None
        )
        if clean and role_landing and not notices:
            dest = role_landing
        elif len(accepted) == 1 and clean:
            dest = f"/analysis/{quote(accepted[0])}"
        else:
            dest = "/"
        # home.js posts with X-SF-Ajax and navigates to `redirect` itself: a fetch (not a full-page
        # form.submit) means a browser-side read failure surfaces as a catchable error in-app
        # instead of nuking the page to Chrome's ERR_ACCESS_DENIED. The server-side flash still
        # renders on the followed GET, so the single-open jump + import manifest both survive.
        if request.headers.get("x-sf-ajax"):
            return JSONResponse(
                {
                    "redirect": dest,
                    "accepted": len(accepted),
                    "errors": len(errors),
                    "skipped_unreadable": len(client_skipped),
                }
            )
        return RedirectResponse(url=dest, status_code=303)

    @app.get("/help", response_class=HTMLResponse)
    def help_page() -> HTMLResponse:
        st = session()
        rows = "".join(
            f'<tr id="m-{_e(d.metric_id)}"><td>{_e(d.name)}</td>'
            f"<td class=muted>{_e(reliability_dimension(d.metric_id))}</td>"
            f"<td>{_e(d.definition)}</td>"
            f"<td><code>{_e(d.formula)}</code></td><td class=muted>{_e(d.source)}</td></tr>"
            for d in METRIC_DICTIONARY.values()
        )
        body = (
            "<div class=panel><h2>Metric dictionary</h2>"
            "<p class=muted>Every metric the tool emits, with its formula and source. "
            "Each computed value also cites file + UniqueID + task name so you can verify it "
            "in the parent schedule. The <b>Dimension</b> column tags each metric with the NASA "
            "Schedule Management Handbook reliability dimension it most informs (Comprehensiveness "
            "/ Construction / Realism / Affordability) &mdash; an organizational lens, not a "
            "computed figure.</p>"
            f"<table><tr><th scope=col>Metric</th><th scope=col>Dimension</th>"
            f"<th scope=col>Definition</th><th scope=col>Formula</th>"
            f"<th scope=col>Source</th></tr>{rows}</table></div>"
        )
        return _page(st, "Metric Dictionary", body)

    @app.post("/target")
    def set_target(uid: str = Form(""), next_url: str = Form("/")) -> RedirectResponse:
        """Set (or clear, with a blank/invalid uid) the session-wide target activity.

        The target now also acts as the analysis ENDPOINT (every metric/visual is restricted to it
        and its drivers), so this funnels through :meth:`SessionState.set_target` to invalidate the
        scope/analysis caches — otherwise stale full-population results would survive the change."""
        st = session()
        st.set_target(_parse_uid(uid))
        # local redirect only: a path on this app, never a scheme/host ("//host" included)
        dest = next_url if next_url.startswith("/") and not next_url.startswith("//") else "/"
        return RedirectResponse(url=dest, status_code=303)

    @app.post("/dcma/scope")
    def set_dcma_scope(parity: str = Form(""), next: str = Form("/")) -> RedirectResponse:
        """Toggle the single Acumen-parity DCMA mode (ADR-0280). The checkbox is absent when
        unchecked, so the POST carries its full current state. Funnels through the SessionState
        setter, which re-keys the analysis cache epoch so the audit recomputes on the next render
        (never a stale audit across the toggle)."""
        session().set_dcma_acumen_parity(bool(parity))
        # local redirect only: a path on this app, never a scheme/host ("//host" included)
        dest = next if next.startswith("/") and not next.startswith("//") else "/"
        return RedirectResponse(url=dest, status_code=303)

    @app.post("/project/select")
    def select_project(pid: str = Form(""), next_url: str = Form("/")) -> RedirectResponse:
        """Set the session's ACTIVE project (ADR-0258) — the banner switcher and Portfolio's
        "Analyze" action. Selection is population-only (per-key caches stay valid; nothing is
        invalidated); an unknown/stale pid is ignored (fail-soft). Returns to the page the
        operator was on, carried as an explicit ``next_url`` (the app sends
        ``Referrer-Policy: no-referrer``, so the Referer header is never available)."""
        if pid:
            session().set_active_project(pid)
        # local redirect only: a path on this app, never a scheme/host ("//host" included)
        dest = next_url if next_url.startswith("/") and not next_url.startswith("//") else "/"
        return RedirectResponse(url=dest, status_code=303)

    @app.post("/project/exclude")
    def exclude_version(key: str = Form(""), excluded: str = Form("")) -> RedirectResponse:
        """Portfolio's duplicate/revision resolution (ADR-0259): EXCLUDE one loaded version from
        every analysis population, or RESTORE it. Reversible — the file stays loaded and listed
        (badged); nothing is deleted or merged silently. Unknown keys are ignored (fail-soft)."""
        session().set_excluded(key, excluded == "1")
        return RedirectResponse(url="/portfolio", status_code=303)

    @app.post("/project/combine")
    def combine_projects_route(
        pids: tuple[str, ...] = Form(()), title: str = Form("")
    ) -> RedirectResponse:
        """Portfolio's explicit "these files are ONE project" override (operator 2026-08-20).

        Automatic grouping never merges differing titles on its own — per-update P6 exports
        carry per-copy Project IDs, and a renamed project name shatters one real project into
        N one-version populations, disabling every cross-version view. This route is the
        operator saying they belong together: the selected populations are re-labeled with one
        shared ingestion folder (``SessionState.combine_projects``), the combined Project
        becomes active, and the wall's version series light up. Fail-soft on unknown or
        too-few pids and on a blank name, like every project action."""
        session().combine_projects(pids, title)
        return RedirectResponse(url="/portfolio", status_code=303)

    @app.post("/role")
    def set_role_route(role: str = Form("")) -> RedirectResponse:
        """Set (or clear, via ``role=""``) the audience role (v4 F4, ADR-0255) — a curated entry
        point only; fail-soft on an unknown id. Returns to the front page, where the Start-here
        strip and nav highlight reflect the pick."""
        session().set_role(role or None)
        return RedirectResponse(url="/", status_code=303)

    @app.post("/language")
    def set_language(
        request: Request, lang: str = Form("en"), next_url: str = Form("")
    ) -> RedirectResponse:
        """Set the UI/AI display language (ADR-0099); returns to the page the user was on.

        The destination comes from an explicit ``next_url`` the form stamps with the current
        page, because the Referer this used to rely on is never sent: the app's own
        ``Referrer-Policy: no-referrer`` strips it, so every language change bounced the operator
        to the dashboard (audit M5-02, measured absent from four pages). Referer stays as a
        fallback for a form posted without the field. Both are validated to a local path — a
        host-bearing or protocol-relative value can never leave the machine.
        """
        session().language = i18n.normalize(lang)
        candidate = next_url or urlparse(request.headers.get("referer") or "/").path or "/"
        dest = candidate if candidate.startswith("/") and not candidate.startswith("//") else "/"
        return RedirectResponse(url=dest, status_code=303)

    @app.post("/session/wipe")
    def wipe() -> RedirectResponse:
        st = session()
        with st._lock:  # atomic vs any in-flight render (QC audit D18)
            # ADR-0332: reset by REFLECTION, not by naming fields. This handler used to enumerate
            # them and had fallen 27 fields behind the dataclass — the whole SRA setup (factors,
            # Best/Worst pairs, the correlation matrix, the cached Criticality Index), every JCL
            # cost setting, margin_rate, the AI translations of imported activity names, and
            # dcma_acumen_parity (a metric-MODE flag) all survived a "wipe". Since the SRA maps
            # are keyed by UniqueID, the next project loaded inherited the previous one's risk
            # inputs wherever UIDs collided. `reset()` now returns every field to its default
            # except state.WIPE_PRESERVED, so a NEW field is wiped by default.
            st.reset()
            # ADR-0263: bump the wipe generation FIRST, then clear the on-disk CUI cache (parsed
            # schedules + derived metrics) UNDER the same lock that gates every store — so an
            # in-flight compute that started pre-wipe can never re-insert the operator's data
            # (in memory or on disk) after this point. "Nothing survives the reset" holds.
            # wipe_gen is in WIPE_PRESERVED precisely so reset() cannot rewind this guard to 0.
            st.wipe_gen += 1
            get_default_cache().clear()
            # A wipe is a full reset: turn the AI back off and stop any local model it is
            # running, so a wiped session never leaves Ollama consuming RAM/CPU (operator
            # report: Ollama survived a Wipe → Quit). Re-enabling is one click in AI Settings.
            # The classification is carried across deliberately — it describes the OPERATOR's
            # handling posture, not the schedules that were just discarded.
            st.ai_config = AIConfig(classification=st.ai_config.classification, backend="null")
            try:  # ADR-0404: a wipe's AI reset persists like any other settings change
                save_ai_config(st.ai_config)
            except Exception:
                logger.warning("could not persist AI settings; they will not survive this session")
        manager = getattr(app.state, "ollama", None)
        if manager is not None:
            threading.Thread(target=manager.shutdown, daemon=True).start()
        logger.info("session wiped")
        return RedirectResponse(url="/", status_code=303)

    @app.post("/session/ram-threshold")
    def ram_threshold(gb: float = Form(...)) -> RedirectResponse:
        """Set the loaded-schedule RAM warn threshold, in GB (v4 Feature 2). A warning only — it
        never blocks a load. Clamped to a sane floor so it can't be set to nag on every file."""
        st = session()
        st.ram_warn_bytes = max(1, int(gb * 1024**3))  # >=1 byte; 0/negative → 1 (warn always)
        logger.info("ram warn threshold set to %.2f GB", gb)
        return RedirectResponse(url="/portfolio", status_code=303)
