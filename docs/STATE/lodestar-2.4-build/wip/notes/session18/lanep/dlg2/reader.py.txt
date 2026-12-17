"""dlg2/reader.py — read a printed PDF per sheet: pdftotext -bbox (words, y) + a raster count of
given colours (pdftoppm). Independent of the page's DOM and of Chromium."""
from __future__ import annotations

import html
import os
import re
import subprocess
import tempfile
from typing import Any

from PIL import Image

WORD = re.compile(r'<word xMin="([\d.\-]+)" yMin="([\d.\-]+)" xMax="([\d.\-]+)" yMax="([\d.\-]+)">(.*?)</word>')
PAGE = re.compile(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', re.S)


def words(pdf: str) -> list[dict[str, Any]]:
    out = subprocess.run(["pdftotext", "-bbox", pdf, "-"], capture_output=True, text=True, check=True).stdout
    sheets = []
    for w, h, body in PAGE.findall(out):
        ws = [(float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in WORD.findall(body)]
        sheets.append({"w": float(w), "h": float(h), "words": ws})
    return sheets


def lines(sheet: dict[str, Any], tol: float = 2.0) -> list[tuple[float, float, str]]:
    """Words grouped into lines by their yMin (within tol), joined in x order: (y0, y1, text)."""
    rows: list[list[Any]] = []
    for x0, y0, x1, y1, t in sorted(sheet["words"], key=lambda w: (w[1], w[0])):
        for r in rows:
            if abs(r[0] - y0) <= tol:
                r[2].append((x0, t)); r[1] = max(r[1], y1); break
        else:
            rows.append([y0, y1, [(x0, t)]])
    return [(r[0], r[1], " ".join(t for _, t in sorted(r[2]))) for r in rows]


def count_text(sheet: dict[str, Any], needle: str, whole: bool = True) -> int:
    """How many lines carry ``needle`` (spaces ignored: letter-spaced text arrives in pieces),
    counting only lines that lie wholly on the sheet when ``whole``."""
    key = needle.replace(" ", "").upper()
    n = 0
    for y0, y1, text in lines(sheet):
        if key in text.replace(" ", "").upper():
            if not whole or (y0 >= 0 and y1 <= sheet["h"]):
                n += 1
    return n


def raster_runs(pdf: str, colours: dict[str, tuple[int, int, int]], dpi: int = 40,
                min_frac: float = 0.25, tol: int = 40) -> list[dict[str, list[tuple[int, int]]]]:
    """Per sheet, per colour: the runs of rows (in px at ``dpi``) whose share of that colour's
    pixels is at least ``min_frac`` of the row — a strip's band."""
    out = []
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdftoppm", "-r", str(dpi), "-png", pdf, os.path.join(d, "p")], check=True)
        for f in sorted(os.listdir(d), key=lambda s: int(re.findall(r"(\d+)\.png$", s)[0])):
            im = Image.open(os.path.join(d, f)).convert("RGB")
            w, h = im.size
            px = im.load()
            res: dict[str, list[tuple[int, int]]] = {}
            for name, (r, g, b) in colours.items():
                runs = []
                start = None
                for y in range(h):
                    c = 0
                    for x in range(0, w, 2):
                        pr, pg, pb = px[x, y]
                        if abs(pr - r) <= tol and abs(pg - g) <= tol and abs(pb - b) <= tol:
                            c += 1
                    hit = c >= min_frac * (w / 2)
                    if hit and start is None:
                        start = y
                    if not hit and start is not None:
                        runs.append((start, y)); start = None
                if start is not None:
                    runs.append((start, h))
                res[name] = runs
            res["_size"] = [(w, h)]
            out.append(res)
    return out
