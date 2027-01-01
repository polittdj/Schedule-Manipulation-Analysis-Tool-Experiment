"""Build Marco's release kit: the zip for another computer, and the two guides as PDFs.

Usage (from the repo root)::

    python tools/lodestar/build_kit.py --out DIR     # DIR gets the four files below

* ``Marco-<version>-Install-Guide.pdf`` from ``marco/INSTALL.md``
* ``Marco-<version>-User-Manual.pdf`` from ``marco/MANUAL.md``
* ``Marco-<version>.zip``: ONE top folder with ``Marco.pyz`` and its three starters, the
  ``.mpp`` converter (``mpxj/``: what git tracks of ``tools/mpxj``), the README and both PDFs
* ``SHA256.txt``: the sums of those three

The version is the program's own (``web/lodestar_shell.py``). Built twice from one tree on one
computer (one Chromium, one zlib) the files are the same bytes: every zip member has the release's
day and fixed permissions, and the PDFs' two time stamps are set to that day.

A developer's tool. It is in no archive, and nothing the program runs imports it. The PDFs are
printed by Chromium through Playwright, and the contents page's numbers are read back with pypdf;
both are imported only when a PDF is built, so reading a guide (:func:`to_html`) needs neither.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import html
import re
import subprocess  # nosec B404 -- git, to name the converter's tracked files
import sys
import zipfile
from io import BytesIO
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "marco"
STATIC = ROOT / "src" / "schedule_forensics" / "web" / "static"
SHELL = ROOT / "src" / "schedule_forensics" / "web" / "lodestar_shell.py"
#: The day each release was made: the zip members' date and the PDFs' stamp. A new version has to
#: be named here, so that a kit is never stamped with the day of the one before.
DAYS: dict[str, tuple[int, int, int]] = {
    "2.10.0": (2026, 12, 26),
    "2.10.1": (2026, 12, 27),
    "3.0.0": (2026, 12, 28),
    "3.1.0": (2026, 12, 28),
    "3.1.1": (2026, 12, 30),
    "3.1.2": (2027, 1, 1),
}
#: What the zip's top folder holds beside the PDFs and ``mpxj/``, and whether it can be run.
FILES: tuple[tuple[str, bool], ...] = (
    ("Marco.pyz", False),
    ("Marco.bat", False),
    ("Marco.command", True),
    ("marco.sh", True),
    ("README.md", False),
)
#: Chromium where this project's containers keep it; elsewhere Playwright's own.
CHROMIUM = Path("/opt/pw-browsers/chromium")


def version() -> str:
    """The program's version, read out of its source without importing it."""
    found = re.search(r'^VERSION = "([^"]+)"', SHELL.read_text(encoding="utf-8"), re.MULTILINE)
    if found is None:
        raise SystemExit("web/lodestar_shell.py names no VERSION")
    return found.group(1)


# -- the guides' Markdown: headings, paragraphs, lists, tables, one picture a line, a note ------

_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_LIST = re.compile(r"(?:(\d+)\.|-) +(.*)")
_PICTURE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")


def slug(text: str) -> str:
    """A heading's anchor."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def _inline(text: str) -> str:
    """One line's marks. Code first: nothing inside it is a mark."""
    out = []
    for n, part in enumerate(text.split("`")):
        safe = html.escape(part, quote=False)
        if n % 2:
            out.append(f"<code>{safe}</code>")
            continue
        safe = _LINK.sub(r'<a href="\2">\1</a>', safe)
        safe = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", safe)
        out.append(re.sub(r"\*(.+?)\*", r"<i>\1</i>", safe))
    return "".join(out)


def _table(rows: list[str]) -> str:
    cells = [[c.strip() for c in row.strip().strip("|").split("|")] for row in rows]
    head = "".join(f"<th>{_inline(c)}</th>" for c in cells[0])
    body = "".join(
        "<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in row) + "</tr>" for row in cells[2:]
    )
    kind = f"c{len(cells[0])}" + (" short" if len(cells) < 12 else "")
    return f"<table class='{kind}'><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def _figure(alt: str, src: str, base: Path) -> str:
    data = base64.b64encode((base / src).read_bytes()).decode("ascii")
    kind = "png" if src.endswith(".png") else "jpeg"
    name = Path(src).stem
    caption = f"<figcaption>{_inline(alt)}</figcaption>"
    return (
        f'<figure class="{name}"><img alt="{html.escape(alt)}" '
        f'src="data:image/{kind};base64,{data}">{caption}</figure>'
    )


