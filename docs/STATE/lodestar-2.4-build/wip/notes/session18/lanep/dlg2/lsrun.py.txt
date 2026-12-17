"""dlg2/lsrun.py — a LODESTAR server from a GIVEN tree (T or a prototype copy), in this process,
holding one named state; the page opened in the FULL headed Chromium.  The caller runs python with
PYTHONPATH=<tree>/src:<tree>/tests (the import trap) — ``tree()`` checks it.
States: "empty" (nothing loaded), "example" (the example list loaded by the page's own button: K=1),
"k3" (the 130-row list: K=3), "s120" (a 120-task schedule: K=2), "compare" (the example pair),
"mpp" / "mpp1" (00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp through the REAL upload door, #lsFile,
then the page's fields form: Text9 lanes, Flag9 -> K=2 / Flag7 -> K=1)."""
from __future__ import annotations

import datetime as dt
import os
import socketserver
import sys
import threading
from typing import Any

import schedule_forensics as _sf

TREE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(_sf.__file__))))
sys.path.insert(0, os.path.join(TREE, "tests", "lodestar"))
sys.path.insert(0, os.path.join(TREE, "tests", "reports"))
sys.path.insert(0, os.path.join(TREE, "tests"))

from schedule_forensics.lodestar.server import LodestarServer, LodestarState  # noqa: E402

TODAY = dt.date(2026, 9, 30)
MPP = os.path.join(TREE, "00_REFERENCE_INTAKE", "mpp", "Large_Test_File.mpp")
MPP_LANE = "ext:188743749"  # Text9 "IPT/ SUB"
MPP_FLAGS = {"mpp": "ext:188743760", "mpp1": "ext:188743758"}  # Flag9 Handoff (K=2), Flag7 (K=1)


def _hold(target: Any, source: Any) -> None:
    for name in ("onepager", "onepager_title", "onepager_today", "onepager_links"):
        setattr(target, name, getattr(source, name))


class Ls:
    def __init__(self, state_name: str, patch: list | None = None) -> None:
        self.state = LodestarState()
        if state_name == "k3":
            import test_onepager_deck_exports as dx
            _hold(self.state, dx._cap())
        elif state_name == "s120":
            import deck_population as dp
            dc = next(d for d in dp.schedule_family() if d.ident == "schedule-120-tasks-3-lanes-2-extras")
            _hold(self.state, dp.session(dc))
        self.name = state_name
        self.srv = LodestarServer(0, self.state, TODAY)
        # a MUTATION of a served asset, in memory only (the tests' own ``patch`` idiom)
        for name, a, b in patch or ():
            data, ct = self.srv.assets[name]
            assert a.encode() in data, f"the patch's anchor moved in {name}: {a!r}"
            self.srv.assets[name] = (data.replace(a.encode(), b.encode()), ct)
        self.t = threading.Thread(target=self.srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
        self.t.start()
        self.base = f"http://127.0.0.1:{self.srv.server_address[1]}"

    def open(self, browser: Any, *, path: str = "/onepager", view: str = "dark",
             init: str = "", viewport: tuple[int, int] = (1440, 900)) -> Any:
        ctx = browser.new_context(viewport={"width": viewport[0], "height": viewport[1]})
        seed = (f"try {{ localStorage.setItem('lodestar-view', '{view}');"
                " sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}")
        ctx.add_init_script(init + "\n" + seed)
        page = ctx.new_page()
        page.goto(self.base + (path if self.name != "compare" else "/onepager-compare"))
        if self.name in ("example", "compare"):
            page.click("main [data-ls-example]")
            page.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null", timeout=60000)
        elif self.name in ("mpp", "mpp1"):
            # the committed twin through the REAL upload door, then the page's own fields form:
            # swimlane = Text9 ("IPT/ SUB"), include = Flag9 ("Handoff": K = 2) or Flag7 (K = 1)
            page.set_input_files("#lsFile", MPP)
            page.wait_for_function("() => !!document.getElementById('lsInclude')", timeout=180000)
            flag = MPP_FLAGS[self.name]
            page.evaluate("""([lane, flag]) => { document.getElementById('lsLane').value = lane;
                document.getElementById('lsInclude').value = flag;
                document.getElementById('lsFieldsForm').requestSubmit(); }""", [MPP_LANE, flag])
            page.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null", timeout=60000)
            if self.name == "mpp":
                page.wait_for_selector("#lsPager", state="attached")
        elif self.name in ("k3", "s120"):
            page.wait_for_selector("#lsPager", state="attached")
        page.wait_for_timeout(500)
        return page

    def close(self) -> None:
        socketserver.BaseServer.shutdown(self.srv)
        self.srv.server_close()
