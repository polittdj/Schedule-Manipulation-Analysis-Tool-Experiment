"""The click-through half of the render oracle sees every route, and does not shrink (ADR-0599).

``tests/web/oracle_sequences.py`` was written because 47 of the 50 POST routes had never been sent
by the corpus and 17 GET routes had only ever refused. These guards keep that from coming back:
every declared route gives at least one real answer (below 400) to the two halves together, each
sequence keeps its steps, every field a POST sends is one its route reads, and the headers a route
sets by hand are kept.
"""

from __future__ import annotations

import json
import logging
import sys
from collections import Counter
from collections.abc import Callable
from contextlib import AbstractContextManager
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests" / "web"))

import oracle_corpus  # noqa: E402
import oracle_sequences as sequences  # noqa: E402

from schedule_forensics.web import lodestar_desk as desk_mod  # noqa: E402

FIXTURES = ROOT / "tests" / "fixtures"
#: Steps per sequence. A step more is an edit here; a step less is a page nobody looks at any more.
STEPS = {
    "onepager": 70,  # 42 before Marco (ADR-0612)
    "onepager_compare": 40,  # 23 before him
    "drills": 92,
    "margin": 38,
    "sra": 64,
    "ask_without_a_model": 34,
    "ai_with_a_model": 29,
    "session": 80,
    "filtered": 49,
    "unmarked": 8,
    "refused": 7,
}


#: Two routes read the form themselves, so FastAPI knows none of their fields.
READS_ITS_OWN_FORM = {
    "/margin/confirm": {"key", "action", "back", "uid"},
    "/margin/band": {"action", "watch_pct", "ca_pct"}
    | {f"phase{i}" for i in range(4)}
    | {f"{bound}{i}" for bound in ("low", "high") for i in range(3)},
}
#: And one page its address: a filter has as many pairs as the operator adds.
READS_ITS_OWN_ADDRESS = {
    "/groups": {"field", "value", "apply", "breakdown"},
    "/onepager/api/state": {"page"},
}
SENT: list[tuple[str, set[str]]] = []


#: Marco's forms are read by his actions (ADR-0612), so FastAPI knows none of their fields either.
#: What each action ASKED its form for while the clicks were played: observed, not typed here.
ASKED: dict[tuple[str, str], set[str]] = {}


class _Watched(dict[str, str]):
    """A form that writes down what it is asked for."""

    def __init__(self, given: dict[str, str], asked: set[str]) -> None:
        super().__init__(given)
        self._asked = asked

    def get(self, key: str, default: Any = None) -> Any:
        self._asked.add(key)
        return super().get(key, default)

    def __contains__(self, key: object) -> bool:
        self._asked.add(str(key))
        return super().__contains__(key)

    def __getitem__(self, key: str) -> str:
        self._asked.add(key)
        return super().__getitem__(key)


def _marco_reads(path: str) -> set[str]:
    if path in ("/onepager/undo", "/onepager/redo"):
        return {"next"}
    page = "compare" if path.startswith("/onepager-compare") else "timeline"
    if path in desk_mod._UPLOAD_KINDS:
        return {"file"} | ASKED.get(("upload", page), set())
    return ASKED.get(desk_mod._FORM_ROUTES.get(path, ("", "")), set())


#: Whether the package's log records reach the root logger: before the clicks, and after them.
PROPAGATES: list[bool] = []


