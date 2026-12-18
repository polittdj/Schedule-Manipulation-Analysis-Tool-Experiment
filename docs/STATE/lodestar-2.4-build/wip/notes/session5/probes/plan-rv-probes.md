# Probe scripts from `plan/rv/probes/` (session 5, scratch-only until now)

Kept verbatim so a later session can re-run them; paths inside them name this session's scratchpad (`/tmp/claude-0/s/681654402863/scratchpad/...`) and must be re-rooted. Testimony, not evidence: re-run before trusting.

## `p_ctrl_c_leftover.py` (2789 bytes, sha256 15243760f72070fe)

```text
"""SK2 probe: TODAY's Ctrl+C exit with a schedule's private folder that cannot be removed.

Claim under attack (finding 3): on the Ctrl+C / SIGTERM way out, `main()` discards what the bridge
could not remove and prints only "LODESTAR stopped." -- so a copy of the schedule left on disk is
kept quiet, against `_discard`'s own rule ("said, never kept quiet"); B7 gives `stop()` a return
but its tasks name only Quit's page as the place that says it.
Refutation would be: stop() returning the folder AND main() printing it today, or the folder gone.

Everything is patched IN MEMORY in this process (never the tree): `serve` returns a fake server
whose serve_forever raises KeyboardInterrupt (a Ctrl+C), the shortcut writer is a no-op, the bridge
holds one live folder created under this probe's own scratch dir, and `shutil.rmtree` is a no-op
(a removal that fails -- e.g. a file another program holds open on Windows).
"""

import contextlib
import io
import os
import shutil
import sys
import tempfile

from schedule_forensics.lodestar import __main__ as lm
from schedule_forensics.lodestar import mpp_bridge as mb

HERE = os.path.dirname(os.path.abspath(__file__))
scratch = tempfile.mkdtemp(prefix="sk2-ctrlc-", dir=HERE)
folder = os.path.join(scratch, "lodestar-mpp-abcdefgh")
os.mkdir(folder)
with open(os.path.join(folder, "input.mpp"), "wb") as fh:
    fh.write(b"stand-in for the schedule's copy")


class FakeServer:
    server_port = 1

    def serve_forever(self, poll_interval: float = 0.5) -> None:
        raise KeyboardInterrupt  # the operator presses Ctrl+C


class Made:
    note = ""


lm.serve = lambda port: FakeServer()  # type: ignore[assignment]
lm.shortcut.ensure = lambda force=False, skip=False: Made()  # type: ignore[assignment]
FakeServer.server_close = lambda self: None  # type: ignore[attr-defined]
mb.sweep = lambda now=None: []  # type: ignore[assignment]
mb.STOP_WAIT_S = 0.05
mb._LIVE[folder] = None  # a folder the bridge holds (a conversion between steps)
real_rmtree = shutil.rmtree
shutil.rmtree = lambda path, ignore_errors=False, onerror=None: None  # removal fails silently

out = io.StringIO()
with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
    code = lm.main(["--no-browser", "--no-shortcut"])
shutil.rmtree = real_rmtree
printed = out.getvalue()
still_there = os.path.exists(os.path.join(folder, "input.mpp"))
named = folder in printed or "lodestar-mpp-abcdefgh" in printed
print("main() returned:", code)
print("printed       :", repr(printed[-200:]))
print("copy on disk  :", still_there)
print("folder named  :", named)
real_rmtree(scratch)
verdict = still_there and not named
print("VERDICT:", "CONFIRMED - the copy stays on disk and the exit says nothing" if verdict else "REFUTED")
sys.exit(0 if verdict else 1)
```

## `probe_s19.py` (3216 bytes, sha256 b39f82ddb8feb0cd)

