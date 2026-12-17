# ICON-V notes (verifier, lane ICON; T = $B/wt/ICON = 8771201 + ICON-B build, uncommitted)
- 21:54Z start (date -u). Read whole: S19-ROUND2.md, LEAD-RULINGS-A185 (R-175..R-187), ICON-B-RETURN.md, ICON-B.md,
  the full text diff (8 files) + shortcut.py ensure()/writers, server.py favicon route.
- Copy for real archives: $B/mut/ICON-V/new (cp -a src lodestar tools tests pyproject.toml from T), pyz rebuilt there:
  1,963,867 B, 59 members, --check current (== ICON-B's size). OLD = T's lodestar/LODESTAR.pyz (== HEAD, 1,952,514 B).
- probe1 (runs/ICON-V/probe1.txt): frozen star in the test == the PRISTINE module's lodestar_rgba (git show HEAD) at 5/5 sizes;
  witness misses on the star 54/54/54/54/63, on the compass 0 x5; preview-256/32/16.png == T's render pixel for pixel;
  OLD ico frames == old render; T ico frames == new render; T ico bytes == lodestar_ico_bytes().
- PNGs READ: 256 = compass instrument (bezel, 8 ticks, N in bezel gap, red/pale needle, gold-ring pivot) — not a star.
  32 = ring, N, red/pale needle, dark pivot — a compass. 16 = gold ring + red-over-pale needle blob; the E/W ticks merge into the
  ring; reads as a ring badge with a needle, not a star; the needle's points are not distinct at 16.
- T run (runs/ICON-V/T-icon-tests.txt; MODULE = T's src): tests/desktop + test_lodestar_shortcut + test_round_site_ledger:
  29 passed, 1 FAILED = the committed-archive harness (REBUILD NEEDED: T's pyz still writes LODESTAR.png).
- COPY with pyz rebuilt (C-icon-tests.txt): tests/desktop + test_lodestar_shortcut + test_lodestar_pyz: 61 passed + 2 (the two
  precommit-hook tests failed only for want of .githooks in the copy; with it copied: 2 passed) = 63; py310 (3.10) 11 passed.
- PREMISE re-run with my own probe (premise_v.py; runs/ICON-V/premise.txt), REAL archives, fresh HOMEs, icon classified by
  decoding the png vs the OLD module's render and the NEW's: S1 OLD first run -> Icon=LODESTAR.png [STAR]; S2 NEW copied over in
  place -> [] nothing, still [STAR], mtime unchanged; S3 same folder --shortcut -> LODESTAR-compass.png [COMPASS], Exec same;
  S4 again no flag -> nothing; F2 NEW first run in a NEW folder -> [COMPASS], Exec -> new folder; F3 -> nothing;
  D2 (old shortcut deleted, NEW in a new folder) -> recreated [COMPASS] (README's "you had deleted it" case). SURVIVED.
- Anti-weakening: removed test lines = exactly the 4 re-pins ICON-B's LEAD NOTE names (plist name, Resources name, two png
  paths) + 2 ledger rows (call text of the rewritten round() sites); 1 '-' assert line (the plist one, re-added split with the
  new name), 21 '+' assert lines. No assert deleted.
- Mutants (mine; copies under mut/ICON-V, each run printed its module path; runs/ICON-V/mut-*.txt): all RED BY NAME — see RETURN.
- Statics on T: ruff check . clean; format 2,506; mypy 2.3.1 195 clean; mypy 2.5.0 (isolated venv mut/ICON-V/venv-mypy25,
  --python-executable system python) 195 clean; bandit exit 0.
- T: tests/guards + test_state_docs + tests/installer: 582 passed, 5 skipped, 1 FAILED = wheel lockstep (REBUILD NEEDED).
  README corpus test (test_lodestar_frame_browser -k every_export) 1 passed.
- 22:15Z RETURN written.
