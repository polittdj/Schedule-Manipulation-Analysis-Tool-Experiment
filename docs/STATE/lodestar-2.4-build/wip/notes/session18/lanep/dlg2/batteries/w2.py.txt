"""witness 2 of v2 §6 (page.pdf, _Paper): the four views, an UNCLASSIFIED session (the in-page switch), K=3, on A5
100 % and Letter 130 %: sheets == K, every sheet 2 markings of the session's kind, none of the other, 1 source line."""
import sys, json
sys.path.insert(0, "/tmp/claude-0/s/670510468272/scratchpad/build/lanep/dlg2")
from lsrun import Ls
from pdfmatrix import pdf_of, read
from playwright.sync_api import sync_playwright
from web.browser_chrome import chrome_kwargs
with sync_playwright() as pw:
    b = pw.chromium.launch(**chrome_kwargs())
    for view in ("dark", "bright", "contrast", "console"):
        for flip in (False, True):
            if flip and view != "dark":
                continue
            ls = Ls("k3"); page = ls.open(b, view=view)
            if flip:
                page.click("#lsMarking"); page.wait_for_function("() => LSStudio.state().marking.cls === 'unclassified'")
            for paper, sc in (("A5", 1.0), ("Letter", 1.3)):
                per = read(pdf_of(page, paper, sc))
                ok = len(per) == 3 and all((p["umk"] if flip else p["mk"]) == 2 and (p["mk"] if flip else p["umk"]) == 0
                                           and p["strips"] == 2 and p["src"] == 1 for p in per)
                print(("OK " if ok else "BAD"), view, "unclassified" if flip else "cui", paper, int(sc * 100),
                      "sheets", len(per), "mk", [p["mk"] for p in per], "umk", [p["umk"] for p in per],
                      "strips", [p["strips"] for p in per], "src", [p["src"] for p in per], flush=True)
            page.context.close(); ls.close()
    b.close()
