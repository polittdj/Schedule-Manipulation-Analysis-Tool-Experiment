"""The swimlane tints as the EXPORTS paint them (LODESTAR 2.8, the operator's report of 2026-12-21).

A swimlane's band keeps 16 % of its hue and its name block 28 %, in the PowerPoint and in the PDF,
on the Timeline and on Compare. The byte pins cannot hold this: a test that keeps an earlier tree's
digest renders with 2.7's two tints (``tints_of_2_7``), so a writer with 2.7's strengths typed into
it would pass every one of them. (The re-verifier's finding R2-2: five of the six call sites put
back to 0.07 / 0.16 survived 1,735 tests.) So the two strengths are TYPED here and read back out of
the files, with no fixture.
"""

from __future__ import annotations

import io
import re
import zipfile
import zlib
from typing import Any

import pytest

from reports import deck_population as pop
from schedule_forensics.reports.pptx import LANE_PALETTE
from schedule_forensics.web import onepager_actions as actions

#: The operator's approved strengths — and the band LODESTAR 2.7 painted.
BAND, NAME_BLOCK = 0.16, 0.28
OLD_BAND = 0.07
CASES = {"timeline": "schedule-30-tasks-8-lanes-0-extras", "compare": "schedule-compare-30-tasks"}


def _tint(hue: str, keep: float) -> str:
    """``hue`` mixed toward white, by hand (never the writers' own ``tint``)."""
    return "".join(f"{round(255 - (255 - int(hue[i : i + 2], 16)) * keep):02X}" for i in (0, 2, 4))


def _export(page: str, kind: str) -> tuple[Any, bytes]:
    case = next(c for c in pop.deck_cases() if c.ident == CASES[page])
    assert case.kind == page
    st, today = pop.session(case), pop.today(case)
    seam = getattr(actions, f"{'onepager' if page == 'timeline' else 'compare'}_{kind}")
    got = seam(st, today, "CUI TEST", "GEN")
    assert not isinstance(got, str), got
    return got, got.content


def _lane_count(page: str) -> int:
    return 8 if page == "timeline" else 3


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_powerpoint_paints_every_band_and_name_block_at_the_approved_strength(
    page: str,
) -> None:
    _got, data = _export(page, "pptx")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        slides = [n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
        xml = "".join(z.read(n).decode("utf-8") for n in sorted(slides))
    fills: dict[str, list[str]] = {"Lane": [], "Lane label": []}
    for shape in re.findall(r"<p:sp>.*?</p:sp>", xml, re.S):
        named = re.search(r'name="(Lane|Lane label): ', shape)
        if named:
            fill = re.search(r'<a:solidFill><a:srgbClr val="([0-9A-F]{6})"', shape)
            assert fill is not None, shape[:200]
            fills[named.group(1)].append(fill.group(1))
    hues = LANE_PALETTE[: _lane_count(page)]
    assert sorted(set(fills["Lane"])) == sorted(_tint(h, BAND) for h in hues)
    assert sorted(set(fills["Lane label"])) == sorted(_tint(h, NAME_BLOCK) for h in hues)


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_pdf_paints_every_band_and_name_block_at_the_approved_strength(page: str) -> None:
    """The fill operators of the page streams: each swimlane's two new tints are set, and neither of
    2.7's is (its name block's 16 % IS today's band, so only its 7 % is looked for)."""
    _got, data = _export(page, "pdf")
    ops = b""
    for body in re.findall(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        try:
            ops += zlib.decompress(body) + b"\n"
        except zlib.error:
            continue
    seen: dict[str, int] = {}
    for r, g, b in re.findall(rb"(?<![\d.])([\d.]+) ([\d.]+) ([\d.]+) rg\b", ops):
        colour = "".join(f"{round(float(c) * 255):02X}" for c in (r, g, b))
        seen[colour] = seen.get(colour, 0) + 1
    for hue in LANE_PALETTE[: _lane_count(page)]:
        assert _tint(hue, BAND) in seen, (hue, "band")
        assert _tint(hue, NAME_BLOCK) in seen, (hue, "name block")
        assert _tint(hue, OLD_BAND) not in seen, (hue, "2.7's band")
