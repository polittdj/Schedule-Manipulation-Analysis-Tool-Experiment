"""THE EXPORTS' PAGES (LODESTAR 2.5, stage Px — PLAN-R 1.2, LEAD-RULINGS-A177 R-21 / R-25).

No export leaves anything off for space: the six export actions (both programs' OLD names) lay
out through the deck (``onepager_deck`` / ``onepager_compare_deck``) and write K slides, K PDF
pages and one workbook. A deck that fits one slide is HEAD's export byte for byte (F3) — except
the five lists drawn at 4.6 pt before (``AT_THE_FLOOR``), now drawn at 5.0 on one page.

Every expected value here is typed or computed by hand beside its arithmetic; K is READ from the
deck seam (Pa's) and printed; the package, the PDF's page tree, the workbook and the restores
are read back by this file's own readers (zip + XML, the PDF's objects), never by the writer.
"""

from __future__ import annotations

import datetime as dt
import gzip
import hashlib
import html
import io
import json
import posixpath
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile
import zlib
from collections import Counter
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import deck_population as dp
import pytest
import test_record_2_2 as r22
from test_onepager_schedule_tables import _doc, _mspdi, _pair

import schedule_forensics
from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager as eng
from schedule_forensics.reports import onepager_compare as ceng
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports.onepager import PROGRESS_LEGEND, layout_notes, onepager_tableset
from schedule_forensics.reports.onepager_compare import compare_tableset
from schedule_forensics.reports.pdf import render_onepager_compare_pdf, render_onepager_pdf
from schedule_forensics.reports.pptx import (
    ITEM_DESCR,
    SETTINGS_DESCR,
    render_onepager_compare_pptx,
    render_onepager_pptx,
)
from schedule_forensics.reports.session_payload import SETTINGS_SHEET
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.reports.xlsx_read import read_xlsx_numbered
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.state import SessionState

CAP = 20 * 1024 * 1024
NAME = "LODESTAR X"
MARKING = "CUI"
TODAY = dt.date(2027, 5, 1)
HEAD6 = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
_P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
_REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
_R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
_SLIDE = re.compile(r"ppt/slides/slide(\d+)\.xml")
FIXTURES = Path(schedule_forensics.__file__).resolve().parents[2] / "tests" / "fixtures"


# ── the inputs ──────────────────────────────────────────────────────────────────────────────


def _rows(n: int = 130, lane: str = "Flight") -> tuple[tuple[object, ...], ...]:
    """``n`` activities in ONE swimlane that all overlap — re-typed from
    ``test_onepager_surface_uid._capacity_rows``: 130 are more rows than one slide holds."""
    start = dt.date(2027, 1, 4)
    out: list[tuple[object, ...]] = []
    for i in range(n):
        first = start + dt.timedelta(days=i % 3)
        last = first + dt.timedelta(days=60)
        out.append(
            (lane, str(1000 + i), f"Row {i:03d}", f"{first:%m/%d/%Y}", f"{last:%m/%d/%Y}", "")
        )
    return tuple(out)


def _book(rows: tuple[tuple[object, ...], ...]) -> bytes:
    return render_xlsx(TableSet("list", (Table("Sheet1", HEAD6, rows),)))


def _cap(lane: str = "Flight", links: tuple[tuple[int, int], ...] = ()) -> LodestarState:
    """The 130-row one-swimlane list as LODESTAR holds it, with FS links by list index."""
    st = LodestarState()
    act.load_list(st, "long.xlsx", _book(_rows(lane=lane)), max_bytes=CAP)
    st.onepager_title = "Long list"
    st.onepager_today = TODAY
    key_of = {row: key for key, _label, row in act.linkable_items(st)}
    for a, b in links:
        act.edit_links(st, "onepager", "add", key_of[a + 2], key_of[b + 2], "FS")
        assert not st.onepager_links_is_error, (a, b)
    return st


def _cap_pair() -> LodestarState:
    st = LodestarState()
    data = _book(_rows())
    act.load_compare(st, "prior", "prior.xlsx", data, max_bytes=CAP)
    act.load_compare(st, "current", "current.xlsx", data, max_bytes=CAP)
    st.onepager_compare_title = "Long list, compared"
    return st


def _case(ident: str) -> dp.DeckCase:
    return next(dc for dc in (*dp.schedule_family(), *dp.deck_cases()) if dc.ident == ident)


def _deck(st: Any, page: str, today: dt.date) -> eng.Deck:
    seam = page_compare.onepager_compare_deck if page == "compare" else page_timeline.onepager_deck
    deck = seam(st, today, today)
    assert deck is not None
    return deck


def _old(st: Any, page: str, today: dt.date) -> Any:
    seam = (
        page_compare.onepager_compare_layout if page == "compare" else page_timeline.onepager_layout
    )
    lay = seam(st, today, today)
    assert lay is not None
    return lay


_ACTIONS: dict[tuple[str, str], Callable[..., Any]] = {
    ("timeline", "pptx"): act.onepager_pptx,
    ("timeline", "pdf"): act.onepager_pdf,
    ("compare", "pptx"): act.compare_pptx,
    ("compare", "pdf"): act.compare_pdf,
}


def _export(st: Any, page: str, kind: str, today: dt.date = TODAY) -> bytes:
    """``page``'s export of ``kind`` — the bytes the download hands back."""
    if kind == "xlsx":
        make = act.compare_workbook if page == "compare" else act.onepager_workbook
        tables = make(st, today, today, NAME)
        assert not isinstance(tables, str), tables
        return render_xlsx(tables)
    got = _ACTIONS[(page, kind)](st, today, MARKING, NAME, today)
    assert not isinstance(got, str), got
    return bytes(got.content)


# ── this file's readers ─────────────────────────────────────────────────────────────────────


def _parts(data: bytes) -> dict[str, bytes]:
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return {n: z.read(n) for n in z.namelist()}


def _slides(data: bytes) -> list[ET.Element]:
    """The deck's slide parts in slide-NUMBER order (2 before 10)."""
    parts = _parts(data)
    named = sorted((int(m.group(1)), n) for n in parts if (m := _SLIDE.fullmatch(n)) is not None)
    return [ET.fromstring(parts[n]) for _k, n in named]


def _shapes(slide: ET.Element) -> list[tuple[str, str, str]]:
    """Every shape's ``(name, descr, text)``."""
    out = []
    for nv in slide.iter(_P + "cNvPr"):
        out.append((nv.get("name") or "", nv.get("descr") or "", ""))
    texts = {}
    for sp in slide.iter(_P + "sp"):
        nv = sp.find(f"{_P}nvSpPr/{_P}cNvPr")
        if nv is not None:
            texts[nv.get("name") or ""] = "".join(
                t.text or "" for t in sp.iter() if t.tag.endswith("}t")
            )
    return [(n, d, texts.get(n, "")) for n, d, _t in out]


def _records(slide: ET.Element, prefix: str) -> list[dict[str, Any]]:
    return [json.loads(d[len(prefix) :]) for _n, d, _t in _shapes(slide) if d.startswith(prefix)]


def _pdf_objects(data: bytes) -> dict[int, bytes]:
    return {
        int(m.group(1)): m.group(2)
        for m in re.finditer(rb"(?m)^(\d+) 0 obj\n(.*?)\nendobj\n", data, re.S)
    }


def _pdf_pages(data: bytes) -> list[list[tuple[str, str]]]:
    """Each page of the PDF's page tree, in /Kids order, as its ``(% name, text)`` blocks."""
    objs = _pdf_objects(data)
    tree = re.search(rb"/Type /Pages /Kids \[([^\]]*)\] /Count (\d+)", objs[2])
    assert tree is not None
    kids = [int(k) for k in re.findall(rb"(\d+) 0 R", tree.group(1))]
    assert len(kids) == int(tree.group(2)), "the /Count is not the number of /Kids"
    pages = []
    for kid in kids:
        content = re.search(rb"/Contents (\d+) 0 R", objs[kid])
        assert content is not None
        body = objs[int(content.group(1))]
        start = body.index(b"stream\n") + len(b"stream\n")
        length = int(re.search(rb"/Length (\d+)", body).group(1))  # type: ignore[union-attr]
        text = zlib.decompress(body[start : start + length]).decode("latin-1")
        blocks: list[tuple[str, str]] = []
        for line in text.split("\n"):
            if line.startswith("% "):
                blocks.append((line[2:].encode("latin-1").decode("utf-8"), ""))
            elif blocks:
                shown = "".join(
                    _unlit(m.group(1))
                    for m in re.finditer(r"\(((?:\\.|[^\\)])*)\) ?Tj", line)
                    if " 1 Tr " not in line
                )
                blocks[-1] = (blocks[-1][0], blocks[-1][1] + shown)
        pages.append(blocks)
    return pages


def _unlit(raw: str) -> str:
    out = bytearray()
    i = 0
    while i < len(raw):
        if raw[i] == "\\":
            if raw[i + 1].isdigit():
                out.append(int(raw[i + 1 : i + 4], 8))
                i += 4
                continue
            out.append(ord(raw[i + 1]))
            i += 2
            continue
        out.append(ord(raw[i]))
        i += 1
    return out.decode("cp1252", "replace")


def _strip_record(data: bytes) -> bytes:
    """The deck as an app that drops the custom XML part re-saves it (every shape kept)."""
    buf = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(data)) as z, zipfile.ZipFile(buf, "w") as out:
        for name in z.namelist():
            blob = z.read(name)
            if name.startswith("customXml/"):
                continue
            if name == "[Content_Types].xml":
                blob = re.sub(rb'<Override PartName="/customXml/[^>]*/>', b"", blob)
            if name.endswith(".rels"):
                blob = re.sub(rb"<Relationship [^>]*customXml[^>]*/>", b"", blob)
            out.writestr(name, blob)
    return buf.getvalue()


def _restore(data: bytes, page: str, name: str = "deck.pptx") -> tuple[LodestarState, Any]:
    back = LodestarState()
    got = act.restore_export(
        back, page, name, data, max_bytes=CAP, schedule_sentences=ls.schedule_sentences
    )
    assert not isinstance(got, str), got
    return back, got


# ── F3: a deck that fits one slide is HEAD's export, byte for byte ───────────────────────────


