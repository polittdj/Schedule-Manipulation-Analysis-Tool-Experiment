"""The render oracle's other half: what the operator DOES, one fresh session per family (ADR-0599).

:mod:`oracle_corpus` renders every GET at eight session states and never sends a POST but three
setup steps: measured on ``main`` @ ``d20db743``, 47 of the 50 POST routes were never sent, and 17
of the 110 GET routes answered nothing but a refusal (a drill with no metric, a One-Pager with no
list, a JCL with no cost). A route moved to another file is only as safe as the page that shows it,
so each family gets a sequence here: load, click, look, export — and the answers a mistake gets.

Every step is recorded in full (status, headers, body), in order, under ``"<sequence> NNN METHOD
url"``. Each sequence starts from a NEW session, outside the corpus' cumulative stages, so the
corpus' own labels and bodies do not change by a byte.

Nothing here is a product module, and nothing leaves the machine: the "AI" of
:func:`ai_with_a_model` is a loopback server in this process.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs

FORM = "application/x-www-form-urlencoded"

#: The headers a moved route could change without changing its body: a media type, a file name, a
#: cache rule, where a click leads. A route of this app sets no other by hand.
HEADERS = ("content-type", "content-disposition", "cache-control", "location")


def recorded(resp: Any) -> bytes:
    """One answer as bytes: the status on the first line (the corpus' own format), the headers a
    route sets by hand on the second, then the body."""
    seen = {h: resp.headers[h] for h in HEADERS if h in resp.headers}
    return f"{resp.status_code}\n{json.dumps(seen, sort_keys=True)}\n".encode() + resp.content


class Session:
    """A fresh app, and everything it answered."""

    def __init__(self, name: str, out: dict[str, bytes], fixtures: Path) -> None:
        from fastapi.testclient import TestClient

        from schedule_forensics.web.app import SessionState, create_app

        self.name, self.out, self.fixtures = name, out, fixtures
        self.app = create_app(SessionState())
        self.client = TestClient(self.app)
        self.hide: list[tuple[bytes, bytes]] = []
        #: POST by POST, the route's path and the fields it was sent: a field that lost its name is
        #: ignored by the route and answered like any other (see the guard of this file).
        self.sent: list[tuple[str, set[str]]] = []
        self.n = 0

    def _keep(self, method: str, url: str, resp: Any) -> Any:
        self.n += 1
        label, body = f"{self.name} {self.n:03d} {method} {url}".encode(), recorded(resp)
        for this, that in self.hide:
            label, body = label.replace(this, that), body.replace(this, that)
        self.out[label.decode()] = body
        return resp

    def get(self, *urls: str) -> None:
        for url in urls:
            self._keep("GET", url, self.client.get(url, follow_redirects=False))

    def post(self, url: str, data: Any = None, **kw: Any) -> Any:
        fields = set(data or ()) | {name for name, _ in dict(kw.get("files") or ()).items()}
        if kw.get("headers", {}).get("content-type") == FORM:
            fields |= set(parse_qs(str(kw["content"]), keep_blank_values=True))
        self.sent.append((url, fields))
        return self._keep(
            "POST", url, self.client.post(url, data=data, follow_redirects=False, **kw)
        )

    def both(self, tail: str) -> None:
        """An export in both formats, and in one that does not exist."""
        joint = "&" if "?" in tail else "?"
        for fmt in ("xlsx", "docx"):
            self.get(f"/export/{fmt}/{tail}")
        self.get(f"/export/pdf/{tail}{joint}x=1")

    def upload(self, *files: tuple[str, bytes], **data: str) -> None:
        self.post("/upload", data=data, files=[("files", (n, b, "text/xml")) for n, b in files])

    # ── what the sequences load ───────────────────────────────────────────────────────────────
    def fixture(self, relative: str, *, strip_title: bool = False) -> tuple[str, bytes]:
        path = self.fixtures / relative
        data = path.read_bytes()
        if strip_title:  # one Project of several versions, not several of one (ADR-0375)
            data = re.sub(rb"<Title>.*?</Title>", b"", data, flags=re.S)
        return path.name, data

    def goldens(self) -> None:
        self.upload(*(self.fixture(f"golden/project2_5/{n}.mspdi.xml") for n in GOLDENS))

    def rig(self) -> None:
        self.upload(*rig_files())


GOLDENS = ("Project2", "Project5")
#: The newer golden's session key, and an activity on its driving path.
P5, UID = "Project5", 143
MON = dt.datetime(2026, 1, 5, 8, 0)
DAY = 480


def rig_files() -> list[tuple[str, bytes]]:
    """Two versions of a made-up schedule with what no fixture has: a cost on every task, two margin
    activities, a completed one and a link that slipped. Written in the tool's own Save format."""
    from schedule_forensics.importers.json_schedule import to_json_text
    from schedule_forensics.model.relationship import Relationship, RelationshipType
    from schedule_forensics.model.schedule import Schedule
    from schedule_forensics.model.task import Task

    def version(status: int, stretch: int, margin: int) -> Schedule:
        rows = (
            (1, "Start works", 2, 100),
            (2, "Design", 8, 60 if status > 5 else 20),
            (3, "Build frame", 12 + stretch, 0),
            (4, "Fit out", 9, 0),
            (5, "Frame margin", margin, 0),
            (6, "Commission", 6, 0),
            (7, "Schedule margin", 5, 0),
            (8, "Hand over", 1, 0),
        )
        tasks = tuple(
            Task(
                unique_id=u,
                name=name,
                duration_minutes=days * DAY,
                percent_complete=done,
                actual_start=MON if done else None,
                actual_finish=MON + dt.timedelta(days=1, hours=9) if done == 100 else None,
                baseline_duration_minutes=days * DAY,
                budgeted_cost=float(1000 * u),
            )
            for u, name, days, done in rows
        )
        links = ((1, 2), (2, 3), (3, 4), (3, 5), (5, 6), (4, 6), (6, 7), (7, 8))
        return Schedule(
            name="Rig",
            project_start=MON,
            status_date=MON + dt.timedelta(days=status),
            tasks=tasks,
            relationships=tuple(
                Relationship(predecessor_id=p, successor_id=s, type=RelationshipType.FS)
                for p, s in links
            ),
        )

    return [
        ("rig_v1.json", to_json_text(version(4, 0, 6)).encode()),
        ("rig_v2.json", to_json_text(version(9, 3, 2)).encode()),
    ]


def _book(headers: tuple[str, ...], *rows: tuple[object, ...], title: str = "Sheet1") -> bytes:
    from schedule_forensics.reports.tableset import Table, TableSet
    from schedule_forensics.reports.xlsx import render_xlsx

    return render_xlsx(TableSet("list", (Table(title, headers, rows),)))


def _filled_in(s: Session, what: str, *rows: tuple[object, ...]) -> bytes:
    """The workbook the page itself hands out, filled in — so its headers are the route's own."""
    from schedule_forensics.reports.xlsx_read import read_xlsx

    book = read_xlsx(s.client.get(f"/export/xlsx/{what}-template").content)
    title, sheet = next(iter(book.items()))
    return _book(tuple(sheet[0]), *rows, title=title)


def _list(shift: int = 0) -> bytes:
    day = f"{20 + shift:02d}"
    return _book(
        ("Swimlane", "Task", "Start", "Finish", "% Complete"),
        ("Civil", "Pour slab", "03/02/2026", f"03/{day}/2026", 50),
        ("Civil", "Cure slab", f"03/{day}/2026", "04/10/2026", 0),
        ("Steel", "Raise frame", "04/13/2026", "05/22/2026", 0),
        ("Steel", "Frame up", "05/22/2026", "05/22/2026", 0),
    )


# ───────────────────────────────────────── the sequences ─────────────────────────────────────────


def _tasks_on(s: Session, page: str) -> list[str]:
    """The keys the page's own link form offers, in its order."""
    which = "compare" if page == "/onepager-compare" else "timeline"
    state = s.client.get(f"/onepager/api/state?page={which}").json()
    return [row["key"] for row in state["linkable"]]


def _link(keys: list[str], pred: int, succ: int, kind: str) -> dict[str, str]:
    return {"pred": keys[pred], "succ": keys[succ], "kind": kind}


def onepager(s: Session) -> None:
    page = ("/onepager",)
    up = {"file": ("list.xlsx", _list())}
    s.post("/onepager/upload", files={"file": ("bad.xlsx", b"no workbook")})
    s.get(*page)
    s.post("/onepager/upload", data={"layout": "rows"}, files=up)
    s.get(*page)
    s.post("/onepager/upload", files=up)
    s.get(*page)
    s.post("/onepager/title", data={"title": "Bay 4 <one page>"})
    for data in (
        {"start": "2026-03-01", "end": "2026-05-31"},
        {"start": "2026-06-01", "end": "2026-05-31"},
        {"start": "soon"},
    ):
        s.post("/onepager/window", data=data)
        s.get(*page)
    s.post("/onepager/window", data={"action": "clear"})
    for today in ("2026-04-01", "nonsense"):
        s.post("/onepager/today", data={"today": today})
        s.get(*page)
    keys = _tasks_on(s, "/onepager")
    for link in ((0, 2, "FS"), (1, 2, "SS"), (2, 2, "FS"), (2, 0, "FS")):
        s.post("/onepager/links", data=_link(keys, *link))
        s.get(*page)
    s.post("/onepager/links", data={"pred": "nothing", "succ": keys[0]})
    s.post("/onepager/links", data={"action": "remove", **_link(keys, 0, 2, "FS")})
    s.get(*page, "/export/pptx/onepager")
    s.both("onepager")
    s.both("onepager-template")
    s.post("/onepager/links", data={"action": "clear"})
    s.post("/onepager/today", data={"action": "clear"})
    s.post("/onepager/clear")
    s.get(*page, "/export/pptx/onepager", "/export/xlsx/onepager")
    _marco(s)


def _marco(s: Session) -> None:
    """What Marco brought (ADR-0612): steps back and forward, a slide opened again, risks, a
    schedule with its fields, several schedules, items by hand, the looks, the studio's calls."""
    page = ("/onepager",)
    s.post("/onepager/undo", data={"next": "/onepager"})
    s.post("/onepager/redo", data={"next": "/onepager-compare"})
    s.post("/onepager/example")
    s.get(*page, "/export/pdf/onepager", "/onepager/api/state", "/export/xlsx/risks-template")
    slide = s.client.get("/export/pptx/onepager").content
    risks = s.client.get("/export/xlsx/risks-template").content
    s.post("/onepager/risks/upload", files={"file": ("risks.xlsx", risks)})
    s.get(*page)
    s.post("/onepager/risks", data={"action": "clear"})
    hand = {"action": "add", "kind": "task", "name": "By hand", "lane": "Dallas"}
    s.post("/onepager/manual", data={**hand, "start": "2027-05-01", "finish": "2027-06-01"})
    s.post("/onepager/timescale", data={"row1": "years", "row2": "quarters", "row3": "months"})
    s.post("/onepager/colours", data={"action": "default"})
    s.post("/onepager/grounds", data={"action": "default"})
    s.get(*page)
    s.post("/onepager/restore/upload", files={"file": ("slide.pptx", slide)})
    s.get(*page)
    name, plan = s.fixture("golden/project2_5/Project2.mspdi.xml")
    s.post("/onepager/upload", files={"file": (name, plan)})
    s.post("/onepager/upload", data={"add": "1"}, files={"file": (f"2-{name}", plan)})
    s.get(*page)
    s.post("/onepager/parts", data={"action": "remove", "part": "2"})
    s.post("/onepager/mapping", data={"lane": "Text1", "include": "Flag1"})
    s.post("/onepager/percent", data={"percent": "off"})
    s.get(*page)
    for action, sent in (
        ("title", {"page": "timeline", "title": "By a call"}),
        ("preview", {"page": "timeline", "today": "2027-03-01"}),
        ("undo", {"page": "timeline"}),
        ("nothing", {}),
    ):
        s.post(f"/onepager/api/{action}", json=sent)


def onepager_compare(s: Session) -> None:
    page = "/onepager-compare"
    s.get("/export/pptx/onepager-compare")
    for slot, shift in (("prior", 0), ("current", 5), ("sideways", 0)):
        files = {"file": (f"{slot}.xlsx", _list(shift))}
        s.post(f"{page}/upload", data={"slot": slot}, files=files)
        s.get(page)
    s.post(f"{page}/title", data={"title": "June against July"})
    s.post(f"{page}/window", data={"start": "2026-03-01", "end": "2026-06-30"})
    s.post(f"{page}/today", data={"today": "2026-04-01"})
    s.post(f"{page}/links", data=_link(_tasks_on(s, page), 0, 1, "FS"))
    s.get(page, "/export/pptx/onepager-compare")
    s.both("onepager-compare")
    s.post(f"{page}/swap")
    s.get(page)
    s.post(f"{page}/links", data={"action": "clear"})
    s.post(f"{page}/window", data={"action": "clear"})
    s.post(f"{page}/today", data={"action": "clear"})
    s.post(f"{page}/clear")
    s.get(page)
    # what Marco brought (ADR-0612)
    s.post(f"{page}/example")
    s.get("/export/pdf/onepager-compare", "/onepager/api/state?page=compare")
    slide = s.client.get("/export/pptx/onepager-compare").content
    risks = s.client.get("/export/xlsx/risks-template").content
    s.post(f"{page}/risks/upload", files={"file": ("risks.xlsx", risks)})
    s.post(f"{page}/risks", data={"action": "clear"})
    s.post(f"{page}/timescale", data={"row1": "years", "row2": "quarters", "row3": "months"})
    s.post(f"{page}/colours", data={"action": "default"})
    s.post(f"{page}/grounds", data={"action": "default"})
    s.post(f"{page}/restore/upload", files={"file": ("slide.pptx", slide)})
    for slot, which in (("prior", "Project2"), ("current", "Project5")):
        name, plan = s.fixture(f"golden/project2_5/{which}.mspdi.xml")
        s.post(f"{page}/upload", data={"slot": slot}, files={"file": (name, plan)})
    s.post(f"{page}/mapping", data={"slot": "current", "lane": "Text1", "include": "Flag1"})
    s.post(f"{page}/target", data={"target": "143"})
    s.post(f"{page}/slack", data={"show": "on"})
    s.post(f"{page}/push", data={"push": "on"})
    s.post(f"{page}/percent", data={"percent": "off"})
    s.get(page)


def drills(s: Session) -> None:
    """The GET routes that answer only a refusal without a question: which bar, which metric."""
    from schedule_forensics.engine.metrics import ribbon_offender_map
    from schedule_forensics.engine.resources import compute_resource_loading

    s.goldens()
    st = s.app.state.session
    a = st.analysis_for(P5, st.schedules[P5])
    metric = next(m for m, uids in ribbon_offender_map(a.scoped, a.cpm, a.audit).items() if uids)
    res = next(r for r in compute_resource_loading(a.scoped, a.cpm, "month").resources if r.series)
    name, pair = P5, f"a={GOLDENS[0]}.mspdi.xml&b={GOLDENS[1]}.mspdi.xml"
    s.get(
        f"/api/driving/{name}?target={UID}",
        f"/api/driving/{name}?target=999999",
        "/api/driving/nobody?target=1",
        f"/driving-path?target={UID}",
        f"/driving-path?target={UID}&source=1",
        f"/api/driving-path?uid={UID}",
        f"/api/workbench/drill?metric=DCMA06&file={name}",
        "/api/workbench/drill?metric=nope&file=nobody",
        "/api/workbench",
        f"/api/activities/drill?uids={UID},1,2&file={name}",
        "/api/activities/drill?uids=٣&file=nobody",
        "/api/group-values?field=Resource",
        "/groups?field=Critical&value=Yes&breakdown=Critical",
        "/compare?a=1&b=0",
        "/path",
        f"/analysis/{name}",
        f"/card/{name}",
        f"/wbs/{name}",
        "/analysis/nobody",
        "/card/nobody",
        "/wbs/nobody",
        "/api/wbs/nobody",
        "/api/analysis/nobody",
    )
    for tail in (
        f"driving-tiers/{name}?target={UID}",
        f"path/{name}?target={UID}",
        "field-forecast?field=Resource",
        "field-forecast?field=nope",
        *(f"float-band/{name}?band={b}" for b in (0, 1, 99)),
        f"ribbon-drill/{name}?metric={metric}",
        f"ribbon-drill/{name}?metric=nope",
        f"workbench-drill/{name}?metric=DCMA06",
        f"resource-drill?resource={res.resource_id}&period={res.series[0].period}&bucket=month",
        "resource-drill?resource=999&period=2026-01&bucket=month",
        f"activities-drill?uids={UID},1&file={name}",
        f"activities/{name}?uids={UID},1&cols=Critical,Resource%20Names",
        f"whatif?{pair}",
        f"whatif-added?{pair}",
        "whatif?a=nobody&b=nobody",
        f"analysis/{name}",
        "analysis/nobody",
        "wbs/nobody",
        "activities/nobody?uids=1",
        "driving-tiers/nobody?target=1",
    ):
        s.both(tail)
    s.get(f"/download/{name}", "/download/nobody")


def margin(s: Session) -> None:
    s.rig()
    views = ("/margin", "/api/margin", "/api/margin/dashboard", "/api/margin/risk?iterations=100")
    s.get(*views, "/evm", "/portfolio", "/api/dashboard")
    key = next(reversed(s.app.state.session.schedules))
    for form in (
        f"key={key}&uid=5&uid=4&uid=x&uid=999",
        f"key={key}",
        f"key={key}&action=reset&back=/analysis/{key}",
        "key=nobody&uid=5&back=//elsewhere",
    ):
        s.post("/margin/confirm", content=form, headers={"content-type": FORM})
        s.get("/api/margin", "/api/dashboard")
    band = {f"phase{i}": f"2026-0{i + 1}-05" for i in range(4)}
    band |= {f"low{i}": "0.5" for i in range(3)} | {f"high{i}": "1.5" for i in range(3)}
    s.post("/margin/band", data={**band, "watch_pct": "60", "ca_pct": "40"})
    s.get(*views)
    s.post("/margin/band", data={**band, "low1": "x", "watch_pct": "x"})
    s.get("/margin")
    s.both("margin")
    s.both("evm")
    s.both("resources")
    s.post("/margin/band", data={"action": "clear"})
    s.get("/margin")


def sra(s: Session) -> None:
    empty = {"file": ("f.xlsx", b"no workbook")}
    s.post("/sra/grid", data={"deltas": "[]"})
    s.post("/sra/import/risk-register", files=empty)
    s.rig()
    s.get("/sra", "/api/sra?iterations=100", "/api/sra/ssi?iterations=100")
    s.post("/sra/risk", data={"low": "80", "ml": "100", "high": "x"})
    s.post("/sra/risk", data={"low": "80", "ml": "100", "high": "140"})
    s.post(
        "/sra/risk",
        data={"low": "", "uid": "3", "opt_days": "9", "ml_days": "15", "pess_days": "30"},
    )
    s.get("/sra", "/api/sra?iterations=100")
    risk = {"name": "Late steel", "prob": "40", "affected": "3,4", "consequence": "4"}
    s.post("/sra/risk-register", data={**risk, "impact_days": "5"})
    s.post("/sra/risk-register", data={**risk, "name": "Rain", "impact_pct": "12.5"})
    s.post("/sra/risk-register", data={"name": "", "prob": "x"})
    s.get("/sra")
    leg = {"low": "2", "ml": "4", "high": "9"}
    s.post("/sra/branch", data={"name": "Weld", "prob": "30", "after_uid": "3", "before_uid": "4"})
    s.post(
        "/sra/branch",
        data={"name": "Weld", "prob": "30", "after_uid": "3", "before_uid": "4", **leg},
    )
    legs = {f"{x}_{k}": v for x in "ab" for k, v in leg.items()}
    ends = {"a_after": "3", "a_before": "4", "b_after": "4", "b_before": "6"}
    gate = {"name": "Gate", "monitor_uid": "3", "threshold": "13"}
    s.post("/sra/conditional", data={**gate, **legs, **ends})
    s.post("/sra/conditional", data={**gate, "monitor_uid": "999"})
    s.get("/sra")
    s.post("/sra/ssi-run-config", data={"focus_uid": "6", "correlation": "0.3", "use_risks": "1"})
    s.post("/sra/correlation-matrix", data={"uid_a": "3", "uid_b": "4", "rho": "0.5"})
    s.post(
        "/sra/correlation-matrix", data={"action": "add-group", "uids": "3,4,6", "group_rho": "2"}
    )
    s.post("/sra/factor-table", data={"sub1": "45", "add5": "60"})
    s.post("/sra/factor", data={"uids": "3,4", "factor": "4"})
    s.post("/sra/load-from-schedule")
    s.post("/sra/auto-calc", data={"scope": "uids", "uids": "3,6"})
    s.post("/sra/auto-calc")
    deltas = [
        {"uid": 3, "factor": 5, "focus": True},
        {"uid": 4, "bc_days": 2.0, "wc_days": 21.0},
        {"uid": 6, "factor": 9},
        {"uid": 6, "bc_days": -1, "wc_days": "x"},
        {"uid": 1, "bc_days": 1},
        {"uid": 4, "bc_days": ""},
        {"uid": 999, "factor": 3},
    ]
    s.post("/sra/grid", data={"deltas": json.dumps(deltas)})
    s.post("/sra/grid", data={"deltas": "{"})
    runs = (
        "/api/sra/ssi?iterations=100",
        "/api/sra/grid",
        "/api/sra/oat",
        "/api/sra/jcl?iterations=100",
    )
    s.get("/sra", *runs)
    s.post(
        "/sra/jcl-config",
        data={
            "target_date": "2026-03-20",
            "target_cost": "40000",
            "td_share": "50",
            **{f"cost_{k}": v for k, v in (("low", "90"), ("ml", "100"), ("high", "130"))},
            "confidence": "70",
        },
    )
    s.get("/sra", "/api/sra/jcl?iterations=100")
    s.post("/sra/jcl-config", data={"reset": "1"})
    s.both("sra")
    s.both("sra-registry")
    s.get("/export/xlsx/risk-register-template", "/export/xlsx/task-risk-template")
    filled: dict[str, tuple[tuple[object, ...], ...]] = {
        "risk-register": (
            ("R9", "Import", 50, 4, 3, "3;4"),
            ("R10", "No such task", 20, 2, 9, 999),
        ),
        "task-risk": ((3, "Build frame", 15, 4, "", ""), (4, "Fit out", 9, "", 7, 14)),
    }
    for what, rows in filled.items():
        blob = _filled_in(s, what, *rows)
        s.post(f"/sra/import/{what}", files={"file": (f"{what}.xlsx", blob)})
        s.get("/sra")
        s.post(f"/sra/import/{what}", files=empty)
        s.get("/sra")
    s.get("/sra/ssi/save")
    saved = s.client.get("/sra/ssi/save").content
    s.post("/sra/risk", data={"clear": "1"})
    s.post("/sra/risk-register", data={"action": "clear"})
    s.post("/sra/branch", data={"action": "clear"})
    s.post("/sra/conditional", data={"action": "clear"})
    s.get("/sra")
    s.post("/sra/ssi/load", files={"setup": ("setup.json", saved)})
    s.post("/sra/ssi/load", files={"setup": ("setup.json", b"{")})
    s.get("/sra")


class _Model(BaseHTTPRequestHandler):
    """An OpenAI-compatible server on this machine that always says the same."""

    def log_message(self, *args: object) -> None:
        return None

    def _send(self, obj: dict[str, Any]) -> None:
        body = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        self._send({"object": "list", "data": [{"id": "oracle-model", "object": "model"}]})

    def do_POST(self) -> None:
        self.rfile.read(int(self.headers.get("Content-Length", "0")))
        said = {"role": "assistant", "content": "The finish moved. See the cited activities."}
        self._send({"choices": [{"message": said, "finish_reason": "stop"}]})


@contextmanager
def _a_model() -> Iterator[str]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Model)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()