```text
"""M2 probe S19 (G31's sniff: "`<\\0` / `\\0<` with no mark -> read_mspdi, which reads or refuses
by its own rules"). What DOES the reader do with a UTF-16 MSPDI that carries no byte-order mark?
S16 showed a minimal one gets PAST the parse. Here a real committed fixture is transcoded (in
memory / in this probe's own folder) and read by LODESTAR's reader and by the product's importer.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
TMP = HERE / "tmp_s19"
shutil.rmtree(TMP, ignore_errors=True)
TMP.mkdir()

from schedule_forensics.importers import mspdi  # noqa: E402
from schedule_forensics.reports import schedule_read as sr  # noqa: E402

SOURCE = ROOT / "tests/fixtures/test_projects/TP1_Library_Progressed.xml"
utf8 = SOURCE.read_bytes()
text = utf8.decode("utf-8")
print(f"FACT fixture {SOURCE.name}: {len(utf8):,} bytes; pure ASCII: {text.isascii()}; "
      f"declares: {text[:60]!r}")
base = sr.read_mspdi(utf8, "a.xml")
names = [t.name for t in base.tasks]
target = next(n for n in names if n and n.isascii() and len(n) > 4)
accented = text.replace(f"<Name>{target}</Name>", f"<Name>{target} Café</Name>", 1)
assert accented != text


def reader(data: bytes) -> str:
    try:
        got = sr.read_mspdi(data, "a.xml")
    except sr.ScheduleError as exc:
        return f"REFUSED: {str(exc)[:150]}"
    mine = [t.name for t in got.tasks]
    odd = [n for n in mine if n not in names and "Café" not in n]
    hit = [n for n in mine if "Caf" in n]
    return (f"READ {len(mine)} tasks; names equal to the UTF-8 read: {mine == names}; the "
            f"accented name comes back as {hit!r}; names found nowhere in the original: {odd[:3]!r}")


def product(data: bytes, name: str) -> str:
    path = TMP / name
    path.write_bytes(data)
    try:
        got = mspdi.parse_mspdi(path)
    except Exception as exc:  # noqa: BLE001
        return f"REFUSED ({type(exc).__name__}): {str(exc)[:150]}"
    mine = [t.name for t in got.tasks]
    hit = [n for n in mine if "Caf" in n]
    return f"READ {len(mine)} tasks; the accented name comes back as {hit!r}"


def wide(doc: str, codec: str) -> bytes:
    return doc.replace('encoding="UTF-8"', 'encoding="UTF-16"').encode(codec)


CASES = [
    ("UTF-8, as committed", utf8),
    ("UTF-8, one name accented", accented.encode("utf-8")),
    ("UTF-16 LE, NO mark, ASCII only", wide(text, "utf-16-le")),
    ("UTF-16 BE, NO mark, ASCII only", wide(text, "utf-16-be")),
    ("UTF-16 LE, NO mark, one name accented", wide(accented, "utf-16-le")),
    ("UTF-16 BE, NO mark, one name accented", wide(accented, "utf-16-be")),
    ("UTF-16 LE, WITH its mark", b"\xff\xfe" + wide(text, "utf-16-le")),
    ("UTF-16 LE, NO mark, a DOCTYPE added",
     wide(text.replace("?>", "?><!DOCTYPE Project [<!ENTITY a 'b'>]>", 1), "utf-16-le")),
]
for label, data in CASES:
    print(f"== {label} ({len(data):,} bytes; first bytes {data[:4]!r})")
    print(f"FACT LODESTAR's reader : {reader(data)}")
    print(f"FACT the product       : {product(data, 'case.xml')}")
shutil.rmtree(TMP, ignore_errors=True)
print("done")
```

## `rv_compobj.py` (3531 bytes, sha256 0b1e9b2d97d07d9c)

