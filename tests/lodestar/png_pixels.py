"""A PNG's pixels with the standard library alone (``zlib`` + ``struct``) — the browser tests'
reader of Chromium's screenshots.

CI installs no Pillow (and the runtime stays std-lib only), so a test that read a screenshot through
Pillow SKIPPED there — and the ``browser`` job turns a skip into a failure (``.github/workflows/
ci.yml``: "a skip is a FAILURE"). This is the one reader the browser tests share: 8-bit RGB / RGBA,
not interlaced (what Chromium writes), every PNG row filter undone (None, Sub, Up, Average, Paeth —
PNG 1.2, section 6.3). Anything else is refused by an assertion that names it, never guessed.
"""

from __future__ import annotations

import struct
import zlib

SIGNATURE = b"\x89PNG\r\n\x1a\n"


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


class Png:
    """A decoded PNG: ``width``, ``height`` and its rows of RGB bytes (alpha dropped).
    :meth:`getpixel` answers as Pillow's ``Image.getpixel`` does for an RGB image."""

    def __init__(self, data: bytes) -> None:
        assert data[:8] == SIGNATURE, "not a PNG"
        pos, idat, head = 8, bytearray(), b""
        while pos < len(data):
            n, kind = struct.unpack(">I4s", data[pos : pos + 8])
            body = data[pos + 8 : pos + 8 + n]
            if kind == b"IHDR":
                head = body
            elif kind == b"IDAT":
                idat += body
            elif kind == b"IEND":
                break
            pos += 12 + n
        assert len(head) == 13, "no IHDR"
        width, height, depth, colour, _comp, _filt, interlace = struct.unpack(">IIBBBBB", head)
        assert depth == 8, f"{depth}-bit samples (8 read here)"
        assert colour in (2, 6), f"colour type {colour} (RGB 2 / RGBA 6 read here)"
        assert interlace == 0, "an interlaced PNG (not read here)"
        bpp = 3 if colour == 2 else 4
        stride = width * bpp
        raw = zlib.decompress(bytes(idat))
        assert len(raw) == height * (stride + 1), "the image data is not width x height"
        prev = bytearray(stride)
        rows: list[bytes] = []
        for y in range(height):
            at = y * (stride + 1)
            kind_, line = raw[at], bytearray(raw[at + 1 : at + 1 + stride])
            if kind_ == 1:  # Sub
                for i in range(bpp, stride):
                    line[i] = (line[i] + line[i - bpp]) & 0xFF
            elif kind_ == 2:  # Up
                line = bytearray((v + u) & 0xFF for v, u in zip(line, prev, strict=True))
            elif kind_ == 3:  # Average
                for i in range(stride):
                    left = line[i - bpp] if i >= bpp else 0
                    line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
            elif kind_ == 4:  # Paeth
                for i in range(stride):
                    left = line[i - bpp] if i >= bpp else 0
                    upleft = prev[i - bpp] if i >= bpp else 0
                    line[i] = (line[i] + _paeth(left, prev[i], upleft)) & 0xFF
            else:
                assert kind_ == 0, f"row {y}: filter type {kind_}"
            prev = line
            rgb = bytearray(line)
            if bpp == 4:
                del rgb[3::4]  # the alpha samples
            rows.append(bytes(rgb))
        self.width, self.height, self._rows = width, height, rows

    def getpixel(self, xy: tuple[int, int]) -> tuple[int, int, int]:
        x, y = xy
        assert 0 <= x < self.width and 0 <= y < self.height, (xy, self.width, self.height)
        row = self._rows[y]
        return row[3 * x], row[3 * x + 1], row[3 * x + 2]
