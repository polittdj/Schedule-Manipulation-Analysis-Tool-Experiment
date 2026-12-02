import os, sys, tempfile
from pathlib import Path
from schedule_forensics.lodestar import mpp_bridge as B
V = Path(sys.argv[1]); mode = sys.argv[2]
priv = V / "tmp-private"; other = V / "tmp-other"
for d in (priv, other):
    d.mkdir(exist_ok=True)
    for c in d.iterdir():
        import shutil; shutil.rmtree(c, ignore_errors=True) if c.is_dir() else c.unlink()
os.environ["TMPDIR"] = str(priv)
if mode == "tool":
    os.environ["JAVA_TOOL_OPTIONS"] = os.environ.get("JAVA_TOOL_OPTIONS", "") + f" -Djava.io.tmpdir={other}"
elif mode == "jdk":
    os.environ["JDK_JAVA_OPTIONS"] = f"-Djava.io.tmpdir={other}"
bad = bytes.fromhex("d0cf11e0a1b11ae1") + os.urandom(4096)
try:
    B.convert(bad, "garbage.mpp"); print(mode, "RETURNED")
except B.BridgeError as e:
    print(f"[{mode}] refused: {str(e)[:150]}")
print(f"[{mode}] private TMPDIR now holds: {sorted(p.name for p in priv.iterdir())} | the OTHER folder named by the option holds: {sorted(p.name for p in other.iterdir())}")
