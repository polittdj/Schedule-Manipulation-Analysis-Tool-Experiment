"""dlg2/dialog.py — print a page through Chromium's REAL dialog, set by the dialog's own selects.

``dialog_print(browser, page, out_pdf, paper=, margins=, scale=, hf=, bg=, opener=)``:
* opener "print" — ``setTimeout(() => window.print())`` in the page (the call returns at once);
  "button" — a click on a page selector (``opener="button:#lsPrint"``); "ctrlp" — a REAL Ctrl+P on
  the X display (XTEST), no page script involved.
* each setting through its <select> (value + bubbling ``change``), the scale through the Custom
  scaling select and its number box (``input`` + ``change``), the checkboxes by a click;
* the dialog's MODEL read back just before Save (``ticket``) — a setting is never assumed;
* Save clicked; the GTK chooser accepted by XTEST Return; the PDF moved to ``out_pdf``.
A preview that says "Print preview failed." raises ``Flake`` (a known harness flake: re-run it,
never read it as a result).
"""
from __future__ import annotations

import glob
import json
import os
import shutil
import time
from typing import Any

from cdp import DEEP, Bridge, find_dialog, xtest_key

PAPERS = ("Legal", "Letter", "Tabloid", "A0", "A1", "A2", "A3", "A4", "A5")
MARGINS = {"Default": "0", "None": "1", "Minimum": "2", "Custom": "3"}


class Flake(RuntimeError):
    pass


SETSEL = r"""(function(hostTag, want, byText){
  var s = __q('select').filter(function(x){ var h=x.getRootNode().host; var hh=h&&h.getRootNode().host;
     return (h&&h.tagName===hostTag)||(hh&&hh.tagName===hostTag); })[0];
  if (!s) return 'no select ' + hostTag;
  var o = [].filter.call(s.options, function(o){ return byText ? o.textContent.trim()===want : o.value===want; })[0];
  if (!o) return 'no option ' + want;
  if (s.value === o.value) return 'same';
  s.value = o.value; s.dispatchEvent(new Event('change', {bubbles:true, composed:true}));
  return 'set';
})"""

STATE = r"""(function(){
  var pa = __q('print-preview-preview-area')[0];
  var save = __q('cr-button.action-button')[0];
  var txt = pa ? (pa.shadowRoot.textContent||'') : '';
  return {prev: pa && pa.previewState, save: save && !save.disabled,
          failed: /Print preview failed/.test(txt)};
})()"""

TICKET = r"""(function(){
  var m=__model; var ms=m.getSettingValue('mediaSize');
  return {margins:m.getSettingValue('margins'), media: ms && (ms.custom_display_name||ms.name),
    scalingType:m.getSettingValue('scalingType'), scaling:m.getSettingValue('scaling'),
    hf:m.getSettingValue('headerFooter'), bg:m.getSettingValue('cssBackground'),
    layout:m.getSettingValue('layout'), selectionOnly:m.getSettingValue('selectionOnly'),
    sheets:m.getSettingValue('pages').length};
})()"""


def _settle(br: Bridge, timeout: float = 40.0) -> None:
    end = time.time() + timeout
    stable = 0
    time.sleep(0.6)
    while time.time() < end:
        st = br.js(STATE)
        if st["failed"]:
            raise Flake("Print preview failed.")
        if st["prev"] == "display-preview" and st["save"]:
            stable += 1
            if stable >= 3:
                return
        else:
            stable = 0
        time.sleep(0.3)
    raise TimeoutError(f"preview never settled: {st}")


def open_dialog(browser: Any, page: Any, opener: str = "print") -> Bridge:
    bs = browser.new_browser_cdp_session()
    if opener == "print":
        page.evaluate("setTimeout(function(){ window.print(); }, 0)")
    elif opener.startswith("button:"):
        # the page's own button, clicked from a task: its handler calls window.print(), which blocks
        # the page until the dialog closes (a direct click from the driver would wait on it)
        page.evaluate("(sel) => setTimeout(function(){ document.querySelector(sel).click(); }, 0)",
                      opener[len("button:"):])
    elif opener == "ctrlp":
        page.bring_to_front()
        xtest_key("p", ("Control_L",))
    else:
        raise ValueError(opener)
    br = Bridge(bs, find_dialog(bs))
    end = time.time() + 30
    while time.time() < end:
        try:
            if br.js("!!(document.querySelector('print-preview-app') && document.querySelector('print-preview-app').shadowRoot.querySelector('#model'))"):
                break
        except Exception:
            pass
        time.sleep(0.2)
    br.js(DEEP)
    _settle(br)
    return br


