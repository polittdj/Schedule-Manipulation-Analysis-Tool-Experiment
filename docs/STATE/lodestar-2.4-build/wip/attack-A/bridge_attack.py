"""Stage V attack 6 (part 1): the bridge with a FAKE JVM - version strings, a hanging -version,
argv and file-name injection, the private directory's permissions, stderr content in messages,
what remains after a timeout. In-memory patches only; the repository is not touched."""
from __future__ import annotations

import os
import stat
import sys
import tempfile
import time
from pathlib import Path

V = Path("/tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/1eaa49fa-a386-5323-a882-02cf8bd1bf72/scratchpad/build/V")
FAKE = str(V / "fake" / "java")
TMPW = V / "tmpw"
os.environ["TMPDIR"] = str(TMPW)
tempfile.tempdir = None

from schedule_forensics.lodestar import mpp_bridge as B  # noqa: E402

# isolate: no real Java reachable except through the pin
empty = V / "emptyroot"
empty.mkdir(exist_ok=True)
B._POSIX_ROOT = empty
os.environ["PATH"] = "/nonexistent-bin"
os.environ.pop("JAVA_HOME", None)
os.environ.pop("SF_JAVA", None)
os.environ["LODESTAR_JAVA"] = FAKE
OLE = bytes.fromhex("d0cf11e0a1b11ae1") + b"\0" * 2048
CANARY = "ZQXCANARY7781"
findings: list[str] = []


def leftovers() -> list[str]:
    return sorted(p.name for p in TMPW.iterdir())


print("== 6a version strings (fake java, nothing else reachable) ==")
for label, banner, expect in (
    ("java 8", 'java version "1.8.0_292"\\nJava(TM) SE Runtime Environment (build 1.8.0_292-b10)\\n', False),
    ("java 9", 'java version "9"\\n', False),
    ("java 11", 'openjdk version "11.0.20" 2023-07-18\\n', False),
    ("java 16", 'openjdk version "16.0.2" 2021-07-20\\n', False),
    ("java 17", 'openjdk version "17.0.8" 2023-07-18\\n', True),
    ("java 17 bare", 'openjdk version "17" 2021-09-14\\n', True),
    ("java 21", 'openjdk version "21.0.13.1" 2026-11-17\\n', True),
    ("java 22-ea", 'openjdk version "22-ea" 2024-03-19\\n', True),
    ("java 1.17 (nonsense)", 'openjdk version "1.17.0"\\n', True),
    ("picked-up line with digits first", 'Picked up JAVA_TOOL_OPTIONS: -Dx="21" version "21.0.1"\\nopenjdk version "11.0.20" 2023-07-18\\n', False),
    ("picked-up + _JAVA_OPTIONS then 21", 'Picked up JAVA_TOOL_OPTIONS: -Dfoo=bar\\nPicked up _JAVA_OPTIONS: -XX:+X\\nopenjdk version "21.0.4" 2024-07-16\\n', True),
    ("no version at all", 'hello world\\n', False),
    ("empty banner", '', False),
    ("version 0", 'java version "0"\\n', False),
    ("huge version", 'java version "99999999999999999999.1"\\n', True),
    ("CRLF banner", 'openjdk version "17.0.8" 2023-07-18\\r\\nOpenJDK Runtime\\r\\n', True),
    ("indented banner", '   openjdk version "17.0.8"\\n', True),
    ("two-word vendor line 'IBM J9 version \"8\"' then real", 'IBM J9 version "8"\\nopenjdk version "17.0.1"\\n', False),
):
    os.environ["FAKE_BANNER"] = banner
    os.environ.pop("FAKE_VERSION_MODE", None)
    cap = B.capability()
    ok = cap.available is expect
    print(f"  {'ok ' if ok else 'XXX'} {label:42s} available={cap.available} reason={cap.reason[:110]!r}")
    if not ok:
        findings.append(f"version '{label}': available={cap.available}, expected {expect}")
    if not cap.available and (CANARY in cap.reason):
        findings.append("canary in capability reason")

print("== 6b a hanging java -version (timeout patched to 2 s in memory) ==")
B.VERSION_TIMEOUT_S = 2
os.environ["FAKE_VERSION_MODE"] = "hang"
t0 = time.perf_counter()
cap = B.capability()
dt_ = time.perf_counter() - t0
print(f"  {dt_:.2f}s available={cap.available} reason={cap.reason[:150]!r}")
if cap.available or dt_ > 5:
    findings.append(f"hanging -version: available={cap.available} after {dt_:.1f}s")
