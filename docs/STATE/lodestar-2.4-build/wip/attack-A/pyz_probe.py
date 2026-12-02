import sys, os
arch = sys.argv[1]
sys.path.insert(0, arch)
from schedule_forensics.lodestar import mpp_bridge as B
cap = B.capability()
print("python", sys.version.split()[0], "| module file:", B.__file__.replace(os.path.dirname(arch), "<folder>"))
print("available:", cap.available, "| java:", cap.java, "| mpxj:", cap.mpxj)
print("reason:", cap.reason[:230])
foreign = sorted(m for m in sys.modules if m.split(".")[0] in {"pydantic", "fastapi", "uvicorn", "jinja2", "openpyxl"})
print("third-party modules loaded:", foreign)
if len(sys.argv) > 2 and cap.available:
    data = open(sys.argv[2], "rb").read()
    out = B.convert(data, os.path.basename(sys.argv[2]))
    from schedule_forensics.reports import schedule_read as R, schedule_slack as S
    sch = R.read_mspdi(out, "x")
    print("converted bytes:", len(out), "| tasks:", len(sch.tasks), "links:", len(sch.links), "text fields:", len(R.text_fields(sch)), "flag fields:", len(R.flag_fields(sch)))
    open(sys.argv[3], "wb").write(out)
