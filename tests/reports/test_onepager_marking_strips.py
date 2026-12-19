"""THE CUI MARKING STRIPS AT 9 PT (LODESTAR 2.6, build 1 — LAW 1).

The operator: "at the top and the bottom of the PowerPoint export where you write Controlled
Unclassified Information CUI [set it] to be font size 9 by default" — and the PDF too (their
answer 4). Both writers set the two strips at ``pptx.MARKING_PT``; this module reads every slide
and every page they write back with its OWN readers (zip + XML; the PDF's objects inflated here)
and asserts, on each:

* PPTX — each slide has exactly one "CUI marking (top)" and one "CUI marking (bottom)" shape,
  every run of each is ``sz="900"``, bold, and the session's marking, and each box is on the slide;
* PDF — each page (the slide's, the rows-left-off annex's, every deck page's and the links annex's)
  has exactly one block of each strip, every ``Tf`` in it is 9, and each strip's WORD BOX — from
  the block's own ``Tm`` baseline and Helvetica-Bold's published AFM Ascender 718 / Descender -207
  (an oracle the writer does not use: it places by its own 0.36 em baseline rule) — lies on the
  page; and, where poppler is installed, poppler's own word boxes for the marking agree.

The bottom strip stands 10 pt above the page's bottom edge: at 9 pt from it, the 9-pt words' box
ended 0.103 pt past a 540-pt page (poppler: 540.103; the AFM sum: 535 + 0.36 x 9 + 0.207 x 9).

MUTATIONS (builder B's notes): ``pptx.MARKING_PT = 6`` turns the two size tests red by name;
``pptx.MARKING_BOTTOM_UP = 9`` turns the two on-page tests red by name.
"""

from __future__ import annotations

import html
import io
import re
import shutil
import subprocess
import zipfile
import zlib
from collections.abc import Iterator
from pathlib import Path

import pytest

import reports.test_onepager_deck_exports as de
import reports.test_onepager_painters as tp
from schedule_forensics.reports import pdf as pdf_mod
from schedule_forensics.reports import pptx as pp
from schedule_forensics.web.htmlkit import CUI_MARKING, UNCLASSIFIED_MARKING

#: The operator's size, typed here — not read from the module under test.
SIZE_PT = 9.0
#: Helvetica-Bold's AFM (Adobe Core 14): Ascender 718, Descender -207, per 1000 em.
ASCENT, DESCENT = 0.718, 0.207
STRIPS = ("CUI marking (top)", "CUI marking (bottom)")


# ── the exports under test ───────────────────────────────────────────────────────────────────


def _one_slide_cases() -> Iterator[tuple[str, object]]:
    """A Timeline and a Compare slide, and each kind's slide that leaves rows off (an annex)."""
    yield "timeline", tp._subject("timeline", "wrapped")
    yield "compare", tp._subject("compare", "dense")
    yield "timeline-left-off", tp._lay("timeline", tp.LEFT_OFF["timeline"])
    yield "compare-left-off", tp._lay("compare", tp.LEFT_OFF["compare"])


def _exports(marking: str) -> Iterator[tuple[str, str, bytes]]:
    """``(case, kind, bytes)``: every one-slide case as a deck and a PDF, then a K-slide
    Timeline deck with a cross-slide link (so the PDF carries the links annex) and a K-slide
    Compare deck — all with ``marking``."""
    src = "Source: probe.xlsx"
    for case, lay in _one_slide_cases():
        compare = "compare" in case
        deck = pp.render_onepager_compare_pptx if compare else pp.render_onepager_pptx
        page = pdf_mod.render_onepager_compare_pdf if compare else pdf_mod.render_onepager_pdf
        yield case, "pptx", deck(lay, marking=marking, source=src)  # type: ignore[arg-type]
        yield case, "pdf", page(lay, marking=marking, source=src)  # type: ignore[arg-type]
    st = de._cap(links=((0, 128),))
    tdeck = de._deck(st, "timeline", de.TODAY)
    assert len(tdeck.pages) >= 2
    yield "timeline-deck", "pptx", pp.render_onepager_deck_pptx(tdeck, marking=marking, source=src)
    yield (
        "timeline-deck",
        "pdf",
        pdf_mod.render_onepager_deck_pdf(tdeck, marking=marking, source=src),
    )
    cdeck = de._deck(de._cap_pair(), "compare", de.TODAY)
    assert len(cdeck.pages) >= 2
    yield (
        "compare-deck",
        "pptx",
        pp.render_onepager_compare_deck_pptx(cdeck, marking=marking, source=src),
    )
    yield (
        "compare-deck",
        "pdf",
        pdf_mod.render_onepager_compare_deck_pdf(cdeck, marking=marking, source=src),
    )


