"""An Excel list's world, pinned before stage B touches it: ``RECORD_2_2`` and six whole exports.

LODESTAR 2.5 (the native-.mpp unit) changes the record, the painters and the exports for a slide
fed by a schedule. A slide fed by an Excel list must come out of every one of them exactly as it
did (contract G25, G27, G37). This file holds that world byte for byte, and its oracles are the
RELEASED programs, never this tree (QC-1; ``RECORD_2_1``'s precedent in
``tests/reports/test_session_payload_uid.py``). The session: a Unique-ID Excel list on a Timeline
slide and a pair of them on a Compare slide, one logic link each.

* ``RECORD_2_2`` -- the four places a record lives, for each slide, as LODESTAR 2.2.2 wrote them:
  (1) the record JSON, ``session_payload.payload_bytes(build_payload(...))``; (2) the record's
  sheets as ``onepager_actions._with_record`` appends them to the Excel export -- in THAT door's
  order (the JSON's sorted keys put "current" before "prior"; this door does not); (3)
  ``onepager_actions._record``'s settings, key order and types included; (4) the Title shape's
  description (``pptx._settings_descr``) read back out of the exported .pptx.
* ``RESTORED_2_2`` -- the session 2.2.2 restores from each slide's record, one digest a slide.
* ``EXPORTS_2_4_0`` -- the six whole exports (PowerPoint, PDF and Excel of each slide), sha256
  and length: pinned as LODESTAR 2.4.0 wrote them, the witness that an Excel list's world is
  untouched, and G37's byte pin WITH a payload (the PDF's ``ATTACHMENT_DESC`` and the custom XML
  part's constants are in these bytes; no other test pins the first). LODESTAR 2.6 RE-PINNED
  all six to this tree's bytes (none is 2.4.0's now; the name is kept), what moved proven by
  class, not by the released program -- see the pin's own note.

DERIVED 2026-12-04 (stage B0) from the released archives, never from this tree:

    git show 92d64277:lodestar/LODESTAR.pyz    # LODESTAR 2.2.2, sha256
        3e0a0898b7c5da8cb0f724b8e9056d7823d3305fa2a0b54473fa0bed0cbd736c
    git show bb33bd23:lodestar/LODESTAR.pyz    # LODESTAR 2.4.0, sha256
        5dd622ebfe7ed47545b89ae8db090ded04a1f6597c9bb916f0a987ccc81ff95f
    python3.10 -I derive_record_2_2.py <archive> tests/reports/test_record_2_2.py  # 3.10.20

``derive_record_2_2.py`` (stage B0's notes keep it) takes THIS file's session, carriers, Title
read-back, restored-session facts and exports out of the file (``ast``: no copy), runs them with
the archive first on ``sys.path`` and prints each value beside the pin it is held to. Measured on
the day: 2.2.1 (``78685917``) writes the same carriers, restores and exports as 2.2.2; 2.4.0 the
same carriers, restores and workbooks as 2.2.2, and decks and PDFs of its own (the dates at the
bar); this tree (Python 3.13.18, zlib 1.3) every pin below, the archives' Python 3.10 (zlib 1.3.2)
the same bytes. The file needs no archive, no git and no Python 3.10 to run.

Red first: each pin is green on the pristine tree -- that is the finding -- and goes red BY NAME
under its own one-key mutant (the ``test_mutation_*`` tests; the whole mutant-by-pin matrix is in
stage B0's notes). The contract's single mutant (``"derived": ""`` written by
``session_payload._list_record``) reddens the JSON alone, so each carrier has its own.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import hashlib
import io
import json
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Callable
from typing import Any

import pytest

from schedule_forensics.lodestar import server
from schedule_forensics.reports import pdf, pptx
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import onepager_actions as act

CAP = 20 * 1024 * 1024
#: The generator name the exports are made under (the server passes ``"LODESTAR"``: no version).
NAME = "LODESTAR X"
TODAY = dt.date(2027, 3, 15)
HEAD = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
ROWS = (
    ("Design", "101", "Draft the plan", "2027-01-04", "2027-02-12", "Complete"),
    ("Design", "102", "Review", "2027-02-15", "2027-03-01", ""),
    ("Build", "103", "Assemble", "2027-03-02", "2027-05-28", ""),
    ("Build", "104", "Gate", "2027-06-01", "2027-06-01", ""),
)
PRIOR = (
    ("Design", "101", "Draft the plan", "2027-01-04", "2027-02-01", ""),
    ("Design", "102", "Review", "2027-02-15", "2027-03-01", ""),
    ("Build", "103", "Assemble", "2027-03-02", "2027-05-14", ""),
    ("Build", "105", "Old gate", "2027-06-01", "2027-06-01", ""),
)
#: The two list workbooks the sessions drop (sha256), as 2.2.2, 2.4.0 and this tree write them:
#: the input every pin was taken on. A change to the Excel writer shows here first.
INPUTS = {
    ROWS: "c02bae2251ecebc13846c1c2f188457b57ef9b8009442f20aadb7e34c77d01f1",
    PRIOR: "380630e9be4f477295e1ab8d7f16cc46b45cc8b5cdf397250715fcc2770b845b",
}
SLIDES = ("timeline", "compare")
CARRIERS = ("json", "sheets", "settings", "title")
KINDS = ("pptx", "pdf", "xlsx")
_P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"


def _book(rows: tuple[tuple[str, ...], ...]) -> bytes:
    data = render_xlsx(TableSet("list", (Table("Sheet1", HEAD, tuple(rows)),)))
    assert hashlib.sha256(data).hexdigest() == INPUTS[rows], (
        "the input the pins were taken on moved"
    )
    return data


def _sessions() -> dict[str, Any]:
    """The two sessions the carriers are taken from (stage B0's probe ``q1``): a Timeline with a
    title, a window and a data date; a Compare with a title. One logic link each."""
    st = server.LodestarState()
    act.load_list(st, "plan.xlsx", _book(ROWS), max_bytes=CAP)
    keys = [k for k, _l, _r in act.linkable_items(st)]
    act.edit_links(st, "onepager", "add", keys[0], keys[1], "FS")
    st.onepager_title = "Plan"
    st.onepager_window = (dt.date(2027, 1, 1), dt.date(2027, 12, 31))
    st.onepager_today = TODAY
    sc = server.LodestarState()
    act.load_compare(sc, "prior", "prior.xlsx", _book(PRIOR), max_bytes=CAP)
    act.load_compare(sc, "current", "current.xlsx", _book(ROWS), max_bytes=CAP)
    ck = [k for k, _l, _r in act.linkable_rows(sc)]
    act.edit_links(sc, "compare", "add", ck[0], ck[1], "FS")
    sc.onepager_compare_title = "Plan, compared"
    return {"timeline": st, "compare": sc}


def _export_session() -> Any:
    """The ONE session the six exports are taken from (stage B0's probe ``q3``): both slides."""
    st = server.LodestarState()
    act.load_list(st, "plan.xlsx", _book(ROWS), max_bytes=CAP)
    keys = [k for k, _l, _r in act.linkable_items(st)]
    act.edit_links(st, "onepager", "add", keys[0], keys[1], "FS")
    st.onepager_title = "Plan"
    st.onepager_today = TODAY
    act.load_compare(st, "prior", "prior.xlsx", _book(PRIOR), max_bytes=CAP)
    act.load_compare(st, "current", "current.xlsx", _book(ROWS), max_bytes=CAP)
    ck = [k for k, _l, _r in act.linkable_rows(st)]
    act.edit_links(st, "compare", "add", ck[0], ck[1], "FS")
    return st


def _title_text(deck: bytes) -> str:
    """The Title shape's description as any XML reader reads it out of the deck's slide."""
    slide = zipfile.ZipFile(io.BytesIO(deck)).read("ppt/slides/slide1.xml")
    found = [
        e.get("descr") for e in ET.fromstring(slide).iter(_P + "cNvPr") if e.get("name") == "Title"
    ]
    assert len(found) == 1 and found[0] is not None, found
    return str(found[0])


def _carriers(slide: str) -> dict[str, Any]:
    """The four carriers of ``slide``'s record, each through the door an export takes."""
    st = _sessions()[slide]
    compare = slide == "compare"
    raw = sp.payload_bytes(sp.build_payload(st, slide, program=NAME, today=st.onepager_today))
    book = (act.compare_workbook if compare else act.onepager_workbook)(st, TODAY, TODAY, NAME)
    titles = [t.title for t in book.tables]
    record_sheets = book.tables[titles.index(sp.SETTINGS_SHEET) :]
    _raw, settings = act._record(st, slide, NAME)
    deck = (act.compare_pptx if compare else act.onepager_pptx)(st, TODAY, "CUI", NAME, TODAY)
    return {
        "json": raw.decode("utf-8"),
        "sheets": tuple((t.title, t.headers, t.rows) for t in record_sheets),
        "settings": settings,
        "title": _title_text(deck.content),
    }


def _doc_facts(doc: Any) -> dict[str, Any] | None:
    if doc is None:
        return None
    return {
        "doc": [
            doc.source,
            doc.sheet,
            doc.problems,
            doc.notes,
            doc.completion_notes,
            doc.layout,
            doc.status_column,
            doc.layout_note,
            doc.rows,
            doc.forced_layout,
            doc.uid_column,
        ],
        "items": [
            [i.lane, i.name, i.start, i.finish, i.row, i.complete, i.key, i.uid] for i in doc.items
        ],
    }


def _state_facts(st: Any, got: Any) -> str:
    """Everything a restore puts on the session and says, named field by field -- only fields
    2.2.2 has, so the fields stage B adds are not in it and the same function ran there."""
    seen = {
        "restored": [got.page, got.message, got.counts],
        "list": _doc_facts(st.onepager),
        "prior": _doc_facts(st.onepager_prior),
        "current": _doc_facts(st.onepager_current),
        "links": [dataclasses.astuple(ln) for ln in st.onepager_links],
        "compare_links": [dataclasses.astuple(ln) for ln in st.onepager_compare_links],
        "settings": [
            st.onepager_title,
            st.onepager_window,
            st.onepager_compare_title,
            st.onepager_compare_window,
            st.onepager_today,
            st.unclassified,
            st.onepager_risks,
        ],
    }
    blob = json.dumps(seen, default=str, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def _exports() -> dict[tuple[str, str], bytes]:
    """The six downloads of the export session, made as the server's routes make them."""
    st = _export_session()
    tl = act.onepager_workbook(st, TODAY, TODAY, NAME)
    cw = act.compare_workbook(st, TODAY, TODAY, NAME)
    return {
        ("timeline", "pptx"): act.onepager_pptx(st, TODAY, "CUI", NAME, TODAY).content,
        ("timeline", "pdf"): act.onepager_pdf(st, TODAY, "CUI", NAME, TODAY).content,
        ("timeline", "xlsx"): render_xlsx(tl),
        ("compare", "pptx"): act.compare_pptx(st, TODAY, "CUI", NAME, TODAY).content,
        ("compare", "pdf"): act.compare_pdf(st, TODAY, "CUI", NAME, TODAY).content,
        ("compare", "xlsx"): render_xlsx(cw),
    }


# ── RECORD_2_2: what LODESTAR 2.2.2 wrote (DERIVED 2026-12-04; the oracle: the released program)

#: The Timeline record's JSON, 881 bytes (sha256 9fa0217520061e2a...).
_JSON_TIMELINE = (
    '{"lodestar":{"format":2,"links":[{"kind":"FS","pred":"68a285dcd41300d7","pred_ident"'
    ':["design","draft the plan","2027-01-04","2027-02-12"],"pred_label":"Design \xb7 Dra'
    'ft the plan (1/4/27 to 2/12/27)","succ":"6ee71fb6b487e4c6","succ_ident":["design","r'
    'eview","2027-02-15","2027-03-01"],"succ_label":"Design \xb7 Review (2/15/27 to 3/1/2'
    '7)"}],"lists":{"list":{"layout":null,"rows":[[1,["Swimlane Name","Unique ID","Task",'
    '"Start","Finish","Complete"]],[2,["Design","101","Draft the plan","2027-01-04","2027'
    '-02-12","Complete"]],[3,["Design","102","Review","2027-02-15","2027-03-01",""]],[4,['
    '"Build","103","Assemble","2027-03-02","2027-05-28",""]],[5,["Build","104","Gate","20'
    '27-06-01","2027-06-01",""]]],"sheet":"Sheet1","source":"plan.xlsx"}},"marking":"cui"'
    ',"page":"timeline","program":"LODESTAR X","risks":null,"title":"Plan","today":"2027-'
    '03-15","window":["2027-01-01","2027-12-31"]}}'
)
#: The record's sheets as ``_with_record`` appends them to the Timeline workbook.
_SHEETS_TIMELINE = (
    (
        "LODESTAR",
        ("Setting", "Value"),
        (
            ("format", 2),
            ("program", "LODESTAR X"),
            ("page", "timeline"),
            ("title", "Plan"),
            ("window", "2027-01-01 to 2027-12-31"),
            ("today", "2027-03-15"),
            ("marking", "cui"),
            ("list source", "plan.xlsx"),
            ("list sheet", "Sheet1"),
            ("list layout", ""),
        ),
    ),
    (
        "List (restore)",
        ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete"),
        (
            ("Design", "101", "Draft the plan", "2027-01-04", "2027-02-12", "Complete"),
            ("Design", "102", "Review", "2027-02-15", "2027-03-01", ""),
            ("Build", "103", "Assemble", "2027-03-02", "2027-05-28", ""),
            ("Build", "104", "Gate", "2027-06-01", "2027-06-01", ""),
        ),
    ),
    (
        "Links (restore)",
        (
            "From key",
            "From swimlane",
            "From item",
            "From start",
            "From finish",
            "To key",
            "To swimlane",
            "To item",
            "To start",
            "To finish",
            "Type",
            "From label",
            "To label",
        ),
        (
            (
                "68a285dcd41300d7",
                "design",
                "draft the plan",
                "2027-01-04",
                "2027-02-12",
                "6ee71fb6b487e4c6",
                "design",
                "review",
                "2027-02-15",
                "2027-03-01",
                "FS",
                "Design \xb7 Draft the plan (1/4/27 to 2/12/27)",
                "Design \xb7 Review (2/15/27 to 3/1/27)",
            ),
        ),
    ),
)
#: ``_record``'s settings for the Timeline slide, in their key order.
_SETTINGS_TIMELINE = {
    "page": "timeline",
    "title": "Plan",
    "window": ["2027-01-01", "2027-12-31"],
    "today": "2027-03-15",
    "marking": "cui",
    "program": "LODESTAR X",
    "links": [
        {
            "pred": "68a285dcd41300d7",
            "succ": "6ee71fb6b487e4c6",
            "kind": "FS",
            "pred_label": "Design \xb7 Draft the plan (1/4/27 to 2/12/27)",
            "succ_label": "Design \xb7 Review (2/15/27 to 3/1/27)",
            "pred_ident": ["design", "draft the plan", "2027-01-04", "2027-02-12"],
            "succ_ident": ["design", "review", "2027-02-15", "2027-03-01"],
        },
    ],
    "sources": {"list": "plan.xlsx"},
}
#: The Timeline deck's Title-shape description, read back out of the .pptx.
_TITLE_TIMELINE = (
    'LODESTAR slide: {"links": [{"kind": "FS", "pred": "68a285dcd41300d7", "pred_ident": '
    '["design", "draft the plan", "2027-01-04", "2027-02-12"], "pred_label": "Design \\u0'
    '0b7 Draft the plan (1/4/27 to 2/12/27)", "succ": "6ee71fb6b487e4c6", "succ_ident": ['
    '"design", "review", "2027-02-15", "2027-03-01"], "succ_label": "Design \\u00b7 Revie'
    'w (2/15/27 to 3/1/27)"}], "marking": "cui", "page": "timeline", "program": "LODESTAR'
    ' X", "sources": {"list": "plan.xlsx"}, "title": "Plan", "today": "2027-03-15", "wind'
    'ow": ["2027-01-01", "2027-12-31"]}'
)

#: The Compare record's JSON, 1,252 bytes (sha256 991ab94f35608f73...).
_JSON_COMPARE = (
    '{"lodestar":{"format":2,"links":[{"kind":"FS","pred":"68a285dcd41300d7","pred_ident"'
    ':["design","draft the plan","2027-01-04","2027-02-12"],"pred_label":"Design \xb7 Dra'
    'ft the plan (1/4/27 to 2/12/27)","succ":"6ee71fb6b487e4c6","succ_ident":["design","r'
    'eview","2027-02-15","2027-03-01"],"succ_label":"Design \xb7 Review (2/15/27 to 3/1/2'
    '7)"}],"lists":{"current":{"layout":null,"rows":[[1,["Swimlane Name","Unique ID","Tas'
    'k","Start","Finish","Complete"]],[2,["Design","101","Draft the plan","2027-01-04","2'
    '027-02-12","Complete"]],[3,["Design","102","Review","2027-02-15","2027-03-01",""]],['
    '4,["Build","103","Assemble","2027-03-02","2027-05-28",""]],[5,["Build","104","Gate",'
    '"2027-06-01","2027-06-01",""]]],"sheet":"Sheet1","source":"current.xlsx"},"prior":{"'
    'layout":null,"rows":[[1,["Swimlane Name","Unique ID","Task","Start","Finish","Comple'
    'te"]],[2,["Design","101","Draft the plan","2027-01-04","2027-02-01",""]],[3,["Design'
    '","102","Review","2027-02-15","2027-03-01",""]],[4,["Build","103","Assemble","2027-0'
    '3-02","2027-05-14",""]],[5,["Build","105","Old gate","2027-06-01","2027-06-01",""]]]'
    ',"sheet":"Sheet1","source":"prior.xlsx"}},"marking":"cui","page":"compare","program"'
    ':"LODESTAR X","risks":null,"title":"Plan, compared","today":null,"window":null}}'
)
#: The record's sheets as ``_with_record`` appends them to the Compare workbook.
_SHEETS_COMPARE = (
    (
        "LODESTAR",
        ("Setting", "Value"),
        (
            ("format", 2),
            ("program", "LODESTAR X"),
            ("page", "compare"),
            ("title", "Plan, compared"),
            ("window", ""),
            ("today", ""),
            ("marking", "cui"),
            ("prior source", "prior.xlsx"),
            ("prior sheet", "Sheet1"),
            ("prior layout", ""),
            ("current source", "current.xlsx"),
            ("current sheet", "Sheet1"),
            ("current layout", ""),
        ),
    ),
    (
        "Prior list (restore)",
        ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete"),
        (
            ("Design", "101", "Draft the plan", "2027-01-04", "2027-02-01", ""),
            ("Design", "102", "Review", "2027-02-15", "2027-03-01", ""),
            ("Build", "103", "Assemble", "2027-03-02", "2027-05-14", ""),
            ("Build", "105", "Old gate", "2027-06-01", "2027-06-01", ""),
        ),
    ),
    (
        "Current list (restore)",
        ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete"),
        (
            ("Design", "101", "Draft the plan", "2027-01-04", "2027-02-12", "Complete"),
            ("Design", "102", "Review", "2027-02-15", "2027-03-01", ""),
            ("Build", "103", "Assemble", "2027-03-02", "2027-05-28", ""),
            ("Build", "104", "Gate", "2027-06-01", "2027-06-01", ""),
        ),
    ),
    (
        "Links (restore)",
        (
            "From key",
            "From swimlane",
            "From item",
            "From start",
            "From finish",
            "To key",
            "To swimlane",
            "To item",
            "To start",
            "To finish",
            "Type",
            "From label",
            "To label",
        ),
        (
            (
                "68a285dcd41300d7",
                "design",
                "draft the plan",
                "2027-01-04",
                "2027-02-12",
                "6ee71fb6b487e4c6",
                "design",
                "review",
                "2027-02-15",
                "2027-03-01",
                "FS",
                "Design \xb7 Draft the plan (1/4/27 to 2/12/27)",
                "Design \xb7 Review (2/15/27 to 3/1/27)",
            ),
        ),
    ),
)
#: ``_record``'s settings for the Compare slide, in their key order.
_SETTINGS_COMPARE = {
    "page": "compare",
    "title": "Plan, compared",
    "window": None,
    "today": None,
    "marking": "cui",
    "program": "LODESTAR X",
    "links": [
        {
            "pred": "68a285dcd41300d7",
            "succ": "6ee71fb6b487e4c6",
            "kind": "FS",
            "pred_label": "Design \xb7 Draft the plan (1/4/27 to 2/12/27)",
            "succ_label": "Design \xb7 Review (2/15/27 to 3/1/27)",
            "pred_ident": ["design", "draft the plan", "2027-01-04", "2027-02-12"],
            "succ_ident": ["design", "review", "2027-02-15", "2027-03-01"],
        },
    ],
    "sources": {"prior": "prior.xlsx", "current": "current.xlsx"},
}
#: The Compare deck's Title-shape description, read back out of the .pptx.
_TITLE_COMPARE = (
    'LODESTAR slide: {"links": [{"kind": "FS", "pred": "68a285dcd41300d7", "pred_ident": '
    '["design", "draft the plan", "2027-01-04", "2027-02-12"], "pred_label": "Design \\u0'
    '0b7 Draft the plan (1/4/27 to 2/12/27)", "succ": "6ee71fb6b487e4c6", "succ_ident": ['
    '"design", "review", "2027-02-15", "2027-03-01"], "succ_label": "Design \\u00b7 Revie'
    'w (2/15/27 to 3/1/27)"}], "marking": "cui", "page": "compare", "program": "LODESTAR '
    'X", "sources": {"current": "current.xlsx", "prior": "prior.xlsx"}, "title": "Plan, c'
    'ompared", "today": null, "window": null}'
)

RECORD_2_2: dict[str, dict[str, Any]] = {
    "timeline": {
        "json": _JSON_TIMELINE,
        "sheets": _SHEETS_TIMELINE,
        "settings": _SETTINGS_TIMELINE,
        "title": _TITLE_TIMELINE,
    },
    "compare": {
        "json": _JSON_COMPARE,
        "sheets": _SHEETS_COMPARE,
        "settings": _SETTINGS_COMPARE,
        "title": _TITLE_COMPARE,
    },
}
#: sha256 of each slide's sheets literal's ``repr``, taken from 2.2.2's output on the day.
SHEETS_DIGEST = {
    "timeline": "be944da74b610cb4eb00b6b4964442af78c77e184ab1c68d84e384380e3a63a9",
    "compare": "921ca4a843378add87fa5f56ba5bcba83eb8f78f8c60b65b5c552db24cabfefb",
}
#: The session LODESTAR 2.2.2 restored from each record (:func:`_state_facts`'s sha256).
RESTORED_2_2 = {
    "timeline": "6ce69405f9d3202ada03e85f2e57cbfbc28a74a1b983c4b5c222f324327debeb",
    "compare": "6bd531e9da0ed5f891862bc8c77ab5be953f76c0d445b7541059beb4851e3fee",
}
#: The six exports: (sha256, length in bytes). WHAT THEY WERE: the released LODESTAR 2.4.0's
#: bytes (derived from its archive, above). WHAT THEY ARE NOW: LODESTAR 2.6 RE-PINNED all six to
#: this tree's own bytes, so NONE is 2.4.0's any more (the name ``EXPORTS_2_4_0`` is kept). What
#: moved was proven BY CLASS, not by the released program: the 2.6 build-1 integrator's class diff
#: (ADR-0577) dumped every PPTX/PDF/XLSX the pin modules write on origin/main eefc4d65 and on the
#: build-1 tree (2,695 pairs), and every changed byte is a CUI marking strip (6 -> 9 pt, the
#: bottom one 1 pt up — builder B: the four PowerPoint / PDF exports), a CHANGE SUMMARY box's text
#: (each task named once, start before finish — builder A, the operator's request of 2026-12-18:
#: the Compare slide), or an appended file column ("Schedule"; "Prior schedule" / "Current
#: schedule") / start-first Change-log cell (builder A: both workbooks).
#: The values each step replaced — 2.4.0's: timeline-pptx (55783e1b…, 11_167), timeline-pdf
#: (156bf301…, 4_343), timeline-xlsx (405c6a7d…, 6_107), compare-pptx (e5f1ee32…, 12_329),
#: compare-pdf (8597ea49…, 5_696), compare-xlsx (ab40b337…, 9_758); builder A's: compare-pptx
#: (673ad22d…, 12_297), compare-pdf (57894fd2…, 5_666). The two workbooks are builder A's values.
EXPORTS_2_4_0 = {
    ("timeline", "pptx"): (
        "2f1963a1317a2579824b7e89922de65dabbb75aca04f5c51a91f25929812d6ee",
        11_169,
    ),
    ("timeline", "pdf"): (
        "ca87c3f9e80752497c4d5099940bd08cfdbda1fd5af3eedbcc3c2deeb95017b5",
        4_349,
    ),
    ("timeline", "xlsx"): (
        "3f0ea71381039114afc0616eaf8e77086ef1db599a506028ccf681f96fe35d0c",
        6_141,
    ),
    ("compare", "pptx"): (
        "6205de6f68cfeef3a3f5558ab906806802f025cbb1313aea7438de438e92e76e",
        12_299,
    ),
    ("compare", "pdf"): (
        "9f5b7de984b78d9799d718d24ef833ce1288633940e19d8eed3c181c4ca35392",
        5_673,
    ),
    ("compare", "xlsx"): (
        "53122ddca7b0386aaa9e10436f88669cbc67fd3c1ea7178072d3b335b984d152",
        9_902,
    ),
}


# ── the eight carrier pins and the restore ──────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("slide", "carrier"),
    [(s, c) for s in SLIDES for c in CARRIERS],
    ids=[f"{s}-{c}" for s in SLIDES for c in CARRIERS],
)
def test_a_carrier_is_byte_for_byte_what_lodestar_2_2_2_wrote(slide: str, carrier: str) -> None:
    got = _carriers(slide)[carrier]
    want = RECORD_2_2[slide][carrier]
    if carrier in ("json", "title"):
        assert got == want  # the text itself, character for character
    else:
        assert repr(got) == repr(want)  # the order of keys, sheets and rows, and every type
    if carrier == "sheets":  # the longest literal also against its digest, taken on the day
        assert hashlib.sha256(repr(want).encode("utf-8")).hexdigest() == SHEETS_DIGEST[slide]


def test_the_session_2_2_2_restores_from_its_own_record_is_restored_here() -> None:
    for slide in SLIDES:
        back = server.LodestarState()
        got = sp.restore_payload(back, sp.parse_payload(RECORD_2_2[slide]["json"].encode()))
        assert _state_facts(back, got) == RESTORED_2_2[slide], slide
        live = _sessions()[slide]  # ...and the documents are the very ones the slide held
        if slide == "timeline":
            assert back.onepager == live.onepager and back.onepager_links == live.onepager_links
        else:
            assert back.onepager_prior == live.onepager_prior
            assert back.onepager_current == live.onepager_current
            assert back.onepager_compare_links == live.onepager_compare_links


# ── the six exports, 2.4.0's as LODESTAR 2.6 re-pinned them ───────────────────────────────────


@pytest.mark.usefixtures("tints_of_2_7", "as_2_8_1")
@pytest.mark.parametrize(
    ("slide", "kind"),
    [(s, k) for s in SLIDES for k in KINDS],
    ids=[f"{s}-{k}" for s in SLIDES for k in KINDS],
)
def test_an_export_of_an_excel_list_session_is_lodestar_2_4_0s_bytes(slide: str, kind: str) -> None:
    data = _exports()[(slide, kind)]
    assert (hashlib.sha256(data).hexdigest(), len(data)) == EXPORTS_2_4_0[(slide, kind)]


# ── mutation: each pin goes red BY NAME under its own one-key mutant (in memory) ────────────────


def _json_mutant(m: pytest.MonkeyPatch) -> None:
    """A: one key more in an Excel list's record (``values``, a format-4 key)."""
    real = sp._list_record
    m.setattr(sp, "_list_record", lambda doc: {**real(doc), "values": []})


def _sheets_mutant(m: pytest.MonkeyPatch) -> None:
    """B: one settings row more per list in the Excel carrier (``<slot> derived``)."""
    real = act.payload_tables

    def more(payload: Any) -> list[Table]:
        tables = real(payload)
        head = tables[0]
        rows = tuple((f"{slot} derived", "") for slot in payload[sp.ROOT]["lists"])
        return [Table(head.title, head.headers, (*head.rows, *rows)), *tables[1:]]

    m.setattr(act, "payload_tables", more)
    m.setattr(sp, "payload_tables", more)


def _settings_mutant(m: pytest.MonkeyPatch) -> None:
    """C: one key more in ``_record``'s settings (the format-4 marker's key, empty)."""
    real = act._record

    def more(st: Any, page: str, generator: str) -> tuple[bytes, dict[str, Any]]:
        raw, settings = real(st, page, generator)
        return raw, {**settings, "derived": {}}

    m.setattr(act, "_record", more)


def _title_mutant(m: pytest.MonkeyPatch) -> None:
    """D: the Title text written without ``sort_keys`` -- the same settings, another text."""
    m.setattr(pptx, "_settings_descr", lambda s: pptx.SETTINGS_DESCR + json.dumps(s))


_MUTANTS: dict[str, Callable[[pytest.MonkeyPatch], None]] = {
    "json": _json_mutant,
    "sheets": _sheets_mutant,
    "settings": _settings_mutant,
    "title": _title_mutant,
}
#: The exports each carrier lives in: its mutant moves their bytes too.
_CARRIED_BY = {
    "json": ("pptx", "pdf"),
    "sheets": ("xlsx",),
    "settings": ("pptx",),
    "title": ("pptx",),
}


# lead note (LODESTAR 2.9): both fixtures, or an export pin is red with no mutant at all and the
# ``raises`` below say nothing (``tints_of_2_7`` was owed since 2.8)
@pytest.mark.usefixtures("tints_of_2_7", "as_2_8_1")
@pytest.mark.parametrize("carrier", CARRIERS)
def test_mutation_each_carrier_goes_red_under_its_own_one_key_mutant(
    carrier: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    _MUTANTS[carrier](monkeypatch)
    for slide in SLIDES:
        with pytest.raises(AssertionError):
            test_a_carrier_is_byte_for_byte_what_lodestar_2_2_2_wrote(slide, carrier)
        for kind in _CARRIED_BY[carrier]:
            with pytest.raises(AssertionError):
                test_an_export_of_an_excel_list_session_is_lodestar_2_4_0s_bytes(slide, kind)


def test_mutation_the_one_key_the_contract_named_reddens_the_json_alone(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """G25 v2's mutant, ``"derived": ""`` written into an Excel list's record: the JSON goes red
    and the other three carriers do not see it -- why each carrier has a mutant of its own."""
    real = sp._list_record
    monkeypatch.setattr(sp, "_list_record", lambda doc: {**real(doc), "derived": ""})
    for slide in SLIDES:
        with pytest.raises(AssertionError):
            test_a_carrier_is_byte_for_byte_what_lodestar_2_2_2_wrote(slide, "json")
        for carrier in ("sheets", "settings", "title"):
            test_a_carrier_is_byte_for_byte_what_lodestar_2_2_2_wrote(slide, carrier)


def test_mutation_a_restore_that_loses_the_complete_column_moves_restored_2_2(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A format-2 record read back six cells short of a row (column F, Complete, dropped): the
    restored session is not the one 2.2.2 restored, and the restore pin is red."""
    real = sp.list_from_record

    def short(item: Any) -> Any:
        return real({**item, "rows": [[n, cells[:5]] for n, cells in item["rows"]]})

    monkeypatch.setattr(sp, "list_from_record", short)
    with pytest.raises(AssertionError):
        test_the_session_2_2_2_restores_from_its_own_record_is_restored_here()


@pytest.mark.usefixtures("tints_of_2_7", "as_2_8_1")
def test_mutation_a_changed_attachment_description_or_part_constant_moves_an_export_pin(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """G37: the PDF's attachment description and the PowerPoint custom XML part's constants are
    bytes only these pins hold. Each change below moves THAT export's pins on both slides and
    leaves the other exports' bytes as they were. The data store's item ID is baked into
    ``_CUSTOM_XML_PROPS`` when the module loads, so an edit of it is simulated there."""
    item_id = "{00000000-0000-0000-0000-000000000000}"
    real_item = pptx._custom_xml_item
    mutants: list[tuple[str, Any, str, object]] = [
        ("pdf", pdf, "ATTACHMENT_DESC", pdf.ATTACHMENT_DESC.replace("risks)", "risks, schedules)")),
        (
            "pptx",
            pptx,
            "_CUSTOM_XML_PROPS",
            pptx._CUSTOM_XML_PROPS.replace(pptx._DATASTORE_ITEM_ID, item_id),
        ),
        ("pptx", pptx, "CUSTOM_XML_NS", "urn:lodestar:session:4"),
        (
            "pptx",
            pptx,
            "_custom_xml_item",
            lambda payload: real_item(payload).replace(' format="1">', ' format="4">', 1),
        ),
    ]
    for moved, module, name, value in mutants:
        with monkeypatch.context() as m:
            m.setattr(module, name, value)
            for slide in SLIDES:
                for kind in KINDS:
                    if kind == moved:
                        with pytest.raises(AssertionError):
                            test_an_export_of_an_excel_list_session_is_lodestar_2_4_0s_bytes(
                                slide, kind
                            )
                    else:
                        test_an_export_of_an_excel_list_session_is_lodestar_2_4_0s_bytes(
                            slide, kind
                        )