```text
"""RV probe (SK2-08): read the ROOT \\x01CompObj stream of each OLE2 file properly (FAT, directory,
mini-stream) and print its strings — the ProgID an allow-list would test. Std-lib; prints structure
strings only (ProgIDs / user types), never schedule content. Usage: rv_compobj.py <file>..."""
import re, struct, sys
MAGIC = bytes.fromhex("d0cf11e0a1b11ae1"); FREE, END = 0xFFFFFFFF, 0xFFFFFFFE

def read(data):
    ssz = 1 << struct.unpack_from("<H", data, 30)[0]
    msz = 1 << struct.unpack_from("<H", data, 32)[0]
    n_fat = struct.unpack_from("<I", data, 44)[0]
    first_dir = struct.unpack_from("<I", data, 48)[0]
    cutoff = struct.unpack_from("<I", data, 56)[0]
    first_mini = struct.unpack_from("<I", data, 60)[0]
    first_difat = struct.unpack_from("<I", data, 68)[0]
    difat = [s for s in struct.unpack_from("<109I", data, 76) if s not in (FREE, END)]
    sec = first_difat
    while sec not in (FREE, END) and len(difat) < n_fat:
        vals = struct.unpack_from(f"<{ssz // 4}I", data, (sec + 1) * ssz)
        difat.extend(v for v in vals[:-1] if v not in (FREE, END)); sec = vals[-1]
    fat = []
    for s in difat[:n_fat]:
        fat.extend(struct.unpack_from(f"<{ssz // 4}I", data, (s + 1) * ssz))
    def chain(start):
        out, sec, seen = bytearray(), start, set()
        while sec not in (FREE, END) and sec not in seen and sec < len(fat):
            seen.add(sec); out += data[(sec + 1) * ssz:(sec + 2) * ssz]; sec = fat[sec]
        return bytes(out)
    raw = chain(first_dir)
    ents = []
    for i in range(len(raw) // 128):
        e = raw[i * 128:(i + 1) * 128]
        nlen = struct.unpack_from("<H", e, 64)[0]
        name = e[:max(nlen - 2, 0)].decode("utf-16-le", "replace")
        typ = e[66]; left, right, child = struct.unpack_from("<III", e, 68)
        start, size = struct.unpack_from("<IQ", e, 116)
        ents.append(dict(name=name, typ=typ, left=left, right=right, child=child, start=start, size=size & 0xFFFFFFFF))
    root = ents[0]
    ministream = chain(root["start"])
    minifat = []
    mf = chain(first_mini) if first_mini not in (FREE, END) else b""
    minifat = list(struct.unpack_from(f"<{len(mf) // 4}I", mf)) if mf else []
    def minichain(start, size):
        out, sec, seen = bytearray(), start, set()
        while sec not in (FREE, END) and sec not in seen and sec < len(minifat):
            seen.add(sec); out += ministream[sec * msz:(sec + 1) * msz]; sec = minifat[sec]
        return bytes(out[:size])
    # the root's direct children: walk the red-black tree from root.child
    kids, stack = [], [root["child"]]
    while stack:
        k = stack.pop()
        if k in (FREE, END) or k >= len(ents): continue
        kids.append(ents[k]); stack += [ents[k]["left"], ents[k]["right"]]
    out = {}
    for k in kids:
        if k["name"] == "\x01CompObj" and k["typ"] == 2:
            body = minichain(k["start"], k["size"]) if k["size"] < cutoff else chain(k["start"])[:k["size"]]
            out["compobj"] = [s.decode("latin-1") for s in re.findall(rb"[\x20-\x7e]{4,}", body)]
    out["root"] = sorted(k["name"] for k in kids)
    return out

for p in sys.argv[1:]:
    d = open(p, "rb").read()
    if d[:8] != MAGIC:
        print(f"{p.rsplit('/',1)[-1][:44]:44} not OLE2"); continue
    try:
        r = read(d)
        print(f"{p.rsplit('/',1)[-1][:44]:44} CompObj={r.get('compobj')}")
    except Exception as exc:  # a probe: say it, do not hide it
        print(f"{p.rsplit('/',1)[-1][:44]:44} UNREADABLE {type(exc).__name__}: {exc}")
```

## `rv_format_cell.py` (932 bytes, sha256 9eac1690d7a3da86)

```text
"""RV probe: what the sheet door does with odd 'format' cells (inf, nan, 4.9, 4.0, 1e400)."""
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.web import onepager_actions as act
import inspect
for cell in ["4", "4.0", "4.9", "inf", "nan", "1e400", "-0"]:
    sheets = {sp.SETTINGS_SHEET: [(1, ["Setting", "Value"]), (2, ["format", cell]), (3, ["page", "timeline"])]}
    try:
        got = sp.payload_from_sheets(sheets)
        try:
            sp.check_format(got[sp.ROOT]); verdict = "ACCEPTED"
        except sp.PayloadError as e:
            verdict = f"refused: {e}"
        print(f"{cell!r:8} payload format={got[sp.ROOT].get('format')!r} -> {verdict}")
    except sp.PayloadError as e:
        print(f"{cell!r:8} PayloadError: {e}")
    except Exception as e:  # noqa: BLE001
        print(f"{cell!r:8} UNCAUGHT {type(e).__name__}: {e}")
print(inspect.getsource(act._is_export_workbook))
```

## `rv_format_route.py` (1298 bytes, sha256 acc784e93c525095)