# ── this file's readers ─────────────────────────────────────────────────────────────────────


_SP = re.compile(r"<p:sp>.*?</p:sp>", re.S)


def _pptx_strips(data: bytes) -> tuple[tuple[int, int], list[dict[str, list[str]]]]:
    """The slide size in EMU and, per slide in part order, each marking shape's XML by name."""
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        pres = zf.read("ppt/presentation.xml").decode()
        size = re.search(r'<p:sldSz cx="(\d+)" cy="(\d+)"', pres)
        assert size is not None
        names = sorted(
            (n for n in zf.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)),
            key=lambda n: int(re.findall(r"\d+", n)[-1]),
        )
        slides = []
        for n in names:
            found: dict[str, list[str]] = {s: [] for s in STRIPS}
            for sp in _SP.findall(zf.read(n).decode()):
                got = re.search(r'<p:cNvPr id="\d+" name="([^"]*)"', sp)
                if got and got.group(1) in found:
                    found[got.group(1)].append(sp)
            slides.append(found)
    return (int(size.group(1)), int(size.group(2))), slides


def _pdf_pages(data: bytes) -> list[tuple[float, bytes]]:
    """Each page of the page tree, in /Kids order: ``(page height, inflated content)``."""
    objs = {
        int(n): body for n, body in re.findall(rb"(?m)^(\d+) 0 obj\n(.*?)\nendobj\n", data, re.S)
    }
    tree = re.search(rb"/Type /Pages /Kids \[([^\]]*)\] /Count (\d+)", objs[2])
    assert tree is not None
    kids = [int(k) for k in re.findall(rb"(\d+) 0 R", tree.group(1))]
    assert len(kids) == int(tree.group(2))
    pages = []
    for kid in kids:
        box = re.search(rb"/MediaBox \[0 0 ([\d.]+) ([\d.]+)\]", objs[kid])
        content = re.search(rb"/Contents (\d+) 0 R", objs[kid])
        assert box is not None and content is not None
        body = objs[int(content.group(1))]
        length = re.search(rb"/Length (\d+)", body)
        assert length is not None
        start = body.index(b"stream\n") + len(b"stream\n")
        pages.append(
            (float(box.group(2)), zlib.decompress(body[start : start + int(length.group(1))]))
        )
    return pages


def _pdf_block(stream: bytes, name: str) -> list[bytes]:
    """Every block of ``stream`` headed ``% name``: the lines up to the next ``% `` heading."""
    lines = stream.split(b"\n")
    head = b"% " + name.encode()
    out = []
    for i, line in enumerate(lines):
        if line == head:
            j = i + 1
            while j < len(lines) and not lines[j].startswith(b"% "):
                j += 1
            out.append(b"\n".join(lines[i + 1 : j]))
    return out


# ── the size, in both writers ───────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    "marking", [CUI_MARKING, UNCLASSIFIED_MARKING], ids=["cui", "unclassified"]
)
def test_every_slide_sets_both_marking_strips_at_9_pt(marking: str) -> None:
    decks = [(case, data) for case, kind, data in _exports(marking) if kind == "pptx"]
    seen = 0
    for case, data in decks:
        (cx, cy), slides = _pptx_strips(data)
        for k, found in enumerate(slides, start=1):
            for strip in STRIPS:
                assert len(found[strip]) == 1, (case, k, strip, len(found[strip]))
                sp = found[strip][0]
                sizes = re.findall(r'<a:rPr lang="en-US" sz="(\d+)"', sp)
                assert sizes and set(sizes) == {str(round(SIZE_PT * 100))}, (case, k, strip, sizes)
                assert sp.count(' b="1"') == len(sizes), (case, k, strip, "not bold")
                assert "".join(re.findall(r"<a:t>(.*?)</a:t>", sp)) == html.escape(
                    marking, quote=False
                ), (case, k, strip)
                off = re.search(
                    r'<a:off x="(-?\d+)" y="(-?\d+)"/><a:ext cx="(\d+)" cy="(\d+)"/>', sp
                )
                assert off is not None
                x, y, w, h = (int(v) for v in off.groups())
                assert x >= 0 and x + w <= cx and y >= 0 and y + h <= cy, (case, k, strip)
                seen += 1
    assert seen >= 2 * (4 + 2 + 2), seen  # four one-slide decks and two K >= 2 decks