def _f3_sessions() -> Iterator[tuple[str, str, Any, dt.date]]:
    """``(ident, page, session, today)``: record_2_2's session (both slides); every 20th case of
    the F2 population that is ONE page (minus the five AT_THE_FLOOR lists — drawn at 4.6 pt
    before, at 5.0 now: R-25 (2)); two schedules (``…-0-extras``, ``…-6-extras`` at 5.0 pt);
    and P-PLAN F3's real-file pair on the committed Large Test File (R-25 (2))."""
    st = r22._export_session()
    yield "record_2_2-timeline", "timeline", st, r22.TODAY
    yield "record_2_2-compare", "compare", st, r22.TODAY
    population = [dc for dc in dp.deck_cases() if dc.family == "population"][::20]
    for dc in population:
        if dc.ident.startswith(dp.AT_THE_FLOOR_2_8_1):
            continue
        yield dc.ident, dc.kind, dp.session(dc), dp.today(dc)
    for ident in ("schedule-30-tasks-3-lanes-0-extras", "schedule-30-tasks-3-lanes-6-extras"):
        dc = _case(ident)
        yield ident, dc.kind, dp.session(dc), dp.today(dc)
    rel = "golden/fuse_ltf/Large_Test_File.mspdi.xml.gz"
    sched = sr.read_mspdi(gzip.decompress((FIXTURES / rel).read_bytes()), rel)
    keys: dict[str, str] = {}
    for f in sched.fields:
        keys.setdefault(f.alias or "", f.key)
    for flag in ("Plng Pkg", "Honeycutt"):
        alias = next(a for a in keys if flag in a)
        mapping = sr.FieldMapping(lane=keys["Event"], include=keys[alias], extras=())
        doc = ls.adopt(ls.document(sched, mapping, source="L1", digest="d"), None)
        real = SessionState()
        real.onepager = doc
        yield f"large-test-file-{flag}", "timeline", real, dt.date(2025, 6, 1)


def _old_export(st: Any, page: str, kind: str, today: dt.date) -> bytes:
    """HEAD's export, made by HEAD's path: the OLD one-slide layout, the OLD renderers, the
    same source line, record and facts — and for the workbook, HEAD's Notes (the layout notes;
    a slide that leaves nothing off adds no left-off sentence) and the layout's own links."""
    lay = _old(st, page, today)
    assert not lay.left_off and lay.legend_note == "", "not a slide that fits"
    compare = page == "compare"
    if kind == "xlsx":
        if compare:
            doc, omitted = page_compare.onepager_compare_view(st)
            ts = compare_tableset(
                doc, st.onepager_compare_window, omitted, full=page_compare.change_log_doc(st)
            )
            links = st.onepager_compare_links
        else:
            doc, omitted = page_timeline.onepager_view(st)
            ts = onepager_tableset(
                doc, st.onepager_window, omitted, extra_notes=tuple(layout_notes(doc))
            )
            links = st.onepager_links
        ts = act._with_links(ts, links, lay.links, lay.link_notes)
        window = st.onepager_compare_window if compare else st.onepager_window
        got = act._with_record(st, page, ts, window, NAME)
        assert not isinstance(got, str), got
        return render_xlsx(got)
    payload, settings = act._record(st, page, NAME)  # type: ignore[misc]
    if compare:
        doc, _o = page_compare.onepager_compare_view(st)
        source = (
            f"Prior: {doc.prior_source} · Current: {doc.current_source} · {len(doc.rows)} rows · "
            f"moves in calendar days · generated {today.isoformat()} by {NAME}"
        )
    else:
        doc, _o = page_timeline.onepager_view(st)
        source = (
            f"Source: {doc.source} · {len(doc.items)} items · generated {today.isoformat()} "
            f"by {NAME}"
        )
    common: dict[str, Any] = {"marking": MARKING, "source": source, "product": NAME}
    if kind == "pdf":
        paint_pdf = render_onepager_compare_pdf if compare else render_onepager_pdf
        return paint_pdf(lay, **common, payload=payload)
    if compare:
        facts = act._compare_facts(st, list(lay.items))
        return render_onepager_compare_pptx(
            lay, **common, payload=payload, settings=settings, facts=facts
        )
    facts_t = act._facts(st.onepager) or None
    return render_onepager_pptx(lay, **common, payload=payload, settings=settings, facts=facts_t)


#: sha256 over ``ident NUL sha256(export)`` of every K = 1 case of :func:`_f3_sessions`, in order,
#: as the program at 52435142 wrote them (its ``onepager_pptx`` … ``compare_workbook``: the
#: one-slide export path) — printed by ``scratch/Px-builder/probes/q6_head_f3.py`` on a
#: ``git archive 52435142`` copy. NUMBERS.
#: RE-PINNED for LODESTAR 2.6 (the operator's request of 2026-12-18), all three. Were: pptx
#: ``d703f5a0…f83e9``, pdf ``a529da54…a825f``, xlsx ``95d4c459…72f7``. Measured 2026-12-19 case
#: by case against origin/main 4dc85376 on these 35 K = 1 sessions: every Compare page's layout
#: differs from main's in its CHANGE SUMMARY boxes ALONE (each task named once, start before
#: finish; 0 differ with ``summaries`` taken off; every Timeline page is main's) — the pptx and
#: the pdf; and every workbook differs only by its APPENDED columns ("Schedule" on the One-Pager
#: items; "Prior schedule" / "Current schedule" on the Compared items and the Change log — every
#: older column's cells equal) and 19 Change-log cells whose sentences now read start first.
#: RE-PINNED AGAIN on the merged build-1 tree (integrator, 2026-12-19): the CUI marking strips at 9
#: pt (builder B) move the pptx and pdf digests too. Proof (scratch ``diffcheck2.py``, every
#: PPTX/PDF/XLSX the pin modules write, dumped on origin/main eefc4d65 and on this tree, 2,695
#: pairs): every changed byte is a marking strip (the writer's own, 6 -> 9 pt, the bottom one 1 pt
#: up), a CHANGE SUMMARY box's words, or an appended file column / start-first Change-log cell.
#: Were (builder A's): pptx ``5fbf2e21…8b42b``, pdf ``0d16ba76…70463``; xlsx unmoved.
#: RE-PINNED for LODESTAR 2.7 (build 2, item 10; :data:`F3_ITEM10`): the pptx and pdf digests are
#: now over every K = 1 case BUT the one whose slide carried extras — and are the same digests on
#: the 2.6 tree ``abc21c37`` with that case left out (measured: pptx ``4896536f…3da4``, pdf
#: ``c043de25…5d0d`` on both trees — no other case moved); the xlsx digest is unmoved. Were (2.6):
#: pptx ``1fac67a5…a41b``, pdf ``d76e98cc…1486``.
F3_DIGESTS = {
    "pptx": "4896536feb29798c3ae5c549a806774639aa638e4ad6eb16f5181b2b996f3da4",
    "pdf": "c043de2584f2f8a2e44a54dfadf4b6d44876e880990a66a6668437c1d69a5d0d",
    "xlsx": "786b7c4ff5e345a0af89b45ca9b9986b5846fae4db997b1bb46644c4469c5358",
}
#: LODESTAR 2.5.0, C' (lead rulings R-86, R-90 item 5: the F3 pin SPLIT, as R-88 L9 splits it) —
#: the ONE F3 case that moves, and the one task in it that moves: the Honeycutt flag of the
#: committed Large Test File draws task 3948, whose recorded work stops after 2024-11-01 (MPXJ_W:
#: segments 2024-02-19 .. 11-01, 11-27, 12-31 .. 2025-01-03, 02-11 .. 02-25) before its drawn
#: done point 2025-01-03 — by hand: Start 2024-02-19 08:00, Finish 2025-02-25 17:00 (372 days),
#: Stop 2025-01-03 17:00, 7,665 of 8,937 hours: k = floor(372 * 7665 / 8937 + 1/2) = 319, so it
#: WAS shaded 319/372 = 0.857527 and is not now. The case still enters the OLD digest, as the
#: export of the same session with that one done part put back — which must be the old bytes —
#: and its new bytes are pinned below (printed by C2A's probe ``f3_cases.py`` on the tree).
F3_MOVED = {"large-test-file-Honeycutt": ("3948", 0.857527)}
#: RE-PINNED for LODESTAR 2.6 (the 9-pt marking strips, builder B; checked as above): pptx was
#: ``d47557e9…0b1``, pdf ``e6efe57d…385c`` — a Timeline page: the strips alone moved.
F3_MOVED_NOW = {
    "pptx": "550b25eb38adaed48a8427c258d7960b1c018752809ebf876a0416ec7bc725da",
    "pdf": "758c39218bc6506003e561874d819d0ff5e762df8b113ad2e11729f209aa5490",
    # RE-PINNED for LODESTAR 2.6: was ``3eb3629c…ccb77`` — the same workbook with the appended
    # "Schedule" column (measured: no older cell moved)
    "xlsx": "925c9e4efeaf131c9952457653694f15739f4d6fc077665df481b99b43ccfad3",
}


#: LODESTAR 2.7, build 2, item 10 (the operator: added fields go to the Excel export only) — the
#: ONE F3 case whose slide carried extras: its labels lose their selected fields' runs, so its
#: PowerPoint and PDF move and its workbook does not. The pin is SPLIT as C' split it: the case
#: leaves the old digest for those two kinds (every OTHER case still enters it — the digest below
#: re-recorded without this case, and the same on ``abc21c37``, the 2.6 tree: only this case
#: moved) and its new bytes are pinned apart; its workbook stays in the old digest, unmoved.
F3_ITEM10 = "schedule-30-tasks-3-lanes-6-extras"
F3_ITEM10_NOW = {
    "pptx": "46c21273e91b1d2d6d0911fd60983c373e14bb7d3d46b3f836e56798319f6233",
    "pdf": "d2ba851a96d6327c702b6b8f2bed462ff2c6ec1d0193d86aa899d7af2ca789c3",
}


def _part_put_back(st: Any, uid: str, part: float) -> Any:
    """``st``'s Timeline session with item ``uid``'s done part set to ``part``: nothing else."""
    from dataclasses import replace

    doc = st.onepager
    items = tuple(replace(it, done_part=part) if it.uid == uid else it for it in doc.items)
    back = SessionState()
    back.onepager = replace(doc, items=items)
    return back


