"""v2 §5's named bound, re-created: A6 (148 x 105 mm) at 200 % with a source line of ~330 characters (a list whose
file name is 300 characters), K = 3 — is the bottom strip whole? (page.pdf + _Paper; the last lines of each sheet)."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/670510468272/scratchpad/build/lanep/dlg2")
import lsrun
from lsrun import Ls
from pdfmatrix import pdf_of
import test_onepager_deck_exports as dx
from playwright.sync_api import sync_playwright
from web.browser_chrome import chrome_kwargs
from web.test_cui_marking_every_sheet_browser import _Paper
name = ("L" * 296) + ".xlsx"
with sync_playwright() as pw:
    b = pw.chromium.launch(**chrome_kwargs())
    ls = Ls("empty")
    dx.act.load_list(ls.state, name, dx._book(dx._rows()), max_bytes=dx.CAP)
    ls.name = "k3"
    page = ls.open(b)
    print("source chars", len(page.evaluate("LSStudio.state().source")))
    for paper, sc in (("A6", 2.0), ("A6", 1.5), ("A5", 2.0), ("Statement", 2.0)):
        data = pdf_of(page, paper, sc)
        open(f"/tmp/claude-0/s/670510468272/scratchpad/build/scratch/P-A2/a6long-{paper}-{int(sc*100)}.pdf", "wb").write(data)
        sh = _Paper(data).sheets
        print(paper, int(sc * 100), "sheets", len(sh), "height", round(sh[0].height, 1), "last lines sheet 1:",
              [(round(y, 1), t[:30]) for y, (t, _i) in sorted(sh[0].lines.items())][-3:], flush=True)
    page.context.close(); ls.close(); b.close()
