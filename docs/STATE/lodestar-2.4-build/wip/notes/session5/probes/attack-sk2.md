# Probe scripts from `attack/sk2/mine/` (session 5, scratch-only until now)

Kept verbatim so a later session can re-run them; paths inside them name this session's scratchpad (`/tmp/claude-0/s/681654402863/scratchpad/...`) and must be re-rooted. Testimony, not evidence: re-run before trusting.

## `fidelity.py` (2483 bytes, sha256 80f87347f7df8582)

```text
"""SK2 fidelity probe: are the operator's ask and rulings 1-11 byte for byte across the amendment?

Independent of the predecessor's extract_operator.py: it splits on EVERY line that starts with "## "
and keys a section by its full heading line, so a heading that was itself reworded shows as a
missing key, not as a silently re-matched prefix.

Usage: python3 -I fidelity.py <before.md> <after.md> [--mutate]
--mutate: flip one character inside ruling 11 of <after> in memory first (the check must go RED).
"""

import hashlib
import sys

OPERATOR_PREFIXES = (
    "## The operator's ask",
    "## The operator's four rulings",
    "## The operator's rulings of 2026-12-03",
)


def split_sections(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    head = None
    buf: list[str] = []
    for line in text.split("\n"):
        if line.startswith("## "):
            if head is not None:
                out[head] = "\n".join(buf)
            head, buf = line, [line]
        elif head is not None:
            buf.append(line)
    if head is not None:
        out[head] = "\n".join(buf)
    return out


def operator(text: str) -> dict[str, str]:
    secs = split_sections(text)
    return {h: b for h, b in secs.items() if h.startswith(OPERATOR_PREFIXES)}


def main() -> int:
    before = open(sys.argv[1], encoding="utf-8").read()
    after = open(sys.argv[2], encoding="utf-8").read()
    if "--mutate" in sys.argv:
        i = after.index("11. **The scope of ruling 8:**")
        after = after[: i + 40] + after[i + 40].swapcase() + after[i + 41 :]
    b, a = operator(before), operator(after)
    ok = True
    print("before headings:", len(b), "after headings:", len(a))
    for h in sorted(set(b) | set(a)):
        hb, ha = b.get(h), a.get(h)
        if hb is None or ha is None:
            ok = False
            print("MISSING", "before" if hb is None else "after", repr(h))
            continue
        eq = hb == ha
        ok &= eq
        print(
            "EQUAL" if eq else "DIFFER",
            len(hb.encode()),
            len(ha.encode()),
            hashlib.sha256(ha.encode()).hexdigest()[:16],
            repr(h[:60]),
        )
        if not eq:
            import difflib

            for d in difflib.unified_diff(hb.split("\n"), ha.split("\n"), lineterm="", n=0):
                print("   ", d)
    print("RESULT:", "BYTE-EQUAL" if ok else "CHANGED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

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

## `p_doc_to_bridge.py` (1914 bytes, sha256 ed74d703226d98aa)

```text
"""SK2 probe for G46(e): a non-project OLE2 file (a Word .doc made by LibreOffice in this scratch
folder) handed to TODAY's bridge -- is it written to disk as input.mpp before anything refuses it?

Claim under attack (finding 8): G46(e) as written ("any other [OLE2] goes to the bridge") puts a
.doc / .ppt / .msg on disk; the bridge only checks the 8-byte OLE2 magic, so the file's bytes land
in the private folder and reach the JVM before MPXJ refuses them. An allow-list on the root
CompObj's ProgID (the MSProject.MPPn / MPTn / GLOBALn strings MPXJ's MPPReader itself accepts)
would refuse it with nothing written.
Run with TMPDIR pointing into this scratch folder so sweep() and the private folder stay here.
Usage: TMPDIR=<scratch>/tmp python p_doc_to_bridge.py <file.doc>
"""

import pathlib
import sys
import tempfile

from schedule_forensics.lodestar import mpp_bridge as mb

doc = pathlib.Path(sys.argv[1]).read_bytes()
writes: list[tuple[str, int, str]] = []
real_write = pathlib.Path.write_bytes


def spy(self: pathlib.Path, data: bytes) -> int:  # type: ignore[override]
    if self.name == "input.mpp":
        writes.append((str(self.parent.name), len(data), data[:8].hex()))
    return real_write(self, data)


pathlib.Path.write_bytes = spy  # type: ignore[method-assign]
print("temp dir     :", tempfile.gettempdir())
try:
    mb.convert(doc, "note.doc")
    print("convert      : ACCEPTED (unexpected)")
except mb.BridgeError as exc:
    print("convert      : refused:", str(exc)[:160])
