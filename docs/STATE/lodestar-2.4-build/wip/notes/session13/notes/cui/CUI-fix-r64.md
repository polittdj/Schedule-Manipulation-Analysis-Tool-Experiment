# CUI-fix-r64 notes
- Red first: current _faults (module_before.py) on alpha mutant PDFs (rgba(0,0,0,.06), 21 sheets Letter+A4): 0 faults; new: 42 each.
- Module now 30 tests (27 + alpha twin x2 (Letter,A4) + hand-built reader test). 30 passed default fonts (87.6 s) and CI fonts (84.7 s).
- Red copy (231cc3bf base.css) default fonts: 29 failed, 1 passed (the hand-built reader test, no css), 1 error. CI fonts: pending.
- v2b-r1 mutants (1pt,7pt,#fff,alpha .06,swap,text-indent,max-height,margin-bottom 0): all red by name; scratch test_probe_mutants.py.
- reader mutants (gs ignored, Q no restore, q saves 1.0, form not inheriting, last-not-lowest): all red on hand-built test; no_composite red on alpha twin.
- Red copy CI fonts: 29 failed, 1 passed, 1 error (same). Docs edited (ADR-0565, HANDOFF, SESSION-LOG r64 bullet, module docstring). ruff 0 / format 1483 / state docs trio 13 passed 16 xfailed.
