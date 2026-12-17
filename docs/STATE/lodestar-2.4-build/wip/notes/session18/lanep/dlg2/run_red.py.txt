"""PROVE THE HARNESS RED (lane P2 step 6): a hand-made static page with two position:fixed bars,
printed in the REAL dialog at Margins None — at scroll 0 (control) and scrolled ~1400 px (ADR-0568's
measured clip: the bottom bar lost). The harness must SEE the lost bottom bar, or it proves nothing.
usage: xvfb-run -a -s "-screen 0 1500x1000x24" python -u run_red.py OUTDIR [scroll ...]"""
import functools, http.server, json, os, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import FULL_CHROME, R98
from dialog import dialog_print, Flake
from reader import words, count_text, raster_runs
from playwright.sync_api import sync_playwright

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
scrolls = [int(a) for a in sys.argv[2:]] or [0, 1400]
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "redpage")
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=here)
class Q(H.func):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=here))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_address[1]}/fixed.html"
with sync_playwright() as pw:
    for sc in scrolls:
        for margins in ("None", "Default"):
            home = os.path.join(out, f"home-{sc}-{margins}")
            b = pw.chromium.launch(executable_path=FULL_CHROME, headless=False, args=R98, env={**os.environ, "HOME": home})
            pg = b.new_page(viewport={"width": 1280, "height": 900})
            pg.goto(url); pg.wait_for_timeout(300)
            pg.evaluate(f"window.scrollTo(0,{sc})")
            got = pg.evaluate("window.scrollY")
            pdf = os.path.join(out, f"red-{sc}-{margins}.pdf")
            try:
                t = dialog_print(b, pg, home, pdf, paper="Letter", margins=margins)
            except Flake as e:
                print("FLAKE", sc, margins, e); b.close(); continue
            S = words(pdf)
            top = [count_text(s, "TOPMARK TOPMARK") for s in S]
            bot = [count_text(s, "BOTMARK BOTMARK") for s in S]
            ras = raster_runs(pdf, {"red": (208, 0, 0), "blue": (0, 0, 208)})
            red = [len(r["red"]) for r in ras]; blue = [len(r["blue"]) for r in ras]
            print(json.dumps({"scroll": got, "margins": margins, "ticket": t, "sheets": len(S),
                  "top_text": top, "bottom_text": bot, "red_bands": red, "blue_bands": blue,
                  "sheets_no_bottom": [i + 1 for i, (a, c) in enumerate(zip(bot, blue)) if not a or not c]}))
            b.close()
srv.shutdown()
