"""N5: the order of the 'beforeprint' / 'afterprint' listeners on a LODESTAR page (which file registered each,
from the stack at registration), CSP violations and console errors, and the served printguard.js bytes."""
import sys, json
sys.path.insert(0, "/tmp/claude-0/s/670510468272/scratchpad/build/lanep/dlg2")
from lsrun import Ls
from playwright.sync_api import sync_playwright
from web.browser_chrome import chrome_kwargs
INIT = r"""
window.__reg = [];
(function(){ var add = EventTarget.prototype.addEventListener;
  EventTarget.prototype.addEventListener = function(t, f, o){
    if (this === window && (t === 'beforeprint' || t === 'afterprint')) {
      var s = (new Error()).stack.split('\n').slice(2,3).join('').replace(/^\s+at\s+/, '');
      window.__reg.push([t, (s.match(/\/static\/([a-z_]+\.js)/)||[,'?'])[1]]);
    }
    return add.call(this, t, f, o); }; })();
document.addEventListener('securitypolicyviolation', function(e){ (window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI); });
"""
with sync_playwright() as pw:
    b = pw.chromium.launch(**chrome_kwargs())
    for st, path in (("k3", "/onepager"), ("empty", "/launch"), ("compare", "/onepager-compare")):
        ls = Ls(st)
        errs = []
        if path == "/launch":
            ctx = b.new_context(); ctx.add_init_script(INIT); pg = ctx.new_page()
            pg.on("console", lambda m: errs.append(m.type + ":" + m.text) if m.type in ("error", "warning") else None)
            pg.goto(ls.base + path); pg.wait_for_timeout(500)
        else:
            pg = ls.open(b, path=path, init=INIT)
        res = pg.request.get(ls.base + "/static/printguard.js")
        print(st, path, "listeners", pg.evaluate("window.__reg"), "csp", pg.evaluate("window.__csp || []"),
              "printguard", res.status, len(res.body()), "lifted", pg.evaluate("document.documentElement.classList.contains('sf-print-marks')"),
              "console", errs, flush=True)
        pg.context.close(); ls.close()
    b.close()