#: DD (lead rulings R-84 (3), R-88 L1 / L2 / L9; DESIGN-DD-v3 §6): the F3 cases whose schedule
#: carries a status date — both flags of the committed Large Test File (``<StatusDate>2025-02-07``).
#: Nothing is typed in them, so their export gains EXACTLY the record's ``status_date`` of the drawn
#: slot and the Title's ``status`` (pptx), the record's key (pdf), the settings row (xlsx) — and is
#: otherwise the old bytes: the case enters the old digest as the export of the same session with
#: the status date taken away, which must be the old bytes (as C' puts a done part back).
#: RE-PINNED BY NAME (DD-v3 §8 P1, ruled R-180 Q4): NO constant changed — F3_DIGESTS and
#: F3_MOVED_NOW stand byte for byte; the old loop ran ``assert data == _old_export(...)`` and went
#: on to the C' put-back with ``data`` as exported (it still does, on the status-free session).
F3_STATUS = {"large-test-file-Plng Pkg": "2025-02-07", "large-test-file-Honeycutt": "2025-02-07"}


def _status_taken_away(st: Any) -> Any:
    """``st``'s Timeline session with its document's status date set to None: nothing else."""
    from dataclasses import replace

    back = SessionState()
    back.onepager = replace(st.onepager, status_date=None)
    return back


def _streams(pdf: bytes) -> list[bytes]:
    out = []
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", pdf, re.S):
        try:
            out.append(zlib.decompress(m.group(1)))
        except zlib.error:
            out.append(m.group(1))
    return out


def _dd_delta(new: bytes, old: bytes, kind: str) -> dict[str, Any]:
    """What ``new`` adds to ``old``, decoded — every other byte equal (else the assert names it)."""
    if kind == "xlsx":
        a = read_xlsx_numbered(new, max_columns=act.RESTORE_COLUMNS)
        b = read_xlsx_numbered(old, max_columns=act.RESTORE_COLUMNS)
        assert list(a) == list(b)
        diff = [n for n in a if a[n] != b[n]]
        assert diff == [SETTINGS_SHEET], diff
        ca = [cells for _n, cells in a[SETTINGS_SHEET]]
        cb = [cells for _n, cells in b[SETTINGS_SHEET]]
        extra = [c for c in ca if c not in cb]
        assert [c for c in ca if c not in extra] == cb  # the rest in order, cell for cell
        return {"settings rows": [list(c) for c in extra]}
    if kind == "pdf":
        sa, sb = _streams(new), _streams(old)
        only_a = [x for x in sa if x not in sb]
        only_b = [x for x in sb if x not in sa]
        assert len(only_a) == len(only_b) == 1 and len(sa) == len(sb), (len(only_a), len(only_b))
        ra, rb = json.loads(only_a[0])["lodestar"], json.loads(only_b[0])["lodestar"]
        added = {k: v.pop("status_date") for k, v in ra["lists"].items() if "status_date" in v}
        assert ra == rb
        return {"record": added}
    za, zb = zipfile.ZipFile(io.BytesIO(new)), zipfile.ZipFile(io.BytesIO(old))
    assert za.namelist() == zb.namelist()
    diff = [n for n in za.namelist() if za.read(n) != zb.read(n)]
    out: dict[str, Any] = {}
    for n in diff:
        ta, tb = za.read(n).decode(), zb.read(n).decode()
        if n.startswith("customXml/item"):
            ja = json.loads(re.search(r"\{.*\}", html.unescape(ta), re.S).group(0))["lodestar"]
            jb = json.loads(re.search(r"\{.*\}", html.unescape(tb), re.S).group(0))["lodestar"]
            out["record"] = {
                k: v.pop("status_date") for k, v in ja["lists"].items() if "status_date" in v
            }
            assert ja == jb, n
        else:
            assert n == "ppt/slides/slide1.xml", n
            pat = r'descr="LODESTAR slide: ([^"]*)"'
            da = json.loads(html.unescape(re.findall(pat, ta)[0]))
            db = json.loads(html.unescape(re.findall(pat, tb)[0]))
            out["title"] = da.pop("status")
            assert da == db and re.sub(pat, "", ta) == re.sub(pat, "", tb), n
    return out


@pytest.mark.usefixtures("tints_of_2_7", "as_2_8_1")
@pytest.mark.parametrize("kind", ["pptx", "pdf", "xlsx"])
def test_a_fitting_deck_exports_the_old_bytes(kind: str) -> None:
    """F3 (the 2.4 compatibility promise): wherever the deck is ONE page, every export is the
    bytes HEAD wrote — the deck path changes nothing a fitting list exports. Every K printed.
    The one case C' moves (:data:`F3_MOVED`) is the old bytes but for its one unshaded task;
    the one case item 10 moves (:data:`F3_ITEM10`, LODESTAR 2.7: its labels lose their extras)
    is pinned apart for the PowerPoint and the PDF, and its workbook is the old bytes."""
    seen = []
    moved: dict[str, str] = {}
    digest = hashlib.sha256()
    for ident, page, st, today in _f3_sessions():
        k = len(_deck(st, page, today).pages)
        seen.append((ident, k))
        if k != 1:
            continue
        data = _export(st, page, kind, today)
        assert data == _old_export(st, page, kind, today), ident
        if ident in F3_STATUS:  # DD: exactly the drawn status date added, else the old bytes
            plain = _status_taken_away(st)
            old_bytes = _export(plain, page, kind, today)
            sd = F3_STATUS[ident]
            want = {
                "pptx": {"record": {"list": sd}, "title": {"list": sd}},
                "pdf": {"record": {"list": sd}},
                "xlsx": {"settings rows": [["list status date", sd]]},
            }[kind]
            assert _dd_delta(data, old_bytes, kind) == want, ident
            st, data = plain, old_bytes
        if st.onepager is not None and st.onepager.schedule is not None:
            tasks = {str(t.uid): t for t in st.onepager.schedule.tasks}
            # lead note: ``if ls.unshaded_why(tasks[it.uid])`` until LODESTAR 2.9, which names a
            # stopped task no more; here 2.8.1's rules are put back, and it has no done part
            unshaded = [
                it.uid
                for it in st.onepager.items
                if it.done_part is None
                and not tasks[it.uid].summary  # lead note (2026-12-28, ADR-0598): shaded now
                and ls._shading(tasks[it.uid]) is not None
            ]
            assert unshaded == ([F3_MOVED[ident][0]] if ident in F3_MOVED else []), ident
        if ident in F3_MOVED:
            moved[ident] = hashlib.sha256(data).hexdigest()
            data = _export(_part_put_back(st, *F3_MOVED[ident]), page, kind, today)
            assert hashlib.sha256(data).hexdigest() != moved[ident], ident
        if ident == F3_ITEM10 and kind != "xlsx":  # item 10: pinned apart (above)
            moved[ident] = hashlib.sha256(data).hexdigest()
            continue
        digest.update(ident.encode() + b"\0" + hashlib.sha256(data).digest())
    want_moved = {ident: F3_MOVED_NOW[kind] for ident in F3_MOVED}
    if kind != "xlsx":
        want_moved[F3_ITEM10] = F3_ITEM10_NOW[kind]
    print("F3", kind, "moved", moved)
    print("F3 K per case:", seen)
    print("F3", kind, "digest", digest.hexdigest())
    assert moved == want_moved, moved
    assert {i for i, _k in seen} >= set(F3_STATUS), seen
    # ... and the SAME bytes HEAD's own writer wrote (independent of this tree's package writer,
    # which the one-slide renderers above share): the digest over every K = 1 case's export, made
    # by the program at 52435142 (G2's head, before stage Px) on these very sessions
    assert digest.hexdigest() == F3_DIGESTS[kind], kind
    ones = [i for i, k in seen if k == 1]
    assert len(ones) >= 25 and {"record_2_2-timeline", "record_2_2-compare"} <= set(ones), seen
    assert {"large-test-file-Plng Pkg", "large-test-file-Honeycutt"} <= set(ones), seen
    assert "schedule-30-tasks-3-lanes-6-extras" in ones, seen


# ── K slides: the package ───────────────────────────────────────────────────────────────────


def _k_slide_inputs() -> Iterator[tuple[str, str, Any, dt.date]]:
    """The K >= 2 decks the package tests read: the 130-row list as a Timeline AND as a Compare
    pair of that list (every row unchanged: one current shape per row, no ghost), and a
    schedule's Timeline."""
    yield "capacity-130", "timeline", _cap(), TODAY
    yield "capacity-130-compare", "compare", _cap_pair(), TODAY
    # LEAD NOTE (anti-weakening, ADR-0564): the schedule witness was the 120-task schedule of 3
    # swimlanes and 6 fields (4 slides on 2.6), which LODESTAR 2.7's item 10 (no extras on a
    # label) draws on ONE slide; re-pointed to the 8-swimlane one, which still pages (2 slides)
    dc = _case("schedule-120-tasks-8-lanes-6-extras")
    yield dc.ident, dc.kind, dp.session(dc), dp.today(dc)


def test_a_k_slide_deck_is_k_slide_parts_in_order() -> None:
    """K = the deck's pages (Pa's seam, printed). The package holds ``slide1..K``, each with its
    Override; ``sldId`` 256 … 256 + K - 1 in order, each relationship id naming ITS slide; the
    app properties ``<Slides>K</Slides>``; no notes page without a cross-slide link."""
    for ident, page, st, today in _k_slide_inputs():
        deck = _deck(st, page, today)
        k = len(deck.pages)
        print(ident, "K", k, "items per page", [len(p.items) for p in deck.pages])
        assert k >= 2, ident
        parts = _parts(_export(st, page, "pptx", today))
        numbers = sorted(int(m.group(1)) for n in parts if (m := _SLIDE.fullmatch(n)))
        assert numbers == list(range(1, k + 1)), (ident, numbers)
        types = parts["[Content_Types].xml"].decode()
        for n in range(1, k + 1):
            assert types.count(f'PartName="/ppt/slides/slide{n}.xml"') == 1, (ident, n)
            assert f"ppt/slides/_rels/slide{n}.xml.rels" in parts, (ident, n)
        pres = ET.fromstring(parts["ppt/presentation.xml"])
        ids = [(int(s.get("id") or 0), s.get(_R + "id")) for s in pres.iter(_P + "sldId")]
        assert [i for i, _rid in ids] == list(range(256, 256 + k)), (ident, ids)
        rels = {
            rel.get("Id"): rel.get("Target")
            for rel in ET.fromstring(parts["ppt/_rels/presentation.xml.rels"])
        }
        assert [rels[rid] for _i, rid in ids] == [f"slides/slide{n}.xml" for n in range(1, k + 1)]
        assert len(set(rels)) == len(rels)
        assert f"<Slides>{k}</Slides>" in parts["docProps/app.xml"].decode(), ident
        assert not any(n.startswith("ppt/notesSlides/") for n in parts), ident  # no link: no notes