_QUESTIONS = ("Is the project improving over time?", "Which activity drives UID 143?", "")


def ask_without_a_model(s: Session) -> None:
    s.post("/api/ask", data={"question": _QUESTIONS[0]})
    s.get("/export/xlsx/ask")
    s.goldens()
    s.post("/settings", data={"backend": "null"})
    s.get("/settings")
    for question in _QUESTIONS:
        s.post("/api/ask", data={"question": question})
        s.post(f"/api/ask/{P5}", data={"question": question})
        s.both("ask")
    s.post("/api/ask/nobody", data={"question": _QUESTIONS[0]})
    s.get("/brief", "/briefing", "/api/ai/briefing", f"/api/ai/narrative?key={P5}")
    s.both("brief")
    s.both("briefing")
    s.post("/api/translate", json={"lang": "es", "texts": ["Finish", "not in any catalogue"]})
    s.post("/api/translate", json={"lang": "xx", "texts": "no list"})
    s.post("/api/translate", content=b"{")


def ai_with_a_model(s: Session) -> None:
    s.goldens()
    with _a_model() as at:
        s.hide.append((at.encode(), b"<MODEL>"))
        config = {"backend": "openai", "model": "oracle-model", "openai_endpoint": f"http://{at}"}
        for mode in ("strict", "annotate", "interpretive"):
            s.post("/settings", data={**config, "qa_mode": mode})
            s.post("/api/ask", data={"question": _QUESTIONS[0]})
            s.post(f"/api/ask/{P5}", data={"question": _QUESTIONS[1]})
        s.post("/settings", data={**config, "second_backend": "openai", "second_model": "second"})
        s.post("/api/ask", data={"question": _QUESTIONS[0]})
        s.get("/settings", "/", f"/api/ai/models?kind=openai&endpoint=http://{at}")
        s.get("/api/ai/briefing", f"/api/ai/narrative?key={P5}", f"/api/driving-path?uid={UID}")
        s.post("/api/translate", json={"lang": "fr", "texts": ["not in any catalogue"]})
        for query in (
            "kind=openai&endpoint=https://example.com",
            "kind=gateway&endpoint=https://example.com",
            "kind=ollama&endpoint=http://127.0.0.1:9",
            "kind=what",
        ):
            s.get(f"/api/ai/models?{query}")
        s.both("ask")
        s.post("/settings/ai-off")
        s.get("/settings", "/")


