# ICON-B RETURN (lane ICON, T = $B/wt/ICON = 8771201d + this build, UNCOMMITTED) — 2026-12-17 21:34Z
$B = /tmp/claude-0/s/633146967856/scratchpad/build. Notes: $B/notes/ICON-B.md. Runs: $B/runs/ICON-B/.

## What was built
- `src/schedule_forensics/desktop_icon.py`: `lodestar_rgba` now draws a nautical compass INSTRUMENT (no rose): gold #F0C24B on the
  dark rounded square #0B1220; a round bezel; 4 cardinal + 4 minor ticks; an "N" standing in a gap of the bezel above the north
  tick; a two-tone needle (north #D9442E red, south #F3EAD2 pale; west halves shaded at >= 128 px); a pivot (gold ring + dark
  centre). Per-size geometry (`_Compass`): 64 px drops the shading; 32 px drops the minor ticks, keeps the N (bolder), dark pivot
  only, bolder bezel/needle; 16 px drops the N, the N/S ticks and the pivot (ring + E/W ticks + needle). Same 4x4 supersampling,
  sizes 256/128/64/32/16, std-lib only, the same TWO round() sites (ledger rows re-worded, family geometry).
- `web/static/lodestar.ico` regenerated (5,230 -> 11,281 B; == `lodestar_ico_bytes()` byte for byte).
- `lodestar/shortcut.py`: `ICON = "LODESTAR-compass"` — data-folder files LODESTAR-compass.ico/.icns/.png and the macOS bundle's
  CFBundleIconFile + Resources name. Old LODESTAR.* files are left alone. Docstrings say compass.
- `lodestar/README.md`: "its own compass icon" + a paragraph: new file names; an older shortcut gets the compass from a NEW folder's
  first run or with `--shortcut` (`py -3 LODESTAR.pyz --shortcut`); a pyz replaced in place writes nothing. `docs/DESIGN-SYSTEM.md`
  §LODESTAR launch page: its false "carry the same ✦" sentence fixed.
- Tests: tests/desktop/test_desktop_icon.py +6 (pixel pin of the committed file; not-star witness x5 sizes with the 2.4 star FROZEN
  in the test and the witness's checks run against it every time); tests/lodestar/test_lodestar_shortcut.py +3 (the premise, per
  platform linux/darwin/win32) and 4 asserts RE-PINNED by name (LEAD NOTE, ADR-0564: no assert deleted; the four now name the new
  file: macOS CFBundleIconFile "LODESTAR.icns" -> "LODESTAR-compass.icns"; Resources/LODESTAR.icns -> LODESTAR-compass.icns;
  data/LODESTAR.png -> LODESTAR-compass.png in test_ensure_writes_once and in the committed-archive harness).

