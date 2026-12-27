"""The tool's own icon for a desktop shortcut, in the form each desktop wants (ADR-0540).

The installers put ONE icon on the Desktop — "Polaris²" — and the operator asked that it carry
the tool's own picture, not the Python interpreter's. The picture already ships: the favicon the
app serves (``web/static/favicon.ico``), a Windows icon holding PNG frames at 256, 128, 64, 32
and 16 pixels. Windows takes that ``.ico`` as it is; a Linux ``.desktop`` entry wants a PNG; a
macOS application bundle wants an ``.icns`` — which may carry PNG frames directly (``ic07`` 128,
``ic08`` 256 pixels). So the installers ask the installed package for the file they need:

    python -m schedule_forensics.desktop_icon ico  <out.ico>
    python -m schedule_forensics.desktop_icon png  <out.png>
    python -m schedule_forensics.desktop_icon icns <out.icns>

LODESTAR (ADR-0541) has an icon of its OWN — since LODESTAR 2.5 a nautical compass in gold on a
dark rounded square (a bezel, tick marks, an "N", a red-and-pale needle on a pivot; the ✦ star
before it), so the two programs are told apart on a Desktop that carries both. It is not a
shipped picture but a picture this module DRAWS (:func:`lodestar_ico_bytes`: the compass
rasterised with 16x supersampling at 256 / 128 / 64 / 32 / 16 pixels, packed as a Windows icon of
PNG frames), committed as ``web/static/lodestar.ico`` so LODESTAR serves it as its favicon;
``tests/desktop/test_desktop_icon.py`` decodes the committed file and holds its pixels to a fresh
render (the PNG's deflate stream is not byte-pinned — zlib builds differ; the pixels cannot). The
same three forms, from that picture:

    python -m schedule_forensics.desktop_icon lodestar-ico  <out.ico>
    python -m schedule_forensics.desktop_icon lodestar-png  <out.png>
    python -m schedule_forensics.desktop_icon lodestar-icns <out.icns>

Standard library only, as everything the deployed tool runs (Law 1); nothing here reads a schedule.
"""

from __future__ import annotations

import math
import struct
import sys
import zlib
from importlib.resources import files
from pathlib import Path

_PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
#: icns frame types by the PNG's pixel size (Apple's PNG-bearing types).
_ICNS_TYPES = {128: b"ic07", 256: b"ic08", 512: b"ic09"}


def favicon_bytes() -> bytes:
    """The shipped ``favicon.ico``, from the installed package."""
    return files("schedule_forensics.web").joinpath("static", "favicon.ico").read_bytes()


def _png_size(png: bytes) -> tuple[int, int]:
    """``(width, height)`` from the PNG's own IHDR, after EVERY chunk's CRC has been checked —
    a frame whose bytes no longer match their CRC is refused by name, never copied."""
    if png[:8] != _PNG_MAGIC or png[12:16] != b"IHDR":
        raise ValueError("frame is not a PNG")
    at = 8
    while True:
        if at + 12 > len(png):
            raise ValueError("PNG frame has no IEND")
        (length,) = struct.unpack(">I", png[at : at + 4])
        kind, end = png[at + 4 : at + 8], at + 12 + length
        if end > len(png):
            raise ValueError(f"PNG chunk {kind!r} is truncated")
        (crc,) = struct.unpack(">I", png[end - 4 : end])
        if zlib.crc32(png[at + 4 : end - 4]) & 0xFFFFFFFF != crc:
            raise ValueError(f"PNG chunk {kind!r} fails its CRC")
        if kind == b"IEND":
            break
        at = end
    width, height = struct.unpack(">II", png[16:24])
    return int(width), int(height)


