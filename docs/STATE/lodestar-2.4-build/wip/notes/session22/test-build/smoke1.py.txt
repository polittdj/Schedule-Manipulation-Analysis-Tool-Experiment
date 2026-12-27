"""Lead A190: run test-1 checklist lines through the TEST pyz's own server (std-lib only)."""
import io, re, sys, zipfile, urllib.request, urllib.parse, http.cookiejar
BASE = "http://127.0.0.1:8765"
cj = http.cookiejar.CookieJar()
class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj), NoRedir)
def post(path, **f):
    try: r = op.open(BASE + path, urllib.parse.urlencode(f).encode())
    except urllib.error.HTTPError as e: r = e
    return r.status, r.headers.get("Location")
def get(path): return op.open(BASE + path).read()
def pptx_text(b):
    z = zipfile.ZipFile(io.BytesIO(b)); return "".join(z.read(n).decode("utf-8","replace") for n in z.namelist() if n.endswith(".xml"))
def xlsx_text(b):
    z = zipfile.ZipFile(io.BytesIO(b)); return "".join(z.read(n).decode("utf-8","replace") for n in z.namelist() if n.endswith(".xml"))
ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)
print(post("/onepager/example"))
p0 = pptx_text(get("/export/pptx/onepager"))
check("default export: no dash, no format-6 colours", 'prstDash val="dash"' not in p0)
# colours
print(post("/onepager/colours", action="apply", lane1="Flight Manifests", colour1="Rose", lane2="Dallas", colour2="", lane3="Crew Life", colour3=""))
p1 = pptx_text(get("/export/pptx/onepager"))
check("Rose (A0334F) reaches the PowerPoint", "A0334F" in p1.upper())
page = get("/onepager").decode()
check("page offers Default (Blue) for lane 1 after choice? select shows Rose", 'value="Rose" selected' in page)
# hand items
print(post("/onepager/manual", action="add", name="Hand milestone X", kind="milestone", start="2027-06-01", finish="", lane="", newlane="Brand New Lane"))
print(post("/onepager/manual", action="add", name="Hand task Y", kind="task", start="2026-03-01", finish="2026-04-15", lane="Dallas", newlane=""))
p2 = pptx_text(get("/export/pptx/onepager"))
check("hand items dashed in PowerPoint", 'prstDash val="dash"' in p2)
check("legend says Added by hand", "Added by hand (dashed outline)" in p2)
x2 = xlsx_text(get("/export/xlsx/onepager"))
check("Excel says Added by hand", "Added by hand" in x2)
pdf2 = get("/export/pdf/onepager")
check("PDF exports", pdf2[:5] == b"%PDF-")
page = get("/onepager").decode()
lanes = re.findall(r'id=lsColour\d+>([^<]+)</label>', page)
check("new swimlane lands last: %s" % lanes, lanes and lanes[-1] == "Brand New Lane")
# mark off
print(post("/onepager/manual", action="mark", mark="off"))
p3 = pptx_text(get("/export/pptx/onepager"))
check("mark off: no dash, no legend entry", 'prstDash val="dash"' not in p3 and "Added by hand (dashed outline)" not in p3)
x3 = xlsx_text(get("/export/xlsx/onepager"))
check("mark off: Excel still says Added by hand", "Added by hand" in x3)
print(post("/onepager/manual", action="mark", mark="on"))
# refusals
s, loc = post("/onepager/manual", action="add", name="", kind="task", start="2026-03-01", finish="2026-04-15", lane="Dallas", newlane="")
page = get("/onepager").decode()
check("empty name refused, Nothing changed", "Nothing changed" in page)
# restore round-trip
pptx = get("/export/pptx/onepager")
print(post("/onepager/clear"))
page = get("/onepager").decode()
check("clear removes hand items", "Hand task Y" not in page)
bnd = "----smoke"
body = (f"--{bnd}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"t.pptx\"\r\nContent-Type: application/octet-stream\r\n\r\n").encode() + pptx + f"\r\n--{bnd}--\r\n".encode()
req = urllib.request.Request(BASE + "/onepager/restore/upload", body, {"Content-Type": f"multipart/form-data; boundary={bnd}"})
try: r = op.open(req); st = r.status
except urllib.error.HTTPError as e: st = e.status
print("restore", st)
page = get("/onepager").decode()
check("restore brings back hand items and Rose", "Hand task Y" in page and "Hand milestone X" in page and 'value="Rose" selected' in page)
# undo
print(post("/onepager/manual", action="add", name="Undo me", kind="milestone", start="2026-05-05", finish="", lane="Dallas", newlane=""))
print(post("/undo", next="/onepager"))
check("undo removes the last hand item", "Undo me" not in get("/onepager").decode())
print("ALL PASS" if ok else "SOME FAILED")