def to_html(text: str, base: Path) -> tuple[str, list[tuple[int, str, str]]]:
    """``(the body, [(level, heading, anchor)])`` of a guide. A mark this reader does not know is
    printed as it is written, never dropped."""
    out: list[str] = []
    headings: list[tuple[int, str, str]] = []
    lines = text.splitlines()
    n = 0
    while n < len(lines):
        line = lines[n]
        if not line.strip():
            n += 1
            continue
        picture = _PICTURE.fullmatch(line)
        item = _LIST.match(line)
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            title = line[level:].strip()
            anchor = slug(title)
            headings.append((level, title, anchor))
            out.append(f'<h{level} id="{anchor}">{_inline(title)}</h{level}>')
            n += 1
        elif line.strip() == "---":
            out.append("<hr>")
            n += 1
        elif picture:
            out.append(_figure(picture.group(1), picture.group(2), base))
            n += 1
        elif line.startswith("|"):
            rows = []
            while n < len(lines) and lines[n].startswith("|"):
                rows.append(lines[n])
                n += 1
            out.append(_table(rows))
        elif line.startswith(">"):
            out.append(f"<blockquote>{_inline(line.lstrip('> '))}</blockquote>")
            n += 1
        elif item:
            first = item.group(1)
            items = []
            while (
                n < len(lines)
                and (item := _LIST.match(lines[n]))
                and ((item.group(1) is None) == (first is None))
            ):
                items.append(f"<li>{_inline(item.group(2))}</li>")
                n += 1
            tag = "ul" if first is None else f'ol start="{first}"'
            out.append(f"<{tag}>{''.join(items)}</{tag[:2]}>")
        else:
            out.append(f"<p>{_inline(line)}</p>")
            n += 1
    return "\n".join(out), headings


# -- the PDFs ------------------------------------------------------------------------------------

_CSS = """
@page { size: Letter; }
* { box-sizing: border-box; }
body { font: 10.4pt/1.47 'Plex', 'DejaVu Sans', sans-serif; color: #16202e; margin: 0; }
h1, h2, h3 { font-family: 'Grotesk', 'Plex', sans-serif; line-height: 1.2; break-after: avoid; }
h1 { font-size: 23pt; margin: 0 0 4pt; }
h2 { font-size: 15.5pt; margin: 20pt 0 6pt; padding-bottom: 3pt;
     border-bottom: 1.2pt solid #0b7a6e; }
h3 { font-size: 11.8pt; margin: 12pt 0 4pt; color: #0a5d54; }
p { margin: 0 0 6.5pt; orphans: 2; widows: 2; }
ul, ol { margin: 0 0 7pt; padding-left: 18pt; }
li { margin: 0 0 3.2pt; break-inside: avoid; }
code { font-family: 'Mono', 'DejaVu Sans Mono', monospace; font-size: .89em; background: #eef2f7;
       padding: .5pt 2.5pt; border-radius: 2pt; overflow-wrap: anywhere; }
a { color: #0b6b61; }
table { width: calc(100% - 1pt); border-collapse: collapse; margin: 3pt 0 9pt; font-size: .93em; }
th { text-align: left; background: #e6eef0; }
th, td { border: .6pt solid #b9c4d0; padding: 3pt 5.5pt; vertical-align: top; }
tr { break-inside: avoid; }
thead { display: table-header-group; }
table.short { break-inside: avoid; }
p:has(+ table.short) { break-after: avoid; }
table.c2 td:first-child { width: 42%; }
figure { margin: 7pt 0 10pt; break-inside: avoid; text-align: center; }
figure img { max-width: calc(100% - 1pt); border: .6pt solid #b9c4d0; border-radius: 3pt; }
figcaption { font-size: 8.8pt; color: #4a586a; margin-top: 2pt; }
figure.fields img, figure.links-box img { width: 3.1in; }
figure.timescale-box img { width: 3in; }
figure.menu img { width: 4.1in; }
figure.pushed img { width: 5.8in; }
figure.compare-lane img { width: 6in; }
body.manual ol { break-inside: avoid; }
blockquote { margin: 4pt 0 9pt; padding: 6pt 10pt; background: #fdf3e1;
             border-left: 3pt solid #b45309; break-inside: avoid; }
hr { border: 0; border-top: .6pt solid #b9c4d0; margin: 10pt 0 6pt; }
.toc { font-size: 10.8pt; margin-top: 8pt; }
.toc a { display: flex; color: inherit; text-decoration: none; padding: 3.35pt 0; }
.toc i { flex: 1; border-bottom: .8pt dotted #8a97a6; margin: 0 5pt 3.5pt; }
.by { color: #4a586a; margin: 0 0 10pt; }
.next { break-before: page; }
.next > h2:first-child, .next + h2 { margin-top: 0; }
body.guide { font-size: 9.2pt; line-height: 1.34; }
body.guide h1 { font-size: 19pt; }
body.guide h2 { font-size: 13.5pt; margin: 9pt 0 4pt; }
body.guide h3 { font-size: 10.6pt; margin: 7pt 0 2.5pt; }
body.guide p { margin-bottom: 4pt; }
body.guide ul, body.guide ol { margin-bottom: 4pt; }
body.guide li { margin-bottom: 1.7pt; }
body.guide th, body.guide td { padding: 1.3pt 5pt; }
body.guide table.c2 td:first-child { width: 36%; }
body.guide table.c3 td:first-child { width: 21%; }
body.guide table { margin: 2pt 0 5pt; }
"""


