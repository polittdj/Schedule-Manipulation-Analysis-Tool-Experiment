"""N6: every request the browser makes for LODESTAR's pages (launch, studio empty / a deck, compare) — the served-assets census."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/670510468272/scratchpad/build/lanep/dlg2")
from lsrun import Ls
from playwright.sync_api import sync_playwright
from web.browser_chrome import chrome_kwargs
seen = set()
with sync_playwright() as pw:
    b = pw.chromium.launch(**chrome_kwargs())
    for st, path in (("empty", "/launch"), ("empty", "/onepager"), ("k3", "/onepager"), ("compare", "/onepager-compare")):
        ls = Ls(st)
        ctx = b.new_context(); pg = ctx.new_page()
        pg.on("request", lambda r: seen.add(r.url.split("/", 3)[3].split("?")[0]))
        pg.goto(ls.base + path); pg.wait_for_timeout(800)
        if st == "compare":
            pg.click("main [data-ls-example]"); pg.wait_for_timeout(1500)
        pg.emulate_media(media="print"); pg.evaluate("dispatchEvent(new Event('beforeprint'))"); pg.wait_for_timeout(300)
        ctx.close(); ls.close()
    b.close()
static = sorted(u for u in seen if u.startswith("static/"))
print("static requested:", static)
print("base.css/app.css requested:", [u for u in static if u.endswith(("base.css", "app.css"))])