@pytest.mark.parametrize(
    "marking", [CUI_MARKING, UNCLASSIFIED_MARKING], ids=["cui", "unclassified"]
)
def test_every_pdf_page_sets_both_marking_strips_at_9_pt(marking: str) -> None:
    pages_seen = 0
    for case, kind, data in _exports(marking):
        if kind != "pdf":
            continue
        pages = _pdf_pages(data)
        if "left-off" in case or case == "timeline-deck":
            assert len(pages) >= 2, (case, "no page after the slide(s): the annex is not read")
        for k, (_h, stream) in enumerate(pages, start=1):
            for strip in STRIPS:
                blocks = _pdf_block(stream, strip)
                assert len(blocks) == 1, (case, k, strip, len(blocks))
                sizes = re.findall(rb"/F\d+ ([\d.]+) Tf", blocks[0])
                assert sizes and {float(s) for s in sizes} == {SIZE_PT}, (case, k, strip, sizes)
            pages_seen += 1
    assert pages_seen >= 12, pages_seen


# ── the words on the page ───────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    "marking", [CUI_MARKING, UNCLASSIFIED_MARKING], ids=["cui", "unclassified"]
)
def test_every_marking_strips_word_box_lies_on_its_pdf_page(marking: str) -> None:
    """The strip's word box from its own ``Tm`` baseline and the AFM's ascent and descent: from
    ``baseline - 0.718 x size`` to ``baseline + 0.207 x size`` (y down), inside ``0 .. height``.
    The bottom strip at 9 pt from the edge fails it (540.103 > 540)."""
    for case, kind, data in _exports(marking):
        if kind != "pdf":
            continue
        for k, (height, stream) in enumerate(_pdf_pages(data), start=1):
            for strip in STRIPS:
                (block,) = _pdf_block(stream, strip)
                size = float(re.findall(rb"/F\d+ ([\d.]+) Tf", block)[0])
                for y_up in re.findall(rb"1 0 0 1 [-\d.]+ ([-\d.]+) Tm", block):
                    baseline = height - float(y_up)
                    top, bottom = baseline - ASCENT * size, baseline + DESCENT * size
                    assert 0 <= top < bottom <= height, (
                        case,
                        k,
                        strip,
                        round(top, 3),
                        round(bottom, 3),
                    )


def _poppler_words(exe: str, path: Path) -> list[list[tuple[float, float, float, float, str]]]:
    out = subprocess.run([exe, "-bbox", str(path), "-"], capture_output=True, text=True, check=True)
    pages = []
    for page in re.findall(r'<page width="[\d.]+" height="[\d.]+">(.*?)</page>', out.stdout, re.S):
        pages.append(
            [
                (float(a), float(b), float(c), float(d), html.unescape(t))
                for a, b, c, d, t in re.findall(
                    r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">'
                    r"(.*?)</word>",
                    page,
                )
            ]
        )
    return pages


@pytest.mark.parametrize(
    "marking", [CUI_MARKING, UNCLASSIFIED_MARKING], ids=["cui", "unclassified"]
)
def test_poppler_reads_both_marking_strips_whole_on_every_pdf_page(
    marking: str, tmp_path: Path
) -> None:
    """poppler's own word boxes: on every page, the marking's words are read TWICE — once in the
    top strip, once in the bottom — and every one of them lies on the page. (Poppler drops a word
    past the page's edge, so a strip pushed off the page reads short, too.)"""
    exe = shutil.which("pdftotext")
    if not exe:
        pytest.skip("poppler's pdftotext is not on PATH: the AFM test above stands alone")
    want = marking.split()
    for case, kind, data in _exports(marking):
        if kind != "pdf":
            continue
        path = tmp_path / f"{case}.pdf"
        path.write_bytes(data)
        heights = [h for h, _s in _pdf_pages(data)]
        for k, (words, height) in enumerate(zip(_poppler_words(exe, path), heights, strict=True)):
            top = [w for w in words if w[3] <= 12.0]
            bottom = [w for w in words if w[1] >= height - 12.0]
            for where, band in (("top", top), ("bottom", bottom)):
                said = [t for *_b, t in sorted(band)]
                assert said == want, (case, k, where, said)
                for xmin, ymin, xmax, ymax, text in band:
                    assert 0 <= xmin < xmax <= 960 and 0 <= ymin < ymax <= height, (
                        case,
                        k,
                        where,
                        text,
                        ymax,
                    )


