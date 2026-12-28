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

Marco, the standalone One-Pager program (ADR-0541; LODESTAR until ADR-0597, and still so named in
the code), has an icon of its OWN: the robot's head on a cobalt rounded square — a compass, and a ✦
star before that — so the two programs are told apart on a Desktop that carries both. It is not a
shipped picture but a picture this module DRAWS (:func:`lodestar_ico_bytes`: the head
rasterised with 16x supersampling at 256 / 128 / 64 / 32 / 16 pixels, packed as a Windows icon of
PNG frames), committed as ``web/static/lodestar.ico`` so Marco serves it as its favicon;
``tests/desktop/test_desktop_icon.py`` decodes the committed file and holds its pixels to a fresh
render (the PNG's deflate stream is not byte-pinned — zlib builds differ; the pixels cannot). The
same three forms, from that picture:

    python -m schedule_forensics.desktop_icon lodestar-ico  <out.ico>
    python -m schedule_forensics.desktop_icon lodestar-png  <out.png>
    python -m schedule_forensics.desktop_icon lodestar-icns <out.icns>

They are made from the COMMITTED file, never drawn again: drawing takes seconds, and the first run
of Marco writes its Desktop shortcut before it opens the browser. After a change to the drawing,
write the committed file anew:

    python -m schedule_forensics.desktop_icon lodestar-drawn \\
        src/schedule_forensics/web/static/lodestar.ico

Standard library only, as everything the deployed tool runs (Law 1); nothing here reads a schedule.
"""

from __future__ import annotations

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


def lodestar_icon_bytes() -> bytes:
    """The shipped ``lodestar.ico`` — Marco's icon, already drawn."""
    return files("schedule_forensics.web").joinpath("static", "lodestar.ico").read_bytes()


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


# ── Marco's own icon, drawn here (ADR-0541; Marco's head since ADR-0597) ──────────────────────

#: The picture: Marco's head — cap, antennae, ear pieces, dark visor, two bright eyes and a smile —
#: on a cobalt square whose corners are rounded to a fifth of its side. The colours are the page's
#: own ``--marco-*`` tokens (``static/lodestar_tokens.css``; a test holds the two equal).
MARCO_GROUND = (0x24, 0x58, 0xA6)
MARCO_INK = (0x12, 0x29, 0x4A)
MARCO_SHELL = (0xED, 0xF1, 0xF6)
MARCO_SHADE = (0xB4, 0xC4, 0xD4)
MARCO_VISOR = (0x16, 0x30, 0x4A)
MARCO_EYE = (0x79, 0xD3, 0xE3)
MARCO_TAN = (0xD3, 0xAA, 0x74)
MARCO_BLUE = (0x3E, 0x8F, 0xCB)
MARCO_RED = (0xEA, 0x51, 0x40)
MARCO_STEEL = (0x9D, 0xB1, 0xC0)
LODESTAR_SIZES = (256, 128, 64, 32, 16)
_SS = 4  # supersampling per axis (16 samples a pixel)
#: A sample's paint, by index.
_PAINT = (
    MARCO_GROUND,
    MARCO_INK,
    MARCO_SHELL,
    MARCO_SHADE,
    MARCO_VISOR,
    MARCO_EYE,
    MARCO_TAN,
    MARCO_BLUE,
    MARCO_RED,
    MARCO_STEEL,
)
_GROUND, _INK, _SHELL, _SHADE, _VISOR, _EYE, _TAN, _BLUE, _RED, _STEEL = range(10)


class _Head:
    """Marco's head at one size, in the units of his drawing (``web/lodestar_marco.py``: the head
    spans about 350 to 700 across, 80 to 400 down), every part an ellipse or a band. Small frames
    drop what would smear: below 64 pixels the eyes' glints, the shade and the antennae's stems;
    below 32 the antennae, the ears' red and the smile — and the eyes, the outline and the head
    itself grow as the frame shrinks."""

    def __init__(self, size: int) -> None:
        self.fine, self.mid = size >= 64, size >= 32
        #: how many of the drawing's units the square's side is, and its centre
        self.side = 400.0 if self.fine else 376.0 if self.mid else 336.0
        self.at = (524.0, 243.0) if self.mid else (526.0, 252.0)
        #: the outline's width
        self.edge = 8.0 if self.fine else 11.0 if self.mid else 0.0
        #: each eye: centre x, centre y, half width, half height
        grow = 0.0 if self.fine else 4.0 if self.mid else 10.0
        self.eyes = (
            (504.0, 284.0, 21.0 + grow, 29.0 + grow),
            (610.0, 278.0, 21.0 + grow, 29.0 + grow),
        )

    def _covers(
        self, x: float, y: float, cx: float, cy: float, rx: float, ry: float, power: float = 2.0
    ) -> int:
        """0 outside an ellipse (fuller for a higher ``power``), 1 on its outline, 2 inside it."""
        dx, dy = abs(x - cx), abs(y - cy)
        if (dx / (rx + self.edge)) ** power + (dy / (ry + self.edge)) ** power > 1:
            return 0
        return 2 if (dx / rx) ** power + (dy / ry) ** power <= 1 else 1

    def _face(self, x: float, y: float) -> int:
        """The visor's own paint: the eyes with their glints, the smile, the dark glass."""
        for cx, cy, rx, ry in self.eyes:
            if self.fine and (x - cx + 6) ** 2 + (y - cy + 12) ** 2 <= 64:
                return _SHELL
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                return _EYE
        if self.mid and y >= 318 and ((x - 559) / 29) ** 2 + ((y - 318) / 23) ** 2 <= 1:
            return _EYE
        return _VISOR

    def paint(self, u: float, v: float) -> int:
        """The paint at ``(u, v)`` — a point of the square, from its centre, ``v`` downwards —
        nearest part first: the cap's brim, its crown with the band, the ear in front, the visor,
        the head, the ear behind, the antennae, the ground."""
        x, y = self.at[0] + u * self.side, self.at[1] + v * self.side
        #: the cap's edge, a line rising to the right
        rim = 206 - (x - 405) * 0.33
        turned_x, turned_y = (x - 552) * 0.956 - (y - 170) * 0.292, (x - 552) * 0.292
        turned_y += (y - 170) * 0.956
        brim = self._covers(turned_x, turned_y, 0, 0, 90, 17)
        if brim:
            return _TAN if brim == 2 else _INK
        crown = self._covers(x, y, 500, 193, 94, 98)
        if crown and y <= rim:
            if crown == 1:
                return _INK
            if y > rim - 20:
                return _GROUND
            return _TAN
        ear = self._covers(x, y, 393, 300, 28, 50)
        if ear:
            if self.mid and ((x - 379) / 15) ** 2 + ((y - 301) / 33) ** 2 <= 1:
                return _RED
            return _BLUE if ear == 2 else _INK
        head = self._covers(x, y, 528, 282, 142, 112, 2.35)
        if head:
            if head == 1:
                return _INK
            if self._covers(x, y, 549, 288, 104, 72, 3.0):
                return self._face(x, y)
            if self.fine and ((x - 520) / 150) ** 2 + ((y - 262) / 112) ** 2 > 1 and y > 300:
                return _SHADE
            return _SHELL
        behind = self._covers(x, y, 668, 280, 23, 44)
        if behind:
            return _BLUE if behind == 2 else _INK
        if self.mid:
            for bx, by in ((367, 172), (657, 150)):
                ball = self._covers(x, y, bx, by, 16, 16)
                if ball:
                    return _RED if ball == 2 else _INK
            if self.fine:
                for near, far, top, foot in ((370, 384, 172, 256), (656, 660, 150, 240)):
                    if top <= y <= foot:
                        off = abs(x - (near + (far - near) * (y - top) / (foot - top)))
                        if off <= 6:
                            return _STEEL
                        if off <= 6 + self.edge * 0.7:
                            return _INK
        return _GROUND


def _in_rounded_square(x: float, y: float, size: float) -> bool:
    r = size / 5
    cx = min(max(x, r), size - r)
    cy = min(max(y, r), size - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def lodestar_rgba(size: int) -> bytes:
    """The picture at ``size`` pixels as RGBA rows (top to bottom), anti-aliased by sampling
    ``_SS x _SS`` points a pixel: each sample takes the drawing's paint where it falls inside
    the rounded square, and a pixel is the mean of its samples' colours, its alpha the share of
    its samples inside the square — transparent outside it."""
    head = _Head(size)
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
                        colour = _PAINT[head.paint(x / size - 0.5, y / size - 0.5)]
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
    """Marco's icon: a Windows icon holding one PNG frame per size in :data:`LODESTAR_SIZES`,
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
    ``lodestar-ico`` / ``lodestar-png`` / ``lodestar-icns`` of Marco's own picture, or
    ``lodestar-drawn`` (that picture drawn anew, as an ``.ico``) — to ``out``; returns ``out``."""
    source: bytes | None = None
    if kind == "lodestar-drawn":
        source, kind = lodestar_ico_bytes(), "ico"
    elif kind.startswith("lodestar-"):
        source, kind = lodestar_icon_bytes(), kind[len("lodestar-") :]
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
            "{ico|png|icns|lodestar-ico|lodestar-png|lodestar-icns|lodestar-drawn} <out>",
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
