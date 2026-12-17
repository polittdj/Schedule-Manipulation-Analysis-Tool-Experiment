"""dlg2/pdfmatrix.py — the CI-shaped witness route: the HEADLESS SHELL (chrome_kwargs), ``beforeprint``
dispatched under print media, ``page.pdf`` at explicit landscape sizes and scales, read by the REPO's
std-lib reader ``_Paper`` (tests/web/test_cui_marking_every_sheet_browser.py) — no poppler.
usage: cd TREE && PYTHONPATH=TREE/src:TREE/tests python -u pdfmatrix.py OUTDIR CASESET
CASESET: "deck" (E-04-F1 matrix), "guard" (launch / empty / non-Chromium simulation), "ink" (E-02-F1)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lsrun import Ls
from playwright.sync_api import sync_playwright
from web.browser_chrome import chrome_kwargs
from web.test_cui_marking_every_sheet_browser import _Paper, _norm, _contrast, _composite
from schedule_forensics.web.htmlkit import CUI_MARKING, UNCLASSIFIED_MARKING

IN = 1.0
PAPERS = {"Letter": (11, 8.5), "A4": (11.69, 8.27), "A5": (8.27, 5.83), "Executive": (10.5, 7.25),
          "B5": (9.84, 6.93), "Statement": (8.5, 5.5), "Legal": (14, 8.5), "A6": (5.83, 4.13)}
PURPLE, GREEN = (0x50 / 255, 0x2B / 255, 0x85 / 255), (0x00, 0x7A / 255, 0x33 / 255)
NOTICE = "This browser cannot mark every printed sheet"
EMPTY = "Nothing on this page prints"


def near(a, b, t=0.03):
    return all(abs(x - y) <= t for x, y in zip(a, b))


def read(pdf: bytes):
    out = []
    for sh in _Paper(pdf).sheets:
        texts = [(y, t, ink) for y, (t, ink) in sorted(sh.lines.items())]
        mk = [y for y, t, _ in texts if _norm(CUI_MARKING) in _norm(t)]
        umk = [y for y, t, _ in texts if _norm(UNCLASSIFIED_MARKING) in _norm(t)]
        strips = [(round(a, 1), round(b, 1)) for a, b, rgb in sh.fills if near(rgb, PURPLE) or near(rgb, GREEN)]
        # the ink of each marking line AS PRINTED over the last fill under it
        inks = []
        for y in mk + umk:
            grounds = [rgb for a, b, rgb in sh.fills if a <= y <= b]
            ground = grounds[-1] if grounds else (1.0, 1.0, 1.0)
            ink = sh.lines[y][1]
            printed = _composite(ink, sh.alphas[y], ground)
            inks.append({"y": y, "size": round(sh.sizes[y], 2), "ratio": round(_contrast(printed, ground), 2),
                         "ground": [round(v, 2) for v in ground], "ink": [round(v, 2) for v in ink]})
        for y, t, ink in texts:
            if _norm(NOTICE) in _norm(t) or _norm(EMPTY) in _norm(t):
                grounds = [rgb for a, b, rgb in sh.fills if a <= y <= b]
                ground = grounds[-1] if grounds else (1.0, 1.0, 1.0)
                printed = _composite(ink, sh.alphas[y], ground)
                inks.append({"y": y, "what": t[:24], "size": round(sh.sizes[y], 2),
                             "ratio": round(_contrast(printed, ground), 2)})
        src = sum(1 for _, t, _ in texts if t.strip().startswith("Source:"))
        out.append({"h": round(sh.height, 1), "mk": len(mk), "umk": len(umk), "strips": len(set(strips)),
                    "src": src, "notice": sum(1 for _, t, _ in texts if _norm(NOTICE) in _norm(t)),
                    "empty": sum(1 for _, t, _ in texts if _norm(EMPTY) in _norm(t)),
                    "lines": len(texts), "inks": inks})
    return out


def pdf_of(page, paper, scale, bg=False):
    w, h = PAPERS[paper]
    page.emulate_media(media="print")
    page.evaluate("() => dispatchEvent(new Event('beforeprint'))")
    data = page.pdf(width=f"{w}in", height=f"{h}in", scale=scale, print_background=bg)
    page.evaluate("() => dispatchEvent(new Event('afterprint'))")
    page.emulate_media(media="null")
    return data


def main():
    out, caseset = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(**chrome_kwargs())
        if caseset == "deck":
            for st in ("k3", "mpp", "example"):
                ls = Ls(st)
                page = ls.open(b)
                k = page.evaluate("(LSStudio.state().pages||[]).length") or 1
                for paper, scale in (("Letter", 1.0), ("A4", 1.0), ("A5", 1.0), ("Executive", 1.0), ("B5", 1.0),
                                     ("Statement", 1.0), ("Letter", 1.2), ("Letter", 1.3), ("A4", 1.1),
                                     ("Letter", 1.06), ("Letter", 1.1), ("A4", 1.03), ("A6", 1.0), ("A6", 2.0)):
                    per = read(pdf_of(page, paper, scale))
                    bad = [i + 1 for i, p in enumerate(per) if p["mk"] < 2 or p["strips"] < 2 or p["src"] != 1]
                    print(json.dumps({"case": f"{st} K={k} {paper} {int(scale*100)}%", "sheets": len(per), "K": k,
                                      "mk": [p["mk"] for p in per], "strips": [p["strips"] for p in per],
                                      "src": [p["src"] for p in per], "bad": bad,
                                      "verdict": "OK" if not bad and len(per) == k else "BAD"}), flush=True)
                page.context.close(); ls.close()
        elif caseset == "guard":
            for st, path, sim in (("empty", "/launch", False), ("empty", "/onepager", False),
                                  ("empty", "/onepager-compare", False), ("k3", "/onepager", True),
                                  ("example", "/onepager", True), ("empty", "/launch", True), ("empty", "/onepager", True)):
                ls = Ls(st)
                init = "delete Navigator.prototype.userAgentData;" if sim else ""
                page = ls.open(b, path=path, init=init) if path != "/launch" else None
                if page is None:
                    ctx = b.new_context(viewport={"width": 1440, "height": 900}); ctx.add_init_script(init)
                    page = ctx.new_page(); page.goto(ls.base + path); page.wait_for_timeout(300)
                k = page.evaluate("(window.LSStudio && (LSStudio.state().pages||[]).length) || 0")
                lifted = page.evaluate("document.documentElement.classList.contains('sf-print-marks')")
                for paper in ("Letter", "A4"):
                    per = read(pdf_of(page, paper, 1.0))
                    print(json.dumps({"case": f"{path} state={st} nonchromium={sim} lifted={lifted} K={k} {paper}",
                                      "sheets": len(per), "mk": [p["mk"] for p in per], "umk": [p["umk"] for p in per],
                                      "strips": [p["strips"] for p in per], "notice": [p["notice"] for p in per],
                                      "empty": [p["empty"] for p in per], "src": [p["src"] for p in per],
                                      "lines": [p["lines"] for p in per],
                                      "inks": [[(i.get("what", "mark"), i["ratio"], i["size"]) for i in p["inks"]] for p in per]}), flush=True)
                page.context.close(); ls.close()
        elif caseset == "ink":
            for st in ("k3", "example"):
                ls = Ls(st)
                page = ls.open(b)
                for bg in (False, True):
                    per = read(pdf_of(page, "Letter", 1.0, bg=bg))
                    print(json.dumps({"case": f"{st} Letter bg={bg}", "sheets": len(per),
                                      "inks": [p["inks"] for p in per]}), flush=True)
                page.context.close(); ls.close()
        b.close()


if __name__ == "__main__":
    main()