def test_the_timeline_deck_here_carries_a_links_annex() -> None:
    """A guard on this file's inputs: the K-slide Timeline deck carries a links annex (a page
    after its K slides), so the PDF tests above read a page of that kind too."""
    deck = de._deck(de._cap(links=((0, 128),)), "timeline", de.TODAY)
    data = pdf_mod.render_onepager_deck_pdf(deck, marking=CUI_MARKING, source="Source: probe.xlsx")
    pages = _pdf_pages(data)
    assert len(pages) == len(deck.pages) + 1, (len(deck.pages), len(pages))
    assert _pdf_block(pages[-1][1], "Links between slides"), "the last page is not the links annex"


# ── the marking can be SEEN (verifier F2, LAW 1) ────────────────────────────────────────────
#
# Everything above reads the content stream and poppler's TEXT — and poppler reads text that a
# later shape paints over. The verifier's mutant M3 (an opaque white bar over the bottom strip of
# deck pages 2 .. K, painted after the page) wiped the strip's ink (1737 dark pixels -> 0) and
# every test here stayed green. So this one RENDERS every page with poppler's pdftoppm and looks
# at the pixels inside each marking word's own box (poppler's ``-bbox``):
#
# * as exported, every word box holds the marking's ink (pixels darker than INK_BELOW — the
#   marking's colour 4B2E83 renders at grey ~64 on white — over at least INK_SHARE of the box);
# * rendered again with the two strips NOT painted (``_marking_strips`` a no-op, in memory), the
#   same boxes hold NO ink — so the ink seen above is the marking's, not something else's.
#
# Only the PDF: the .pptx would need LibreOffice to paint it AND poppler to rasterise it, and the
# one CI job with LibreOffice installs no poppler (nor does any other — ADR-0555), so a PPTX twin
# could only ever skip there. A missing pdftoppm / pdftotext SKIPS by name, as every poppler test
# in this suite does — and NO CI job installs poppler today, so in CI this test SKIPS (like the
# poppler test above): until a job that a merge waits for installs poppler-utils and fails on a
# skip, it is a local witness only (UNVERIFIED in CI; the wiring is the lead's ruling). No Pillow:
# pdftoppm's PGM is read with the standard library.
#
# MUTATIONS (QC-1), run on a scratch copy of src/: M3 above turns this test red by name, page 2's
# bottom strip ("is not seen (0 px of ink)"); M1 (the strips painted white, ``_CUI`` -> FFFFFF in
# ``_marking_strips``) turns it red by name on the first page, the same words; M4 (a 1-pt black bar
# across the top strip, painted after the frame) turns it red by name ("px of other ink").

#: a rendered pixel darker than this is ink (8-bit grey; the page is white, 255)
INK_BELOW = 160
#: the render's resolution: a 9-pt bold glyph is ~18 px tall at 144 dpi
DPI = 144
#: the least share of a marking word's box its ink must cover (measured at 144 dpi on these
#: exports: 0.19 at the least — the "•" — so a strip half wiped still reads short somewhere)
INK_SHARE = 0.10


def _multi_page_exports(marking: str) -> Iterator[tuple[str, bytes]]:
    """Every PDF of :func:`_exports` that has MORE than one page: each one-slide case that leaves
    rows off (its annex), the K-slide Timeline deck (with its links annex), the K-slide Compare
    deck."""
    for case, kind, data in _exports(marking):
        if kind == "pdf" and len(_pdf_pages(data)) >= 2:
            yield case, data