@pytest.fixture(scope="module")
def answers(
    put_logging_back: Callable[[], AbstractContextManager[None]],
) -> dict[str, bytes]:
    # `lifecycle` stops an app for good and seals this process's cache with it: it is played by the
    # proof tool, in a process of its own, and by its own test below
    names = tuple(f.__name__ for f in sequences.SEQUENCES if f is not sequences.lifecycle)
    SENT.clear()
    log = logging.getLogger("schedule_forensics")
    PROPAGATES[:] = [log.propagate]
    real = desk_mod.studio_actions.perform

    def watched(st: Any, history: Any, action: str, params: Any, **kw: Any) -> Any:
        page = desk_mod.studio_actions.page_of(params.get("page"))
        asked = ASKED.setdefault((action, page), set())
        return real(st, history, action, _Watched(dict(params), asked), **kw)

    with put_logging_back(), pytest.MonkeyPatch.context() as patch:
        patch.setattr(desk_mod.studio_actions, "perform", watched)
        played = sequences.play(FIXTURES, names, SENT)
    PROPAGATES.append(log.propagate)
    return played


def test_every_sequence_keeps_its_steps(answers: dict[str, bytes]) -> None:
    steps = Counter(label.split(" ", 1)[0].strip("<>") for label in answers)
    assert dict(steps) == STEPS
    assert sequences.SEQUENCES[-1] is sequences.lifecycle  # nothing may come after it


def test_the_clicks_leave_the_log_as_they_found_it(answers: dict[str, bytes]) -> None:
    """Building the app sets ``propagate = False`` (right for the tool, LAW 1). Left behind by this
    file's one fixture, it emptied ``caplog`` for four importer tests that ran after it."""
    assert PROPAGATES[0] == PROPAGATES[1]


def test_nothing_a_sequence_does_is_a_server_error(answers: dict[str, bytes]) -> None:
    assert not [label for label, body in answers.items() if body[:1] == b"5"]


def test_every_route_gives_a_real_answer_to_the_oracle(answers: dict[str, bytes]) -> None:
    """The sequences', and for a plain page the corpus' own ``[loaded]`` stage."""
    from fastapi.testclient import TestClient

    from schedule_forensics.web.app import SessionState, create_app

    client = TestClient(create_app(SessionState()))
    app = client.app
    real = {
        route
        for route, statuses in sequences.reached(app, answers).items()
        if any(status < 400 for status in statuses)
    }
    declared = {
        (method, route.path)
        for route in app.routes  # type: ignore[attr-defined]
        for method in (getattr(route, "methods", None) or ())
        if method in ("GET", "POST")
    }
    assert len(declared) == 191  # ADR-0612: +30, Marco's; was 161
    server = {("POST", f"/api/{x}") for x in ("heartbeat", "closing", "shutdown")}  # `lifecycle`'s
    left = {route for route in declared - real - server if route[0] == "GET"}
    assert declared - real - server == left, sorted(declared - real - server - left)
    oracle_corpus._enter_stage(client, "[loaded]")
    pages = {
        f"[loaded] {label.key()}": sequences.recorded(client.get(label.url))
        for label in oracle_corpus.corpus(app, "[loaded]")
        if sequences.reached(app, {f"GET {label.url}": b"200\n"}).keys() & left
    }
    real |= {
        route
        for route, statuses in sequences.reached(app, pages).items()
        if any(status < 400 for status in statuses)
    }
    assert not declared - real - server, f"no half of the oracle sees {declared - real - server}"


def test_every_field_a_click_sends_is_one_its_route_reads(answers: dict[str, bytes]) -> None:
    """A POST answers 303 whether it did anything or not: with a field's name misspelled the click
    does nothing, the pages after it still answer, and the oracle would look at an untouched app."""
    from fastapi.testclient import TestClient
    from starlette.routing import Match

    from schedule_forensics.web.app import SessionState, create_app

    app = TestClient(create_app(SessionState())).app
    posts = [r for r in app.routes if "POST" in (getattr(r, "methods", None) or ())]  # type: ignore[attr-defined]
    unread, asked = [], set()
    for url, fields in SENT:
        scope = {"type": "http", "method": "POST", "path": url, "root_path": "", "headers": []}
        route = next((r for r in posts if r.matches(scope)[0] is Match.FULL), None)
        if route is None:
            continue
        asked |= {(route.path, f) for f in fields}
        reads = {p.alias for p in route.dependant.body_params}
        reads |= READS_ITS_OWN_FORM.get(route.path, set()) | _marco_reads(route.path)
        unread += [f"{url} is sent {f!r}" for f in sorted(fields - reads)]
    assert not unread
    assert len(asked) >= 133, "the clicks fill in fewer fields than they did"  # as of ADR-0599


