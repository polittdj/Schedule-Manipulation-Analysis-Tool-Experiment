"""Re-creates DESIGN-P-v2 §4 (4.1, 4.3, 4.4's three shipped sentences) in a COPY of T, from the
design's words (the original make_proto_v2.py is GONE). usage: python make_proto_v2b.py PROTO_ROOT"""
import sys
from pathlib import Path

R = Path(sys.argv[1]) / "src" / "schedule_forensics"


def sub(path, old, new, count=1):
    p = R / path
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == count, (path, old[:60], s.count(old))
    p.write_text(s.replace(old, new), encoding="utf-8")


# 4.1 — the deck's sheet is the page area
sub("web/static/lodestar_studio.css",
    "  /* a deck: the studio leaves the print; each slide prints on a sheet of its own, between its\n"
    "     two marking strips (one landscape sheet on Letter and on A4: 7.3in fits both) */\n",
    "  /* a deck: the studio leaves the print; each slide prints on a sheet of its own, between its\n"
    "     two marking strips: the sheet is the page area's height after the dialog's paper, margins\n"
    "     and scale (100vh in print), so one slide is one sheet on any paper (E-04-F1) */\n")
sub("web/static/lodestar_studio.css",
    ".ls-print-page{height:7.3in;display:grid;",
    ".ls-print-page{height:100vh;box-sizing:border-box;overflow:hidden;display:grid;")

# 4.3 CSS — appended after the print block (tokens only)
GUARD_CSS = """
/* the print guard (lane P, R-77 answer 1; ADR-0566's rule, served from POLARIS's printguard.js) */
.ls-print-guard,.ls-print-guard .ls-guard-empty{display:none}
@media print{
  .ls-print-guard .ls-mark-bar{-webkit-print-color-adjust:exact;print-color-adjust:exact}
  .ls-print-guard .ls-guard-notice,.ls-print-guard .ls-guard-empty{margin:10mm 0;padding:4mm;
    font:700 12pt/1.4 var(--font-sans);text-align:center;color:var(--text-primary);
    background:var(--bg-panel);-webkit-print-color-adjust:exact;print-color-adjust:exact}
  html:not(.sf-print-marks) body>*:not(.ls-print-guard){display:none!important}
  html:not(.sf-print-marks) body>.ls-print-guard{display:block!important;visibility:visible!important;
    position:static!important}
  html:not(.sf-print-marks) body>.ls-print-guard *{visibility:visible!important}
  html:not(.sf-print-marks):not(#ls-print-guard) body>*:not(.ls-print-guard){display:none!important}
  html:not(.sf-print-marks):not(#ls-print-guard) body>.ls-print-guard{display:block!important}
  @layer ls-print-guard{
    html:not(.sf-print-marks) body>*:not(.ls-print-guard){display:none!important}
    html:not(.sf-print-marks) body>.ls-print-guard{display:block!important}
  }
  /* lifted, and nothing to print (the launch page, an empty studio): the guard's sheet with
     the "nothing prints" sentence in place of the notice */
  html.sf-print-marks body.ls-app:not(.ls-paged):not(:has(.ls-print-zone)) .ls-root{display:none!important}
  html.sf-print-marks body.ls-app:not(.ls-paged):not(:has(.ls-print-zone))>.ls-print-guard{
    display:block!important;visibility:visible!important}
  html.sf-print-marks body.ls-app:not(.ls-paged):not(:has(.ls-print-zone))>.ls-print-guard *{
    visibility:visible!important}
  html.sf-print-marks body.ls-app:not(.ls-paged):not(:has(.ls-print-zone))>.ls-print-guard .ls-guard-notice{display:none}
  html.sf-print-marks body.ls-app:not(.ls-paged):not(:has(.ls-print-zone))>.ls-print-guard .ls-guard-empty{display:block}
}
"""
p = R / "web/static/lodestar_studio.css"
s = p.read_text(encoding="utf-8")
assert s.endswith("}\n")
p.write_text(s + GUARD_CSS, encoding="utf-8")

# 4.3 server: serve printguard.js
sub("lodestar/server.py",
    "#: The ONLY static files LODESTAR serves (ADR-0543, LODESTAR 2.0 — none of Polaris²'s): the view\n",
    "#: The ONLY static files LODESTAR serves (ADR-0543, LODESTAR 2.0 — none of Polaris²'s but ONE:\n"
    "#: ``printguard.js``, ADR-0566's print guard, shared so both programs keep one rule): the view\n")
