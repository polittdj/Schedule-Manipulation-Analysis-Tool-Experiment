"""ADR-0540: the installers' Desktop shortcut carries the tool's OWN icon, written from the
shipped favicon by ``schedule_forensics.desktop_icon`` in the form each desktop wants. Each
writer is checked against the format's own header rules (an independent reading, not the
writer's), and the ICO frames against the real shipped file."""

from __future__ import annotations

import math
import struct
import subprocess
import sys
import zlib
from importlib.resources import files
from pathlib import Path

import pytest

from schedule_forensics import desktop_icon as di


def _png_size(png: bytes) -> tuple[int, int]:
    assert png[:8] == b"\x89PNG\r\n\x1a\n" and png[12:16] == b"IHDR"
    w, h = struct.unpack(">II", png[16:24])
    # the IHDR chunk's CRC, as PNG defines it — a truncated or altered frame fails here
    (crc,) = struct.unpack(">I", png[29:33])
    assert crc == zlib.crc32(png[12:29]) & 0xFFFFFFFF
    return w, h


def test_the_shipped_favicon_carries_the_five_png_frames() -> None:
    frames = di.ico_frames(di.favicon_bytes())
    assert sorted(frames) == [16, 32, 64, 128, 256]
    for size, png in frames.items():
        assert _png_size(png) == (size, size)


def test_the_png_is_the_largest_frame() -> None:
    assert _png_size(di.png_bytes()) == (256, 256)


def test_the_icns_holds_the_256_and_128_frames_with_correct_lengths() -> None:
    data = di.icns_bytes()
    assert data[:4] == b"icns"
    (total,) = struct.unpack(">I", data[4:8])
    assert total == len(data)
    at, seen = 8, {}
    while at < len(data):
        kind, length = data[at : at + 4], struct.unpack(">I", data[at + 4 : at + 8])[0]
        png = data[at + 8 : at + length]
        seen[kind] = _png_size(png)
        at += length
    assert at == len(data)
    assert seen == {b"ic07": (128, 128), b"ic08": (256, 256)}


@pytest.mark.parametrize("kind", ["ico", "png", "icns"])
def test_the_command_line_writes_each_form(tmp_path: Path, kind: str) -> None:
    out = tmp_path / f"icon.{kind}"
    proc = subprocess.run(
        [sys.executable, "-m", "schedule_forensics.desktop_icon", kind, str(out)],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    data = out.read_bytes()
    assert data == {"ico": di.favicon_bytes(), "png": di.png_bytes(), "icns": di.icns_bytes()}[kind]


def test_the_command_line_refuses_an_unknown_form(tmp_path: Path) -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "schedule_forensics.desktop_icon", "bmp", str(tmp_path / "x")],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 1 and "unknown icon kind" in proc.stderr
    assert di.main(["png"]) == 2


def test_mutation_a_bmp_only_icon_and_a_truncated_one_are_refused() -> None:
    bmp = (
        b"\x00\x00\x01\x00"
        + struct.pack("<H", 1)
        + struct.pack("<BBBBHHII", 16, 16, 0, 0, 1, 32, 4, 22)
        + b"\x28\x00\x00\x00"
    )
    with pytest.raises(ValueError, match="no PNG frame"):
        di.ico_frames(bmp)
    with pytest.raises(ValueError, match="truncated"):
        di.ico_frames(di.favicon_bytes()[:-100])
    with pytest.raises(ValueError, match="not a Windows icon"):
        di.ico_frames(b"GIF89a")


def _frame_span(ico: bytes, size: int) -> tuple[int, int]:
    """``(offset, length)`` of the directory entry whose width byte says ``size`` (0 = 256)."""
    (count,) = struct.unpack("<H", ico[4:6])
    for i in range(count):
        width, _h, _c, _r, _p, _b, length, offset = struct.unpack(
            "<BBBBHHII", ico[6 + 16 * i : 22 + 16 * i]
        )
        if (width or 256) == size:
            return offset, length
    raise AssertionError(size)


