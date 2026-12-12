"""dlg3/run_ls3.py (P-F2: run_ls.py + "ctrla" (a REAL Ctrl+A over the page, XTEST), "inputsel" (select the text of an input by id), and the TEXT of every sheet (pdftotext) in "text")
 — LODESTAR through the REAL print dialog, read per sheet.
usage (from the tree under test, the import trap honoured):
  cd TREE && PYTHONPATH=TREE/src:TREE/tests xvfb-run -a -s "-screen 0 1500x1000x24" \
     python -u $B/lanep/dlg2/run_ls.py OUTDIR RUNS.json
RUNS.json: a list of {"id", "state", "paper", "margins", "scale"?, "opener"?, "scroll"? (px of .ls-main,
"bottom" or a number), "rail"? (same for .ls-rail), "viewport"? [w,h], "nonchromium"? (delete
Navigator.prototype.userAgentData before any script — ADR-0566's method), "nojs"?, "zoom"? (browser
zoom by Ctrl+= presses through XTEST), "select"? (select the slide title's text first),
"selection_only"?, "hf"?, "path"?, "flip"? (the in-page switch to Unclassified first), "patch"? [[asset, old, new], ...] (served in memory)}.
One JSON line per run: sheets, per sheet: mk/umk (marking text lines WHOLLY on the sheet), cut (a
marking line not wholly on it), strips (raster bands of the strip colours), edge (a band touching the
sheet's top or bottom edge), src (source lines), notice, empty, words; the ticket read back at Save."""
import json, os, sys, time
sys.path.insert(0, "/tmp/claude-0/s/670510468272/scratchpad/build/lanep/dlg2")
import subprocess
from cdp import FULL_CHROME, R98, xtest_key
from dialog import dialog_print, Flake
from reader import words, count_text, raster_runs, lines
from lsrun import Ls
from schedule_forensics.web.htmlkit import CUI_MARKING, UNCLASSIFIED_MARKING
from playwright.sync_api import sync_playwright

NOTICE = "This browser cannot mark every printed sheet"
EMPTY = "Nothing on this page prints"
COL = {"cui": (0x50, 0x2B, 0x85), "unc": (0x00, 0x7A, 0x33)}


def read(pdf):
    S = words(pdf)
    R = raster_runs(pdf, COL)
    per = []
    for s, r in zip(S, R):
        h = r["_size"][0][1]
        cut = 0
        for y0, y1, t in lines(s):
            k = t.replace(" ", "").upper()
            if (CUI_MARKING.replace(" ", "").upper() in k or UNCLASSIFIED_MARKING.replace(" ", "").upper() in k) and not (y0 >= 0 and y1 <= s["h"]):
                cut += 1
        bands = r["cui"] + r["unc"]
        per.append({"mk": count_text(s, CUI_MARKING), "umk": count_text(s, UNCLASSIFIED_MARKING), "cut": cut,
                    "strips": len(bands), "edge": sum(1 for a, b in bands if a <= 0 or b >= h - 1),
                    "bands": bands, "src": count_text(s, "Source:", whole=False),
                    "notice": count_text(s, NOTICE, whole=False), "empty": count_text(s, EMPTY, whole=False),
                    "words": len(s["words"])})
    return per


