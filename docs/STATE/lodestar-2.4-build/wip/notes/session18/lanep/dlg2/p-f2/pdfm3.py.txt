"""dlg3/pdfm3.py (P-F2) — the CI-shaped route of dlg2/pdfmatrix.py (headless shell, beforeprint dispatched under
print media, page.pdf at explicit sizes, read by the REPO's std-lib _Paper) + MUTANTS served in memory + the N4
EVENT witness + a JOINED strip reader (a strip's wrapped lines joined, R-? ATTACK-P2 (e)).
usage: cd TREE && PYTHONPATH=TREE/src:TREE/tests python -u pdfm3.py OUTDIR CASESET [MUTANT]
CASESET: deck | guard | ink | event | a6 ; MUTANT: a name in MUTANTS (asset patches) or PYMUT (python seams)."""
import json, os, sys
sys.path.insert(0, "/tmp/claude-0/s/670510468272/scratchpad/build/lanep/dlg2")
from lsrun import Ls
from playwright.sync_api import sync_playwright
from web.browser_chrome import chrome_kwargs
from web.test_cui_marking_every_sheet_browser import _Paper, _norm, _contrast, _composite
from schedule_forensics.web.htmlkit import CUI_MARKING, UNCLASSIFIED_MARKING

PAPERS = {"Letter": (11, 8.5), "A4": (11.69, 8.27), "A5": (8.27, 5.83), "Executive": (10.5, 7.25),
          "B5": (9.84, 6.93), "Statement": (8.5, 5.5), "Legal": (14, 8.5), "A6": (5.83, 4.13)}
PURPLE, GREEN = (0x50 / 255, 0x2B / 255, 0x85 / 255), (0x00, 0x7A / 255, 0x33 / 255)
NOTICE = "This browser cannot mark every printed sheet"
EMPTY = "Nothing on this page prints"
CSS = "lodestar_studio.css"
MUTANTS = {
    "m7in": [(CSS, ".ls-print-page{height:100vh;", ".ls-print-page{height:7.3in;")],
    "mInk": [(CSS, ".ls-print-page .ls-print-mark{display:block;-webkit-print-color-adjust:exact;print-color-adjust:exact}",
              ".ls-print-page .ls-print-mark{display:block}")],
    "mHide": [(CSS, "body>*:not(.ls-print-guard){display:none!important}", "body>*:not(.ls-print-guard){}")],
    "mVis": [(CSS, "html:not(.sf-print-marks) body>.ls-print-guard *{visibility:visible!important}",
              "html:not(.sf-print-marks) body>.ls-print-guard *{}")],
    "mPG": [("printguard.js", "document.documentElement.classList.add(\"sf-print-marks\");", ";")],
    "mEmpty": [(CSS, "html.sf-print-marks body.ls-app:not(.ls-paged):not(:has(.ls-print-zone))",
                "html.sf-print-marks body.ls-app.ls-never-x")],
    "mSel": [("printguard.js", "if (selection) selection.removeAllRanges();", ";")],
    "mSelAsync": [("printguard.js", "if (selection) selection.removeAllRanges();",
                   "if (selection) setTimeout(function () { selection.removeAllRanges(); }, 0);")],
    "mGuardInk": [(CSS, ".ls-print-guard .ls-mark-bar{-webkit-print-color-adjust:exact;print-color-adjust:exact}",
                   ".ls-print-guard .ls-mark-bar{}")],
}
PYMUT = {"mMark"}


def pymut(name):
    if name == "mMark":  # the guard's bars without data-ls-mark: the in-page switch leaves them stale
        from schedule_forensics.web import lodestar_shell as sh, lodestar_launch as la
        orig = sh.print_guard
        def pg(unclassified):
            out = orig(unclassified)
            assert " data-ls-mark " in out
            return out.replace(" data-ls-mark ", " ")
        sh.print_guard = pg; la.print_guard = pg


def near(a, b, t=0.03):
    return all(abs(x - y) <= t for x, y in zip(a, b))