def _fonts() -> str:
    """The program's own fonts, so that the guides look like the page they describe."""
    faces = []
    for family, name, weights in (
        ("Plex", "ibm-plex-sans", (400, 600, 700)),
        ("Mono", "ibm-plex-mono", (400,)),
        ("Grotesk", "space-grotesk", (700,)),
    ):
        for weight in weights:
            data = (STATIC / "fonts" / f"{name}-latin-{weight}-normal.woff2").read_bytes()
            src = base64.b64encode(data).decode("ascii")
            faces.append(
                f"@font-face{{font-family:'{family}';font-weight:{weight};"
                f"src:url(data:font/woff2;base64,{src}) format('woff2')}}"
            )
    return "".join(faces)


def page(source: Path, *, contents: dict[str, int] | None = None) -> str:
    """A guide as one HTML page. With ``contents`` (empty on the first pass) the chapters are
    listed on page 1, each with the page it starts on."""
    body, headings = to_html(source.read_text(encoding="utf-8"), source.parent)
    title = headings[0][1]
    first, _, rest = body.partition("</h1>")
    if contents is None:
        # macOS and Linux share the last page: Windows has the first two to itself
        rest = rest.replace('<h2 id="macos">', '<div class="next"></div><h2 id="macos">')
        kind = "guide"
    else:
        rows = "".join(
            f'<a href="#{anchor}"><span>{html.escape(name)}</span><i></i>'
            f"<span>{contents.get(anchor, 0)}</span></a>"
            for level, name, anchor in headings
            if level == 2
        )
        rest = (
            '<p class="by">Created by David Politte. For the program that says '
            f"Marco {version()} at the bottom right of its page.</p>"
            f'<h2 id="contents">Contents</h2><nav class="toc">{rows}</nav>'
            f'<div class="next">{rest}</div>'
        )
        kind = "manual"
    return (
        f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}'
        f"</title><style>{_fonts()}{_CSS}</style></head><body class={kind}>{first}</h1>{rest}"
        "</body></html>"
    )


_NODE = re.compile(rb"\(node\d{8}\)")
_NAMES = re.compile(rb"/Names \[((?:\(node\d{8}\) \d+ 0 R ?)+)\]")
_LIMITS = re.compile(rb"/Limits \[\(node\d{8}\) \(node\d{8}\)\]")


def _tags_named(data: bytes) -> bytes:
    """The PDF with its table headings' tags (for a screen reader) named in the order they stand
    in. Chromium names them after its own count of nodes, which is not the same in every print
    (measured: 3 of 25 differed). The tree that finds a tag by its name is sorted, so its entries
    are put in the new order too. No byte is added or taken: the file's index stays right."""
    names: dict[bytes, bytes] = {}
    for old in _NODE.findall(_LIMITS.sub(b"", data)):
        names.setdefault(old, b"(node%08d)" % (len(names) + 1))
    out = _NODE.sub(lambda m: names[m[0]], data)
    trees = _NAMES.findall(out)
    if len(trees) != bool(names):
        raise SystemExit("Chromium keeps its PDF tags in another form now: mend _tags_named()")
    ends = sorted(names.values())
    if ends:
        entries = sorted(re.findall(rb"\(node\d{8}\) \d+ 0 R", trees[0]))
        out = _NAMES.sub(lambda m: b"/Names [" + b" ".join(entries) + b"]", out)
        out = _LIMITS.sub(lambda m: b"/Limits [" + ends[0] + b" " + ends[-1] + b"]", out)
    if len(out) != len(data):
        raise SystemExit("Chromium keeps its PDF tags in another form now: mend _tags_named()")
    return out


