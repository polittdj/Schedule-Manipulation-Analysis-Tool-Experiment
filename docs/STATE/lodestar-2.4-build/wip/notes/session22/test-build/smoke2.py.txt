"""Lead A190: a .mpp Timeline through the test pyz's own intake; a hand item survives a re-map."""
import re, sys, urllib.request, urllib.parse, http.cookiejar
BASE="http://127.0.0.1:8765"
class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k): return None
op=urllib.request.build_opener(NoRedir)
def post(path, **f):
    try: r=op.open(BASE+path, urllib.parse.urlencode(f).encode())
    except urllib.error.HTTPError as e: r=e
    return r.status, r.headers.get("Location")
def get(p): return op.open(BASE+p).read().decode()
def upload(path, fname, data, **fields):
    b="----s2"; parts=[]
    for k,v in fields.items(): parts.append(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
    parts.append(f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{fname}\"\r\nContent-Type: application/octet-stream\r\n\r\n".encode()+data+b"\r\n")
    parts.append(f"--{b}--\r\n".encode())
    req=urllib.request.Request(BASE+path,b"".join(parts),{"Content-Type":f"multipart/form-data; boundary={b}"})
    try: r=op.open(req); return r.status
    except urllib.error.HTTPError as e: return e.status
print(post("/onepager/clear"))
print("upload", upload("/onepager/upload","Large_Test_File.mpp",open(sys.argv[1],"rb").read()))
h=get("/onepager")
lane=re.search(r'<select name="lane" id=lsLane.*?</select>',h,re.S).group(0)
inc=re.search(r'<select name="include" id=lsInclude.*?</select>',h,re.S).group(0)
opt=lambda sel: re.findall(r'<option value="([^"]+)"[^>]*>([^<]+)</option>',sel)
lo, io_ = opt(lane), opt(inc)
lv=[v for v,t in lo if 'Text9' in t] or [lo[0][0]]
iv=[v for v,t in io_ if 'Flag7' in t] or [io_[0][0]]
print('lane opts', [t for v,t in lo][:8], 'flag opts', [t for v,t in io_][:8])
print("fields", lv, iv)
print(post("/onepager/mapping", lane=lv[0], include=iv[0], action="apply"))
h=get("/onepager"); print("drawn items:", re.findall(r'\d+ items[^<]*',h)[:2])
print(post("/onepager/manual", action="add", name="Hand MPP task", kind="task", start="2025-03-01", finish="2025-04-01", lane="", newlane="Hand lane"))
h=get("/onepager"); print("with hand:", re.findall(r'\d+ items[^<]*',h)[:2], "Hand MPP task" in h)
# re-map: pick the same fields again via another include (switch to another flag then back)
others=[v for v,t in io_ if v!=iv[0]][:1]
print("remap to", others, post("/onepager/mapping", lane=lv[0], include=others[0], action="apply"))
print("remap back", post("/onepager/mapping", lane=lv[0], include=iv[0], action="apply"))
h=get("/onepager"); print("SURVIVES re-map:", "Hand MPP task" in h, re.findall(r'\d+ items[^<]*',h)[:1])