pathlib.Path.write_bytes = real_write  # type: ignore[method-assign]
left = sorted(p.name for p in pathlib.Path(tempfile.gettempdir()).glob("lodestar-mpp-*"))
print("input.mpp writes:", writes)
print("folders left :", left)
verdict = bool(writes) and writes[0][1] == len(doc)
print("VERDICT:", "CONFIRMED - the .doc was written to disk as input.mpp" if verdict else "REFUTED")
sys.exit(0 if verdict else 1)
```

## `p_g45b.py` (1694 bytes, sha256 3e82edb3a1371fdd)

```text
"""SK2 probe: G45(b) against ruling 9 ("readers take formats 1, 2 and 4 and refuse every other number").

Runs the CURRENT tree's two record doors on a non-whole format number, then the same with
FORMATS patched IN MEMORY to (1, 2, 4) (B4's change), never an edit of the tree.
Claim under attack: under G45(b) as written, a sheet saying "4.9" is taken as format 4 while the
JSON door refuses 4.9 -- the doors disagree and "4.9" (another number) is not refused.
"""

from schedule_forensics.reports import session_payload as sp


def json_door(fmt: object) -> str:
    try:
        sp.check_format({"format": fmt})
        return "ACCEPTED"
    except sp.PayloadError as exc:
        return f"refused: {exc}"


def sheet_door(text: str) -> str:
    sheets = {
        sp.SETTINGS_SHEET: [
            (1, ["Setting", "Value"]),
            (2, ["format", text]),
            (3, ["page", "timeline"]),
        ]
    }
    try:
        rec = sp.payload_from_sheets(sheets)
    except sp.PayloadError as exc:
        return f"refused at read: {exc}"
    got = rec[sp.ROOT]["format"]
    try:
        sp.check_format(rec[sp.ROOT])
        return f"read as {got!r} -> ACCEPTED"
    except sp.PayloadError as exc:
        return f"read as {got!r} -> refused: {exc}"


def run(label: str) -> None:
    print(f"== {label}: FORMATS = {sp.FORMATS}")
    for text in ("2", "2.0", "2.5", "3", "3.5", "4", "4.0", "4.9"):
        print(f"   sheet {text!r:6} -> {sheet_door(text)}")
    for num in (2, 2.0, 2.5, 4, 4.0, 4.9):
        print(f"   json  {num!r:6} -> {json_door(num)}")


run("pristine tree")
sp.FORMATS = (1, 2, 4)  # B4's change, in memory only
run("FORMATS patched in memory as B4 builds it")
```

## `p_ole2_dirs.py` (5680 bytes, sha256 3ec977fbe0c70ff7)

```text
"""SK2 probe for G46(e): what does an MS Project .mpp's OLE2 root directory hold, beside an Excel
.xls's? Settles whether an ALLOW-list (MS Project's own root entries) is available as the safe
direction, instead of "any other OLE2 goes to the bridge" (written to disk as input.mpp).

Std-lib only; reads the tracked reference files READ-ONLY (non-CUI per CLAUDE.md's Law-1 note);
prints only entry names of the compound file's ROOT storage (structure, never content).
Usage: python p_ole2_dirs.py <file> [<file> ...]
"""

import struct
import sys

MAGIC = bytes.fromhex("d0cf11e0a1b11ae1")
FREE, END = 0xFFFFFFFF, 0xFFFFFFFE