def _printed(browser: Any, markup: str, foot: str, *, tight: bool) -> bytes:
    """Chromium's PDF of ``markup``, with what changes from one print to the next made fast: its
    two time stamps (the release's day) and the names of its tags."""
    tab = browser.new_page()
    tab.set_content(markup, wait_until="load")
    tab.evaluate("document.fonts.ready.then(() => true)")
    style = "font:7.5pt sans-serif;color:#4a586a;width:100%;margin:0 .8in;display:flex"
    footer = (
        f'<div style="{style}"><span style="flex:1">{html.escape(foot)}</span><span>'
        '<span class="pageNumber"></span> of <span class="totalPages"></span></span></div>'
    )
    side = "0.75in" if tight else "0.85in"
    top = "0.55in" if tight else "0.75in"
    data = tab.pdf(
        format="Letter",
        print_background=True,
        display_header_footer=True,
        header_template="<span></span>",
        footer_template=footer,
        margin={"top": top, "bottom": "0.7in", "left": side, "right": side},
        outline=True,
        tagged=True,
    )
    tab.close()
    year, month, day = DAYS[version()]
    stamp = f"D:{year:04}{month:02}{day:02}000000+00'00'".encode()
    fixed: bytes = re.sub(
        rb"/(CreationDate|ModDate) \(D:[^)]*\)", lambda m: b"/" + m[1] + b" (" + stamp + b")", data
    )
    if len(fixed) != len(data):  # the file's index counts bytes: a longer stamp would break it
        raise SystemExit("Chromium writes its PDF dates in another form now: mend _printed()")
    return _tags_named(fixed)


def _pages(data: bytes) -> dict[str, int]:
    """``anchor -> page`` of a printed guide."""
    from pypdf import PdfReader

    reader = PdfReader(BytesIO(data))
    where = {}
    for name, target in reader.named_destinations.items():
        number = reader.get_destination_page_number(target)
        if number is not None:
            where[str(name).lstrip("/")] = number + 1
    return where


def guides() -> dict[str, bytes]:
    """The two PDFs, by file name."""
    from playwright.sync_api import sync_playwright

    name = f"Marco-{version()}"
    manual = KIT / "MANUAL.md"
    with sync_playwright() as p:
        path = str(CHROMIUM) if CHROMIUM.exists() else None
        browser = p.chromium.launch(executable_path=path)
        install = _printed(
            browser, page(KIT / "INSTALL.md"), f"Marco {version()} · Install Guide", tight=True
        )
        foot = f"Marco {version()} · User Manual"
        draft = _printed(browser, page(manual, contents={}), foot, tight=False)
        where = _pages(draft)
        final = _printed(browser, page(manual, contents=where), foot, tight=False)
        browser.close()
    if _pages(final) != where:
        raise SystemExit("the contents page moved a chapter: its numbers would be wrong")
    return {f"{name}-Install-Guide.pdf": install, f"{name}-User-Manual.pdf": final}


# -- the zip -------------------------------------------------------------------------------------


def converter_files() -> list[tuple[str, Path, bool]]:
    """``(name under mpxj/, file, can be run)`` of the converter: what git tracks, no more."""
    listed = subprocess.run(  # nosec B603 B607 -- a developer's own git, fixed arguments
        ["git", "ls-files", "-s", "--", "tools/mpxj"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    out = []
    for line in listed:
        meta, name = line.split("\t", 1)
        out.append((name.removeprefix("tools/"), ROOT / name, meta.startswith("100755")))
    return sorted(out)


def archive(pdfs: dict[str, bytes]) -> bytes:
    """The zip's bytes."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import build_lodestar

    pyz = (KIT / "Marco.pyz").read_bytes()
    if pyz != build_lodestar.build():
        raise SystemExit(f"marco/Marco.pyz is stale: run {build_lodestar.REBUILD}")
    members = [(name, (KIT / name).read_bytes(), run) for name, run in FILES]
    members += [(name, data, False) for name, data in pdfs.items()]
    members += [(name, path.read_bytes(), run) for name, path, run in converter_files()]
    buf = BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for name, data, run in members:
            info = zipfile.ZipInfo(f"Marco-{version()}/{name}", (*DAYS[version()], 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3  # "UNIX": the two starters keep the right to run
            info.external_attr = (0o100755 if run else 0o100644) << 16
            zf.writestr(info, data)
    return buf.getvalue()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build Marco's release kit.")
    parser.add_argument("--out", type=Path, required=True, help="the folder the files go to")
    out: Path = parser.parse_args(argv).out
    out.mkdir(parents=True, exist_ok=True)
    made = guides()
    made[f"Marco-{version()}.zip"] = archive(made)
    sums = "".join(f"{hashlib.sha256(b).hexdigest()}  {n}\n" for n, b in sorted(made.items()))
    made["SHA256.txt"] = sums.encode("ascii")
    for name, data in made.items():
        (out / name).write_bytes(data)
        print(f"wrote {out / name} ({len(data):,} bytes)")
    print(sums, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
