"""LODESTAR 2.8, item 12: reach a control the way the operator does now (builder B, stage 2).

Since item 12 the controls that are not REQUIRED live in the menu bar (``#lsBar``): a direct
action is an entry of a ``<details class=ls-menu>``, a control that needs input sits in a pane
(``.ls-pane``) a menu entry opens. A browser test that used to click or fill such a control in
the side panel first REVEALS it here — by the UI alone (the menu's summary, then its entry), so
the test still exercises the path the operator takes, with scripting on (the script opens the
pane as a dialog) and with scripting off (the entry is a fragment link: ``:target`` shows the
pane). A control already visible is left alone, so a call is idempotent.
"""

from __future__ import annotations

from typing import Any

#: Where ``selector``'s element sits: ``{"pane": id, "menu": id}`` for a pane (the menu whose
#: entry opens it), ``{"menu": id}`` for a menu entry, ``{}`` for anything else (the page, the
#: side panel) and ``None`` when there is no such element.
_HOST = """(sel) => {
  const n = document.querySelector(sel);
  if (!n) return null;
  const pane = n.closest('#lsBar .ls-pane');
  if (pane) {
    const entry = document.querySelector('#lsBar .ls-menubar [data-ls-pane="' + pane.id + '"]');
    const m = entry ? entry.closest('details.ls-menu') : null;
    return {pane: pane.id, menu: m ? m.id : null, shown: n.checkVisibility()};
  }
  const m = n.closest('#lsBar details.ls-menu');
  if (m) return {menu: m.id, shown: m.open};
  return {shown: n.checkVisibility()};
}"""


def reveal(page: Any, selector: str, *, settle: bool = True) -> None:
    """Open the menu or the pane that holds ``selector`` (by clicks, as the operator does) —
    with ``settle``, once the studio's script (when it runs) has applied every answer in
    flight, since an answer can move a control (a satisfied card leaves the side panel for a
    pane). A test that reveals WHILE it holds a call in flight passes ``settle=False``: the
    wait would outlast the hold, and the choice would no longer be made while the call is out."""
    if settle:
        page.wait_for_function(
            "() => !window.LSStudio"
            " || (!LSStudio.view.busy && !(LSStudio.view.queue || []).length)"
        )
    host = page.evaluate(_HOST, selector)
    assert host is not None, f"no {selector} on the page"
    if host.get("shown") or ("pane" not in host and "menu" not in host):
        return
    menu = host.get("menu")
    if "pane" in host:
        assert menu, f"no menu entry opens {host['pane']} (the pane of {selector})"
        if not page.evaluate("(m) => document.getElementById(m).open", menu):
            page.click(f"#{menu} > summary")
        page.click(f"#{menu} [data-ls-pane='{host['pane']}']")
        page.wait_for_selector(f"#{host['pane']}", state="visible")
        return
    if not page.evaluate("(m) => document.getElementById(m).open", menu):
        page.click(f"#{menu} > summary")


def pane(page: Any, ident: str) -> None:
    """Open the pane ``ident`` from its menu entry (scripting on or off)."""
    reveal(page, f"#{ident} > :not(.ls-pane-close)")


_OPEN = (
    "() => [...document.querySelectorAll('#lsBar details.ls-menu[open], #lsBar .ls-pane')]"
    ".filter(n => n.tagName === 'DETAILS' || n.checkVisibility()).length"
)


def close_panes(page: Any) -> None:
    """Shut an open pane, then the menu its Esc hands the keyboard back to (scripting on), so
    nothing of the bar lies over the slide. One Esc per open thing — never a spare one (a
    spare Esc clears a half-picked link)."""
    for _ in range(3):
        if not page.evaluate(_OPEN):
            return
        page.keyboard.press("Escape")
    assert not page.evaluate(_OPEN), "a menu or a pane stays open after Esc"