def test_every_content_type_override_names_a_part_of_the_package() -> None:
    """Every ``<Override>`` of ``[Content_Types].xml`` names a part the package holds, once — on
    the K-slide decks with no notes and on the two decks with a cross-slide link (Timeline and
    Compare: notes pages {1, 3} of K = 3, :func:`_linked_pair`), where no notes page exists for
    slide 2, so an Override for ``notesSlide2.xml`` would name a part that is not there."""
    decks = [(ident, page, st, today) for ident, page, st, today in _k_slide_inputs()]
    decks += [
        ("capacity-130-links", "timeline", _cap(links=_LINKS), TODAY),
        ("capacity-130-compare-links", "compare", _linked_pair()[0], TODAY),
    ]
    for ident, page, st, today in decks:
        parts = _parts(_export(st, page, "pptx", today))
        types = ET.fromstring(parts["[Content_Types].xml"])
        named = [o.get("PartName") or "" for o in types if o.tag.endswith("}Override")]
        print(ident, "overrides", len(named), "notes pages", [n for n in named if "notesS" in n])
        assert len(named) == len(set(named)), ident
        missing = [n for n in named if n.lstrip("/") not in parts]
        assert not missing, (ident, missing)


def _pdf_items(blocks: list[tuple[str, str]]) -> Counter[str]:
    """The item shapes a PDF page draws (``Activity: <name>`` / ``Milestone: <name>``), by name."""
    return Counter(
        n.split(": ", 1)[1] for n, _t in blocks if n.startswith(("Activity: ", "Milestone: "))
    )


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_pdf_pages_are_the_deck_s_pages_in_order(page: str) -> None:
    """PDF page n (n = 1..K) is deck page n: its subtitle ends "slide n of K" and it draws exactly
    page n's items (the 130-row list and its Compare pair, K printed). A PDF whose pages 2..K came
    in another order would show "slide 3 of 3" second."""
    st = _cap() if page == "timeline" else _cap_pair()
    deck = _deck(st, page, TODAY)
    k = len(deck.pages)
    pdf = _pdf_pages(_export(st, page, "pdf"))
    print(page, "K", k, "pdf pages", len(pdf), "items per page", [len(p.items) for p in deck.pages])
    assert k >= 2 and len(pdf) == k  # no cross-slide link: no annex
    for n, (blocks, lay) in enumerate(zip(pdf, deck.pages, strict=True), start=1):
        subtitle = dict(blocks).get("Subtitle", "")
        assert subtitle.endswith(f" · slide {n} of {k}"), (page, n, subtitle)
        assert _pdf_items(blocks) == Counter(p.name for p in lay.items), (page, n)


def test_every_item_is_described_once_over_the_deck() -> None:
    """Each item drawn on page k is described by ONE ``LODESTAR item:`` record on slide k and on
    no other; the settings record (``LODESTAR slide:``) is on slide 1 only — R-25 (3): the alt
    text of slides 2..K is written though they carry no settings. On the Compare pair (every row
    unchanged) each row is ONE current-side record with the current dates, and no prior-side
    record exists."""
    for ident, page, st, today in _k_slide_inputs():
        deck = _deck(st, page, today)
        slides = _slides(_export(st, page, "pptx", today))
        assert len(slides) == len(deck.pages) >= 2, ident
        for k, (slide, lay) in enumerate(zip(slides, deck.pages, strict=True)):
            settings = _records(slide, SETTINGS_DESCR)
            assert len(settings) == (1 if k == 0 else 0), (ident, k, len(settings))
            records = _records(slide, ITEM_DESCR)
            got = Counter((it["name"], it["start"], it["finish"]) for it in records)
            if page == "compare":
                assert {it["side"] for it in records} == {"current"}, (ident, k)
                want = Counter(
                    (p.name, str(p.current_start), str(p.current_finish)) for p in lay.items
                )
            else:
                want = Counter((p.name, p.start, p.finish) for p in lay.items)
            assert got == want, (ident, k, (got - want), (want - got))


def test_a_continued_swimlane_is_written_bare() -> None:
    """PT-02: the 130-row list's ONE swimlane is drawn "Flight" on slide 1 and "Flight
    (continued)" after; with its record gone the deck restores ONE swimlane, "Flight". Twin: a
    REAL swimlane named "Flight (continued)" keeps its name (never a strip of the suffix)."""
    for lane in ("Flight", "Flight (continued)"):
        st = _cap(lane)
        deck = _deck(st, "timeline", TODAY)
        drawn = {ln.name for p in deck.pages for ln in p.lanes}
        assert drawn == {lane, lane + eng.CONTINUED}, (lane, drawn)
        back, _got = _restore(_strip_record(_export(st, "timeline", "pptx")), "timeline")
        assert back.onepager is not None
        lanes = {it.lane for it in back.onepager.items}
        print("restored swimlanes", sorted(lanes))
        assert lanes == {lane}, (lane, lanes)
        assert len(back.onepager.items) == 130


@pytest.mark.parametrize("kind", ["pptx", "pdf"])
def test_a_k_slide_deck_restores_the_same_deck(kind: str) -> None:
    """The record travels ONCE, unchanged by pages: restored from a K-slide pptx or PDF, the
    session lays out the SAME deck (``deck_json`` equal), K included."""
    for page, st in (("timeline", _cap(links=((0, 128), (0, 1)))), ("compare", _cap_pair())):
        live = _deck(st, page, TODAY)
        back, got = _restore(_export(st, page, kind), page, f"deck.{kind}")
        assert "Rebuilt from the deck's shapes" not in got.message, got.message  # the record's
        again = _deck(back, page, TODAY)
        print(kind, page, "K live", len(live.pages), "restored", len(again.pages))
        assert len(live.pages) >= 2
        same = ceng.compare_deck_json if page == "compare" else eng.deck_json
        assert json.dumps(same(again)) == json.dumps(same(live)), (kind, page)


def test_a_k_slide_deck_restores_from_its_alt_text() -> None:
    """With its record gone, the K-slide deck's shapes rebuild every item (by Unique ID, name,
    swimlane and dates) — none twice, none "(continued)". Whether the rebuilt session lays out
    the same deck is MEASURED and printed (the alt text carries no title words: UNVERIFIED)."""
    st = _cap(links=((0, 128),))
    back, got = _restore(_strip_record(_export(st, "timeline", "pptx")), "timeline")
    assert st.onepager is not None and back.onepager is not None

    def facts(doc: Any) -> Counter[tuple[str, str, str, Any, Any]]:
        return Counter((it.uid, it.name, it.lane, it.start, it.finish) for it in doc.items)

    assert facts(back.onepager) == facts(st.onepager)
    live, again = _deck(st, "timeline", TODAY), _deck(back, "timeline", TODAY)
    print("alt-text restore: deck_json equal:", eng.deck_json(again) == eng.deck_json(live))
    print("restore said:", got.message)


def _typed_rows() -> Counter[tuple[str, str, str, dt.date, dt.date]]:
    """:func:`_rows` by hand: ``(Unique ID, name, swimlane, start, finish)`` of row ``i`` is
    ``(1000 + i, "Row iii", "Flight", 2027-01-04 + (i mod 3) days, that + 60 days)``."""
    out: Counter[tuple[str, str, str, dt.date, dt.date]] = Counter()
    for i in range(130):
        first = dt.date(2027, 1, 4) + dt.timedelta(days=i % 3)
        out[(str(1000 + i), f"Row {i:03d}", "Flight", first, first + dt.timedelta(days=60))] += 1
    return out


def test_a_k_slide_compare_deck_restores_from_its_alt_text() -> None:
    """R-25 (3) on the COMPARE deck: every slide's shapes carry their alt text though only slide 1
    carries the settings — so with its record gone the K-slide Compare deck rebuilds BOTH lists
    whole: 130 rows each, by Unique ID, name, swimlane and dates exactly as :func:`_rows` typed
    them (:func:`_typed_rows`). (A deck whose slides 2..K lost their alt text rebuilds only
    slide 1's rows.)"""
    st = _cap_pair()
    deck = _deck(st, "compare", TODAY)
    print("compare deck K", len(deck.pages), "rows per page", [len(p.items) for p in deck.pages])
    assert len(deck.pages) >= 2
    back, got = _restore(_strip_record(_export(st, "compare", "pptx")), "compare")
    assert "Rebuilt from the deck's shapes" in got.message, got.message  # not the record
    for doc in (back.onepager_prior, back.onepager_current):
        assert doc is not None
        rebuilt = Counter(
            (it.uid, it.name, it.lane, _day(it.start), _day(it.finish)) for it in doc.items
        )
        assert rebuilt == _typed_rows(), sorted((_typed_rows() - rebuilt).elements())[:3]


def _day(value: Any) -> dt.date:
    """An item's date as a ``date`` (the document may hold a ``date`` or a ``datetime``)."""
    return value.date() if isinstance(value, dt.datetime) else value


# ── LAW 1: every slide and page carries the marking and the source ──────────────────────────


def test_every_slide_and_page_carries_the_marking_and_the_source_pptx() -> None:
    st = _cap(links=((0, 128),))
    doc, _o = page_timeline.onepager_view(st)
    source = f"Source: {doc.source} · 130 items · generated {TODAY.isoformat()} by {NAME}"
    slides = _slides(_export(st, "timeline", "pptx"))
    assert len(slides) >= 2
    for k, slide in enumerate(slides):
        named = {n: t for n, _d, t in _shapes(slide)}
        for strip in ("CUI marking (top)", "CUI marking (bottom)"):
            assert named.get(strip) == MARKING, (k, strip)
        assert named.get("Source") == source, (k, named.get("Source"))


def test_every_slide_and_page_carries_the_marking_and_the_source_pdf() -> None:
    """Every PDF page — each slide's AND each page of the links annex — carries both strips
    and the source line; the annex exists here (a link from slide 1 to the last slide)."""
    st = _cap(links=((0, 128),))
    k = len(_deck(st, "timeline", TODAY).pages)
    doc, _o = page_timeline.onepager_view(st)
    source = f"Source: {doc.source} · 130 items · generated {TODAY.isoformat()} by {NAME}"
    pages = _pdf_pages(_export(st, "timeline", "pdf"))
    assert len(pages) > k >= 2, (len(pages), k)  # K slides + the links annex
    for n, blocks in enumerate(pages):
        named = dict(blocks)
        for strip in ("CUI marking (top)", "CUI marking (bottom)"):
            assert named.get(strip) == MARKING, (n, strip)
        assert named.get("Source") == source, (n, named.get("Source"))