def root_entries(data: bytes) -> list[str]:
    shift = struct.unpack_from("<H", data, 30)[0]
    size = 1 << shift
    n_fat = struct.unpack_from("<I", data, 44)[0]
    first_dir = struct.unpack_from("<I", data, 48)[0]
    first_difat = struct.unpack_from("<I", data, 68)[0]
    difat = [s for s in struct.unpack_from("<109I", data, 76) if s not in (FREE, END)]
    sec = first_difat
    while sec not in (FREE, END) and len(difat) < n_fat:
        off = (sec + 1) * size
        vals = struct.unpack_from(f"<{size // 4}I", data, off)
        difat.extend(v for v in vals[:-1] if v not in (FREE, END))
        sec = vals[-1]
    fat: list[int] = []
    for s in difat[:n_fat]:
        fat.extend(struct.unpack_from(f"<{size // 4}I", data, (s + 1) * size))
    raw = bytearray()
    sec, seen = first_dir, set()
    while sec not in (FREE, END) and sec not in seen and sec < len(fat):
        seen.add(sec)
        raw += data[(sec + 1) * size : (sec + 2) * size]
        sec = fat[sec]
    entries = []
    for i in range(len(raw) // 128):
        e = raw[i * 128 : (i + 1) * 128]
        nlen = struct.unpack_from("<H", e, 64)[0]
        name = e[: max(nlen - 2, 0)].decode("utf-16-le", "replace")
        kind = e[66]
        left, right, child = struct.unpack_from("<III", e, 68)
        entries.append((name, kind, left, right, child))
    if not entries:
        return []
    out: list[str] = []
    stack = [entries[0][4]]
    visited: set[int] = set()
    while stack:
        i = stack.pop()
        if i in (FREE, END) or i >= len(entries) or i in visited:
            continue
        visited.add(i)
        name, kind, left, right, _child = entries[i]
        out.append(f"{name!r}:{'storage' if kind == 1 else 'stream' if kind == 2 else kind}")
        stack.extend([left, right])
    return sorted(out)


for path in sys.argv[1:]:
    with open(path, "rb") as fh:
        data = fh.read()
    label = path.rsplit("/", 1)[-1]
    if not data.startswith(MAGIC):
        print(f"{label}: NOT OLE2 (first bytes {data[:4].hex()})")
        continue
    try:
        print(f"{label}: {', '.join(root_entries(data))}")
    except Exception as exc:  # a probe: say it, keep going
        print(f"{label}: unreadable ({type(exc).__name__})")


# --- part 2: the root's \x01CompObj stream, reassembled (mini stream aware): its ProgID ---------


def compobj_progids(data: bytes) -> list[str]:
    import re

    shift = struct.unpack_from("<H", data, 30)[0]
    size = 1 << shift
    mini_cut = struct.unpack_from("<I", data, 56)[0]
    first_minifat = struct.unpack_from("<I", data, 60)[0]
    n_fat = struct.unpack_from("<I", data, 44)[0]
    first_dir = struct.unpack_from("<I", data, 48)[0]
    first_difat = struct.unpack_from("<I", data, 68)[0]
    difat = [s for s in struct.unpack_from("<109I", data, 76) if s not in (FREE, END)]
    sec = first_difat
    while sec not in (FREE, END) and len(difat) < n_fat:
        vals = struct.unpack_from(f"<{size // 4}I", data, (sec + 1) * size)
        difat.extend(v for v in vals[:-1] if v not in (FREE, END))
        sec = vals[-1]
    fat: list[int] = []
    for s in difat[:n_fat]:
        fat.extend(struct.unpack_from(f"<{size // 4}I", data, (s + 1) * size))

    def chain(start: int) -> bytes:
        out, sec, seen = bytearray(), start, set()
        while sec not in (FREE, END) and sec not in seen and sec < len(fat):
            seen.add(sec)
            out += data[(sec + 1) * size : (sec + 2) * size]
            sec = fat[sec]
        return bytes(out)

    raw = chain(first_dir)
    ents = []
    for i in range(len(raw) // 128):
        e = raw[i * 128 : (i + 1) * 128]
        nlen = struct.unpack_from("<H", e, 64)[0]
        name = e[: max(nlen - 2, 0)].decode("utf-16-le", "replace")
        start, length = struct.unpack_from("<IQ", e, 116)
        ents.append((name, e[66], start, length, struct.unpack_from("<III", e, 68)))
    root = ents[0]
    mini_stream = chain(root[2])
    minifat = chain(first_minifat)
    mfat = list(struct.unpack_from(f"<{len(minifat) // 4}I", minifat)) if minifat else []
    # the CompObj entry that is a CHILD of the root (walk the root's tree)
    stack, seen, target = [root[4][2]], set(), None
    while stack:
        i = stack.pop()
        if i in (FREE, END) or i >= len(ents) or i in seen:
            continue
        seen.add(i)
        if ents[i][0] == "\x01CompObj":
            target = ents[i]
        stack.extend([ents[i][4][0], ents[i][4][1]])
    if target is None:
        return ["(no root CompObj)"]
    _n, _k, start, length, _t = target
    if length < mini_cut:
        buf, sec, seen2 = bytearray(), start, set()
        while sec not in (FREE, END) and sec not in seen2 and sec < len(mfat):
            seen2.add(sec)
            buf += mini_stream[sec * 64 : (sec + 1) * 64]
            sec = mfat[sec]
        body = bytes(buf[:length])
    else:
        body = chain(start)[:length]
    return sorted({m.decode() for m in re.findall(rb"[A-Za-z][A-Za-z0-9 ._]{5,}", body)})


if "--compobj" in sys.argv:
    pass
```

## `p_target_left_out.py` (3859 bytes, sha256 7185fd2a85c21ca7)

```text
"""SK2 probe: can a task that select() LEFT OUT be the pair's driving-slack target, and what name would
B2's `target_name` (G23: value(task, "std:Name") of the target in THAT file) then carry?

Claim under attack (finding 1): G38 + B2 task 5 + B4 task 2 send the target's NAME in the record
whenever a target is set; nothing in B9's `target` action excludes a left-out task; so a left-out
task's name leaves the program, against ruling 11 ("left-out tasks by count and Unique ID (G35)").
Refutation would be: driving_slack refuses a left-out task, or the reader hides its name.
Read-only: imports the CURRENT tree's reader and slack module; writes nothing.
"""

from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports import schedule_slack as ss

NS = 'xmlns="http://schemas.microsoft.com/project"'
DAY = (
    "<WorkingTimes><WorkingTime><FromTime>08:00:00</FromTime><ToTime>12:00:00</ToTime></WorkingTime>"
    "<WorkingTime><FromTime>13:00:00</FromTime><ToTime>17:00:00</ToTime></WorkingTime></WorkingTimes>"
)


def weekday(day_type: int, working: bool) -> str:
    body = f"<DayWorking>1</DayWorking>{DAY}" if working else "<DayWorking>0</DayWorking>"
    return f"<WeekDay><DayType>{day_type}</DayType>{body}</WeekDay>"


WEEK = "".join(weekday(d, d not in (1, 7)) for d in range(1, 8))
CAL = (
    f"<Calendar><UID>1</UID><Name>Standard</Name><BaseCalendarUID>-1</BaseCalendarUID>"
    f"<WeekDays>{WEEK}</WeekDays></Calendar>"
)
LANE, FLAG = 188743749, 188743752  # Text9, Flag1
SECRET = "SENTINEL-LEFT-OUT-NAME"


def task(uid: int, name: str, start: str, finish: str, lane: str | None, pred: int | None) -> str:
    parts = [f"<UID>{uid}</UID><Name>{name}</Name><Start>{start}</Start><Finish>{finish}</Finish>"]
    if pred is not None:
        parts.append(
            f"<PredecessorLink><PredecessorUID>{pred}</PredecessorUID><Type>1</Type>"
            "<LinkLag>0</LinkLag><LagFormat>7</LagFormat></PredecessorLink>"
        )
    if lane is not None:
        parts.append(f"<ExtendedAttribute><FieldID>{LANE}</FieldID><Value>{lane}</Value></ExtendedAttribute>")
    parts.append(f"<ExtendedAttribute><FieldID>{FLAG}</FieldID><Value>1</Value></ExtendedAttribute>")
    return f"<Task>{''.join(parts)}</Task>"


doc = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    f"<Project {NS}><StartDate>2026-03-02T08:00:00</StartDate><CalendarUID>1</CalendarUID>"
    "<ExtendedAttributes>"
    f"<ExtendedAttribute><FieldID>{LANE}</FieldID><FieldName>Text9</FieldName></ExtendedAttribute>"
    f"<ExtendedAttribute><FieldID>{FLAG}</FieldID><FieldName>Flag1</FieldName></ExtendedAttribute>"
    "</ExtendedAttributes>"
    f"<Calendars>{CAL}</Calendars><Tasks>"
    + task(1, "Drawn driver", "2026-03-02T08:00:00", "2026-03-02T17:00:00", "Lane A", None)
    + task(2, SECRET, "2026-03-03T08:00:00", "2026-03-03T17:00:00", None, 1)
    + "</Tasks></Project>"
)

schedule = sr.read_mspdi(doc.encode("utf-8"), "probe.xml")
chosen = sr.select(schedule, sr.FieldMapping(lane=f"ext:{LANE}", include=f"ext:{FLAG}"))
print("drawn UIDs:", [t.uid for t in chosen.tasks])
print("left_out  :", chosen.left_out)
left_out_has_2 = any("Unique ID 2" in s for s in chosen.left_out)
try:
    table = ss.driving_slack(schedule, 2)
    print("driving_slack(target=2): ACCEPTED; slack of drawn UID 1 =", table.days(1))
    accepted = True
except ss.SlackUnavailable as exc:
    print("driving_slack(target=2): REFUSED:", exc.kind, exc)
    accepted = False
target = next(t for t in schedule.tasks if t.uid == 2)
name = sr.value(target, "std:Name")
print("value(target, 'std:Name') =", repr(name))
verdict = left_out_has_2 and accepted and name == SECRET
print(
    "VERDICT:",
    "CONFIRMED - a left-out task is a valid target and G23's target_name is its name"
    if verdict
    else "REFUTED",
)
raise SystemExit(0 if verdict else 1)
```

## `p_unread_refusal.py` (2689 bytes, sha256 f033e408983daf66)

```text
"""SK2 probe for G46(g) / B8 task 5: does a refusal sent UNREAD reach a client that is sending its
body the way a browser does (headers and body at once, no Expect: 100-continue)?

TODAY's only refusal of that shape is the over-size one (Content-Length past UPLOAD_BODY_CAP): the
server answers 413 and closes without reading. The server tests send NO body (raw_exchange), so
they cannot see what a sending client sees. B8 adds a second refusal of the same shape (a list
upload while a schedule upload holds the gate) for bodies of ordinary size. On Linux, close() with
unread bytes in the receive buffer sends RST, and an RST makes the peer discard data it has not
read yet -- so the client may get "connection reset" instead of the sentence.
Claim under attack: the sentence is lost to a sending client. Refutation: every run gets the 413.
The server runs in THIS process on a free port (127.0.0.1); nothing in the tree is changed.
"""

import socket
import threading
import time

from schedule_forensics.lodestar import server as server_mod

srv = server_mod.serve(0)
threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True).start()
port = srv.server_port
cap = server_mod.UPLOAD_BODY_CAP