## Previews (READ by ICON-B; a compass, not a star, at 256 and 32; 16 = ring + red/pale needle)
$B/icon/preview-256.png, preview-32.png, preview-16.png, preview-32-x4.png, preview-16-x4.png (nearest-neighbour),
side-by-side.png (2.4 star row vs 2.5 compass row: 256, 128, 64, 32x4, 16x4, actual 32+16 on light and dark desktops).
Patch: $B/icon/ICON-build-on-8771201d.patch (git diff --binary HEAD; applies clean to 8771201's files, icon byte-identical).

## Measured
- QC-3 premise (b), for real on Linux with TWO archives (OLD = 8771201's committed pyz; NEW = rebuilt in a COPY), runs/ICON-B/premise.txt:
  S1 OLD first run -> Icon=.../LODESTAR.png (== the star render: True). S2 NEW copied over the old pyz in place -> NOTHING written
  ("[]", mtime unchanged, still the star). S3 same folder `--shortcut` -> Icon=.../LODESTAR-compass.png [COMPASS].
  F2 NEW first run from a NEW folder -> Icon=LODESTAR-compass.png [COMPASS], Exec -> the new folder; F3 second run -> nothing.
  => the delivery must say `py -3 LODESTAR.pyz --shortcut` (PLAN-APPROVED step 6 already does) unless it unpacks to a new folder.
- Windows by reading: ensure() -> desktop_icon.write("lodestar-ico", data/"LODESTAR-compass.ico") -> write_windows ->
  CreateShortcut(<existing Desktop\LODESTAR.lnk>) ... IconLocation='<data>\LODESTAR-compass.ico,0' ... Save(). UNVERIFIED on Windows.
- Pixel pin RED first on the stale static star ("FAILED ...test_the_committed_lodestar_icon_is_the_fresh_render", At index 9676
  diff: b'\x0b' != b'6'), green after regenerating. Frozen star == the old module's render at all 5 sizes (True x5); the compass
  checks miss 54/54/54/54/63 probes on it; 0 on the compass.
- Mutants (copies, $B/mut/ICON-B, each run printed its module path): m0 old file names -> 5 FAILED (macOS bundle, ensure_writes_once,
  premise x3); m1 old star module -> pin + not-star x5 (`assert new != star`); m4 needle red->gold -> not-star x5 "no red needle north
  of the centre"; m5 bezel removed -> x5 "no bezel at 30 degrees"; m7 plist keeps LODESTAR.icns -> macOS bundle + premise[darwin];
  m8 needle reversed -> x5 "no red needle north"; m9 --shortcut ignored -> ensure_writes_once + premise x3. All red BY NAME.
- An independent scratch implementation of the same geometry ($B/icon/work/draft.py) == the module's render: 0 differing pixels x5.
- Gate. T: ruff check . clean; format 2,506; mypy 2.3.1 195 clean; bandit exit 0. T chunk (tests/desktop, tests/guards,
  tests/installer, test_state_docs, tests/lodestar non-browser): 2,647 passed, 5 skipped, 4 FAILED = REBUILD NEEDED only (wheel
  lockstep x3 files; pyz byte-identical; pyz members verbatim; the committed-archive shortcut harness). COPY with the pyz rebuilt
  (1,963,867 B, 59 members): test_lodestar_pyz + test_lodestar_shortcut + tests/desktop 63 passed (run alone); test_lodestar_py310
  (3.10.20) 11 passed. Render time 1.62 s -> 2.22 s (all 5 sizes; first run / --shortcut only).

## Findings
- TEETH (pre-existing, FIXED): desktop_icon.py's docstring and ADR-0541 §6 said "a test decodes the committed file and holds its
  pixels to a fresh render" — no such test existed (only test_lodestar_shortcut.py:234 pinned the ARCHIVE-written png). Added.
- NOTE: the premise — a new pyz replacing the old IN PLACE does not replace the shortcut (README already said "writes nothing");
  `--shortcut` or a new folder does. Documented in README; the delivery's PowerShell must carry `--shortcut`.
- NOTE: UNVERIFIED on Windows/macOS: that CreateShortcut+Save rewrites the existing .lnk and Explorer shows the new icon file's
  picture at once; that Finder refreshes the bundle icon. No such host here.
- NOTE: the favicon file keeps its name `web/static/lodestar.ico` (only the Desktop shortcut's files are renamed — the brief's
  "cache" reason is the Desktop's; renaming the static file touches server MIME map, 2 pages, pyz MEMBERS, intake-manifest count).
- NOTE: in-page brand marks are still the ✦ (launch page / header "✦ LODESTAR", "Take a star fix") — outside the Desktop-icon brief;
  the operator may want them to match (lead / operator call).
- NOTE: Windows "medium icons" are 48 px at 100 %: no 48 frame (brief: 256/128/64/32/16), Windows scales the 64 frame (a 64->48
  downscale previewed in $B/icon/work/v2-64-32N-48.png reads as the compass).
- NOTE: ADR-0541's text was NOT edited (a historical record; PLAN-APPROVED asks for its words to say compass — stage F's icon ADR or
  the lead decides). The old LODESTAR.* icon files stay in the data folder; a macOS bundle keeps a stale Resources/LODESTAR.icns.
- REBUILD NEEDED in T: LODESTAR.pyz, the wheel + nine installers (not rebuilt in T, per the brief).
- UNVERIFIED: browser test modules (tests/lodestar/*browser*) were not run (no favicon-pixel assertion found in them by grep;
  test_lodestar_launch/server non-browser — served /favicon.ico == static file — passed).