```text
"""RV probe: a settings sheet whose format cell is 'inf' / '2.9' through the real restore and list-slot load."""
import inspect
from schedule_forensics.lodestar import server
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import onepager_actions as act
CAP = 20 * 1024 * 1024
def book(fmt):
    sett = Table(sp.SETTINGS_SHEET, ("Setting", "Value"), (("format", fmt), ("page", "timeline")))
    return render_xlsx(TableSet("x", (sett,)))
print(inspect.signature(act.restore_export))
for fmt in ["2.9", "inf"]:
    st = server.LodestarState()
    for label, call in [("restore", lambda: act.restore_export(st, "timeline", "r.xlsx", book(fmt), max_bytes=CAP)),
                        ("list slot", lambda: act.load_list(st, "r.xlsx", book(fmt), max_bytes=CAP))]:
        try:
            got = call()
            print(fmt, label, "->", type(got).__name__, str(getattr(got, "message", got))[:120], "| list:", getattr(getattr(st, "onepager_list", None), "source", None), "| err:", str(getattr(st, "onepager_error", ""))[:90])
        except Exception as e:  # noqa: BLE001
            print(fmt, label, "-> UNCAUGHT", type(e).__name__, e)
```

## `rv_meta_census.py` (2005 bytes, sha256 beb54a96f09f4c72)

```text
"""RV probe (SK2-05): which project-level metadata tags are NON-EMPTY in the tracked MSPDI fixtures.
Prints tag presence and value LENGTHS only - never a value. Also: what Schedule attributes the reader keeps."""
import gzip, io, subprocess, sys
import xml.etree.ElementTree as ET
from pathlib import Path
ROOT = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
TAGS = ("Name", "Title", "Subject", "Author", "Company", "Manager", "Category", "Keywords", "Comments")
files = subprocess.run(["git", "-C", str(ROOT), "ls-files", "tests/fixtures/*.xml", "tests/fixtures/*.xml.gz"],
                       capture_output=True, text=True, check=True).stdout.split()
seen = {t: 0 for t in TAGS}; n = 0
for rel in files:
    data = (ROOT / rel).read_bytes()
    if rel.endswith(".gz"):
        data = gzip.decompress(data)
    try:
        it = ET.iterparse(io.BytesIO(data), events=("start", "end"))
        _, root = next(it)
    except (ET.ParseError, StopIteration):
        continue
    if root.tag.rpartition("}")[2] != "Project":
        continue
    n += 1
    found = {}
    depth = 0
    for ev, el in it:
        if ev == "start":
            depth += 1
            continue
        depth -= 1
        tag = el.tag.rpartition("}")[2]
        if depth == 0 and tag in TAGS and (el.text or "").strip():
            found[tag] = len(el.text.strip())
        if depth == 0 and tag in ("Tasks", "Calendars", "Resources"):
            el.clear()
    for t in found:
        seen[t] += 1
    if any(t in found for t in ("Author", "Company", "Manager", "Subject", "Category")):
        print(f"  {rel.split('/')[-1][:48]:48} " + " ".join(f"{t}:{found[t]}" for t in TAGS if t in found))
print(f"MSPDI files {n}; files with a non-empty project-level tag: " + ", ".join(f"{t} {seen[t]}" for t in TAGS))
sys.path.insert(0, str(ROOT / "src"))
from schedule_forensics.reports import schedule_read as sr
import dataclasses
print("Schedule fields:", [f.name for f in dataclasses.fields(sr.Schedule)])
```

## `rv_progid_convert.py` (580 bytes, sha256 9e8a756f36cf3ba7)

```text
"""RV probe (SK2-08): does the vendored MPXJ itself refuse an .mpp whose root CompObj ProgID is not
one it knows? Control: the unaltered file converts. Prints the outcome and XML size only."""
import sys, pathlib
from schedule_forensics.lodestar import mpp_bridge as mb
for p in sys.argv[1:]:
    data = pathlib.Path(p).read_bytes()
    try:
        xml = mb.convert(data, pathlib.Path(p).name)
        print(f"{pathlib.Path(p).name:12} CONVERTED, {len(xml):,} bytes of XML")
    except mb.BridgeError as exc:
        print(f"{pathlib.Path(p).name:12} REFUSED: {str(exc)[:150]}")
```
