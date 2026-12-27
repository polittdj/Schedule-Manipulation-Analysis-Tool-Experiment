"""witness 4 of v2 §6: Letter / A4 at 100 % — is every recovered part equal to today's? Dumps per sheet the
(text, baseline y) lines and the fills of k3 / mpp / example, to compare T with the proto."""
import sys, json
sys.path.insert(0, "/tmp/claude-0/s/670510468272/scratchpad/build/lanep/dlg2")
from lsrun import Ls
from pdfmatrix import pdf_of
from playwright.sync_api import sync_playwright
from web.browser_chrome import chrome_kwargs
from web.test_cui_marking_every_sheet_browser import _Paper
out = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(**chrome_kwargs())
    for st in ("k3", "example", "mpp"):
        ls = Ls(st); page = ls.open(b)
        for paper in ("Letter", "A4"):
            sheets = _Paper(pdf_of(page, paper, 1.0)).sheets
            out[f"{st}-{paper}"] = [{"h": s.height, "lines": sorted((round(y, 1), t) for y, (t, _i) in s.lines.items()),
                                     "fills": sorted((round(a, 1), round(b2, 1)) for a, b2, _c in s.fills)} for s in sheets]
        page.context.close(); ls.close()
    b.close()
json.dump(out, open(sys.argv[1], "w"))