def session(s: Session) -> None:
    s.get("/launch", "/", "/help", "/healthz")
    s.post("/upload", files=[("files", ("notes.txt", b"no schedule", "text/plain"))])
    s.get("/")
    s.upload(("broken.xml", b"<Project"), ("empty.xml", b""))
    s.get("/")
    s.post("/example")
    s.get("/", "/api/dashboard", "/portfolio", "/mission")
    s.upload(
        *(s.fixture(f"test_projects/TP4_DataCenter_v{i}.xml", strip_title=True) for i in (1, 2, 3)),
        file_meta=json.dumps(
            [{"name": "TP4_DataCenter_v1.xml", "path": "a/TP4_DataCenter_v1.xml"}]
        ),
        skipped_files=json.dumps(["readme.md"]),
    )
    s.get("/", "/api/dashboard", "/portfolio")
    s.goldens()
    s.get("/", "/portfolio")
    projects = re.findall(r'name=pids? value="([^"]+)"', s.client.get("/portfolio").text)
    pids = list(dict.fromkeys(projects))
    for pid in (*pids[:2], "nobody"):
        s.post("/project/select", data={"pid": pid, "next_url": "/portfolio"})
        s.get("/", "/trend")
    s.post("/project/combine", data={"pids": pids[:2], "title": "Both"})
    s.get("/portfolio", "/trend")
    for excluded in ("1", ""):
        s.post("/project/exclude", data={"key": P5, "excluded": excluded})
        s.get("/", "/trend")
    for uid, back in ((str(UID), "/analysis/x"), ("٣", "/"), ("", "//elsewhere")):
        s.post("/target", data={"uid": uid, "next_url": back})
        s.get("/", f"/analysis/{P5}")
    for parity in ("1", ""):
        s.post("/dcma/scope", data={"parity": parity, "next": f"/analysis/{P5}"})
        s.get(f"/analysis/{P5}", "/ribbon")
    for role in ("analyst", "pm", "nobody", ""):
        s.post("/role", data={"role": role})
        s.get("/")
    for lang in ("es", "xx", "en"):
        s.post("/language", data={"lang": lang, "next_url": "/trend"})
        s.get("/trend")
    s.post("/fields/roles", data={"wbs": "nope", "cost_account": "Resource"})
    s.get("/groups", f"/wbs/{P5}")
    for gb in ("4", "-1", "x"):
        s.post("/session/ram-threshold", data={"gb": gb})
        s.get("/")
    s.post("/session/wipe")
    s.get("/", "/portfolio", "/api/dashboard")


