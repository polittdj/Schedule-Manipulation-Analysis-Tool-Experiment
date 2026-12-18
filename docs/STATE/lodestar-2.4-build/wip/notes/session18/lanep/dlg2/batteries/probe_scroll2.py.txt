import sys, json
sys.path.insert(0, "/tmp/claude-0/s/670510468272/scratchpad/build/lanep/dlg2")
from lsrun import Ls
from playwright.sync_api import sync_playwright
from web.browser_chrome import chrome_kwargs
with sync_playwright() as pw:
    b = pw.chromium.launch(**chrome_kwargs())
    for st, path in (("k3","/onepager"),("compare","/onepager-compare"),("empty","/launch"),("mpp","/onepager")):
        ls = Ls(st)
        for vp in ((1440,900),(800,400),(360,640),(1440,300)):
            pg = ls.open(b, path=path, viewport=vp) if path != "/launch" else None
            if pg is None:
                ctx = b.new_context(viewport={"width":vp[0],"height":vp[1]}); pg = ctx.new_page(); pg.goto(ls.base+path)
            r = pg.evaluate("""() => { var se=document.scrollingElement; var a=[innerWidth, innerHeight, se.scrollWidth, se.scrollHeight];
                window.scrollTo(5000,5000); a.push(scrollX, scrollY);
                document.querySelectorAll('*').forEach(function(n){ try{ n.scrollIntoView(); }catch(e){} });
                a.push(scrollX, scrollY); return a; }""")
            print(st, path, vp, "inner,scrollWH,after scrollTo,after scrollIntoView-all:", r, flush=True)
            pg.context.close()
        ls.close()
    b.close()
