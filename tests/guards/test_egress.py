"""Network-egress guard (§7 / §6.G): the runtime must stay local-only.

This is the §7 acceptance check — it fails if a forbidden HTTP/cloud client
could reach the shipped runtime, or if a cloud SDK is importable.
"""

from __future__ import annotations

import ast
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

from schedule_forensics import net_guard

SRC = Path(net_guard.__file__).resolve().parent


def test_no_forbidden_runtime_dependencies() -> None:
    # The shipped package declares no remote-HTTP / cloud-SDK runtime dependency.
    assert net_guard.forbidden_runtime_dependencies() == set()


def test_no_cloud_sdks_importable() -> None:
    assert net_guard.importable_cloud_sdks() == set()


def test_modern_llm_and_telemetry_sdks_are_forbidden() -> None:
    # PR-R3 (audit L4): the forbidden-distribution set covers the 2024-2026 LLM clients,
    # gateways, and phone-home telemetry SDKs, not just the first-wave provider SDKs. A
    # regression that dropped one would silently reopen an egress path in a future pyproject.
    dists = net_guard.FORBIDDEN_RUNTIME_DISTRIBUTIONS
    for name in (
        "google-genai",
        "groq",
        "together",
        "litellm",
        "langchain",
        "ollama",
        "sentry-sdk",
        "posthog",
        "datadog",
        "ddtrace",
        "opentelemetry-sdk",
    ):
        assert name in dists, name
    # The import-check set only carries modules that can never be a toolchain transitive dep.
    for name in ("groq", "together", "litellm", "langchain", "google.genai", "sentry_sdk"):
        assert name in net_guard.FORBIDDEN_CLOUD_MODULES, name


def test_assert_local_only_passes_in_clean_runtime() -> None:
    net_guard.assert_local_only()  # must not raise