def ico_frames(ico: bytes) -> dict[int, bytes]:
    """``{pixel size: PNG bytes}`` for every PNG-compressed frame of a Windows icon (a BMP
    frame, which this favicon never carries, is left out). The size is the frame's OWN (its
    IHDR, every chunk CRC-checked); a directory entry that disagrees with it is refused."""
    if len(ico) < 6 or ico[:4] != b"\x00\x00\x01\x00":
        raise ValueError("not a Windows icon")
    (count,) = struct.unpack("<H", ico[4:6])
    out: dict[int, bytes] = {}
    for i in range(count):
        entry = ico[6 + 16 * i : 22 + 16 * i]
        if len(entry) < 16:
            raise ValueError("truncated icon directory")
        width, _h, _c, _r, _planes, _bpp, size, offset = struct.unpack("<BBBBHHII", entry)
        frame = ico[offset : offset + size]
        if len(frame) != size:
            raise ValueError("truncated icon frame")
        if frame[:8] == _PNG_MAGIC:
            w, h = _png_size(frame)
            if (width or 256) != w or w != h:
                raise ValueError(f"icon directory says {width or 256} pixels, the frame is {w}x{h}")
            out[w] = frame
    if not out:
        raise ValueError("the icon carries no PNG frame")
    return out


def png_bytes(ico: bytes | None = None) -> bytes:
    """The largest PNG frame — the picture a Linux desktop entry shows."""
    frames = ico_frames(favicon_bytes() if ico is None else ico)
    return frames[max(frames)]


def icns_bytes(ico: bytes | None = None) -> bytes:
    """An Apple icon holding every frame of a size ``.icns`` takes as PNG (256 and 128 pixels
    here): the ``icns`` header with the file's length, then one ``type + length + PNG`` entry per
    frame, lengths big-endian and including their own 8-byte header."""
    frames = ico_frames(favicon_bytes() if ico is None else ico)
    entries = b"".join(
        _ICNS_TYPES[size] + struct.pack(">I", 8 + len(png)) + png
        for size, png in sorted(frames.items())
        if size in _ICNS_TYPES
    )
    if not entries:
        raise ValueError("no frame of a size an .icns carries as PNG (128, 256 or 512)")
    return b"icns" + struct.pack(">I", 8 + len(entries)) + entries


# ── LODESTAR's own icon, drawn here (ADR-0541; a compass since LODESTAR 2.5) ──────────────────

#: The picture: a nautical compass in the lodestar's gold on the boot screen's dark ground (the
#: two colours of LODESTAR's launch page), the square's corners rounded to a fifth of its side —
#: a round bezel, its tick marks, an "N" in a gap of the bezel above the north tick, and a
#: two-tone needle (north red, south pale) on a centre pivot. An INSTRUMENT, not a rose: the
#: operator asked for "A nautical compass" that is NOT a star (2026-12-17), and a many-pointed
#: rose reads as a star.
LODESTAR_GOLD = (0xF0, 0xC2, 0x4B)
LODESTAR_GROUND = (0x0B, 0x12, 0x20)
LODESTAR_RED = (0xD9, 0x44, 0x2E)
LODESTAR_PALE = (0xF3, 0xEA, 0xD2)
#: The needle's shaded (west) halves, on the frames large enough to show a bevel.
_RED_SHADE = (0xA6, 0x2F, 0x1E)
_PALE_SHADE = (0xC9, 0xBE, 0xA3)
LODESTAR_SIZES = (256, 128, 64, 32, 16)
_SS = 4  # supersampling per axis (16 samples a pixel)
#: A sample's paint, by index: the ground, the gold, the needle's two colours, their shades.
_PAINT = (
    LODESTAR_GROUND,
    LODESTAR_GOLD,
    LODESTAR_RED,
    LODESTAR_PALE,
    _RED_SHADE,
    _PALE_SHADE,
)
_GROUND, _GOLD, _RED, _PALE, _RED_DARK, _PALE_DARK = range(6)