def test_the_pdf_carries_one_record() -> None:
    """R-25 (6): the record is attached ONCE to a K-page PDF (the reader takes the first)."""
    data = _export(_cap(links=((0, 128),)), "timeline", "pdf")
    assert len(_pdf_pages(data)) >= 3
    assert data.count(b"/Type /EmbeddedFile ") == 1 and data.count(b"/Type /Filespec") == 1


# ── links across slides: the notes, the annex, the workbook ────────────────────────────────


#: Row 0 -> row 128 (on different slides: asserted), row 0 -> row 1 (slide 1) and row 125 ->
#: row 128 (the last slide): the second and third are drawn on their slides.
_LINKS = ((0, 128), (0, 1), (125, 128))


def _where(deck: eng.Deck, name: str) -> int:
    return next(k for k, p in enumerate(deck.pages) if any(i.name == name for i in p.items))


def test_only_cross_slide_links_reach_the_notes_and_the_annex() -> None:
    """A link whose ends are on two slides is drawn on neither and named on BOTH ends' slides
    ("is on slide m", R-25 (4)) — in their speaker notes and once each in the PDF's links annex;
    a link inside a slide (slide 1, and the LAST slide — R-25 (7)) is drawn there and named
    nowhere; nothing anywhere says "left off" or "fit one"."""
    st = _cap(links=_LINKS)
    deck = _deck(st, "timeline", TODAY)
    k = len(deck.pages)
    a, b = _where(deck, "Row 000"), _where(deck, "Row 128")
    assert (a, b) == (0, k - 1) and _where(deck, "Row 001") == 0 == a
    assert _where(deck, "Row 125") == b, "the last link's ends are not on one slide"
    parts = _parts(_export(st, "timeline", "pptx"))
    notes = {
        int(m.group(1)): " ".join(re.findall(r"<a:t>([^<]*)</a:t>", parts[n].decode()))
        for n in parts
        if (m := re.fullmatch(r"ppt/notesSlides/notesSlide(\d+)\.xml", n))
    }
    assert sorted(notes) == [a + 1, b + 1], sorted(notes)
    assert f"is on slide {b + 1}." in notes[a + 1] and f"is on slide {a + 1}." in notes[b + 1]
    for n in notes.values():
        assert "Row 001" not in n and "Row 125" not in n
    slides = _slides(_export(st, "timeline", "pptx"))
    drawn = [{nm for nm, _d, _t in _shapes(s) if nm.startswith("Logic link: ")} for s in slides]
    assert any("Row 001" in nm for nm in drawn[a]) and any("Row 125" in nm for nm in drawn[b])
    assert not any("Row 128" in nm and "Row 000" in nm for d in drawn for nm in d)
    pdf = _pdf_pages(_export(st, "timeline", "pdf"))
    annex = pdf[k:]
    assert len(annex) == 1, len(annex)
    rows = [t for name, t in annex[0] if name == "Link between slides"]
    said = " ".join(rows)
    assert dict(annex[0]).get("Links between slides") == "Logic links between slides"
    assert said.count(f"is on slide {b + 1}.") == 1 and said.count(f"is on slide {a + 1}.") == 1
    everything = [t for page in pdf for _n, t in page] + list(notes.values())
    for text in everything:
        assert "left off" not in text and "Rows left off the slide" not in text
        assert "fit one" not in text


def _annex_rows(pages: list[list[tuple[str, str]]]) -> list[list[str]]:
    """Each links-annex page's note lines, in order."""
    return [[t for name, t in blocks if name == "Link between slides"] for blocks in pages]


def test_a_links_annex_of_two_pages_names_every_note_once_and_marks_every_page() -> None:
    """Forty links, each from the i-th row drawn on slide 1 to the i-th row drawn on slide 3 (i =
    0..39; each pair asserted on those two slides), are drawn on no slide and named from both
    ends: 40 x 2 = 80 notes, 40 saying "is on slide 3." and 40 "is on slide 1.". One note is one
    line here (printed), and an annex page holds floor((506 - 34) / (7.0 x 1.3)) = floor(472 /
    9.1) = floor(51.87) = 51 lines, so the annex is ceil(80 / 51) = 2 pages of 51 and 80 - 51 =
    29 lines, headed "(1 of 2)" / "(2 of 2)", numbered 1..80 in order with no note repeated, and
    EACH page carries both marking strips and the source line (LAW 1)."""
    plain = _deck(_cap(), "timeline", TODAY)
    first, last = plain.pages[0].items, plain.pages[-1].items
    pairs = tuple(
        (int(a.name[4:]), int(b.name[4:])) for a, b in zip(first[:40], last[:40], strict=True)
    )
    st = _cap(links=pairs)
    deck = _deck(st, "timeline", TODAY)
    k = len(deck.pages)
    print("K", k, "link notes per page", [len(p.link_notes) for p in deck.pages])
    assert k == 3, k
    for a, b in pairs:
        assert (_where(deck, f"Row {a:03d}"), _where(deck, f"Row {b:03d}")) == (0, 2), (a, b)
    doc, _o = page_timeline.onepager_view(st)
    source = f"Source: {doc.source} · 130 items · generated {TODAY.isoformat()} by {NAME}"
    pdf = _pdf_pages(_export(st, "timeline", "pdf"))
    annex = pdf[k:]
    rows = _annex_rows(annex)
    print("annex pages", len(annex), "lines per page", [len(r) for r in rows])
    assert [len(r) for r in rows] == [51, 29], [len(r) for r in rows]
    for n, blocks in enumerate(annex, start=1):
        named = dict(blocks)
        assert named.get("Links between slides") == f"Logic links between slides ({n} of 2)", n
        for strip in ("CUI marking (top)", "CUI marking (bottom)"):
            assert named.get(strip) == MARKING, (n, strip)
        assert named.get("Source") == source, (n, named.get("Source"))
    lines = [line for page in rows for line in page]
    numbers = [int(m.group(1)) for line in lines if (m := re.match(r"(\d+)\. ", line))]
    assert numbers == list(range(1, 81)), numbers
    bodies = [line.split(". ", 1)[1] for line in lines]
    assert len(set(bodies)) == 80
    assert sum(b.endswith("is on slide 3.") for b in bodies) == 40
    assert sum(b.endswith("is on slide 1.") for b in bodies) == 40


def _linked_pair() -> tuple[LodestarState, tuple[tuple[int, int], ...]]:
    """The Compare pair of the 130-row list with three FS links by list index: row 0 -> row 11
    (slides 1 and 3 of K = 3, printed by the tests that use it), row 0 -> row 3 (slide 1) and
    row 14 -> row 17 (slide 3)."""
    pair = _cap_pair()
    links = ((0, 11), (0, 3), (14, 17))
    key_of = {row: key for key, _label, row in act.linkable_rows(pair)}
    for a, b in links:
        act.edit_links(pair, "compare", "add", key_of[a + 2], key_of[b + 2], "FS")
        assert not pair.onepager_compare_links_is_error, (a, b)
    return pair, links


def test_a_compare_deck_s_cross_slide_link_reaches_its_notes_and_its_annex() -> None:
    """The COMPARE deck's links, as the Timeline's: Row 000 -> Row 011 (slides 1 and 3) is drawn
    on neither and named from each end — notes pages {1, 3} exactly, slide 1's saying "is on
    slide 3." and slide 3's "is on slide 1." — and in ONE links-annex page after the K slides
    (K + 1 PDF pages) as notes 1 and 2, with both marking strips and the Compare source line
    (typed: prior.xlsx, current.xlsx, 130 rows). Row 000 -> Row 003 (slide 1) and Row 014 -> Row
    017 (slide 3) are drawn on their slides and named in no note."""
    pair, _links = _linked_pair()
    deck = _deck(pair, "compare", TODAY)
    k = len(deck.pages)
    where = [_where(deck, f"Row {i:03d}") for i in (0, 11, 3, 14, 17)]
    print("compare K", k, "Row 000 / 011 / 003 / 014 / 017 on pages", where)
    assert k == 3 and where == [0, 2, 0, 2, 2], (k, where)
    parts = _parts(_export(pair, "compare", "pptx"))
    notes = {
        int(m.group(1)): " ".join(re.findall(r"<a:t>([^<]*)</a:t>", parts[n].decode()))
        for n in parts
        if (m := re.fullmatch(r"ppt/notesSlides/notesSlide(\d+)\.xml", n))
    }
    assert sorted(notes) == [1, 3], sorted(notes)
    assert notes[1].endswith("is on slide 3.") and notes[3].endswith("is on slide 1."), notes
    for said in notes.values():
        assert "Row 011" in said and "Row 003" not in said and "Row 017" not in said, said
    drawn = [
        {nm for nm, _d, _t in _shapes(s) if nm.startswith("Logic link: ")}
        for s in _slides(_export(pair, "compare", "pptx"))
    ]
    assert any("Row 003" in nm for nm in drawn[0]) and any("Row 017" in nm for nm in drawn[2])
    assert not any("Row 011" in nm for d in drawn for nm in d)
    pdf = _pdf_pages(_export(pair, "compare", "pdf"))
    assert len(pdf) == k + 1, len(pdf)
    annex = dict(pdf[k])
    assert annex.get("Links between slides") == "Logic links between slides"
    for strip in ("CUI marking (top)", "CUI marking (bottom)"):
        assert annex.get(strip) == MARKING, strip
    assert annex.get("Source") == (
        "Prior: prior.xlsx · Current: current.xlsx · 130 rows · moves in calendar days · "
        f"generated {TODAY.isoformat()} by {NAME}"
    ), annex.get("Source")
    rows = _annex_rows(pdf[k:])[0]
    assert len(rows) == 2 and rows[0].startswith("1. ") and rows[1].startswith("2. "), rows
    assert rows[0].endswith("is on slide 3.") and rows[1].endswith("is on slide 1."), rows


def _targets(parts: dict[str, bytes], owner: str, kind: str) -> list[str]:
    """The package paths ``owner``'s relationships of type ``…/kind`` point at, read from its
    rels part and resolved against ``owner``'s folder (this file's own reader)."""
    folder, name = posixpath.split(owner)
    rels = ET.fromstring(parts[f"{folder}/_rels/{name}.rels"])
    return [
        posixpath.normpath(posixpath.join(folder, rel.get("Target") or ""))
        for rel in rels
        if (rel.get("Type") or "").rsplit("/", 1)[-1] == kind
    ]