def test_assert_local_only_trips_on_forbidden_dependency(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Simulate a forbidden HTTP client sneaking into the runtime dependency set.
    monkeypatch.setattr(net_guard, "runtime_requirement_names", lambda: {"requests", "pydantic"})
    assert net_guard.forbidden_runtime_dependencies() == {"requests"}
    with pytest.raises(net_guard.CUIEgressError, match="requests"):
        net_guard.assert_local_only()


def test_assert_local_only_trips_on_importable_cloud_sdk(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(net_guard, "importable_cloud_sdks", lambda: {"openai"})
    with pytest.raises(net_guard.CUIEgressError, match="openai"):
        net_guard.assert_local_only()


def test_runtime_requirement_names_parses_base_deps(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Base runtime deps are kept; ``extra``-gated (dev) requirements are dropped.
    monkeypatch.setattr(
        net_guard.importlib.metadata,
        "requires",
        lambda _dist: ["Pydantic>=2.0", "requests", 'pytest>=8; extra == "dev"'],
    )
    assert net_guard.runtime_requirement_names() == {"pydantic", "requests"}
    assert net_guard.forbidden_runtime_dependencies() == {"requests"}


def test_runtime_requirement_names_skips_a_blank_requirement_spec(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A requirement whose name portion is blank (strips to "") yields no regex match and is
    # silently skipped (net_guard.py branch 119->114) — a real dep on the same list is still kept.
    monkeypatch.setattr(
        net_guard.importlib.metadata,
        "requires",
        lambda _dist: ["   ", "pydantic>=2.0"],  # blank spec → no match → skipped
    )
    assert net_guard.runtime_requirement_names() == {"pydantic"}


def test_runtime_requirement_names_handles_no_metadata(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(net_guard.importlib.metadata, "requires", lambda _dist: None)
    assert net_guard.runtime_requirement_names() == set()


def test_missing_dist_metadata_fails_closed_not_opaque_crash(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A raw source checkout run without `pip install`, or a frozen build without bundled
    # metadata, makes importlib.metadata.requires() raise PackageNotFoundError. The guard must
    # turn that into a self-explaining CUIEgressError (fail closed), NOT let the bare
    # PackageNotFoundError propagate — under the pythonw desktop icon a bare crash is silent.
    def _raise(_dist: str) -> list[str]:
        raise net_guard.importlib.metadata.PackageNotFoundError(_dist)

    monkeypatch.setattr(net_guard.importlib.metadata, "requires", _raise)
    with pytest.raises(net_guard.CUIEgressError, match="dependency closure"):
        net_guard.runtime_requirement_names()
    with pytest.raises(net_guard.CUIEgressError, match="dependency closure"):
        net_guard.assert_local_only()


def test_importable_cloud_sdks_detects_present_module(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Simulate a cloud SDK being installed into the runtime.
    real_find_spec = net_guard.importlib.util.find_spec

    def fake(name: str) -> object | None:
        if name == "openai":
            return object()  # truthy spec → importable
        if name == "boto3":
            raise ValueError("bad parent package")  # exercise the except branch
        return real_find_spec(name) if name not in net_guard.FORBIDDEN_CLOUD_MODULES else None

    monkeypatch.setattr(net_guard.importlib.util, "find_spec", fake)
    assert net_guard.importable_cloud_sdks() == {"openai"}


@pytest.mark.parametrize(
    "host",
    ["127.0.0.1", "127.0.0.5", "localhost", "LOCALHOST", "::1", "[::1]", " 127.0.0.1 "],
)
def test_loopback_hosts_allowed(host: str) -> None:
    assert net_guard.is_loopback_host(host) is True


@pytest.mark.parametrize(
    "host",
    ["8.8.8.8", "example.com", "10.0.0.5", "169.254.1.1", "0.0.0.0", "", "::"],
)
def test_remote_or_unknown_hosts_rejected(host: str) -> None:
    assert net_guard.is_loopback_host(host) is False


# ── what the source imports, not only what pyproject declares (ADR-0610) ──────────────────────────

#: Every library from outside the standard library that a module of ``src/`` may import. A new one
#: is a LAW 1 decision: it belongs here, in ``pyproject.toml``, and in the table of transport
#: primitives of ``tests/ai/test_txlog_law1.py``.
OUTSIDE = {"fastapi", "jinja2", "pydantic", "uvicorn"}
#: The optional ``monitor`` extra: reads this machine's own counters.
OPTIONAL = {"psutil"}
#: Parts of an allowed library that load a forbidden one: the test client loads ``httpx``.
BRINGS_A_CLIENT = {"fastapi.testclient", "starlette.testclient"}
#: An import whose name no reader of the source can see.
UNSEEN = "<a name only known when it runs>"


def _imported(tree: ast.AST) -> Iterator[str]:
    """The dotted name of everything a module imports by a statement (also inside a function, a
    ``try`` or an ``if``) or by ``import_module`` or ``__import__`` with the name written out; with
    any other argument: :data:`UNSEEN`. For honest code, not against someone who hides an import:
    ``exec``, ``runpy``, a spec loaded by hand or ``getattr`` on ``importlib`` it does not see."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            yield from (f"{node.module}.{alias.name}" for alias in node.names)
            if node.module == "importlib" and any(a.name == "import_module" for a in node.names):
                yield UNSEEN  # under a name of its own nobody could follow it
        elif isinstance(node, ast.Call):
            called = getattr(node.func, "attr", None) or getattr(node.func, "id", None)
            if called in ("import_module", "__import__"):
                name = node.args[0] if node.args else None
                if isinstance(name, ast.Constant) and isinstance(name.value, str):
                    yield name.value
                else:
                    yield UNSEEN


def _outside(source: str) -> set[str]:
    """The libraries a source text brings in, by their top-level name; a part of one that loads a
    client under its own name."""
    known = sys.stdlib_module_names | {"schedule_forensics"}
    found = set()
    for name in _imported(ast.parse(source)):
        part = ".".join(name.split(".")[:2])
        found.add(part if part in BRINGS_A_CLIENT else name.split(".")[0])
    return found - known


def test_the_source_imports_no_library_that_is_not_named_here() -> None:
    """The egress guard reads what ``pyproject.toml`` DECLARES. ``import requests`` in a module,
    undeclared, passed every test: it fails on a clean machine and works, unseen, on any machine
    where something else has installed it (``pip-audit`` does). This reads the source itself."""
    found: dict[str, list[str]] = {}
    files = sorted(p for p in SRC.rglob("*") if p.suffix in (".py", ".pyw"))
    for path in files:
        for name in _outside(path.read_text(encoding="utf-8")):
            found.setdefault(name, []).append(path.relative_to(SRC).as_posix())
    assert len(files) >= 200
    assert set(found) == OUTSIDE | OPTIONAL, {k: found[k] for k in set(found) - OUTSIDE - OPTIONAL}
    assert found["psutil"] == ["web/system.py"]
    assert net_guard.runtime_requirement_names() >= OUTSIDE
    assert not (OUTSIDE | OPTIONAL) & net_guard.FORBIDDEN_RUNTIME_DISTRIBUTIONS


@pytest.mark.parametrize(
    "source,name",
    [
        ("import requests", "requests"),
        ("import json, httpx as quiet", "httpx"),
        ("from urllib3.util import retry", "urllib3"),
        ("try:\n    import requests\nexcept ImportError:\n    requests = None", "requests"),
        ("def f():\n    if True:\n        from aiohttp import web", "aiohttp"),
        ("import importlib\nimportlib.import_module('requests.adapters')", "requests"),
        ("__import__('openai')", "openai"),
        ("import importlib\nimportlib.import_module(chosen)", UNSEEN),
        ("from importlib import import_module as load\nload(chosen)", UNSEEN),
        ("import importlib\nimportlib.import_module(name='requests')", UNSEEN),
        ("from fastapi.testclient import TestClient", "fastapi.testclient"),
        ("from starlette import testclient", "starlette.testclient"),
        ("import fastapi.testclient as tc", "fastapi.testclient"),
    ],
)
def test_mutation_an_outside_library_is_seen_however_it_is_imported(source: str, name: str) -> None:
    assert _outside(source) == {name}


def test_the_reader_of_imports_lets_the_program_be() -> None:
    assert _outside("import json\nimport os.path\nfrom . import state\nfrom .x import y") == set()
    assert _outside("import schedule_forensics.web.app\nfrom urllib.parse import quote") == set()
