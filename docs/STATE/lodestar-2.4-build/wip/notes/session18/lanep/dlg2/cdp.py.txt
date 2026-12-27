"""dlg2 — the smallest driver of Chromium's REAL print dialog (lane P round 2, P-A2).

The page's print opens the dialog (chrome://print/, a WebUI page). Playwright's browser-level CDP
session attaches to it (Target.attachToTarget, flatten false; Target.sendMessageToTarget), so the
dialog's OWN controls can be driven from inside it: each <select> given a value and a BUBBLING
``change`` (what a pick in the list fires), the model read back (getSettingValue) and Save clicked.
The GTK "Save File" chooser that follows is accepted by an XTEST Return (ctypes, libXtst).
Run under ``xvfb-run -a -s "-screen 0 1500x1000x24"`` with the FULL Chromium (R-98 flags).
"""
from __future__ import annotations

import ctypes
import json
import time
from typing import Any

FULL_CHROME = "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome"
R98 = ["--no-sandbox", "--disable-background-networking", "--disable-component-update", "--no-first-run"]


class Bridge:
    """One CDP target (the dialog) reached through a browser-level CDP session."""

    def __init__(self, bsession: Any, target_id: str) -> None:
        self.s = bsession
        self.n = 0
        self.got: dict[int, Any] = {}
        bsession.on("Target.receivedMessageFromTarget", self._on)
        self.sid = bsession.send("Target.attachToTarget", {"targetId": target_id, "flatten": False})["sessionId"]

    def _on(self, ev: dict[str, Any]) -> None:
        if ev.get("sessionId") != self.sid:
            return
        msg = json.loads(ev["message"])
        if "id" in msg:
            self.got[msg["id"]] = msg

    def call(self, method: str, params: dict[str, Any] | None = None, timeout: float = 30.0) -> Any:
        self.n += 1
        i = self.n
        self.s.send("Target.sendMessageToTarget", {"sessionId": self.sid,
                    "message": json.dumps({"id": i, "method": method, "params": params or {}})})
        end = time.time() + timeout
        while i not in self.got:
            if time.time() > end:
                raise TimeoutError(method)
            # the browser session's events are pumped by any send; a cheap one
            self.s.send("Target.getTargets")
            time.sleep(0.05)
        msg = self.got.pop(i)
        if "error" in msg:
            raise RuntimeError(f"{method}: {msg['error']}")
        return msg.get("result")

    def js(self, expr: str, timeout: float = 30.0) -> Any:
        r = self.call("Runtime.evaluate", {"expression": expr, "returnByValue": True,
                                            "awaitPromise": True}, timeout)
        if r.get("exceptionDetails"):
            raise RuntimeError(json.dumps(r["exceptionDetails"])[:600])
        return r["result"].get("value")


def find_dialog(bsession: Any, timeout: float = 20.0) -> str:
    end = time.time() + timeout
    while time.time() < end:
        for t in bsession.send("Target.getTargets")["targetInfos"]:
            if t["url"].startswith("chrome://print"):
                return str(t["targetId"])
        time.sleep(0.2)
    raise TimeoutError("no chrome://print target")


#: helpers injected into the dialog: a deep query over every shadow root
DEEP = r"""
window.__q = function(sel, root) {
  root = root || document; var out = [];
  (function walk(n) {
    if (n.querySelectorAll) n.querySelectorAll(sel).forEach(function(e){ out.push(e); });
    var all = n.querySelectorAll ? n.querySelectorAll('*') : [];
    all.forEach(function(e){ if (e.shadowRoot) walk(e.shadowRoot); });
  })(root);
  return out;
};
window.__app = document.querySelector('print-preview-app');
window.__model = __app && __app.shadowRoot.querySelector('#model');
true
"""


def xtest_key(keysym_name: str, mods: tuple[str, ...] = ()) -> None:
    """Press (and release) one key on the X display through XTEST."""
    x = ctypes.cdll.LoadLibrary("libX11.so.6")
    xt = ctypes.cdll.LoadLibrary("libXtst.so.6")
    x.XOpenDisplay.restype = ctypes.c_void_p
    x.XStringToKeysym.restype = ctypes.c_ulong
    x.XKeysymToKeycode.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
    xt.XTestFakeKeyEvent.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_int, ctypes.c_ulong]
    x.XFlush.argtypes = [ctypes.c_void_p]
    d = x.XOpenDisplay(None)
    codes = [x.XKeysymToKeycode(d, x.XStringToKeysym(m.encode())) for m in mods]
    code = x.XKeysymToKeycode(d, x.XStringToKeysym(keysym_name.encode()))
    for c in codes:
        xt.XTestFakeKeyEvent(d, c, 1, 0)
    xt.XTestFakeKeyEvent(d, code, 1, 0)
    xt.XTestFakeKeyEvent(d, code, 0, 0)
    for c in reversed(codes):
        xt.XTestFakeKeyEvent(d, c, 0, 0)
    x.XFlush(d)