def read(pdf):
    out = []
    for sh in _Paper(pdf).sheets:
        texts = [(y, t, ink) for y, (t, ink) in sorted(sh.lines.items())]
        mk = [y for y, t, _ in texts if _norm(CUI_MARKING) in _norm(t)]
        umk = [y for y, t, _ in texts if _norm(UNCLASSIFIED_MARKING) in _norm(t)]
        bands = sorted({(round(a, 1), round(b, 1)) for a, b, rgb in sh.fills if near(rgb, PURPLE) or near(rgb, GREEN)})
        # JOINED: per strip band, its lines in y order joined -> the marking? (a wrapped strip reads whole)
        joined = []
        for a, b in bands:
            j = "".join(t for y, t, _ in texts if a - 0.5 <= y <= b + 0.5)
            joined.append("CUI" if _norm(CUI_MARKING) in _norm(j) else "UNC" if _norm(UNCLASSIFIED_MARKING) in _norm(j) else _norm(j)[:40])
        inks = []
        for y in mk + umk:
            grounds = [rgb for a, b, rgb in sh.fills if a <= y <= b]
            ground = grounds[-1] if grounds else (1.0, 1.0, 1.0)
            printed = _composite(sh.lines[y][1], sh.alphas[y], ground)
            inks.append(round(_contrast(printed, ground), 2))
        notice_inks = []
        for y, t, ink in texts:
            if _norm(NOTICE) in _norm(t) or _norm(EMPTY) in _norm(t):
                grounds = [rgb for a, b, rgb in sh.fills if a <= y <= b]
                ground = grounds[-1] if grounds else (1.0, 1.0, 1.0)
                notice_inks.append(round(_contrast(_composite(ink, sh.alphas[y], ground), ground), 2))
        src = sum(1 for _, t, _ in texts if t.strip().startswith("Source:"))
        out.append({"mk": len(mk), "umk": len(umk), "strips": len(bands), "joined": joined, "src": src,
                    "notice": sum(1 for _, t, _ in texts if _norm(NOTICE) in _norm(t)),
                    "empty": sum(1 for _, t, _ in texts if _norm(EMPTY) in _norm(t)),
                    "lines": len(texts), "inks": inks, "notice_inks": notice_inks})
    return out


def pdf_of(page, paper, scale, bg=False):
    w, h = PAPERS[paper]
    page.emulate_media(media="print")
    page.evaluate("() => dispatchEvent(new Event('beforeprint'))")
    data = page.pdf(width=f"{w}in", height=f"{h}in", scale=scale, print_background=bg)
    page.evaluate("() => dispatchEvent(new Event('afterprint'))")
    page.emulate_media(media="null")
    return data


def opened(b, st, path="/onepager", init="", patch=None):
    ls = Ls(st, patch)
    if path == "/launch":
        ctx = b.new_context(viewport={"width": 1440, "height": 900}); ctx.add_init_script(init)
        page = ctx.new_page(); page.goto(ls.base + path); page.wait_for_timeout(300)
    else:
        page = ls.open(b, path=path, init=init)
    return ls, page


def emit(**kw):
    print(json.dumps(kw), flush=True)


