"""Stage V attack 6 (part 2): hanging -version, hanging converter, the private directory's modes,
and what stays on disk when LODESTAR ITSELF is interrupted / terminated / killed mid-conversion."""
from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from pathlib import Path

V = Path("/tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/1eaa49fa-a386-5323-a882-02cf8bd1bf72/scratchpad/build/V")
FAKE = str(V / "fake" / "java")
TMPW = V / "tmpw"
for stale in TMPW.iterdir():
    subprocess.run(["/bin/rm", "-rf", str(stale)], check=False)
os.environ["TMPDIR"] = str(TMPW)

from schedule_forensics.lodestar import mpp_bridge as B  # noqa: E402

empty = V / "emptyroot"
empty.mkdir(exist_ok=True)
B._POSIX_ROOT = empty
os.environ["PATH"] = "/nonexistent-bin"
for var in ("JAVA_HOME", "SF_JAVA", "_JAVA_OPTIONS"):
    os.environ.pop(var, None)
os.environ["LODESTAR_JAVA"] = FAKE
OLE = bytes.fromhex("d0cf11e0a1b11ae1") + b"\0" * 2048


def leftovers() -> list[str]:
    out = []
    for p in sorted(TMPW.iterdir()):
        out.append(p.name + "/{" + ",".join(sorted(c.name for c in p.iterdir())) + "}" if p.is_dir() else p.name)
    return out


print("== 6b a hanging java -version (VERSION_TIMEOUT_S patched 20 -> 2 in memory) ==")
B.VERSION_TIMEOUT_S = 2
os.environ["FAKE_VERSION_MODE"] = "hang"
t0 = time.perf_counter()
cap = B.capability()
print(f"  {time.perf_counter() - t0:.2f}s available={cap.available}\n  reason={cap.reason!r}")
os.environ.pop("FAKE_VERSION_MODE")
os.environ["FAKE_BANNER"] = 'openjdk version "21.0.4" 2024-07-16\\n'

print("== 6c' what the JVM sees: modes of the private directory and its files ==")
os.environ["FAKE_CWD_OUT"] = str(V / "cwd.txt")
os.environ["FAKE_MODE"] = "ok"
B.convert(OLE, "plan.mpp")
print("   ", (V / "cwd.txt").read_text().replace("\n", "\n    "))
os.environ.pop("FAKE_CWD_OUT")

print("== 6f a hanging converter (CONVERT_TIMEOUT_S patched 180 -> 2): what remains ==")
B.CONVERT_TIMEOUT_S = 2
os.environ["FAKE_MODE"] = "hang"
os.environ["FAKE_SLEEP"] = "6"
os.environ["FAKE_PID_OUT"] = str(V / "fake.pid")
t0 = time.perf_counter()
try:
    B.convert(OLE, "plan.mpp")
    msg = "RETURNED (no refusal!)"
except B.BridgeError as exc:
    msg = str(exc)
pid = int((V / "fake.pid").read_text())
alive = os.path.exists(f"/proc/{pid}")
print(f"  {time.perf_counter() - t0:.2f}s -> {msg!r}")
print(f"  leftovers after the timeout: {leftovers()}   fake JVM pid {pid} alive: {alive}")

print("== 6i LODESTAR itself is signalled while the converter runs ==")
child_code = f"""
import os, sys
os.environ['TMPDIR'] = {str(TMPW)!r}
from pathlib import Path
from schedule_forensics.lodestar import mpp_bridge as B
B._POSIX_ROOT = Path({str(empty)!r})
try:
    B.convert(bytes.fromhex('d0cf11e0a1b11ae1') + b'\\0' * 2048, 'plan.mpp')
    print('child: returned')
except BaseException as exc:
    print('child:', type(exc).__name__)
    raise
"""
for signame in ("SIGINT", "SIGTERM", "SIGKILL"):
    for stale in TMPW.iterdir():
        subprocess.run(["/bin/rm", "-rf", str(stale)], check=False)
    (V / "fake.pid").unlink(missing_ok=True)
    env = dict(os.environ, FAKE_MODE="hang", FAKE_SLEEP="5", FAKE_PID_OUT=str(V / "fake.pid"))
    child = subprocess.Popen([sys.executable, "-c", child_code], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    for _ in range(100):
        if (V / "fake.pid").exists() and (V / "fake.pid").read_text().strip():
            break
        time.sleep(0.05)
    time.sleep(0.3)
    during = leftovers()
    child.send_signal(getattr(signal, signame))
    out, err = child.communicate(timeout=20)
    jvm = int((V / "fake.pid").read_text())
    time.sleep(0.3)
    right_after = leftovers()
    orphan = os.path.exists(f"/proc/{jvm}")
    time.sleep(6)  # the fake JVM would have finished by now
    later = leftovers()
    print(f"  {signame}: python exit={child.returncode} said={out.decode().strip()!r}")
    print(f"     during the conversion : {during}")
    print(f"     right after the signal: {right_after}   converter process still running: {orphan}")
    print(f"     6 s later             : {later}")
for stale in TMPW.iterdir():
    subprocess.run(["/bin/rm", "-rf", str(stale)], check=False)
print("  (scratch TMPDIR cleaned)")