def test_every_query_name_an_address_carries_is_one_its_route_reads(
    answers: dict[str, bytes],
) -> None:
    """The same of a GET: a misspelled query name is ignored, and the page is the one without it."""
    from fastapi.testclient import TestClient
    from starlette.routing import Match

    from schedule_forensics.web.app import SessionState, create_app

    routes = TestClient(create_app(SessionState())).app.routes  # type: ignore[attr-defined]
    unread, asked = [], set()
    for label in answers:
        step = label.split(" ", 2)[2]
        if not step.startswith("GET ") or "?" not in step:
            continue
        path, query = step.removeprefix("GET ").split("?", 1)
        scope = {"type": "http", "method": "GET", "path": path, "root_path": "", "headers": []}
        route = next((r for r in routes if r.matches(scope)[0] is Match.FULL), None)
        if route is None or not hasattr(route, "dependant"):
            continue
        sent = set(parse_qs(query, keep_blank_values=True)) - {"x"}  # `both`: an address of its own
        reads = {p.alias for p in route.dependant.query_params}
        reads |= READS_ITS_OWN_ADDRESS.get(route.path, set())
        asked |= {(route.path, name) for name in sent}
        unread += [f"{path} is asked with {name!r}" for name in sorted(sent - reads)]
    assert not unread
    assert len(asked) >= 39, "the addresses carry fewer names than they did"  # as of ADR-0599


def test_the_headers_a_route_sets_are_kept(answers: dict[str, bytes]) -> None:
    kept = [json.loads(body.split(b"\n", 2)[1]) for body in answers.values()]
    assert {name for seen in kept for name in seen} == {
        *("content-type", "content-disposition", "cache-control", "location")
    }
    by_step = dict(zip((label.split(" ", 2)[2] for label in answers), kept, strict=True))
    # ADR-0612: nothing of the One-Pager's is stored by a browser. Was: the location alone
    want = {"cache-control": "no-store", "location": "/onepager"}
    assert by_step["POST /onepager/title"] == want
    assert by_step["GET /export/xlsx/trend"]["content-disposition"].startswith("attachment; ")


def test_a_click_that_should_change_the_page_changes_it(answers: dict[str, bytes]) -> None:
    """A POST answers 303 whether it did anything or not. Where a page is asked before and after,
    the two must differ: a form field that lost its name would leave them equal."""
    by_name: dict[str, list[tuple[str, bytes]]] = {}
    for label, body in answers.items():
        name, _, step = label.split(" ", 2)
        by_name.setdefault(name, []).append((step, body))
    same = []
    for name, steps in by_name.items():
        for page in ("/onepager", "/onepager-compare", "/sra", "/margin", "/groups"):
            seen = [body for step, body in steps if step == f"GET {page}"]
            if len(seen) > 1 and len(set(seen)) < 2:
                same.append(f"{name} {page}")
    assert not same


def test_the_lifecycle_sequence_stops_the_app(tmp_path: Path) -> None:
    """In a process of its own, as the proof tool plays it."""
    import os
    import subprocess

    code = (
        "import sys; from pathlib import Path\n"
        f"sys.path.insert(0, {str(ROOT / 'tests' / 'web')!r})\n"
        "import oracle_sequences as s\n"
        f"out = s.play(Path({str(FIXTURES)!r}), ('lifecycle',))\n"
        "assert len(out) == 5 and all(b[:3] == b'200' for b in out.values()), out\n"
    )
    got = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=dict(os.environ),
        capture_output=True, text=True, timeout=120, check=False,
    )  # fmt: skip
    assert got.returncode == 0, got.stderr
