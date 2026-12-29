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

from lodestar.png_pixels import Png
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


# ── Marco's own icon: the committed file is robot B's HEAD (its drawing: the browser module) ────


def _committed_lodestar_ico() -> bytes:
    return files("schedule_forensics.web").joinpath("static", "lodestar.ico").read_bytes()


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


def _png(rgba: bytes, size: int) -> bytes:
    """``rgba`` as a PNG (each row filter 0), so that the witness reads both pictures alike."""

    def chunk(kind: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
        )

    rows = b"".join(b"\x00" + rgba[y * size * 4 : (y + 1) * size * 4] for y in range(size))
    head = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", head)
        + chunk(b"IDAT", zlib.compress(rows))
        + chunk(b"IEND", b"")
    )


def _head_misses(png: bytes) -> list[str]:
    """What MARCO'S HEAD shows, read from the pixels alone (nothing of the drawing's): two bright
    EYES side by side with dark GLASS between them, a tan CAP above them, the pale SHELL beside
    them, and an ORANGE square behind him. Colours by channel ranges, not by the drawing's own."""
    img = Png(png)
    size = img.width

    def row(y: int) -> list[tuple[int, ...]]:
        return [img.getpixel((x, y)) for x in range(size)]

    def cyan(p: tuple[int, ...]) -> bool:
        return p[0] < 170 and p[1] > 180 and p[2] > 190

    def dark(p: tuple[int, ...]) -> bool:
        return max(p) < 110

    def tan(p: tuple[int, ...]) -> bool:
        return p[0] > 150 and p[0] - p[2] > 60 and 90 < p[1] < 185 and p[2] < 150

    def pale(p: tuple[int, ...]) -> bool:
        return min(p) > 175

    def orange(p: tuple[int, ...]) -> bool:
        return p[0] > 225 and 140 < p[1] < 225 and p[2] < 140

    for y in range(size):  # a row through both eyes: bright, dark, bright
        kinds = "".join("e" if cyan(p) else "d" if dark(p) else "." for p in row(y))
        runs = "".join(c for i, c in enumerate(kinds) if i == 0 or kinds[i - 1] != c)
        if "ede" in runs.replace(".", ""):
            break
    else:
        return ["no two eyes on dark glass"]
    misses = []
    if sum(tan(p) for up in range(y) for p in row(up)) < size * size / 50:
        misses.append("no cap above the eyes")
    if not any(pale(p) for near in range(y, size) for p in row(near)):
        misses.append("no pale shell round the glass")
    if sum(orange(p) for every in range(size) for p in row(every)) < size * size / 10:
        misses.append("no orange square behind him")
    return misses


@pytest.mark.parametrize("size", (256, 128, 64, 32, 16))
def test_the_icon_is_marcos_head_and_not_the_old_star(size: int) -> None:
    """The operator's asks (2026-12-21 and 28): the program is Marco and wears robot B. At every
    size of the shipped file, 16 pixels too, the picture shows two eyes on dark glass, a cap, a pale
    shell and the orange square — and the SAME checks fail on LODESTAR 2.4's star (frozen above), so
    this witness is shown, every run, to refuse another picture. (Until ADR-0597 this test held the
    compass of 2026-12-17.)"""
    assert _head_misses(_png(_old_star_rgba(size), size)) == ["no two eyes on dark glass"]
    assert _head_misses(di.ico_frames(_committed_lodestar_ico())[size]) == []


def test_the_shortcuts_icon_is_the_shipped_one_and_nothing_draws(tmp_path: Path) -> None:
    """The first run writes the shortcut BEFORE it opens the browser, and drawing takes seconds: the
    three forms are the shipped file's own bytes, and the program has no way to draw it anew."""
    frames = di.ico_frames(_committed_lodestar_ico())
    for kind in ("lodestar-ico", "lodestar-png", "lodestar-icns"):
        di.write(kind, tmp_path / kind)
    assert (tmp_path / "lodestar-ico").read_bytes() == _committed_lodestar_ico()
    assert (tmp_path / "lodestar-png").read_bytes() == frames[256]
    assert frames[128] in (tmp_path / "lodestar-icns").read_bytes()
    with pytest.raises(ValueError, match="unknown icon kind"):
        di.write("lodestar-drawn", tmp_path / "again.ico")