def attempt(total: int, chunk: int = 64 * 1024) -> str:
    head = (
        f"POST /onepager-compare/upload HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n"
        "Sec-Fetch-Site: same-origin\r\nAccept: application/json\r\n"
        "Content-Type: multipart/form-data; boundary=x\r\n"
        f"Content-Length: {total}\r\n\r\n"
    ).encode()
    s = socket.create_connection(("127.0.0.1", port), timeout=10)
    got = b""
    send_err = ""
    try:
        s.sendall(head)
        sent = 0
        block = b"a" * chunk
        while sent < total:
            n = min(chunk, total - sent)
            s.sendall(block[:n])
            sent += n
    except OSError as exc:
        send_err = type(exc).__name__
    try:
        while True:
            part = s.recv(65536)
            if not part:
                break
            got += part
    except OSError as exc:
        return f"send:{send_err or 'ok'} recv:{type(exc).__name__} got={got[:16]!r}"
    finally:
        s.close()
    return f"send:{send_err or 'ok'} recv:EOF got={got[:16]!r}"


results = []
for _ in range(10):
    results.append(attempt(cap + 1))
    time.sleep(0.05)
for r in results:
    print("over the cap, body sent like a browser:", r)
ok = sum("413" in r for r in results)
print(f"413 received in {ok} of {len(results)} runs")
srv.shutdown()
srv.server_close()
print("VERDICT:", "CONFIRMED - the sentence was lost at least once" if ok < len(results) else "REFUTED - every run got the 413")
```

## `write_sk2.py` (19239 bytes, sha256 13fe783e03d38998)

```text
import json

