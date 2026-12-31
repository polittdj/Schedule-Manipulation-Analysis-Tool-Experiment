"""The files that hold POLARIS's routes and its markup, for every guard that reads their source.

Until the route split (ADR-0599) a guard about "the program that serves the pages" read
``web/app.py``, and one about "nowhere in the view layer" read a list of files typed by hand. Routes
now move out by family, and a guard that goes on reading yesterday's files does not fail: it
passes over a subject that has left (ADR-0349, ADR-0351). So the files are found here, by where
they are, and a guard asks this module.
"""

from __future__ import annotations

from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "src" / "schedule_forensics" / "web"


def files() -> list[Path]:
    """The files that hold routes: ``app.py``, the shared kit, and one per family."""
    kit = [WEB / "routekit.py"] if (WEB / "routekit.py").is_file() else []
    return [WEB / "app.py", *kit, *sorted(WEB.glob("routes_*.py"))]


def text() -> str:
    """The source of the files that hold routes, one after the other."""
    return "\n".join(path.read_text(encoding="utf-8") for path in files())


def view_layer() -> list[Path]:
    """Every module of the web layer: what "nowhere in the view layer" has to read. All of them,
    not only those with markup today: a module that gets its first tag tomorrow is read already."""
    return sorted(WEB.glob("*.py"))


def view_layer_text() -> str:
    """The source of the whole web layer, one module after the other."""
    return "\n".join(path.read_text(encoding="utf-8") for path in view_layer())