os.environ.pop("FAKE_VERSION_MODE")
os.environ["FAKE_BANNER"] = 'openjdk version "21.0.4" 2024-07-16\\n'

print("== 6c argv / file-name injection, the private directory ==")
argv_out = V / "argv.txt"
cwd_out = V / "cwd.txt"
os.environ["FAKE_ARGV_OUT"] = str(argv_out)
os.environ["FAKE_CWD_OUT"] = str(cwd_out)
os.environ["FAKE_MODE"] = "ok"
hostile = [
    "plan.mpp",
    "-Djava.io.tmpdir=/tmp/evil.mpp",
    "--server",
    "x.mpp; touch " + str(V / "PWNED"),
    "$(touch " + str(V / "PWNED2") + ").mpp",
    "`id`.mpp",
    "../../../../etc/passwd",
    "C:\\Users\\op\\secret plan.mpp",
    "a\nb\tc\x00d\x1b[31mred.mpp",
    "\u202egnp.mpp",
    "x" * 500 + ".mpp",
    "",
    "<script>alert(1)</script>.mpp",
    "-cp", "@argfile",
]
for name in hostile:
    for f in (argv_out, cwd_out):
        f.unlink(missing_ok=True)
    try:
        out = B.convert(OLE, name)
        res = f"returned {len(out)} bytes"
    except B.BridgeError as exc:
        res = f"BridgeError: {exc}"
    argv = argv_out.read_text().splitlines() if argv_out.exists() else []
    injected = [a for a in argv if name and (name in a or (len(name) > 3 and name[:20] in a))]
    fixed = argv[-2:] if argv else []
    names_ok = [Path(a).name for a in fixed] == ["input.mpp", "converted.xml"]
    print(f"  name={name[:40]!r:45s} -> {res[:50]} | argv n={len(argv)} last2={[Path(a).name for a in fixed]} injected={injected}")
    if injected or not names_ok or len(argv) != 7 - 0 and len(argv) != 7:
        findings.append(f"argv for name {name!r}: n={len(argv)} {argv}")
print("  full argv of the last run:", argv)
print("  the JVM saw (cwd / listing / modes):\n   ", cwd_out.read_text().replace("\n", "\n    ")[:900])
for marker in ("PWNED", "PWNED2"):
    if (V / marker).exists():
        findings.append(f"shell injection: {marker} created")
print("  leftovers in TMPDIR after 15 conversions:", leftovers())
if leftovers():
    findings.append(f"leftovers after successful conversions: {leftovers()}")

print("== 6d _shown(): what of a hostile name reaches a message ==")
for name in hostile:
    os.environ["FAKE_MODE"] = "nothing"
    try:
        B.convert(OLE, name)
    except B.BridgeError as exc:
        msg = str(exc)
        ctrl = [ch for ch in msg if not ch.isprintable()]
        print(f"  {name[:30]!r:34s} -> {msg[:105]!r}{' CONTROL-CHARS' if ctrl else ''}")
        if ctrl:
            findings.append(f"control characters in a message for name {name!r}")

print("== 6e stderr content in messages (fake JVM fails) ==")
os.environ["FAKE_MODE"] = "fail"
for label, stderr, code in (
    ("message quotes content", f'Exception in thread "main" java.lang.IllegalStateException: bad task {CANARY} in row 7\\n\\tat org.mpxj.X.read(X.java:1)\\n', 1),
    ("caused-by with content", f'Exception in thread "main" java.lang.RuntimeException: wrapper\\nCaused by: org.mpxj.MPXJException: {CANARY}\\n\\tat a.B.c(B.java)\\n', 1),
    ("MPXJ fixed phrase", 'Exception in thread "main" org.mpxj.MPXJException: Invalid file format\\n\\tat a.B.c(B.java)\\n', 1),
    ("password phrase", 'Exception in thread "main" org.mpxj.MPXJException: File is password protected\\n', 1),
    ("phrase + trailing content", f'Exception in thread "main" org.mpxj.MPXJException: Invalid file format {CANARY}\\n', 1),
    ("exit 2", f'unsupported {CANARY}\\n', 2),
    ("OOM", 'Exception in thread "main" java.lang.OutOfMemoryError: Java heap space\\n', 1),
    ("class version", 'Error: LinkageError occurred while loading main class MpxjToMspdi\\n\\tjava.lang.UnsupportedClassVersionError: MpxjToMspdi has been compiled by a more recent version\\n', 1),
    ("INDENTED DOTTED TOKEN from a multi-line message", f'Exception in thread "main" java.lang.IllegalArgumentException: cannot read task named\\n   acme.secret.{CANARY}\\n\\tat org.mpxj.X.read(X.java:1)\\n', 1),
    ("indented dotted token with colon text", f'Exception in thread "main" java.lang.IllegalArgumentException: x\\n\\tproject.codename.Falcon{CANARY}: budget 4,000,000\\n', 1),
    ("class-looking token inside 'Exception in thread' name", f'Exception in thread "{CANARY}" secret.codename.{CANARY}Plan: text\\n', 1),
    ("no stderr at all", '', 1),
    ("negative-ish exit 255", 'boom\\n', 255),
    ("stderr 5 MB of content", (CANARY + " ") * 10 + "\\n", 1),
):
    os.environ["FAKE_STDERR"] = stderr
    os.environ["FAKE_EXIT"] = str(code)
    try:
        B.convert(OLE, "plan.mpp")
        msg = "RETURNED"
    except B.BridgeError as exc:
        msg = str(exc)
    leak = CANARY in msg
    print(f"  {'LEAK' if leak else 'ok  '} {label:50s} -> {msg[:150]!r}")
    if leak:
        findings.append(f"stderr content in a message [{label}]: {msg[:200]}")
