# LS-B RETURN (lane S builder, relaunched after R-93) — checkout wt/LS @ 1bd831ae

STATUS: DONE, items 1-6 in T. lead_ruling_needed: N1 (interpreters differ on what is refused).

- Items 2-6 (predecessor's) VERIFIED by one run: doors 18, restore 11, card 1 passed.
- Item 1 E-08-F1: reproduced again on T first (gio, xdg-settings, xdg-open RAN). Patch applied. QC-3 A3 FELL: the patch's
  opener `subprocess.Popen` had no `creationflags` -> tests/test_windowless_subprocess.py RED by name; fixed with
  `creationflags=mpp_bridge._NO_WINDOW` (15 passed). After: MARK none, console names the address; 3.10 archive likewise.
- R-93 conditions: bridge-identity pins untouched; test_lodestar_mpp_bridge 263 before / 263 after; java_search_roots 39/39;
  shortcut 8/8; launch 5/5; launch_browser 14/14; review_findings 29/29; txlog 63/63 (after the pin move).
- Mutants (copies): gio, py/powershell, webbrowser, inherited PATH, bare-which rule, old census pin — all red by name.
- PIN MOVED: tests/ai/test_txlog_law1.py census (test_every_transport_primitive_lives_in_a_pinned_module):
  "lodestar/__main__.py" {"webbrowser.open"} -> {"webbrowser.open","subprocess.Popen"} — Linux opener by full path.
- Gate: ruff, format, mypy (195), bandit rc 0; every file naming a change green except test_lodestar_pyz's two lockstep
  tests: REBUILD NEEDED. py310 test on a scratch archive: 11 passed.
- N1: '20250207' / '2025-W06-5' RESTORED on 3.13, REFUSED by name on 3.10 (n1.txt). LEAD RULING.
UNVERIFIED: Windows (py, powershell, os.startfile), macOS (osascript; 3.10 bare name), a real xdg-open.