def test_each_notes_page_and_its_slide_are_related_both_ways() -> None:
    """BUILD 1 — "a notes page only for a slide with notes, related both ways": the links deck is
    K = 3 (printed) with its cross-slide link from row 0 (slide 1) to row 128 (slide 3), so by hand
    notes pages {1, 3}: slide n's rels name ``notesSlide{n}`` exactly when n is 1 or 3 (slide 2's
    name none), notes page n's rels name ``slide{n}`` and the one notes master, and every target
    is a part of the package with its content-type Override once."""
    st = _cap(links=_LINKS)
    deck = _deck(st, "timeline", TODAY)
    k = len(deck.pages)
    print("K", k, "notes per page", [len(p.link_notes) for p in deck.pages])
    assert k == 3, k
    parts = _parts(_export(st, "timeline", "pptx"))
    types = parts["[Content_Types].xml"].decode()
    noted = sorted(
        int(m.group(1))
        for n in parts
        if (m := re.fullmatch(r"ppt/notesSlides/notesSlide(\d+)\.xml", n))
    )
    assert noted == [1, 3], noted
    for n in range(1, k + 1):
        slide = f"ppt/slides/slide{n}.xml"
        want = [f"ppt/notesSlides/notesSlide{n}.xml"] if n in (1, 3) else []
        got = _targets(parts, slide, "notesSlide")
        assert got == want, (slide, got)
    for n in noted:
        page = f"ppt/notesSlides/notesSlide{n}.xml"
        assert _targets(parts, page, "slide") == [f"ppt/slides/slide{n}.xml"], page
        master = _targets(parts, page, "notesMaster")
        assert master == ["ppt/notesMasters/notesMaster1.xml"], (page, master)
        assert types.count(f'PartName="/{page}"') == 1, page
    for owner in [f"ppt/slides/slide{n}.xml" for n in range(1, k + 1)] + [
        f"ppt/notesSlides/notesSlide{n}.xml" for n in noted
    ]:
        for kind in ("notesSlide", "slide", "notesMaster", "slideLayout"):
            for target in _targets(parts, owner, kind):
                assert target in parts, (owner, kind, target)


def test_a_link_to_a_row_on_no_slide_reaches_no_notes_and_no_annex() -> None:
    """LAW 1 — the notes and the annex name drawn rows only: a link from row 0 to a row dated
    6/1/28 to 6/30/28, wholly after the date window (12/1/26 to 12/31/27: drawn on NO slide). Its
    page note (which names that row: "… is outside the date window") says no "is on slide", so no
    slide gets a notes page and the PDF no links annex (K pages); no notes part, no drawn text and
    no PDF page names the row. (Its stored label stays in the settings record and the record —
    HEAD's, not this stage's.)"""
    rows = (*_rows(), ("Flight", "2999", "Late one", "06/01/2028", "06/30/2028", ""))
    st = LodestarState()
    act.load_list(st, "long.xlsx", _book(rows), max_bytes=CAP)
    st.onepager_title = "Long list"
    st.onepager_today = TODAY
    key_of = {row: key for key, _label, row in act.linkable_items(st)}
    act.edit_links(st, "onepager", "add", key_of[2], key_of[2 + 130], "FS")  # row 0 -> "Late one"
    assert not st.onepager_links_is_error
    st.onepager_window = (dt.date(2026, 12, 1), dt.date(2027, 12, 31))
    deck = _deck(st, "timeline", TODAY)
    k = len(deck.pages)
    print("K", k, "link notes", [list(p.link_notes) for p in deck.pages])
    assert k >= 2 and not any(i.name == "Late one" for p in deck.pages for i in p.items)
    said = [n for p in deck.pages for n in p.link_notes]
    assert len(said) == 1 and "Late one" in said[0] and "outside the date window" in said[0]
    parts = _parts(_export(st, "timeline", "pptx"))
    assert not any(n.startswith("ppt/notesSlides/") for n in parts), sorted(parts)
    for slide in _slides(_export(st, "timeline", "pptx")):
        assert not any("Late one" in n or "Late one" in t for n, _d, t in _shapes(slide))
    pdf = _pdf_pages(_export(st, "timeline", "pdf"))
    assert len(pdf) == k, (len(pdf), k)  # no links annex
    assert not any("Late one" in t for page in pdf for _n, t in page)


def test_the_workbook_of_a_k_slide_deck() -> None:
    """The workbook holds every row (130) and its Notes say once how many slides the deck takes
    (``deck_notes(deck)[0]``, R-25 (9)) and nothing of a row left off; its Logic links table says
    "yes" for a link drawn on ANY slide (slide 1's and the last slide's) and "no — see the note
    below" for the cross-slide one, whose two notes are each written once (PT-06)."""
    st = _cap(links=_LINKS)
    deck = _deck(st, "timeline", TODAY)
    k = len(deck.pages)
    tables = act.onepager_workbook(st, TODAY, TODAY, NAME)
    assert not isinstance(tables, str), tables
    by = {t.title: t for t in tables.tables}
    assert len(tables.tables[0].rows) == 130
    notes = [str(r[0]) for r in by["Notes"].rows]
    said = (
        f"This list needs {k} slides so that its labels stay readable (at least 5.0 pt): every "
        "row of the list is drawn once."
    )
    assert notes.count(said) == 1 and k >= 2, notes
    assert eng.deck_notes(deck)[0] == said
    assert not any("left off" in n for n in notes), notes
    links = by["Logic links"].rows
    on = [row[3] for row in links if row[2] != "note"]
    assert on == ["no — see the note below", "yes", "yes"], on
    cross = [row[3] for row in links if row[2] == "note"]
    assert len(cross) == 2 and len(set(cross)) == 2, cross
    assert any(f"is on slide {k}." in c for c in cross) and any(
        "is on slide 1." in c for c in cross
    )


def test_the_workbooks_notes_take_no_page_note_but_the_k_slides_sentence() -> None:
    """The workbook's Notes are HEAD's (the document's own notes and the window sentence — never a
    slide's page notes) less any left-off sentence, plus the K-slides sentence ONCE (R-25 (9):
    ``deck_notes(deck)[0]``). Here the window 1/5/27 to 12/31/27 cuts the rows that start 1/4/27 —
    row i with i mod 3 = 0, i = 0, 3, …, 129: 129 / 3 + 1 = 44 — and slide 1's notes say so; the
    workbook does not (HEAD's one-slide workbook never carried that page note either). No row
    lies wholly outside the window (the earliest finish is 1/4/27 + 60 d = 3/5/27): "0 item(s)"."""
    st = _cap()
    st.onepager_window = (dt.date(2027, 1, 5), dt.date(2027, 12, 31))
    deck = _deck(st, "timeline", TODAY)
    k = len(deck.pages)
    page_notes = eng.deck_notes(deck)
    print("K", k, "deck notes", [n[:60] for n in page_notes])
    assert k >= 2
    cut = "44 item(s) run past the date window's edge and are drawn cut at it"
    assert any(n.startswith(cut) for n in page_notes), page_notes
    tables = act.onepager_workbook(st, TODAY, TODAY, NAME)
    assert not isinstance(tables, str), tables
    notes = [str(r[0]) for t in tables.tables if t.title == "Notes" for r in t.rows]
    # RE-PINNED BY NAME (SRC-FIX, lead ruling R-195: E-12-F4 + E-13-X1 — the windowed words say
    # what the workbook holds; a LEAD NOTE). The old pin, kept:
    #   f"This list needs {k} slides so that its labels stay readable (at least 5.0 pt): every "
    #   "row of the list is drawn once.",
    #   "date window 2027-01-05 to 2027-12-31: 0 item(s) wholly outside it left off the slide "
    #   "and this workbook",
    assert notes == [
        f"This list needs {k} slides so that its labels stay readable (at least 5.0 pt): every "
        "row of the list not wholly outside the date window is drawn once.",
        "date window 2027-01-05 to 2027-12-31: 0 item(s) wholly outside it left off the slide "
        "and off this workbook's One-Pager items table — each is named below",
    ], notes


def _small(n: int) -> tuple[LodestarState, LodestarState]:
    """``n`` rows of :func:`_rows` loaded as a list and as a pair of the same list."""
    data = _book(_rows(n))
    st = LodestarState()
    act.load_list(st, "long.xlsx", data, max_bytes=CAP)
    st.onepager_today = TODAY
    pair = LodestarState()
    act.load_compare(pair, "prior", "prior.xlsx", data, max_bytes=CAP)
    act.load_compare(pair, "current", "current.xlsx", data, max_bytes=CAP)
    return st, pair


def test_a_two_slide_deck_s_workbook_says_how_many_slides() -> None:
    """The K-slides sentence is written from K = 2 on (every other K >= 2 fixture of this file is
    K = 3, so this is the boundary): 80 rows of one swimlane are K = 2 on both pages (printed:
    41 + 39 = 80 items), and each workbook's Notes hold its program's sentence ONCE, "2 slides"
    typed; 40 rows are K = 1, whose Notes hold no such sentence (HEAD's one-slide workbook)."""
    st, pair = _small(80)
    for page, who, make, state in (
        ("timeline", "This list needs", act.onepager_workbook, st),
        ("compare", "This comparison needs", act.compare_workbook, pair),
    ):
        deck = _deck(state, page, TODAY)
        sizes = [len(p.items) for p in deck.pages]
        print(page, "K", len(deck.pages), "items per page", sizes)
        assert len(deck.pages) == 2 and sum(sizes) == 80, (page, sizes)
        tables = make(state, TODAY, TODAY, NAME)
        assert not isinstance(tables, str), tables
        notes = [str(r[0]) for t in tables.tables if t.title == "Notes" for r in t.rows]
        said = [n for n in notes if n.startswith(f"{who} 2 slides so that its labels stay")]
        assert len(said) == 1, (page, notes)
    st1, pair1 = _small(40)
    for page, make, state in (
        ("timeline", act.onepager_workbook, st1),
        ("compare", act.compare_workbook, pair1),
    ):
        assert len(_deck(state, page, TODAY).pages) == 1, page
        tables = make(state, TODAY, TODAY, NAME)
        assert not isinstance(tables, str), tables
        notes = [str(r[0]) for t in tables.tables if t.title == "Notes" for r in t.rows]
        assert not any("slides so that" in n for n in notes), (page, notes)


