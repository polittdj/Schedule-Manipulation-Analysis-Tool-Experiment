import sys, time
from pathlib import Path
from schedule_forensics.lodestar import mpp_bridge as B
out = Path(sys.argv[1])
for src in sys.argv[2:]:
    p = Path(src); t0 = time.time()
    xml = B.convert(p.read_bytes(), p.name)
    dest = out / (p.stem.replace(" ", "_") + ".xml"); dest.write_bytes(xml)
    print(f"{time.time()-t0:.1f}s {p.name} ({p.stat().st_size:,} B) -> {dest.name} ({len(xml):,} B)", flush=True)