def configure(br: Bridge, *, paper: str | None = None, margins: str | None = None,
              scale: int | None = None, hf: bool | None = None, bg: bool | None = None,
              selection_only: bool | None = None) -> dict[str, Any]:
    # "More settings" holds paper / margins / scale: open it so every select is laid out
    for b in br.js("__q('cr-button').map(function(b){return b.textContent.trim()})"):
        if b == "See more":
            br.js("__q('cr-button').filter(function(b){return b.textContent.trim()==='See more'})[0].click()")
            time.sleep(0.5)
    if paper:
        r = br.js(SETSEL + f"('PRINT-PREVIEW-MEDIA-SIZE-SETTINGS', {json.dumps(paper)}, true)")
        if r not in ("set", "same"):
            raise RuntimeError(r)
        _settle(br)
    if margins:
        r = br.js(SETSEL + f"('PRINT-PREVIEW-MARGINS-SETTINGS', {json.dumps(MARGINS[margins])}, false)")
        if r not in ("set", "same"):
            raise RuntimeError(r)
        _settle(br)
    if scale is not None and scale != 100:
        r = br.js(SETSEL + "('PRINT-PREVIEW-SCALING-SETTINGS', '4', false)")
        if r not in ("set", "same"):
            raise RuntimeError(r)
        _settle(br)
        br.js(r"""(function(v){ var i = __q('input[type=number]').filter(function(x){
              var h=x.getRootNode().host; var hh=h&&h.getRootNode().host; var hhh=hh&&hh.getRootNode().host;
              return hhh && hhh.tagName==='PRINT-PREVIEW-SCALING-SETTINGS'; })[0];
            i.value = String(v); i.dispatchEvent(new Event('input',{bubbles:true,composed:true}));
            i.dispatchEvent(new Event('change',{bubbles:true,composed:true})); return true; })""" + f"({int(scale)})")
        time.sleep(1.2)
        _settle(br)
    for cid, want in (("headerFooter", hf), ("cssBackground", bg), ("selectionOnly", selection_only)):
        if want is None:
            continue
        cur = br.js(f"(function(){{var c=__q('cr-checkbox#{cid}')[0]; return c ? c.checked : null}})()")
        if cur is None:
            raise RuntimeError(f"no checkbox {cid}")
        if cur != want:
            br.js(f"__q('cr-checkbox#{cid}')[0].click()")
            _settle(br)
    return dict(br.js(TICKET))


def save(br: Bridge, home: str, out_pdf: str, timeout: float = 40.0) -> str:
    dl = os.path.join(home, "Downloads")
    before = set(glob.glob(os.path.join(home, "**", "*.pdf"), recursive=True))
    br.js("__q('cr-button.action-button')[0].click()")
    end = time.time() + timeout
    tries = 0
    while time.time() < end:
        time.sleep(1.0)
        now = set(glob.glob(os.path.join(home, "**", "*.pdf"), recursive=True)) - before
        done = [p for p in now if not p.endswith(".crdownload") and os.path.getsize(p) > 0]
        if done:
            time.sleep(0.5)
            shutil.move(done[0], out_pdf)
            return out_pdf
        if tries < 6:
            xtest_key("Return")
            tries += 1
    raise TimeoutError(f"no PDF saved under {dl}")


def dialog_print(browser: Any, page: Any, home: str, out_pdf: str, *, opener: str = "print",
                 **settings: Any) -> dict[str, Any]:
    br = open_dialog(browser, page, opener)
    ticket = configure(br, **settings)
    save(br, home, out_pdf)
    return ticket