def test_a_one_slide_deck_s_workbook_takes_no_page_note() -> None:
    """K = 1 is HEAD's workbook, byte for byte, even when its ONE page has a note: 40 rows in the
    window 1/5/27 to 12/31/27 are K = 1 (printed), and the window cuts the rows that start 1/4/27
    — row i with i mod 3 = 0, i = 0, 3, …, 39: 39 / 3 + 1 = 14 — so page 1 notes "14 item(s) run
    past the date window's edge". HEAD's one-slide workbook never carried a page note, so the
    Notes are the window sentence alone (no row ends before 1/5/27: the earliest finish is
    1/4/27 + 60 d = 3/5/27, "0 item(s)"), and the bytes are :func:`_old_export`'s."""
    window = (dt.date(2027, 1, 5), dt.date(2027, 12, 31))
    st, _pair = _small(40)
    st.onepager_window = window
    deck = _deck(st, "timeline", TODAY)
    print("K", len(deck.pages), "deck notes", [n[:60] for n in eng.deck_notes(deck)])
    assert len(deck.pages) == 1
    assert any(
        n.startswith("14 item(s) run past the date window's edge") for n in eng.deck_notes(deck)
    )
    tables = act.onepager_workbook(st, TODAY, TODAY, NAME)
    assert not isinstance(tables, str), tables
    notes = [str(r[0]) for t in tables.tables if t.title == "Notes" for r in t.rows]
    # RE-PINNED BY NAME (SRC-FIX, lead ruling R-195: E-13-X1; a LEAD NOTE). The old pin, kept:
    #   "date window 2027-01-05 to 2027-12-31: 0 item(s) wholly outside it left off the slide "
    #   "and this workbook"
    assert notes == [
        "date window 2027-01-05 to 2027-12-31: 0 item(s) wholly outside it left off the slide "
        "and off this workbook's One-Pager items table — each is named below"
    ], notes
    assert _export(st, "timeline", "xlsx") == _old_export(st, "timeline", "xlsx", TODAY)


# ── LAW 1 on a schedule's K-slide deck ──────────────────────────────────────────────────────

_ITEM_KEYS = frozenset(
    {"lane", "name", "start", "finish", "complete", "key", "kind", "prob", "impact", "uid"}
    | {"side", "status", "prior_name", "prior_lane", "shape", "percent"}
    | {"prior_shape", "prior_percent"}
)


def _sched_session(dc: dp.DeckCase, *, select_hidden: bool) -> Any:
    """``dc``'s session; ``select_hidden`` (the twin) also selects the field that holds the
    SENTINEL — so the check below is seen to find it when it is shown."""
    if not select_hidden:
        return dp.session(dc)
    s = dc.sched
    assert s is not None
    # at most six extras are shown: the hidden field takes the place of the last one selected
    keys = (*(dp.field_key(at) for at in s.selected[:5]), dp.field_key(dp.UNSELECTED_AT))
    st = SessionState()
    if dc.kind == "timeline":
        st.onepager = _doc(dp.schedule_xml(s.tasks), keys, source=f"{dc.ident}.xml")
        return st
    prior, current = dp._pair(
        dp.schedule_xml(s.prior),
        dp.schedule_xml(s.tasks),
        None,
        prior_extras=keys,
        current_extras=keys,
    )
    st.onepager_prior, st.onepager_current = prior, current
    return st


def _texts_of(kind: str, data: bytes) -> list[str]:
    if kind == "pdf":
        return (
            [t for page in _pdf_pages(data) for _n, t in page]
            + [n for page in _pdf_pages(data) for n, _t in page]
            + [data.decode("latin-1")]
        )
    return [blob.decode("utf-8") for blob in _parts(data).values()]


def _sentinel_in(texts: list[str]) -> bool:
    shown = ("S1<b>&\"'", "S1&lt;b&gt;&amp;", "S1&lt;b>&amp;")
    return any(s in t for t in texts for s in shown)


@pytest.mark.parametrize(
    # LEAD NOTE (anti-weakening, ADR-0564): the first witness was the 120-task schedule of 3
    # swimlanes (4 slides on 2.6; ONE since item 10); re-pointed to the 8-swimlane one (2 slides)
    "ident",
    ["schedule-120-tasks-8-lanes-6-extras", "schedule-compare-300-tasks"],
)
def test_law_1_on_a_k_slide_schedule_deck(ident: str) -> None:
    """Every slide parses; no ``<b>`` of the data (MARKS) is raw in any slide; the SENTINEL (an
    UNSELECTED field's value) is in no part of the pptx, the PDF or the workbook; no item record
    holds a key beyond HEAD's (no slack, no target, no extra's value). Twin: with that field
    SELECTED the same check finds the sentinel (the check can see it)."""
    dc = _case(ident)
    today = dp.today(dc)
    st = _sched_session(dc, select_hidden=False)
    k = len(_deck(st, dc.kind, today).pages)
    print(ident, "K", k)
    assert k >= 2
    pptx = _export(st, dc.kind, "pptx", today)
    for n, blob in _parts(pptx).items():
        if _SLIDE.fullmatch(n):
            ET.fromstring(blob)
            assert b"<b>" not in blob, n
    for slide in _slides(pptx):
        for rec in _records(slide, ITEM_DESCR):
            assert set(rec) <= _ITEM_KEYS, sorted(set(rec) - _ITEM_KEYS)
    for kind in ("pptx", "pdf", "xlsx"):
        assert not _sentinel_in(_texts_of(kind, _export(st, dc.kind, kind, today))), kind
    twin = _sched_session(dc, select_hidden=True)
    assert _sentinel_in(_texts_of("pptx", _export(twin, dc.kind, "pptx", today)))


def _pair_of_schedules() -> tuple[SessionState, dp.SchedTask]:
    """130 flagged tasks in ONE swimlane, each 60 days, one working day apart, the SAME dates in
    PRIOR and CURRENT (every row unchanged); the LAST task is 100 % complete in PRIOR and 0 % in
    CURRENT — it is drawn once (unchanged), on the last slide (the deck cuts in date order)."""
    tasks = []
    for i in range(130):
        start = dp._workday(i)
        finish = (start + dt.timedelta(days=60)).replace(hour=17)
        tasks.append(dp.SchedTask(10 + i, "Flight", f"Task {i:03d}", start, finish))
    last = tasks[-1]
    body = "".join(dp.task_xml(t) for t in tasks)
    mine = dp.task_xml(last)

    def done(percent: int) -> bytes:
        tag = f"</Finish><PercentComplete>{percent}</PercentComplete>"
        return _mspdi(body.replace(mine, mine.replace("</Finish>", tag, 1)), defs=dp.SCHED_DEFS)

    st = SessionState()
    st.onepager_prior, st.onepager_current = _pair(done(100), done(0), None)
    return st, last


def test_a_compare_row_on_a_later_slide_says_its_prior_sides_facts() -> None:
    """A Compare row drawn ONCE (unchanged) says its PRIOR side's percent where it differs from its
    own (``prior_percent``) — on whichever slide it is drawn. The last task (Unique ID 10 + 129 =
    139; start = working day 129 = 25 weeks + 4 days after Mon 3/2/26 = 3/2/26 + 179 d = 8/28/26,
    finish + 60 d = 10/27/26) is 100 % in PRIOR, 0 % in CURRENT, and on the LAST slide: its record
    there carries ``"percent": "0"`` and ``"prior_percent": "100"``, and with the record gone the
    deck rebuilds PRIOR's task at 100 %, CURRENT's at 0 %."""
    st, last = _pair_of_schedules()
    today = dt.date(2026, 9, 1)
    deck = _deck(st, "compare", today)
    k = len(deck.pages)
    where = _where(deck, last.name)
    print("compare schedule deck K", k, "the task on slide", where + 1)
    assert k >= 2 and where == k - 1
    data = _export(st, "compare", "pptx", today)
    mine = [r for r in _records(_slides(data)[where], ITEM_DESCR) if r.get("uid") == "139"]
    assert [(r["start"], r["finish"], r["status"]) for r in mine] == [
        ("2026-08-28", "2026-10-27", "unchanged")
    ], mine
    assert (mine[0]["percent"], mine[0].get("prior_percent")) == ("0", "100"), mine
    back, got = _restore(_strip_record(data), "compare")
    assert "Rebuilt from the deck's shapes" in got.message, got.message
    assert back.onepager_prior is not None and back.onepager_current is not None
    was = [it.percent for it in back.onepager_prior.items if it.uid == "139"]
    now = [it.percent for it in back.onepager_current.items if it.uid == "139"]
    assert (was, now) == ([100.0], [0.0]), (was, now)


# ── the key on the slides that shade ───────────────────────────────────────────────────────