def test_review_a_frame_whose_bytes_no_longer_match_their_crc_is_refused_not_copied() -> None:
    """Review of ADR-0540 (F5): the writer copied a frame whose IDAT was corrupt — its
    docstring's "an icon that no longer parses is refused" held only for the directory. Every
    chunk's CRC is now checked, so a flipped byte anywhere in a frame refuses the icon by
    name."""
    ico = bytearray(di.favicon_bytes())
    offset, length = _frame_span(ico, 64)
    frame = bytes(ico[offset : offset + length])
    at = frame.index(b"IDAT") + 20  # well inside the IDAT data
    ico[offset + at] ^= 0x5A
    with pytest.raises(ValueError, match="CRC"):
        di.ico_frames(bytes(ico))
    with pytest.raises(ValueError, match="CRC"):
        di.icns_bytes(bytes(ico))


def test_review_the_frames_are_sized_by_their_own_header_not_the_directory() -> None:
    """Review of ADR-0540 (F5): the ICO directory's width byte sized the frames, so a directory
    that mislabels a frame put a 128-pixel picture in the .icns slot that promises 256. The
    IHDR is the picture's own word; a directory that disagrees with it is refused."""
    ico = bytearray(di.favicon_bytes())
    (count,) = struct.unpack("<H", ico[4:6])
    for i in range(count):
        if ico[6 + 16 * i] == 128:
            ico[6 + 16 * i] = 64  # the directory now calls the 128-pixel frame 64
    with pytest.raises(ValueError, match="directory"):
        di.ico_frames(bytes(ico))
    with pytest.raises(ValueError, match="directory"):
        di.icns_bytes(bytes(ico))


# ── Marco's own icon: the committed file IS the render, and the render is Marco's HEAD ────────


def _committed_lodestar_ico() -> bytes:
    return files("schedule_forensics.web").joinpath("static", "lodestar.ico").read_bytes()


def test_the_committed_lodestar_icon_is_the_fresh_render() -> None:
    """The pin ADR-0541 §6 and the module's docstring promise (it was not written until the
    compass, LODESTAR 2.5): ``web/static/lodestar.ico`` — LODESTAR's favicon and the archive's
    member — holds, frame by frame, exactly the pixels :func:`lodestar_rgba` draws now. The
    deflate stream is not compared (zlib builds differ); the pixels are. A redraw that is not
    regenerated into the committed file fails here by its pixels; the message names the frame."""
    frames = di.ico_frames(_committed_lodestar_ico())
    assert sorted(frames, reverse=True) == list(di.LODESTAR_SIZES)
    for size, png in frames.items():
        w, h, pixels = di.png_pixels(png)
        assert (w, h) == (size, size)
        assert pixels == di.lodestar_rgba(size), f"the committed {size}-pixel frame is stale"


def _old_star_rgba(size: int) -> bytes:
    """LODESTAR 2.4's picture, FROZEN here (desktop_icon.py at #738 8771201d, verbatim in its
    geometry): the ✦ four-point star in gold on the dark rounded square, 4 x 4 samples a pixel.
    The witness below is run against it every time, so its checks are shown to fail on the star."""
    gold, ground, ss = (0xF0, 0xC2, 0x4B), (0x0B, 0x12, 0x20), 4
    c = size / 2
    star = [
        (
            c + (size * (0.42 if k % 2 == 0 else 0.13)) * math.cos(math.pi / 4 * k - math.pi / 2),
            c + (size * (0.42 if k % 2 == 0 else 0.13)) * math.sin(math.pi / 4 * k - math.pi / 2),
        )
        for k in range(8)
    ]

    def in_star(x: float, y: float) -> bool:
        inside = False
        for i in range(8):
            (x1, y1), (x2, y2) = star[i], star[(i + 1) % 8]
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                inside = not inside
        return inside

    out = bytearray()
    for py in range(size):
        for px in range(size):
            g = s = 0
            for sy in range(ss):
                y = py + (sy + 0.5) / ss
                for sx in range(ss):
                    x = px + (sx + 0.5) / ss
                    r = size / 5
                    cx, cy = min(max(x, r), size - r), min(max(y, r), size - r)
                    if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                        g += 1
                        s += in_star(x, y)
            if g == 0:
                out += b"\x00\x00\x00\x00"
                continue
            t = s / g
            out += bytes(round(a + (b - a) * t) for a, b in zip(ground, gold, strict=True))
            out += bytes((round(255 * g / (ss * ss)),))
    return bytes(out)


