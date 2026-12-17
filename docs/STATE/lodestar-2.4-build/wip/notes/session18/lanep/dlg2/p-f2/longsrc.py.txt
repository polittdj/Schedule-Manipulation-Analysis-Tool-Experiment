"""P-F2: the 328-character Compare source (two file names at SOURCE_NAME_MAX) printed small and large — v2's A6 200 % bound,
re-measured. The session is the test module's own _long_named (test_lodestar_progress_page.py)."""
import json, sys, threading, socketserver
sys.path.insert(0, "/tmp/claude-0/s/670510468272/scratchpad/build/scratch/P-F2/dlg3")
import pdfm3  # noqa: E402  (its imports set the paths: lsrun inserts tests/lodestar)
from pdfm3 import read, pdf_of  # noqa: E402
import test_lodestar_progress_page as pp  # noqa: E402
from schedule_forensics.lodestar.server import LodestarServer  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402
from web.browser_chrome import chrome_kwargs  # noqa: E402

with sync_playwright() as pw:
    b = pw.chromium.launch(**chrome_kwargs())
    for kind in ("long", "short"):
        st = pp._long_named(kind)
        srv = LodestarServer(0, st, pp.CLOCK)
        t = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True); t.start()
        base = f"http://127.0.0.1:{srv.server_address[1]}"
        for path in ("/onepager-compare", "/onepager"):
            ctx = b.new_context(viewport={"width": 1440, "height": 900})
            ctx.add_init_script("try { sessionStorage.setItem('lodestar-tour-seen','1'); } catch (e) {}")
            page = ctx.new_page(); page.goto(base + path)
            page.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null", timeout=60000)
            k = page.evaluate("(LSStudio.state().pages||[]).length") or 1
            src = page.evaluate("LSStudio.state().source")
            for paper, scale in (("A6", 2.0), ("A6", 1.5), ("A6", 1.0), ("A5", 2.0), ("Statement", 2.0), ("Letter", 1.3)):
                per = read(pdf_of(page, paper, scale))
                print(json.dumps({"case": f"{kind} {path} K={k} {paper} {int(scale*100)}%", "srclen": len(src or ""),
                                  "sheets": len(per), "joined": [p["joined"] for p in per], "src": [p["src"] for p in per],
                                  "mk_oneline": [p["mk"] for p in per]}), flush=True)
            ctx.close()
        socketserver.BaseServer.shutdown(srv); srv.server_close()
    b.close()