def _shaded_schedule() -> tuple[SessionState, str]:
    """130 flagged tasks in ONE swimlane, each 60 days, one working day apart (they overlap: a
    row each, more than a slide holds). The LAST is 50 % complete with a Stop 30 days after its
    start — on the last slide (the deck cuts in date order)."""
    tasks = []
    for i in range(130):
        start = dp._workday(i)
        finish = (start + dt.timedelta(days=60)).replace(hour=17)
        tasks.append(dp.SchedTask(10 + i, "Flight", f"Task {i:03d}", start, finish))
    last = tasks[-1]
    xml = "".join(dp.task_xml(t) for t in tasks)
    mine = dp.task_xml(last)
    stop = (last.start + dt.timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%S")
    xml = xml.replace(
        mine,
        mine.replace(
            "</Finish>",
            f"</Finish><Stop>{stop}</Stop><PercentComplete>50</PercentComplete>",
            1,
        ),
    )
    st = SessionState()
    st.onepager = _doc(_mspdi(xml, defs=dp.SCHED_DEFS), (), source="shade.xml")
    return st, last.name


def _x_extent(slide: ET.Element, name: str) -> int:
    for sp in slide.iter():
        nv = sp.find(f".//{_P}cNvPr")
        if sp.tag in (_P + "sp",) and nv is not None and nv.get("name") == name:
            ext = next(e for e in sp.iter() if e.tag.endswith("}ext"))
            return int(ext.get("cx") or 0)
    raise AssertionError(f"no shape {name!r}")


def test_the_key_is_on_the_slides_that_shade() -> None:
    """The in-progress task's part BY HAND (L-15a): start S 08:00, finish S + 60 d 17:00, Stop
    S + 30 d 08:00 → drawn days = 60, num = 720 h, den = 1449 h, k = (2·720·60 + 1449) // (2·1449)
    = 87849 // 2898 = 30 → part 30 / 60 = 0.5. Its span is half its bar; the key
    (``PROGRESS_LEGEND``, two shapes: the box and its tone — R-25 (8)) is on THAT slide only."""
    st, name = _shaded_schedule()
    today = dt.date(2026, 9, 1)
    deck = _deck(st, "timeline", today)
    k = len(deck.pages)
    where = _where(deck, name)
    print("shaded deck K", k, "task on slide", where + 1)
    assert k >= 2 and where >= 1
    slides = _slides(_export(st, "timeline", "pptx", today))
    key = f"Legend: {PROGRESS_LEGEND}"
    counts = [sum(1 for n, _d, _t in _shapes(s) if n == key) for s in slides]
    assert counts == [2 if n == where else 0 for n in range(k)], counts
    span = _x_extent(slides[where], f"Done part: {name}")
    bar = _x_extent(slides[where], f"Activity: {name}")
    assert abs(span / bar - 0.5) < 0.01, (span, bar)


# ── the done part and its mark on EVERY page of a deck that shades ──────────────────────────

#: E-13-T1 / E-15-T1: five swimlanes, "Lane A" .. "Lane E" (document order = colour 0 .. 4, TYPED
#: here: the deck's later slides start mid-list, so a lane's PLACE on a slide is not its colour),
#: 30 tasks each, and the FIRST and the LAST task of each lane (``A-00``, ``A-29``, ...) 50 %
#: complete.
FIVE_LANES = ("A", "B", "C", "D", "E")
SHADED = tuple(f"{lane}-{i:02d}" for lane in FIVE_LANES for i in (0, 29))


def _five_lanes_xml() -> str:
    """Each task is 60 days long (start ``i`` working days after 2026-03-02 at 08:00, finish 60
    days on at 17:00 — they overlap, so a row each: more rows than one slide holds). A shaded
    task's Stop is 30 days after its start at 08:00. By hand (L-15a): the drawn bar is 60 days,
    ``num`` = 720 h, ``den`` = 1449 h, k = (2 x 720 x 60 + 1449) // (2 x 1449) = 87849 // 2898 =
    30 -> part 30 / 60 = 0.5: a span to the bar's middle AND a mark (the part stops short of the
    bar's end)."""
    out = []
    uid = 10
    for lane in FIVE_LANES:
        for i in range(30):
            start = dp._workday(i)
            finish = (start + dt.timedelta(days=60)).replace(hour=17)
            xml = dp.task_xml(dp.SchedTask(uid, f"Lane {lane}", f"{lane}-{i:02d}", start, finish))
            if i in (0, 29):
                stop = (start + dt.timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%S")
                xml = xml.replace(
                    "</Finish>",
                    f"</Finish><Stop>{stop}</Stop><PercentComplete>50</PercentComplete>",
                    1,
                )
            out.append(xml)
            uid += 1
    return "".join(out)


def _five_lanes(page: str) -> SessionState:
    """The five-swimlane schedule as a Timeline, or as a Compare of two copies of itself (every
    row unchanged: each drawn at its CURRENT dates, shaded by the CURRENT Stop)."""
    xml = _mspdi(_five_lanes_xml(), defs=dp.SCHED_DEFS)
    st = SessionState()
    if page == "timeline":
        st.onepager = _doc(xml, (), source="lanes.xml")
    else:
        st.onepager_prior, st.onepager_current = _pair(xml, xml, None)
    return st


def _names_by_page(data: bytes, kind: str) -> list[list[str]]:
    """The names of every shape / block of each slide / page, in paint order."""
    if kind == "pdf":
        return [[n for n, _t in blocks] for blocks in _pdf_pages(data)]
    return [[n for n, _d, _t in _shapes(s)] for s in _slides(data)]


@pytest.mark.parametrize("kind", ["pdf", "pptx"])
@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_done_part_and_its_mark_are_on_every_page_that_shades(page: str, kind: str) -> None:
    """E-13-T1: a deck of K >= 3 pages whose every page holds shaded tasks writes each one's
    ``Done part: <name>`` AND ``Done mark: <name>`` on ITS page — exactly once, right after the
    span — never only on page 1. Which page a task is on is the deck seam's (printed); that each
    of the ten shaded tasks (the first and the last of five lanes, each part 0.5, k 30 of 60 days
    — :func:`_five_lanes_xml`) has one span and one mark is by hand.

    Red under the mutant that paints no mark on pages 2..K of the Timeline deck's PDF (the E-13
    verifier's M9: 242 + 83 tests of the report area passed it), and on its three twins (the
    Compare deck's PDF, both decks' PowerPoint)."""
    st = _five_lanes(page)
    today = dt.date(2026, 9, 1)
    deck = _deck(st, page, today)
    k = len(deck.pages)
    where = {name: _where(deck, name) for name in SHADED}
    print(page, kind, "K", k, "tasks per page", [list(where.values()).count(n) for n in range(k)])
    assert k >= 3 and set(where.values()) == set(range(k))  # the case's teeth: every page shades
    names = _names_by_page(_export(st, page, kind, today), kind)
    assert len(names) == k, (len(names), k)
    for name in SHADED:
        for prefix in ("Done part: ", "Done mark: "):
            held = [n for n, on_page in enumerate(names) if on_page.count(f"{prefix}{name}") == 1]
            assert held == [where[name]], (page, kind, prefix, name, held)
        on_page = names[where[name]]
        assert on_page.index(f"Done mark: {name}") == on_page.index(f"Done part: {name}") + 1
    for n, on_page in enumerate(names):
        want = sum(1 for at in where.values() if at == n)
        assert sum(1 for x in on_page if x.startswith("Done mark: ")) == want, (page, kind, n)


# ── LibreOffice opens K slides ─────────────────────────────────────────────────────────────


def test_libreoffice_opens_k_slides(tmp_path: Path) -> None:
    """LibreOffice Impress (when installed) reads the K-slide deck as K pages."""
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if exe is None:
        pytest.skip("LibreOffice (soffice) is not on PATH")
    st = _cap()
    k = len(_deck(st, "timeline", TODAY).pages)
    src = tmp_path / "deck.pptx"
    src.write_bytes(_export(st, "timeline", "pptx"))
    out = tmp_path / "out"
    produced = out / "deck.fodp"
    subprocess.run(
        [
            exe,
            f"-env:UserInstallation=file://{out / '_lo_profile'}",
            "--headless",
            "--norestore",
            "--convert-to",
            "fodp",
            "--outdir",
            str(out),
            str(src),
        ],
        capture_output=True,
        timeout=300,
        check=False,
    )
    if not produced.exists():
        pytest.skip("this LibreOffice did not convert the deck (no presentation filter?)")
    root = ET.parse(produced).getroot()
    pages = [el for el in root.iter() if el.tag.endswith("}page")]
    print("LibreOffice pages", len(pages), "K", k)
    assert len(pages) == k >= 2


# ── SRC-FIX (R-195): E-12-F4 + E-13-X1 — the windowed workbook's sentences say what it holds ─────

#: a window whose first day leaves rows 0, 3, …, 129 (each finishing 3/5/27) wholly outside it
LEAVES: tuple[dt.date, dt.date] = (dt.date(2027, 3, 6), dt.date(2027, 12, 31))


def test_under_a_window_the_k_slides_sentence_says_only_the_rows_it_keeps_are_drawn() -> None:
    """E-12-F4: under a date window that leaves 44 of the 130 rows wholly outside it, the deck's
    sentence no longer says "every row of the list is drawn once" (on the tree before SRC-FIX it
    did, beside "44 item(s) wholly outside it left off"): the rows the window keeps are drawn
    once. The Timeline (a list) and the Compare page (a comparison), in the workbook's Notes and
    as page 1's first note. Default words, the operator's to change."""
    st = _cap()
    st.onepager_window = LEAVES
    deck = _deck(st, "timeline", TODAY)
    k = len(deck.pages)
    assert k >= 2
    said = (
        f"This list needs {k} slides so that its labels stay readable (at least 5.0 pt): every "
        "row of the list not wholly outside the date window is drawn once."
    )
    assert eng.deck_notes(deck)[0] == said
    tables = act.onepager_workbook(st, TODAY, TODAY, NAME)
    assert not isinstance(tables, str), tables
    notes = [str(r[0]) for t in tables.tables if t.title == "Notes" for r in t.rows]
    assert notes.count(said) == 1, notes
    pair = LodestarState()
    data = _book(_rows())
    act.load_compare(pair, "prior", "prior.xlsx", data, max_bytes=CAP)
    act.load_compare(pair, "current", "current.xlsx", data, max_bytes=CAP)
    pair.onepager_today = TODAY
    pair.onepager_compare_window = LEAVES
    cdeck = _deck(pair, "compare", TODAY)
    ck = len(cdeck.pages)
    assert ck >= 2
    assert eng.deck_notes(cdeck)[0] == (
        f"This comparison needs {ck} slides so that its labels stay readable (at least 5.0 pt): "
        "every compared row not wholly outside the date window is drawn once."
    )


def test_the_windowed_workbook_says_which_table_leaves_a_row_off_and_names_each() -> None:
    """E-13-X1: the Timeline workbook under a window that leaves 44 rows wholly outside it. The
    window's sentence said they were "left off the slide and this workbook" (2.4.0's words) while
    the same Notes name each one and the record carries it; now it says what is measured here —
    off the slide and off the One-Pager items table, each named below. The oracle counts the
    table's rows and the Notes' named rows itself."""
    st = _cap()
    st.onepager_window = LEAVES
    tables = act.onepager_workbook(st, TODAY, TODAY, NAME)
    assert not isinstance(tables, str), tables
    items = [t for t in tables.tables if t.title.startswith("One-Pager items")]
    assert len(items) == 1 and len(items[0].rows) == 130 - 44
    names = {str(r[2]) for r in items[0].rows}
    outside = {f"Row {i:03d}" for i in range(0, 130, 3)}
    assert len(outside) == 44 and not names & outside
    notes = [str(r[0]) for t in tables.tables if t.title == "Notes" for r in t.rows]
    named = [n for n in notes if n.startswith("left off (outside the window): ")]
    assert len(named) == 44 and all(any(o in n for n in named) for o in outside)
    assert (
        "date window 2027-03-06 to 2027-12-31: 44 item(s) wholly outside it left off the slide "
        "and off this workbook's One-Pager items table — each is named below"
    ) in notes, notes