def filtered(s: Session) -> None:
    """The session-wide filter, set on one page and in force on all of them."""
    s.goldens()
    s.get("/groups?field=Critical&value=Yes&apply=1")
    s.get(
        *("/", "/trend", "/evolution", "/integrity", "/compare", "/path", "/driving-path"),
        *("/performance", "/ribbon", "/scorecards", "/workbench", "/volatility", "/curves"),
        *("/forecast", "/scurve", "/cei", "/resources", "/evm", "/risks", "/standards"),
        *(f"/analysis/{P5}", f"/card/{P5}", f"/wbs/{P5}", "/brief", "/briefing", "/mission"),
    )
    for export in ("trend", "evolution", "integrity", "compare", "performance", "ribbon", "cei"):
        s.both(export)


def unmarked(s: Session) -> None:
    """UNCLASSIFIED: every page and workbook carries the other marking (LAW 1)."""
    s.goldens()
    s.post("/settings", data={"classification": "UNCLASSIFIED", "backend": "null"})
    s.get("/", "/launch", "/trend", f"/analysis/{P5}", "/export/xlsx/trend", "/export/docx/trend")


def refused(s: Session) -> None:
    """What a stranger gets: another site's page, another host's name."""
    s.goldens()
    s.post("/role", data={"role": "analyst"}, headers={"sec-fetch-site": "cross-site"})
    s.post("/session/wipe", headers={"origin": "https://example.com"})
    s._keep("GET", "/ (another host)", s.client.get("/", headers={"host": "example.com"}))
    s.get("/nowhere", "/static/nothing.js", "/upload")