os.environ["FAKE_MODE"] = "failbytes"
try:
    B.convert(OLE, "plan.mpp")
except B.BridgeError as exc:
    print(f"  ok   undecodable bytes on stderr -> {str(exc)[:120]!r}")
except Exception as exc:  # noqa: BLE001
    findings.append(f"undecodable stderr crashes: {type(exc).__name__}")
    print("  XXX undecodable stderr:", type(exc).__name__, exc)
for mode in ("empty", "nothing"):
    os.environ["FAKE_MODE"] = mode
    try:
        B.convert(OLE, "plan.mpp")
        findings.append(f"mode {mode}: returned instead of refusing")
    except B.BridgeError as exc:
        print(f"  ok   converter exit 0, output {mode} -> {str(exc)[:110]!r}")
print("  leftovers in TMPDIR after the failures:", leftovers())
if leftovers():
    findings.append(f"leftovers after failures: {leftovers()}")

print("== 6f a hanging converter (timeout patched to 2 s): what remains ==")
B.CONVERT_TIMEOUT_S = 2
os.environ["FAKE_MODE"] = "hang"
os.environ["FAKE_SLEEP"] = "6"
t0 = time.perf_counter()
try:
    B.convert(OLE, "plan.mpp")
    msg = "RETURNED"
except B.BridgeError as exc:
    msg = str(exc)
print(f"  {time.perf_counter() - t0:.2f}s -> {msg[:140]!r}")
print("  leftovers in TMPDIR after the timeout:", leftovers())
if leftovers():
    findings.append(f"leftovers after a timeout: {leftovers()}")

print("== 6g refusals before any JVM ==")
for label, data in (("not OLE2", b"<Project/>"), ("empty", b""), ("zip", b"PK\x03\x04")):
    argv_out.unlink(missing_ok=True)
    try:
        B.convert(data, f"{CANARY}.mpp")
        findings.append(f"{label}: converted")
    except B.BridgeError as exc:
        print(f"  ok   {label:10s} -> {str(exc)[:120]!r} (JVM started: {argv_out.exists()})")
        if argv_out.exists():
            findings.append(f"{label}: a JVM was started")
os.environ["_JAVA_OPTIONS"] = "-Djava.io.tmpdir=/tmp/elsewhere"
try:
    B.convert(OLE, "plan.mpp")
    findings.append("_JAVA_OPTIONS tmpdir: converted")
except B.BridgeError as exc:
    print(f"  ok   _JAVA_OPTIONS sets java.io.tmpdir -> {str(exc)[:130]!r}")
os.environ.pop("_JAVA_OPTIONS")

print("== 6h pins ==")
os.environ["LODESTAR_MPXJ"] = str(V / "no-such-mpxj")
cap = B.capability()
print(f"  LODESTAR_MPXJ wrong -> available={cap.available} {cap.reason[:120]!r}")
if cap.available:
    findings.append("a wrong LODESTAR_MPXJ pin was passed over")
os.environ.pop("LODESTAR_MPXJ")
os.environ["LODESTAR_JAVA"] = str(V / "no-such-java")
cap = B.capability()
print(f"  LODESTAR_JAVA names nothing -> available={cap.available} {cap.reason[:140]!r}")

print("\nFINDINGS:", len(findings))
for f in findings:
    print("  -", f[:400])