class _Compass:
    """The compass's geometry at one size, every length a fraction of the square's side and
    measured from its centre. Small frames drop what would smear: below 128 pixels the needle's
    shading; below 64 the four minor ticks and the pivot's gold ring (a dark pivot only); below 32
    the "N", the north and south ticks and the pivot — and the needle, the bezel and the "N" grow
    bolder as the frame shrinks."""

    def __init__(self, size: int) -> None:
        #: the bezel: inner and outer radius
        self.ring_in, self.ring_out = 0.365, 0.43
        #: a cardinal tick: inner and outer radius, width
        cardinal = (0.295, 0.36, 0.045)
        #: the north tick, under the letter: inner and outer radius (None: as the others)
        north: tuple[float, float] | None = (0.272, 0.318)
        #: the letter: centre radius, half width, half height, stroke, half the bezel's gap
        self.letter: tuple[float, float, float, float, float] | None = (
            0.40, 0.05, 0.062, 0.026, 0.075,
        )  # fmt: skip
        minor, north_south = size >= 64, True
        #: the needle: half its length, half its width at the pivot
        self.needle = (0.245, 0.075)
        #: the pivot: the gold disc's radius, the dark centre's radius
        self.pivot = (0.05, 0.022)
        if size < 64:  # 32 pixels: a bolder bezel, needle and letter; a dark pivot only
            self.ring_in, self.ring_out = 0.35, 0.44
            cardinal, north = (0.29, 0.35, 0.07), (0.26, 0.30)
            self.letter = (0.395, 0.07, 0.075, 0.04, 0.10)
            self.needle, self.pivot = (0.27, 0.105), (0.045, 0.045)
        if size < 32:  # 16 pixels: no letter, no pivot, east and west ticks only
            self.ring_in, self.ring_out = 0.33, 0.445
            cardinal, north, self.letter, north_south = (0.27, 0.33, 0.09), None, None, False
            self.needle, self.pivot = (0.31, 0.15), (0.0, 0.0)
        self.shade = size >= 128
        #: each tick: unit x, unit y, inner radius, outer radius, half width (clockwise from N)
        self.ticks: list[tuple[float, float, float, float, float]] = []
        for k in range(8):
            ux, uy = math.sin(math.pi / 4 * k), -math.cos(math.pi / 4 * k)
            if k % 2:
                if minor:
                    self.ticks.append((ux, uy, 0.32, 0.36, 0.015))
            elif k in (0, 4) and not north_south:
                continue  # the needle runs north-south; on 16 pixels a tick there would merge
            elif k == 0 and north is not None:
                self.ticks.append((ux, uy, north[0], north[1], cardinal[2] / 2))
            else:
                self.ticks.append((ux, uy, cardinal[0], cardinal[1], cardinal[2] / 2))

    def paint(self, u: float, v: float) -> int:
        """The paint at ``(u, v)`` — a point of the square, from its centre, ``v`` downwards —
        top layer first: the pivot, the needle, the letter, the bezel, the ticks, the ground."""
        r = math.hypot(u, v)
        gold_pivot, dark_pivot = self.pivot
        if r <= dark_pivot:
            return _GROUND
        if r <= gold_pivot:
            return _GOLD
        half_len, half_wid = self.needle
        if abs(u) / half_wid + abs(v) / half_len <= 1:
            if v <= 0:
                return _RED_DARK if self.shade and u < 0 else _RED
            return _PALE_DARK if self.shade and u < 0 else _PALE
        letter = self.letter
        if letter is not None:
            centre, half_w, half_h, stroke, gap = letter
            dy = v + centre
            if abs(u) <= half_w and abs(dy) <= half_h:
                # the two stems, and the diagonal from the top of the left one to the foot of
                # the right one (its distance from that line, the stroke's half and a fifth)
                diagonal = abs((u + half_w) * half_h - (dy + half_h) * half_w) / math.hypot(
                    half_w, half_h
                )
                if u <= stroke - half_w or u >= half_w - stroke or diagonal <= stroke * 0.6:
                    return _GOLD
            if v < 0 and abs(u) < gap and r >= self.ring_in:
                return _GROUND  # the bezel's gap the letter stands in
        if self.ring_in <= r <= self.ring_out:
            return _GOLD
        for ux, uy, inner, outer, half in self.ticks:
            along = u * ux + v * uy
            if inner <= along <= outer and abs(v * ux - u * uy) <= half:
                return _GOLD
        return _GROUND


