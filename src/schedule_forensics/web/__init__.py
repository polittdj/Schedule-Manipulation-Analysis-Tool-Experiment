"""Web UI layer — local-only FastAPI + Jinja2 + HTMX, dark NASA theme.

Upload (≤10 native ``.mpp``), dashboard, interactive Power-BI-style visuals
(vendored ECharts + Tabulator, air-gapped), the in-tool metric dictionary, and
the model-settings panel. Milestones **M13-M14**; see ``docs/PLAN/BUILD-PLAN.md``.

The names below are looked up when they are asked for (PEP 562), so importing ONE module of this
package loads that module and what it needs, not the whole application with its 160 routes
(ADR-0600: each family of routes is a module of its own, below ``web.app``).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from schedule_forensics.web.app import create_app, run
    from schedule_forensics.web.help import METRIC_DICTIONARY, MetricDoc, metric_doc
    from schedule_forensics.web.state import SessionState

__all__ = [
    "METRIC_DICTIONARY",
    "MetricDoc",
    "SessionState",
    "create_app",
    "metric_doc",
    "run",
]

if not TYPE_CHECKING:  # a type checker reads the imports above, and still knows a wrong name

    def __getattr__(name: str) -> object:
        # spelled out, not `import_module(name)`: a module named by a variable can be any module,
        # so the Law 1 census of transport primitives (`TRANSPORT_SITES`) refuses it
        if name in ("create_app", "run"):
            import schedule_forensics.web.app as home
        elif name == "SessionState":
            import schedule_forensics.web.state as home
        elif name in __all__:
            import schedule_forensics.web.help as home
        else:
            raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
        return getattr(home, name)
