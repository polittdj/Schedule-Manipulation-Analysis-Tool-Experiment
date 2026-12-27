# ICON-B RETURN (lane ICON, T = $B/wt/ICON on #738 head 8771201d; uncommitted; 21:25Z)

STATUS: DONE. lead_ruling_needed: none (one OPTION offered below, not required).
Notes: $B/notes/ICON-B.md. Patch: $B/notes/ICON-B.patch (git diff --binary of T).
Previews for the operator: $B/icon/preview-256.png, preview-32.png, preview-16.png (== the committed frames' pixels),
sheet-old-star-vs-compass-light.png / -dark.png (top row OLD star, bottom row compass; 256,128,64,32,16 at 1x, then
64 x4, 32 x8, 16 x16).

## What changed (7 files)
- src/schedule_forensics/desktop_icon.py: lodestar_rgba draws a compass INSTRUMENT: gold #F0C24B on #0B1220 rounded square;
  bezel ring; 4 cardinal + 4 minor ticks; "N" inside the dial just below the north tick; two-tone needle (north #D9442E,
  south pale gold #F7E6B4) at 35 deg (a compass at rest, not a cross); pivot. N + minor ticks only at 64/128/256 (at 32
  the N was a gold blot and minor ticks grey dots — looked at). 16x supersampling, sizes 256/128/64/32/16, std-lib.
  The two round() sites are TEXT-identical (ledger/report untouched). Squared radii, no hypot (IEEE-exact; 3.10 render ==
  committed pixels).
- src/schedule_forensics/web/static/lodestar.ico regenerated (5230 -> 11359 bytes).
- src/schedule_forensics/lodestar/shortcut.py: ICON_STEM = "lodestar-compass" — data-folder lodestar-compass.ico/.icns/
  .png and the macOS bundle's Resources icon + CFBundleIconFile; docstring: compass, the Windows replace-by-reading note,
  the in-place-upgrade rule.
- lodestar/README.md: compass; a "Getting the compass on a shortcut an older LODESTAR made" paragraph with the
  `py -3 .\LODESTAR.pyz --shortcut` (Windows) / `python3 LODESTAR.pyz --shortcut` lines. docs/DESIGN-SYSTEM.md: one line.
- tests: see below.

## QC-3 premises (attacked on the pristine tree first)
- P1 REFUTED: no test pinned the committed lodestar.ico to the render (desktop_icon's docstring said one did): ico
  re-rendered gold->red, 23 tests green. Now ADDED: test_the_committed_lodestar_icon_is_the_drawing_pixel_for_pixel.
- P2 HOLDS (Linux, real archives, fresh HOME; probes/shortcut_premise.py): old star archive in folder A, then the NEW
  archive's first run in a NEW folder B REPLACES the shortcut: Exec -> B, Icon -> lodestar-compass.png (compass).
- P3 REFUTED: a NEW archive put in the OLD one's place (same path) writes NOTHING (marker names that path) — the star
  stays; `--shortcut` replaces it with the compass. => `--shortcut` is the documented step for an in-place upgrade.
- P4 Windows (.lnk, by reading): same ensure() marker logic; CreateShortcut opens the existing .lnk and Save() overwrites
  every property set, IconLocation now ...\LODESTAR\lodestar-compass.ico,0 (a path Explorer has no cached picture for).
  UNVERIFIED on a Windows host. macOS UNVERIFIED (as ADR-0541 already states).

## Tests (red first, then green; anti-weakening)
- ADDED tests/desktop/test_desktop_icon.py: _compass_problems (the test's own reading: gold ring on 72 headings at
  0.36-0.45, red needle, NOT quarter-turn symmetric, dark ground), _four_point_star negative control,
  test_the_compass_reading_refuses_a_four_point_star, test_lodestars_icon_is_a_compass_not_the_old_star[256/128/64/32]
  (drawn AND committed frame), the pixel pin. RED on the old star render by name ('no bezel ring: gold on 4 of 72',
  'no red needle: 0', 'four-fold symmetric ... 0 pixels move').
- ADDED tests/lodestar/test_lodestar_shortcut.py: test_an_older_lodestars_star_shortcut_is_replaced_by_the_compass;
  test_each_desktop_is_handed_the_compass_under_its_new_file_name[win32/darwin/linux] (the Windows branch's icon name,
  run on Linux with sys.platform swapped for one ensure() call). Both RED on the old src by name.
- RE-PINNED (3 existing asserts, NAME changes only, each strengthened; LEAD NOTE owed per ADR-0564):
  test_the_macos_bundle_…: CFBundleIconFile 'LODESTAR.icns' -> 'lodestar-compass.icns' (+ Resources holds only it);
  test_ensure_writes_once_…: data/'LODESTAR.png' -> data/'lodestar-compass.png' (+ data folder holds only it + marker);
  test_the_archives_first_run_…: Icon path LODESTAR.png -> lodestar-compass.png. No assert deleted.
- MUTANTS (copy; all RED BY NAME): M1 old star drawing; M1b old star ico; M2 needle gold; M3 no ring; M6 heading 36;
  M7 detail at 32 (pin names frame [32]); M8 needle north-up; M5 ICON_STEM=NAME; M9 png old name; M10 bundle old name;
  M11 Windows .ico old name; M12 .icns old name.

## Gate
- T: ruff check . / ruff format --check . / mypy src/ (195 files) / bandit exit 0 — all clean. tests/desktop 16 passed;
  round ledger + wp8 + intake manifest + desktop 39 passed; test_lodestar_server 197 passed.
- T expected REBUILD NEEDED: test_lodestar_shortcut's archive test (committed pyz is the star) and test_installers
  test_embedded_wheel_is_in_lockstep (names exactly desktop_icon.py, lodestar/shortcut.py, web/static/lodestar.ico);
  installers otherwise 75 passed. LODESTAR.pyz and the installers' wheel NOT rebuilt in T.
- COPY with the archive rebuilt (59 members, sha256 45ed9770…): tests/desktop + test_lodestar_shortcut + test_lodestar_pyz
  + test_lodestar_launch + round ledger + wp8: 80 passed; test_lodestar_py310 on Python 3.10.20: 11 passed, no skip.

## Findings / notes for the lead
- TEXT (pre-existing, fixed): desktop_icon.py's docstring claimed a pixel pin of the committed ico that did not exist (P1).
- NOTE (operator's test): an in-place upgrade keeps the old star shortcut until `--shortcut`; the R-165 PowerShell steps
  should include `py -3 .\LODESTAR.pyz --shortcut` (or put the new archive in a NEW folder). OPTION (behaviour change, NOT
  made): ensure() could refresh an EXISTING shortcut whose marker predates the compass (keeping "deleted stays deleted").
- NOTE: the old LODESTAR.png/.ico/.icns stays in the data folder after an upgrade (harmless, unreferenced).
- LIMIT: the not-star witness proves NOT the old four-point star; a ringed rose with a red point would pass it — "not a
  rose" rests on the previews (looked at) and the pixel pin.
- Interpretation: "N above the north tick" read as the N at north inside the dial, just inside (below) the tick that meets
  the ring; at 32/16 px the N is dropped (it smears at 32). Stage F ADR to record the icon change (ADR-0541 says ✦).