def _in_rounded_square(x: float, y: float, size: float) -> bool:
    r = size / 5
    cx = min(max(x, r), size - r)
    cy = min(max(y, r), size - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def lodestar_rgba(size: int) -> bytes:
    """The picture at ``size`` pixels as RGBA rows (top to bottom), anti-aliased by sampling
    ``_SS x _SS`` points a pixel: each sample takes the compass's paint where it falls inside
    the rounded square, and a pixel is the mean of its samples' colours, its alpha the share of
    its samples inside the square — transparent outside it."""
    compass = _Compass(size)
    out = bytearray()
    n = _SS * _SS
    for py in range(size):
        for px in range(size):
            totals = [0, 0, 0]
            inside = 0
            for sy in range(_SS):
                y = py + (sy + 0.5) / _SS
                for sx in range(_SS):
                    x = px + (sx + 0.5) / _SS
                    if _in_rounded_square(x, y, size):
                        inside += 1
                        colour = _PAINT[compass.paint(x / size - 0.5, y / size - 0.5)]
                        for channel in range(3):
                            totals[channel] += colour[channel]
            if inside == 0:
                out += b"\x00\x00\x00\x00"
                continue
            out += bytes(round(total / inside) for total in totals)
            out += bytes((round(255 * inside / n),))
    return bytes(out)


def _chunk(kind: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(kind + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", crc)


def png_encode(rgba: bytes, size: int) -> bytes:
    """A truecolour-with-alpha PNG of ``size`` square from RGBA rows (filter 0 on every row)."""
    row = size * 4
    raw = b"".join(b"\x00" + rgba[y * row : (y + 1) * row] for y in range(size))
    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return (
        _PNG_MAGIC
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", zlib.compress(raw, 9))
        + _chunk(b"IEND", b"")
    )


def lodestar_ico_bytes() -> bytes:
    """LODESTAR's icon: a Windows icon holding one PNG frame per size in :data:`LODESTAR_SIZES`,
    the same package shape as the shipped favicon (:func:`ico_frames` reads it back)."""
    frames = [(size, png_encode(lodestar_rgba(size), size)) for size in LODESTAR_SIZES]
    head = b"\x00\x00\x01\x00" + struct.pack("<H", len(frames))
    offset = 6 + 16 * len(frames)
    entries = b""
    for size, png in frames:
        entries += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(png), offset)
        offset += len(png)
    return head + entries + b"".join(png for _size, png in frames)


def png_pixels(png: bytes) -> tuple[int, int, bytes]:
    """``(width, height, RGBA rows)`` of an 8-bit RGBA, filter-0 PNG — the decoder the pixel
    pin uses (it accepts exactly what :func:`png_encode` writes, and refuses anything else)."""
    width, height = _png_size(png)
    if png[24:29] != b"\x08\x06\x00\x00\x00":
        raise ValueError("not an 8-bit RGBA non-interlaced PNG")
    at, idat = 8, b""
    while at + 12 <= len(png):
        (length,) = struct.unpack(">I", png[at : at + 4])
        kind = png[at + 4 : at + 8]
        if kind == b"IDAT":
            idat += png[at + 8 : at + 8 + length]
        at += 12 + length
    raw = zlib.decompress(idat)
    row = width * 4
    rows = b""
    for y in range(height):
        if raw[y * (row + 1)] != 0:
            raise ValueError("a row uses a filter other than 0")
        rows += raw[y * (row + 1) + 1 : (y + 1) * (row + 1)]
    return width, height, rows


def write(kind: str, out: Path) -> Path:
    """Write the icon as ``kind`` — ``ico`` / ``png`` / ``icns`` of the shipped favicon, or
    ``lodestar-ico`` / ``lodestar-png`` / ``lodestar-icns`` of LODESTAR's own picture — to
    ``out``; returns ``out``."""
    source: bytes | None = None
    if kind.startswith("lodestar-"):
        source, kind = lodestar_ico_bytes(), kind[len("lodestar-") :]
    if kind == "ico":
        data = favicon_bytes() if source is None else source
        ico_frames(data)  # a shipped icon that no longer parses (any chunk's CRC) is refused
    elif kind == "png":
        data = png_bytes(source)
    elif kind == "icns":
        data = icns_bytes(source)
    else:
        raise ValueError(f"unknown icon kind {kind!r} — ico, png or icns")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 2:
        print(
            "usage: python -m schedule_forensics.desktop_icon "
            "{ico|png|icns|lodestar-ico|lodestar-png|lodestar-icns} <out>",
            file=sys.stderr,
        )
        return 2
    try:
        write(args[0], Path(args[1]))
    except (ValueError, OSError) as exc:
        print(f"desktop icon not written: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":  # pragma: no cover — the installers' entry point
    raise SystemExit(main())