def _grey_pages(exe: str, path: Path) -> list[tuple[int, int, bytes]]:
    """Every page of ``path`` as poppler RENDERS it: ``(width, height, 8-bit grey)`` at
    :data:`DPI` — binary PGMs, read with the standard library."""
    stem = path.with_suffix("")
    subprocess.run(
        [exe, "-r", str(DPI), "-gray", str(path), str(stem)],
        capture_output=True,
        timeout=300,
        check=True,
    )
    files = sorted(
        path.parent.glob(f"{stem.name}-*.pgm"), key=lambda p: int(p.stem.rsplit("-", 1)[1])
    )
    pages = []
    for f in files:
        data = f.read_bytes()
        head = re.match(rb"P5\s+(\d+)\s+(\d+)\s+255\s", data)
        assert head is not None, f"pdftoppm did not write a binary PGM: {f.name}"
        width, height = int(head.group(1)), int(head.group(2))
        body = data[head.end() :]
        assert len(body) == width * height, f.name
        pages.append((width, height, body))
    return pages


def _ink(page: tuple[int, int, bytes], box: tuple[float, float, float, float]) -> int:
    """The dark pixels inside ``box`` (points, y down) of a rendered ``page``."""
    width, height, grey = page
    s = DPI / 72.0
    x0, y0 = max(0, int(box[0] * s)), max(0, int(box[1] * s))
    x1, y1 = min(width, int(box[2] * s) + 1), min(height, int(box[3] * s) + 1)
    return sum(
        1 for y in range(y0, y1) for v in grey[y * width + x0 : y * width + x1] if v < INK_BELOW
    )


def _bare_exports(marking: str) -> dict[str, bytes]:
    """:func:`_multi_page_exports` again with the two strips NOT painted — ``_marking_strips`` a
    no-op, in memory, restored before this returns."""
    real = pdf_mod._marking_strips
    pdf_mod._marking_strips = lambda *_a, **_k: None
    try:
        return dict(_multi_page_exports(marking))
    finally:
        pdf_mod._marking_strips = real


@pytest.mark.parametrize(
    "marking", [CUI_MARKING, UNCLASSIFIED_MARKING], ids=["cui", "unclassified"]
)
def test_the_marking_is_visible_in_both_strips_of_every_page_of_a_multi_page_pdf(
    marking: str, tmp_path: Path
) -> None:
    """Every page of every multi-page PDF, rendered: each marking word's box (poppler's own, in
    the top and the bottom strip) holds the marking's ink as exported, and NO ink when the strips
    are not painted — a shape painted over a strip, or a strip painted in white, reads 0."""
    totext, toppm = shutil.which("pdftotext"), shutil.which("pdftoppm")
    if not totext or not toppm:
        pytest.skip("poppler's pdftotext / pdftoppm is not on PATH: nothing to render the PDF with")
    want = marking.split()
    cases, bares = dict(_multi_page_exports(marking)), _bare_exports(marking)
    assert set(bares) == set(cases)
    assert {"timeline-deck", "compare-deck", "timeline-left-off", "compare-left-off"} <= set(cases)
    pages_seen = 0
    for case, data in cases.items():
        shown, bare = tmp_path / f"{case}.pdf", tmp_path / f"{case}-bare.pdf"
        shown.write_bytes(data)
        bare.write_bytes(bares[case])
        heights = [h for h, _s in _pdf_pages(data)]
        words = _poppler_words(totext, shown)
        seen, unseen = _grey_pages(toppm, shown), _grey_pages(toppm, bare)
        assert len(words) == len(seen) == len(unseen) == len(heights) >= 2, case
        for k, height in enumerate(heights, start=1):
            page_words = words[k - 1]
            for where, band in (
                ("top", [w for w in page_words if w[3] <= 12.0]),
                ("bottom", [w for w in page_words if w[1] >= height - 12.0]),
            ):
                band = sorted(b for b in band if b[4] in want)
                assert [b[4] for b in band] == want, (case, k, where, "poppler did not read it")
                for xmin, ymin, xmax, ymax, text in band:
                    box = (xmin, ymin, xmax, ymax)
                    ink, area = _ink(seen[k - 1], box), (xmax - xmin) * (ymax - ymin)
                    assert ink >= INK_SHARE * area * (DPI / 72.0) ** 2, (
                        f"{case} page {k} {where} strip: “{text}” is not seen ({ink} px of ink)"
                    )
                    other = _ink(unseen[k - 1], box)
                    assert other == 0, f"{case} page {k} {where}: {other} px of other ink"
            pages_seen += 1
    assert pages_seen >= 11, pages_seen  # 2 + 2 + 4 + 3 pages, measured