M = "/tmp/claude-0/s/681654402863/scratchpad/attack/sk2/mine/"
C = "docs/STATE/lodestar-2.4-build/CONTRACT.md"
B = "/tmp/claude-0/s/681654402863/scratchpad/plan/briefs/"
F = [
    {
        "id": "SK2-01",
        "severity": "blocker",
        "claim": "The amended text sends a LEFT-OUT task's NAME out of the program whenever it is the target, against ruling 11 ('Slack data only' ... 'left-out tasks by count and Unique ID (G35)'). G38 + G23 + the record section put the target's name in every record (PowerPoint custom part, PDF attachment, Excel restore/settings sheets) whenever a target is set, switch off included; D6 paints it in the slide's legend while the switch is on. B9 task 3 takes ANY typed Unique ID, and a task select() left out (e.g. flagged, no swimlane value) is a valid driving-slack target. B5's grep test does not require a session whose target is left out, so this ships green.",
        "evidence": f"EXECUTED on the current tree: {M}p_target_left_out.py -> select() leaves out UID 2, driving_slack(schedule, 2) ACCEPTED, value(task,'std:Name') = its name; VERDICT CONFIRMED (exit 0). Teeth: the same probe with UID 2 given a lane -> REFUTED (exit 1). BY READING (plan code not yet written): {C}:705-711 'the target's name ... whenever a target is set, whether or not \"show driving slack\" is on (G38) (amended 2026-12-04, rulings 8 and 11)'; G38 {C}:494-503 'the target — its Unique ID AND its name in that file, a task that need not be on the slide'; G23 {C}:193-194 target_name = value(task,'std:Name'); D6 {C}:740 'a legend entry names the target'; {B}B2.md:48-50 (task 5), {B}B4.md:40-41 ('name ... WHENEVER a target is set'), {B}B9.md:33-38 (any typed Unique ID), {B}B5.md:54-57 (mutant only writes left-out names into doc.problems). Ruling 11 ({C}:84-86): exports carry 'the slack values, the target and both switches' — a name is not slack data; the ask calls it 'a target UID'.",
        "reproducer": f"{M}p_target_left_out.py (output {M}p_target_left_out.out)",
        "change": "Before B2/B4/B9 start: amend G38/G23/the record section so the target leaves by Unique ID; its name leaves (record, legend) only when the target is a DRAWN row of that document, never when select() left it out (print 'Unique ID N', G35's form) — the safe direction. Put G38's wider reading (an undrawn, unflagged target's name leaving with the switch off; G38's own alternative 'the NAME leaves only while shown') to the operator as one line. Add to B5's census a Compare session whose target is a left-out task with a sentinel name (red under G38 as written), and to B2 a pin that target_name is not carried for a left-out target."
    },
    {
        "id": "SK2-02",
        "severity": "major",
        "claim": "The operator ruled on a misdescribed status quo. Ruling 8 records the question put back as 'the names of flagged tasks LEFT OFF the slide (G35 exports counts and Unique IDs only)', but G35 defines 'left off' (by capacity or the window) as 'named in exports today, rightly' — only 'left out' (by select()) is counts and Unique IDs. So for a schedule, flagged tasks that are kept but do not fit leave by NAME (lane, name, dates) in the deck's speaker notes, the PDF's page after the slide, the record's rows and the Excel export, and the operator answered ('Slack data only') believing they leave by count and Unique ID. The same left-off lines also say 'row N', which G48 forbids in a schedule's sentences.",
        "evidence": f"BY READING: {C}:73-77 (ruling 8's question text) against G35 {C}:455-457 ('\"Left out\" (by select()) and \"left off\" (by capacity or the window, named in exports today, rightly) stay distinct'); src/schedule_forensics/reports/pptx.py:1121-1137 left_off_text ('every row left off by name' -> speaker notes and the PDF page, wired at :1506 and :1862); src/schedule_forensics/reports/onepager.py:3354-3365 builds f\"{{i.lane}} · {{i.name}} ({{item_when(i)}}, row {{i.row}})\"; onepager.py:1727-1735 left_off_note ('still in the data and the Excel export'). G48 {C}:563-565. B11's census ({B}B11.md:25-34) reads the exports inside their containers but does not require a session whose slide leaves rows off.",
        "reproducer": "quoted lines above (not executed: no schedule document exists before B2)",
        "change": "Raise G49 and put one line to the operator: 'flagged tasks that do not fit the slide leave by name, lane and dates in the deck's notes, the PDF's extra page, the Excel export and the record — keep?'. Whatever the answer, B11's census session must include a schedule slide that leaves rows off (deck notes + PDF page) so 'row N' and the names are seen, and the left-off line says 'Unique ID N' for a schedule (G48)."
    },
    {
        "id": "SK2-03",
        "severity": "major",
        "claim": "On the Ctrl+C / SIGTERM way out, a private folder holding a copy of the schedule that could not be removed is kept quiet: main() discards what the bridge could not remove and prints only 'LODESTAR stopped.'. B7 makes stop() return the folders and makes only Quit's page name them (G33, G47 — whose 'main()'s own clean-up ... finds nothing left to do' is true only after Quit); no task makes main() say them, and __main__'s docstring ('...press Ctrl+C, or press Quit on the page, and LODESTAR stops — everything it held was in memory and is gone') stays false on that path, against _discard's rule 'a copy of the schedule left on disk is said, never kept quiet'.",
        "evidence": f"EXECUTED on the current tree (in-memory patches only): {M}p_ctrl_c_leftover.py — main(['--no-browser','--no-shortcut']) with a fake server raising KeyboardInterrupt, one live folder holding input.mpp, rmtree a no-op -> returned 0, printed '...LODESTAR stopped.', copy on disk True, folder named False: CONFIRMED. Control (removal works) -> copy gone, REFUTED (exit 1). BY READING: src/schedule_forensics/lodestar/__main__.py:162-173 (finally: mpp_bridge.stop() — return discarded); :5-6 (docstring); {B}B7.md:43-50 (tasks 3-4: Quit's page only), :58-60 (task 6 rewords the signal sentence only); {C}:557-562 (G47).",
        "reproducer": f"{M}p_ctrl_c_leftover.py (output {M}p_ctrl_c_leftover.out)",
        "change": "Add to B7: main() prints each folder stop() returns, in _discard's sentence (the folder's path and 'delete that folder by hand'), red first on the Ctrl+C path with rmtree a no-op; the docstring says 'is gone — unless a folder is named on the way out'. Say in the README that a closed console window (SIGHUP / CTRL_CLOSE) cannot print, and the next start's sweep() is then the remedy. Windows removal failure (a file still held open) is UNVERIFIED (Linux only here)."
    },
    {
        "id": "SK2-04",
        "severity": "minor",
        "claim": "G45(b) keeps the sheet door's int(float()) reading, so with FORMATS=(1,2,4) a record whose sheet says '4.9' is ACCEPTED as format 4 (and '2.5' as 2, today already), while the JSON door refuses 4.9 and 2.5 — against ruling 9's 'refuse every other number'. The two doors disagree on the same number.",
        "evidence": f"EXECUTED: {M}p_g45b.py on the pristine tree and with FORMATS patched in memory to (1,2,4): sheet '4.9' -> read as 4 -> ACCEPTED; sheet '2.5' -> read as 2 -> ACCEPTED (pristine too); json 4.9 / 2.5 -> refused; json 4.0 / sheet '4.0' -> ACCEPTED. G45(b) {C}:536-537 'pinned as found, not changed here'. (The patched sentence reads 'formats 1 and 2 and 4' — today's join, which B4 task 1 already fixes.)",
        "reproducer": f"{M}p_g45b.py (output {M}p_g45b.out)",
        "change": "In B4: refuse a format that is not a whole number at both doors (float(x).is_integer(), so '4.0' still reads as 4); or, if released-reader parity is wanted, put that exception to ruling 9 to the operator as one line rather than build it silently."
    },
    {
        "id": "SK2-05",
        "severity": "minor",
        "claim": "G35 forbids the schedule's Title, Subject, Author, Company and Manager in every carrier, but B2's and B5's red tests grep for the title only. Real converted files carry the others at project level, so a later reader change that holds one would ship green.",
        "evidence": "EXECUTED (tag presence and value LENGTHS only, no values printed): of 29 tracked MSPDI fixtures, Author is non-empty in EVM1/EVM2 and jacked_up_schedule_1/2/2_with_deadline; Company and Manager in Large_Test_File(2).mspdi.xml.gz and Hard_File_updated3(_24hr)/Hard_File_updated4_24h; Category in the same; every file has a project-level <Name>. The .mpp's \\x05SummaryInformation / \\x05DocumentSummaryInformation streams (present in all 29 tracked .mpp: p_ole2_dirs.out) are where MPXJ takes them from. schedule_read.Schedule holds only `title` today (by reading).",
        "reproducer": f"{M}p_ole2_dirs.out; the tag census command is in this session's transcript (python over git ls-files 'tests/fixtures/*.xml*')",
        "change": "B2's `test_no_left_out_name_and_no_title_of_the_file_enters_the_document` and B5's census use a fixture with sentinel values in Title, Subject, Author, Company, Manager, Category and the project <Name>, each grepped in every carrier."
    },
    {
        "id": "SK2-06",
        "severity": "minor",
        "claim": "G36 says the digest is 'never in a record, export or sentence', but no planned test greps the carriers for it, and `schedule_digest` keeps the default repr (only `schedule` is repr=False).",
        "evidence": f"BY READING: {C}:468-473 (G36); {B}B5.md:35 (only the LibreOffice witness blanks it); {B}B5.md:54-57 (census greps names and the title). No generic serializer exists today (grep for asdict/vars/__dict__ over lodestar/, web/lodestar*, web/onepager*, session_payload.py, pptx.py: none), so this is insurance, not a live leak.",
        "reproducer": "quoted lines",
        "change": "Add the session's digests to B5's census (red under a mutant that writes the digest into the record); field(repr=False) on schedule_digest too."
    },
    {
        "id": "SK2-07",
        "severity": "minor",
        "claim": "In a mixed pair (an Excel list beside a schedule that holds a target), B9 refuses the `target` action WITH THE REASON — including the empty value that clears it — while G39 keeps the state, so the schedule side's slack values, the target (and, per SK2-01, its name) leave in every export from a section the page shows disabled, and the operator cannot remove them without reloading a schedule.",
        "evidence": f"BY READING: {B}B9.md:33-38 (task 3); G39 {C}:504-509 ('keeps the state in the remaining schedule document ... with that side's own values in its column and its record').",
        "reproducer": "quoted lines",
        "change": "Let an EMPTY target clear the state in any pair (refuse only a set), or adopt G39's own alternative (the target is cleared when a slot stops being a schedule)."
    },
    {
        "id": "SK2-08",
        "severity": "minor",
        "claim": "G46(e) sends every OLE2 file that is not Workbook/Book/EncryptedPackage to the bridge, which writes it to disk as input.mpp and starts a JVM before anything refuses it. The safe direction is available and concrete: an allow-list on the root \\x01CompObj ProgID — the MSProject.MPP8/9/12/14, MPT8/9/12/14 and GLOBAL9/12/14 strings that the vendored MPXJ MPPReader itself accepts; every tracked .mpp carries MSProject.MPP14.",
        "evidence": f"EXECUTED: a LibreOffice-made .doc ({M}neg/note.doc: OLE2, root WordDocument/1Table, CompObj 'Word.Document.8') through today's mpp_bridge.convert with TMPDIR in scratch -> written as input.mpp (9,216 bytes) in lodestar-mpp-ka3xzps7, JVM ran, refused 'did not recognise note.doc as an MS Project schedule', folder removed ({M}p_doc_to_bridge.out). {M}p_ole2_dirs.py: all 29 tracked OLE2 .mpp have root entries '   114','   214','Props14',CompObj,summary streams and CompObj ProgIDs ['MSProject.MPP14','MSProject.Project.9','Microsoft.Project 16.0']; the .xls made here has 'Workbook'. The accepted ProgIDs were read out of tools/mpxj/lib's MPPReader.class. G46(e) {C}:549-550.",
        "reproducer": f"{M}p_doc_to_bridge.py, {M}p_ole2_dirs.py (outputs .out beside them)",
        "change": "B8: route an OLE2 file to the bridge only when its root CompObj names an MS Project ProgID; refuse any other OLE2 by name with nothing written ('a Word document, not a schedule' where the ProgID says so). B8's UNVERIFIED '.doc/.ppt/.msg: none here' can be settled with soffice on this machine (.msg excepted)."
    },
    {
        "id": "SK2-09",
        "severity": "minor",
        "claim": "G46(g)/B8 task 5 takes the non-blocking gate before ANY list-route body is read, so while one schedule upload converts (up to CONVERT_TIMEOUT_S = 180 s) every other list upload is refused unread — including the ask's own mixed case (an Excel list dropped on CURRENT while PRIOR's .mpp converts); the studio does not serialise drops (upload() has no in-flight guard). A client trickling its body holds the gate up to BODY_DEADLINE_S = 60 s, where server.py's docstring promises such a client 'holds up only itself'.",
        "evidence": f"BY READING: {B}B8.md:60-64 (task 5; it asks only to 'say what it costs'); G46(g) {C}:554-556; src/schedule_forensics/web/static/lodestar_studio.js:70-84 (upload) and :342-356 (drop handler); src/schedule_forensics/lodestar/server.py:15-18. Tested and DROPPED: the hypothesis that a refusal sent unread is lost to a client still sending its body (Linux RST) — {M}p_unread_refusal.py got the 413 in 10 of 10 runs on loopback (REFUTED); a real browser remains UNVERIFIED.",
        "reproducer": f"quoted lines; {M}p_unread_refusal.py (refuted sub-claim)",
        "change": "Cheaper reading: take the gate before the body only when Content-Length exceeds today's UPLOAD_BODY_CAP (only a schedule, or an over-size workbook about to be refused, can be that large); a smaller body is read as today and takes the gate only once the sniff says schedule — today's memory bound for small bodies, one large body at a time. Or make the studio queue a second drop while one is busy."
    },
    {
        "id": "SK2-10",
        "severity": "minor",
        "claim": "G46(a) calls the product importer's silent garbling of a mark-less UTF-16 file a PRODUCT defect 'reported to the operator separately', but no stage (B0-B11, C, D2, E, F) owns that report, so a Law-2 defect in the product can go unreported.",
        "evidence": f"BY READING: {C}:543-545; grep for 'utf-16' / 'reported to the operator' over the contract, STAGE-B-PLAN.md, PLAN-COMMON.md and every brief finds only G46(a), G31's history lines and B8's probe reference; the stage-F list ({C}:768 ff.) does not carry it.",
        "reproducer": "quoted lines",
        "change": "Give the report an owner (stage F's close-out list, or the lead now as one line to the operator, citing M2's probe_s19.py)."
    },
    {
        "id": "SK2-11",
        "severity": "minor",
        "claim": "The G38-G48 header says each reading is 'the operator's to rule on', but G43, G44 and G47 say 'the lead's to confirm'; and most of the eleven are technical (G40 zero sign, G42, G44 widths, G46 intake edges, G48 wording) — sending them all to the operator spends his attention where only G38 (what leaves), G39 (what leaves from a mixed pair) and G45(b) (an exception to ruling 9) are his.",
        "evidence": f"BY READING: {C}:491-493 (header) against :525 (G43), :530 (G44), :557 (G47).",
        "reproducer": "quoted lines",
        "change": "Mark each G38-G48 'operator' or 'lead' explicitly; send the operator G38's name question (SK2-01), G39 (SK2-07), G45(b) (SK2-04) and G49 (SK2-02) only."
    },
    {
        "id": "SK2-12",
        "severity": "minor",
        "claim": "One stale version name is left in the plan set: STAGE-RULES.md line 1 says 'LODESTAR 2.4' for the 2.5.0 unit (the folder name lodestar-2.4-build is the same staleness, a path). No other stale '2.3' / 'format 3' / '2.4': the contract's 2.4.0 mentions are the released reader and #744 (correct), web/lodestar_shell.py::VERSION '2.4.0' is stage F's (named in the contract), and the tree's 'format 3; this program reads formats 1 and 2' pins are released sentences B4 moves by name (B4.md:84-89).",
        "evidence": f"EXECUTED grep over {C}, STAGE-RULES.md, STAGE-B-PLAN.md, PLAN-COMMON.md, every brief, and src/ + tests/reports + tests/lodestar for 'LODESTAR 2.4', '2.4.0', 'format 3', '2.3 unit', 'LODESTAR 2.3', 'formats 1 and 2'.",
        "reproducer": "head -1 docs/STATE/lodestar-2.4-build/STAGE-RULES.md",
        "change": "Retitle STAGE-RULES.md 'LODESTAR 2.5'; leave the folder name (a working folder deleted at close-out) and say so."
    },
    {
        "id": "SK2-13",
        "severity": "minor",
        "claim": "B7's output watch (task 2) does not forbid a watcher thread — G31's 'no worker thread, so no default threading.excepthook traceback quoting content' — and its red test need not assert that the private folder is removed (or remembered, G47) after the watch stops the converter.",
        "evidence": f"BY READING: {B}B7.md:40-42 (task 2), :66-67 (the red test's name only); G31 {C}:376-381; mpp_bridge._run_converter uses proc.communicate(timeout=CONVERT_TIMEOUT_S) today.",
        "reproducer": "quoted lines",
        "change": "B7: poll on the calling thread (communicate() with a short timeout in a loop, checking converted.xml's size), and assert in the red test that the folder is gone after the watch-stop (and named by stop() under a no-op rmtree)."
    },
    {
        "id": "SK2-14",
        "severity": "minor",
        "claim": "Memory still UNVERIFIED, and who measures it: B8 measures peak RSS of a 64 MB upload and what 64 MiB of .mpp costs on disk and in the JVM heap; B10 measures 60 re-uploads of the 23 MB MSPDI (2 alive), one crafted file at each cap, the caps' values and Quit's wait. NOBODY measures (a) the four-schedule bound in BYTES at the caps (four schedules each at the task/element cap alive at once), or (b) the risks and restore routes, which B8 leaves ungated: concurrent 20 MiB bodies, each about 13x in the email parser (server.py's own comment), read and parsed outside the lock (pre-existing in 2.4.0).",
        "evidence": f"BY READING: {B}B8.md:60-64 ('The risks and restore routes never take it'); {B}B10.md:24-46, :66-72; {C}:468-480 (G36 'Stage B measures (UNVERIFIED)'); server.py MAX_UPLOAD_BYTES comment.",
        "reproducer": "quoted lines",
        "change": "Add to B10's Part 3: RSS with four distinct schedules alive at the proposed caps; and either bound concurrent risks/restore bodies (the same gate, blocking) or measure N concurrent 20 MiB restores and state the figure."
    },
]
assert len({f["id"] for f in F}) == len(F)
for f in F:
    assert set(f) == {"id", "severity", "claim", "evidence", "reproducer", "change"}, f["id"]
    assert f["severity"] in ("blocker", "major", "minor"), f["id"]
out = "/tmp/claude-0/s/681654402863/scratchpad/attack/SK2.json"
with open(out, "w", encoding="utf-8") as fh:
    json.dump(F, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
from collections import Counter
print(out, Counter(f["severity"] for f in F))
```