sub("lodestar/server.py",
    'STATIC_ASSETS: dict[str, str] = {\n    "lodestar_view.js": "text/javascript; charset=utf-8",\n',
    'STATIC_ASSETS: dict[str, str] = {\n    "printguard.js": "text/javascript; charset=utf-8",\n'
    '    "lodestar_view.js": "text/javascript; charset=utf-8",\n')

# 4.3 shell: head, constants, print_guard(), frame
sub("web/lodestar_shell.py",
    "    '<script src=\"/static/lodestar_view.js\"></script>'\n",
    "    '<script src=\"/static/printguard.js\"></script>'\n"
    "    '<script src=\"/static/lodestar_view.js\"></script>'\n")
sub("web/lodestar_shell.py",
    "#: The drawer's locality sentence",
    '''#: The print guard's notice — ``chrome._PRINT_GUARD_NOTICE`` word for word (a test holds the two
#: equal), and the sentence the guard's sheet says where there is nothing to print.
PRINT_GUARD_NOTICE = (
    "This browser cannot mark every printed sheet. Print this page from Microsoft Edge or "
    "Google Chrome."
)
PRINT_NOTHING = "Nothing on this page prints. Load a list or a schedule, then print its slides."


def print_guard(unclassified: bool) -> str:
    """The print guard (R-77 answer 1): a BODY child shown only in print — the session's marking,
    the notice (or the "nothing prints" sentence), the marking. ``data-ls-mark`` so the in-page
    switch repaints its bars as it repaints the frame's."""
    cls, text = marking(unclassified)
    ground, ink = _MARKING_COLOURS[cls]
    bar = (
        f'<div class="ls-mark-bar ls-guard-mark" data-ls-mark '
        f'style="background:{ground};color:{ink}">{_e(text)}</div>'
    )
    return (
        f"<div class=ls-print-guard data-no-i18n>{bar}"
        f"<p class=ls-guard-notice>{_e(PRINT_GUARD_NOTICE)}</p>"
        f"<p class=ls-guard-empty>{_e(PRINT_NOTHING)}</p>{bar}</div>"
    )


#: The drawer's locality sentence''')
sub("web/lodestar_shell.py",
    '        f"{overlays()}</div>{data}{tail}</body></html>"\n',
    '        f"{overlays()}</div>{print_guard(unclassified)}{data}{tail}</body></html>"\n')

# 4.3 launch: head + guard after .ls-root
sub("web/lodestar_launch.py", "    mark_bar,\n)\n", "    mark_bar,\n    print_guard,\n)\n")
sub("web/lodestar_launch.py",
    '<link rel=icon href="/static/lodestar.ico">\n<script src="/static/lodestar_view.js"></script>\n',
    '<link rel=icon href="/static/lodestar.ico">\n<script src="/static/printguard.js"></script>\n'
    '<script src="/static/lodestar_view.js"></script>\n')
sub("web/lodestar_launch.py",
    '{mark_bar(unclassified, "bottom")}\n</div>\n</body></html>"""',
    '{mark_bar(unclassified, "bottom")}\n</div>\n{print_guard(unclassified)}\n</body></html>"""')

# 4.4 the three shipped sentences (default words)
sub("web/lodestar_studio.py",
    "and risks — so dropping it on “Restore a slide” brings the slides back. Print makes a \"\n"
    "        \"page for each slide; a PDF saved from the Print dialog cannot be restored.</div>\"",
    "and risks — so dropping it on “Restore a slide” brings the slides back. Print makes a \"\n"
    "        \"page for each slide in Microsoft Edge or Google Chrome (another browser prints one \"\n"
    "        \"page that says it cannot mark every page); a PDF saved from the Print dialog cannot \"\n"
    "        \"be restored.</div>\"")
sub("web/static/lodestar_studio.js",
    '{ label: "Print every slide as PDF", hint: "print", run: printSlide },',
    '{ label: "Print every slide (Edge or Chrome)", hint: "print", run: printSlide },')
rd = Path(sys.argv[1]) / "lodestar" / "README.md"
s = rd.read_text(encoding="utf-8")
old = ("**Print** prints the slide alone, with its marking,\n  for paper.")
assert s.count(old) == 1, "README anchor"
rd.write_text(s.replace(old,
    "**Print** prints each slide on a sheet of its own, between its two marking\n"
    "  strips, on any paper and at any scale in Microsoft Edge or Google Chrome; another browser\n"
    "  prints ONE sheet with the marking and a note that it cannot mark every page."), encoding="utf-8")
print("v2 applied")
