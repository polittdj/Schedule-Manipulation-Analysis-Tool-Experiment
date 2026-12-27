# ICON-B notes (lane ICON, T = $B/wt/ICON, #738 head 8771201d)
- 20:51Z start. Brief S19-ROUND2.md read whole; R-186 read.
- 20:59Z (session 20 re-start, container new; T = 8771201 pristine, `git status` clean). Read: brief whole, R-175..R-187 whole,
  desktop_icon.py, test_desktop_icon.py, shortcut.py, test_lodestar_shortcut.py, README "The Desktop shortcut", ADR-0541 §6-7.
- QC-2 finding (TEETH/TEXT, pre-existing): desktop_icon.py's docstring and ADR-0541 §6 say "a test decodes the committed file and
  holds its pixels to a fresh render". NO such test exists (git grep: lodestar_rgba only in test_lodestar_shortcut.py:234, which
  pins the archive-WRITTEN png to a fresh render, never web/static/lodestar.ico). Pristine measured: static == fresh render at
  16/32/64/128/256 (pixels and PNG bytes) — so true today, unguarded. ICON-B ADDS the pin (red-first on the old static file).
- Old render time: lodestar_ico_bytes() 1.62 s (all five sizes).
- Shortcut premise read: marker == archive path -> nothing written (README: "A newer LODESTAR.pyz put in the old one's place
  writes nothing"); new folder -> rewritten; --shortcut -> rewritten. Icon file names data/LODESTAR.{ico,png,icns} -> renaming.
- 21:06Z built: desktop_icon.py compass (_Compass, paint(); 2 round() sites kept, same text-family "geometry" -> ledger lines
  must be re-read), static lodestar.ico regenerated (11,281 B; == fresh render bytes), shortcut.py ICON = "LODESTAR-compass".
  Draft renderer (scratch, independent code of the same spec) == module render, 0 differing pixels at all 5 sizes.
  Render time: 2.22 s all sizes (was 1.62 s). Previews written + READ (256 / 32x4 / 16x4 / side-by-side): a compass.
- Pixel pin RED first on the stale static star: "FAILED ...::test_the_committed_lodestar_icon_is_the_fresh_render" (At index
  9676 diff: b'\x0b' != b'6'); GREEN after regenerating (16 passed).
- Frozen star in the test == the old module's lodestar_rgba at all 5 sizes (True x5); compass checks miss 54/54/54/54/63 on it.
- test_lodestar_shortcut.py: 10 passed, 1 FAILED = the committed-archive harness (REBUILD NEEDED in T: archive still writes
  LODESTAR.png). Premise test x3 platforms green on T.
- 21:15Z MUTANTS (copies under mut/ICON-B, each run printed its own module path), witnesses x (desktop icon tests + shortcut
  tests minus the 2 committed-archive harness tests):
  m0 pristine shortcut.py (old LODESTAR.* names): 5 FAILED — macos bundle, ensure_writes_once, premise[linux/darwin/win32]
     ("'LODESTAR.png' == 'LODESTAR-compass.png'" etc.).
  m1 old star module: 6 FAILED — pin (stale 256) + not-star[256..16] (`assert new != star`).
  m4 needle red -> gold: 6 FAILED — not-star x5 "no red needle north of the centre" (+ pin).
  m5 bezel removed: 6 FAILED — not-star x5 "no bezel at 30 degrees" (+ pin).
  m7 macOS plist keeps LODESTAR.icns: 2 FAILED — macos bundle + premise[darwin].
  m8 needle reversed (red south): 6 FAILED — "no red needle north of the centre".
  m9 --shortcut ignored when the marker matches: 4 FAILED — ensure_writes_once + premise x3.
- Ledger: tests/guards/round_site_ledger.tsv's two desktop_icon rows re-worded to the new call text (same family, geometry; count 2).
- 21:14Z PREMISE, for real on Linux, two archives (OLD = 8771201's committed pyz 1,952,514 B; NEW = rebuilt in COPY mut/ICON-B/rebuilt,
  1,963,784 B, 59 members, --check current). runs/ICON-B/premise.txt:
  S1 OLD first run in A -> created, Icon=.../LODESTAR.png (== old star render: True).
  S2 NEW copied over A/LODESTAR.pyz -> NOTHING written, nothing said, Icon still LODESTAR.png (star), mtime unchanged.
  S3 NEW in A with --shortcut -> created, Icon=.../LODESTAR-compass.png [COMPASS], Exec unchanged path.
  F1 OLD in A2 -> star; F2 NEW first run in a NEW folder B -> created, Icon=LODESTAR-compass.png [COMPASS], Exec -> B;
  F3 NEW second run -> nothing. Old LODESTAR.png left in the data folder both times.
  => Replacement happens from a NEW folder or with --shortcut; NOT when the new pyz replaces the old in place (documented in README;
  the delivery's PowerShell must run `py -3 LODESTAR.pyz --shortcut`, as PLAN-APPROVED step 6 already says).
- 21:32Z GATE. T statics: ruff check . clean; ruff format --check 2,506 formatted; mypy (2.3.1) 195 clean; bandit exit 0.
  T chunk (tests/desktop, tests/guards, tests/installer, test_state_docs, tests/lodestar non-browser; runs/ICON-B/gateT.txt):
  2,647 passed, 5 skipped, 4 FAILED = all REBUILD NEEDED (wheel lockstep: desktop_icon.py / shortcut.py / lodestar.ico drifted;
  pyz byte-identical; pyz members verbatim; committed-archive shortcut harness still writes LODESTAR.png).
  COPY (mut/ICON-B/rebuilt, pyz rebuilt 1,963,867 B, 59 members, --check current; gateC2.txt run ALONE): test_lodestar_pyz +
  test_lodestar_shortcut + tests/desktop 63 passed; py310 (3.10.20) 11 passed (gateC.txt).
  (A first copy run was orphaned by a pkill that missed its pytest child and ran beside the second: its "63 passed" line is in
  gateC.txt; gateC2.txt is the clean alone re-run.)
- Patch: icon/ICON-build-on-8771201d.patch (git diff --binary HEAD, 8 files, 55,128 B) applies clean to 8771201's files; icon identical.