def _head_misses(rgba: bytes, size: int) -> list[str]:
    """What MARCO'S HEAD shows, read from the pixels alone (no geometry of the module's): two
    bright EYES side by side with dark GLASS between them, a tan CAP above them and the pale
    SHELL below. Colours by channel ranges, not by the module's constants."""

    def px(x: int, y: int) -> tuple[int, ...]:
        i = (y * size + x) * 4
        return tuple(rgba[i : i + 4])

    def cyan(p: tuple[int, ...]) -> bool:
        return p[3] == 255 and p[0] < 160 and p[1] > 180 and p[2] > 190

    def dark(p: tuple[int, ...]) -> bool:
        return p[3] == 255 and max(p[:3]) < 110

    def tan(p: tuple[int, ...]) -> bool:
        return p[3] == 255 and p[0] > 180 and 130 < p[1] < 190 and p[2] < 140

    def pale(p: tuple[int, ...]) -> bool:
        return p[3] == 255 and min(p[:3]) > 175

    for y in range(size):  # a row through both eyes: bright, dark, bright
        row = "".join(
            "e" if cyan(px(x, y)) else "d" if dark(px(x, y)) else "." for x in range(size)
        )
        runs = "".join(c for i, c in enumerate(row) if i == 0 or row[i - 1] != c)
        if "ede" in runs.replace(".", ""):
            break
    else:
        return ["no two eyes on dark glass"]
    misses = []
    if not any(tan(px(x, up)) for up in range(y) for x in range(size)):
        misses.append("no cap above the eyes")
    if not any(pale(px(x, low)) for low in range(y + 1, size) for x in range(size)):
        misses.append("no pale shell below the eyes")
    return misses


@pytest.mark.parametrize("size", di.LODESTAR_SIZES)
def test_the_icon_is_marcos_head_and_not_the_old_star(size: int) -> None:
    """The operator's ask (2026-12-21 and 28): the program is Marco and wears the robot. At every
    frame size, 16 pixels too, the picture shows two eyes on dark glass, a cap and a pale shell —
    and the SAME checks fail on LODESTAR 2.4's star (frozen above), so this witness is shown, every
    run, to refuse another picture. (Until ADR-0597 this test held the compass of 2026-12-17.)"""
    star = _old_star_rgba(size)
    assert _head_misses(star, size) == ["no two eyes on dark glass"]
    assert _head_misses(di.lodestar_rgba(size), size) == []


def test_the_icons_colours_are_the_pages_own() -> None:
    """One robot: each colour of the drawn icon is the ``--marco-*`` token of the same name."""
    css = (
        files("schedule_forensics.web").joinpath("static", "lodestar_tokens.css").read_text("utf-8")
    )
    pairs = {
        "cobalt": di.MARCO_GROUND,
        "ink": di.MARCO_INK,
        "shell": di.MARCO_SHELL,
        "shade": di.MARCO_SHADE,
        "visor": di.MARCO_VISOR,
        "eye": di.MARCO_EYE,
        "tan": di.MARCO_TAN,
        "blue": di.MARCO_BLUE,
        "red": di.MARCO_RED,
        "steel": di.MARCO_STEEL,
    }
    for name, rgb in pairs.items():
        assert f"--marco-{name}: #{bytes(rgb).hex().upper()};" in css, name


def test_the_shortcuts_icon_is_copied_not_drawn(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The first run writes the shortcut BEFORE it opens the browser, and drawing takes seconds:
    the three forms come from the committed file, with the drawing never called."""

    def drawn(*_a: object) -> bytes:
        raise AssertionError("the icon was drawn again")

    monkeypatch.setattr(di, "lodestar_rgba", drawn)
    for kind in ("lodestar-ico", "lodestar-png", "lodestar-icns"):
        assert di.write(kind, tmp_path / kind).stat().st_size > 0
    assert (tmp_path / "lodestar-ico").read_bytes() == _committed_lodestar_ico()
    with pytest.raises(AssertionError, match="drawn again"):  # the seam is the one that draws
        di.write("lodestar-drawn", tmp_path / "again.ico")