def lifecycle(s: Session) -> None:
    """LAST: stopping seals this process's schedule cache for good."""
    s.post("/api/heartbeat")
    s.post("/api/closing")
    s.get("/api/whoami", "/api/system")
    s.post("/api/shutdown")
    assert s.app.state.shutting_down


SEQUENCES: tuple[Callable[[Session], None], ...] = (
    onepager,
    onepager_compare,
    drills,
    margin,
    sra,
    ask_without_a_model,
    ai_with_a_model,
    session,
    filtered,
    unmarked,
    refused,
    lifecycle,  # the last, on purpose
)


def reached(app: Any, answers: dict[str, bytes]) -> dict[tuple[str, str], set[int]]:
    """Which declared route each recorded answer came from, by the app's OWN matcher, and the
    statuses it gave: the measure of what the sequences (and the corpus) can see at all."""
    from starlette.routing import Match

    found: dict[tuple[str, str], set[int]] = {}
    for label, body in answers.items():
        method, url = re.search(r"\b(GET|POST) (/\S*)", label).groups()  # type: ignore[union-attr]
        scope = {"type": "http", "method": method, "path": url.split("?")[0], "root_path": ""}
        for route in app.routes:
            if route.matches({**scope, "headers": []})[0] is Match.FULL:
                status = int(body.split(b"\n", 1)[0])
                found.setdefault((method, route.path), set()).add(status)
                break
    return found


def play(
    fixtures: Path, names: tuple[str, ...] = (), sent: list[tuple[str, set[str]]] | None = None
) -> dict[str, bytes]:
    """Play every sequence (or those named) and return every answer, in order; what each POST was
    sent goes into ``sent``."""
    out: dict[str, bytes] = {}
    for sequence in SEQUENCES:
        if not names or sequence.__name__ in names:
            session = Session(f"<{sequence.__name__}>", out, fixtures)
            sequence(session)
            if sent is not None:
                sent += session.sent
    return out