def main():
    out, runs = sys.argv[1], json.load(open(sys.argv[2]))
    os.makedirs(out, exist_ok=True)
    with sync_playwright() as pw:
        for r in runs:
            home = os.path.join(out, "home-" + r["id"])
            b = pw.chromium.launch(executable_path=FULL_CHROME, headless=False, args=R98,
                                   env={**os.environ, "HOME": home})
            ls = Ls(r["state"], r.get("patch"))
            init = "delete Navigator.prototype.userAgentData;" if r.get("nonchromium") else ""
            rec = {"id": r["id"], "run": r}
            try:
                if r.get("nojs"):
                    # the state is loaded in a scripted page first; the server keeps it
                    if r["state"] in ("example", "compare", "mpp"):
                        p0 = ls.open(b, view=r.get("view", "dark")); p0.context.close()
                    ctx = b.new_context(java_script_enabled=False, viewport={"width": 1440, "height": 900})
                    page = ctx.new_page(); page.goto(ls.base + r.get("path", "/onepager"))
                    if r.get("tclick"):
                        page.bring_to_front(); page.click(r["tclick"], click_count=3); time.sleep(0.4)
                        rec["selected_nojs"] = "triple-click " + r["tclick"]
                    if r.get("inputkeys"):
                        page.bring_to_front(); page.click(r["inputkeys"]); time.sleep(0.3)
                        xtest_key("a", ("Control_L",)); time.sleep(0.4)
                        rec["selected_nojs"] = "click + XTEST Ctrl+A in " + r["inputkeys"]
                    if r.get("ctrla"):
                        page.bring_to_front(); time.sleep(0.5)
                        xtest_key("a", ("Control_L",)); time.sleep(0.5)
                        rec["selected_nojs"] = "pressed (no script to read it)"
                else:
                    page = ls.open(b, path=r.get("path", "/onepager"), view=r.get("view", "dark"), init=init,
                                   viewport=tuple(r.get("viewport", (1440, 900))))
                    rec["lifted"] = page.evaluate("document.documentElement.classList.contains('sf-print-marks')")
                    rec["K"] = page.evaluate("(window.LSStudio && LSStudio.state() && (LSStudio.state().pages||[]).length) || (document.querySelector('.ls-print-zone')?1:0)")
                    for sel, key in ((".ls-main", "scroll"), (".ls-rail", "rail")):
                        v = r.get(key)
                        if v is None:
                            continue
                        rec[key + "_at"] = page.evaluate(
                            "([s,v]) => { var m=document.querySelector(s); if(!m) return null; m.scrollTop = (v==='bottom'? m.scrollHeight : v); return [m.scrollTop, m.scrollHeight, m.clientHeight]; }",
                            [sel, v])
                    if r.get("flip"):
                        # the in-page marking switch (the studio's own button; no reload)
                        page.click("#lsMarking")
                        page.wait_for_function("() => LSStudio.state().marking.cls === 'unclassified'", timeout=30000)
                        page.wait_for_timeout(400)
                        rec["flipped"] = page.evaluate("LSStudio.state().marking.cls")
                    if r.get("winscroll") is not None:
                        rec["win_at"] = page.evaluate(f"(window.scrollTo(0,{r['winscroll']}), window.scrollY)")
                    if r.get("zoom"):
                        page.bring_to_front()
                        for _ in range(int(r["zoom"])):
                            xtest_key("equal", ("Control_L",)); time.sleep(0.3)
                        rec["zoom_dpr"] = page.evaluate("[devicePixelRatio, innerWidth, innerHeight]")
                    if r.get("ctrla"):
                        page.bring_to_front()
                        page.evaluate("() => { if (document.activeElement) document.activeElement.blur(); getSelection().removeAllRanges(); }")
                        xtest_key("a", ("Control_L",)); time.sleep(0.5)
                        rec["selected"] = page.evaluate("() => { var t=String(getSelection()); return [t.length, t.slice(0,300)]; }")
                    if r.get("tclick"):
                        page.bring_to_front(); page.click(r["tclick"], click_count=3); time.sleep(0.4)
                        rec["selected"] = page.evaluate("() => { var t=String(getSelection()); return [t.length, t.slice(0,120)]; }")
                    if r.get("inputsel"):
                        page.bring_to_front()
                        rec["selected"] = page.evaluate("""(id) => { var n=document.getElementById(id); if(!n) return null; n.focus(); n.select();
                            return [n.value.length, n.value.slice(0,80), document.activeElement===n, n.selectionStart, n.selectionEnd]; }""", r["inputsel"])
                    if r.get("select"):
                        rec["selected"] = page.evaluate("""() => { var n=document.querySelector(%s); if(!n) return null;
                            var rg=document.createRange(); rg.selectNodeContents(n); var s=getSelection(); s.removeAllRanges(); s.addRange(rg); return s.toString().slice(0,60); }""" % json.dumps(r["select"]))
                pdf = os.path.join(out, r["id"] + ".pdf")
                t = dialog_print(b, page, home, pdf, opener=r.get("opener", "print"), paper=r.get("paper"),
                                 margins=r.get("margins"), scale=r.get("scale"), hf=r.get("hf"),
                                 bg=r.get("bg"), selection_only=r.get("selection_only"))
                rec["ticket"] = t
                if not r.get("nojs"):
                    time.sleep(0.8)
                    rec["after"] = page.evaluate("""() => { var m=document.querySelector('.ls-main'), l=document.querySelector('.ls-rail');
                       return {main: m&&m.scrollTop, rail: l&&l.scrollTop, win: scrollY, paged: document.body.classList.contains('ls-paged'),
                               pp: !!document.getElementById('lsPrintPages'), sel: String(getSelection()).length}; }""")
                per = read(pdf)
                rec["text"] = [t[:600] for t in subprocess.run(["pdftotext","-layout",pdf,"-"],capture_output=True,text=True).stdout.split("\f")]
                rec["sheets"] = len(per)
                rec["per"] = per
                rec["bad"] = [i + 1 for i, p in enumerate(per) if (p["mk"] + p["umk"]) < 2 or p["cut"] or p["edge"]]
            except Flake as e:
                rec["flake"] = str(e)
            except Exception as e:  # recorded, never read as a result
                rec["error"] = repr(e)[:400]
            print(json.dumps(rec), flush=True)
            try:
                b.close()
            except Exception:
                pass
            ls.close()


main()