def main():
    out, caseset = sys.argv[1], sys.argv[2]
    mut = sys.argv[3] if len(sys.argv) > 3 else ""
    patch = MUTANTS.get(mut)
    if mut in PYMUT:
        pymut(mut)
    elif mut and patch is None:
        raise SystemExit(f"unknown mutant {mut}")
    os.makedirs(out, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(**chrome_kwargs())
        if caseset == "deck":
            states = sys.argv[4].split(",") if len(sys.argv) > 4 else ["k3", "mpp", "example"]
            for st in states:
                ls, page = opened(b, st, patch=patch)
                k = page.evaluate("(LSStudio.state().pages||[]).length") or 1
                lifted = page.evaluate("document.documentElement.classList.contains('sf-print-marks')")
                for paper, scale in (("Letter", 1.0), ("A4", 1.0), ("A5", 1.0), ("Executive", 1.0), ("B5", 1.0),
                                     ("Statement", 1.0), ("Letter", 1.2), ("Letter", 1.3), ("A4", 1.1),
                                     ("Letter", 1.06), ("Letter", 1.1), ("A4", 1.03), ("A6", 1.0), ("A6", 2.0)):
                    per = read(pdf_of(page, paper, scale))
                    bad = [i + 1 for i, p in enumerate(per) if p["mk"] < 2 or p["strips"] < 2 or p["src"] != 1]
                    badj = [i + 1 for i, p in enumerate(per) if p["joined"].count("CUI") != 2 or p["src"] != 1]
                    emit(mut=mut, case=f"{st} K={k} {paper} {int(scale*100)}%", lifted=lifted, sheets=len(per), K=k,
                         mk=[p["mk"] for p in per], joined=[p["joined"] for p in per], src=[p["src"] for p in per],
                         bad=bad, badj=badj, verdict="OK" if not bad and len(per) == k else "BAD",
                         verdict_joined="OK" if not badj and len(per) == k else "BAD")
                page.context.close(); ls.close()
        elif caseset == "guard":
            for st, path, sim, flip in (("empty", "/launch", False, False), ("empty", "/onepager", False, False),
                                        ("empty", "/onepager-compare", False, False), ("k3", "/onepager", True, False),
                                        ("k3", "/onepager", True, True), ("example", "/onepager", True, False),
                                        ("empty", "/launch", True, False), ("empty", "/onepager", True, False)):
                init = "delete Navigator.prototype.userAgentData;" if sim else ""
                ls, page = opened(b, st, path, init, patch)
                if flip:
                    page.click("#lsMarking")
                    page.wait_for_function("() => LSStudio.state().marking.cls === 'unclassified'", timeout=30000)
                    page.wait_for_timeout(300)
                k = page.evaluate("(window.LSStudio && (LSStudio.state().pages||[]).length) || 0")
                lifted = page.evaluate("document.documentElement.classList.contains('sf-print-marks')")
                for paper in ("Letter",):
                    per = read(pdf_of(page, paper, 1.0))
                    emit(mut=mut, case=f"{path} state={st} nonchromium={sim} flip={flip} lifted={lifted} K={k} {paper}",
                         sheets=len(per), mk=[p["mk"] for p in per], umk=[p["umk"] for p in per],
                         strips=[p["strips"] for p in per], notice=[p["notice"] for p in per],
                         empty=[p["empty"] for p in per], src=[p["src"] for p in per], lines=[p["lines"] for p in per],
                         inks=[p["inks"] for p in per], notice_inks=[p["notice_inks"] for p in per])
                page.context.close(); ls.close()
        elif caseset == "ink":
            for st in ("k3", "example"):
                ls, page = opened(b, st, patch=patch)
                for bg in (False, True):
                    per = read(pdf_of(page, "Letter", 1.0, bg=bg))
                    emit(mut=mut, case=f"{st} Letter bg={bg}", sheets=len(per), inks=[p["inks"] for p in per],
                         min_ink=min((i for p in per for i in p["inks"]), default=None))
                page.context.close(); ls.close()
        elif caseset == "event":
            # N4's CI witness: the selection read INSIDE the same evaluate that dispatches beforeprint
            for st, path in (("example", "/onepager"), ("k3", "/onepager"), ("empty", "/launch"), ("compare", "/onepager-compare")):
                ls, page = opened(b, st, path, "", patch)
                page.keyboard.press("Control+A")
                r = page.evaluate("""() => { var before = String(getSelection()).length;
                    var y0 = [scrollX, scrollY]; scrollTo(0, 1400); var y1 = [scrollX, scrollY];
                    dispatchEvent(new Event('beforeprint'));
                    var inside = String(getSelection()).length, ranges = getSelection().rangeCount;
                    dispatchEvent(new Event('afterprint'));
                    return {before: before, inside: inside, ranges: ranges, win_before: y0, win_after_scrollTo_1400: y1}; }""")
                inp = None
                if page.query_selector("#lsTitle"):
                    page.fill("#lsTitle", "a typed slide title")
                    inp = page.evaluate("""() => { var n = document.getElementById('lsTitle'); n.focus(); n.select();
                        var b = [n.selectionStart, n.selectionEnd, String(getSelection()).length];
                        dispatchEvent(new Event('beforeprint'));
                        var i = [n.selectionStart, n.selectionEnd, String(getSelection()).length];
                        dispatchEvent(new Event('afterprint')); return {before: b, inside: i}; }""")
                emit(mut=mut, case=f"event {path} state={st}", ctrl_a=r, input_title=inp)
                page.context.close(); ls.close()
        elif caseset == "a6":
            for st in ("k3", "example"):
                ls, page = opened(b, st, patch=patch)
                k = page.evaluate("(LSStudio.state().pages||[]).length") or 1
                for paper, scale in (("A6", 2.0), ("A6", 1.5), ("A5", 2.0), ("Statement", 2.0)):
                    per = read(pdf_of(page, paper, scale))
                    emit(mut=mut, case=f"a6 {st} K={k} {paper} {int(scale*100)}%", sheets=len(per),
                         mk_oneline=[p["mk"] for p in per], joined=[p["joined"] for p in per], src=[p["src"] for p in per])
                page.context.close(); ls.close()
        b.close()


if __name__ == "__main__":
    main()
