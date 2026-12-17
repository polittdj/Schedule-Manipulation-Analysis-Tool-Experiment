# ICON-B notes (lane ICON, T = $B/wt/ICON, #738 head 8771201d)
- 20:51Z start. Brief S19-ROUND2.md read whole; R-186 read.

## QC-3 — the plan's premises, attacked on the PRISTINE tree (scratch copy $B/scratch/icon/pristine, 8771201d)
P1 "a pixel-pin test holds the committed lodestar.ico to a fresh render" (desktop_icon.py's docstring says so).
   REFUTED. grep: no test decodes web/static/lodestar.ico; the only pixel compare is test_lodestar_shortcut's Desktop PNG
   vs lodestar_rgba(256) (render vs render through the archive). Executable: mutA1 = pristine with lodestar.ico re-rendered
   gold->RED; tests/desktop + test_lodestar_shortcut + test_lodestar_launch: 23 passed (probe a1_mutate_ico.py). So the
   "re-pin" is an ADD: a new pin, every committed frame's pixels == lodestar_rgba(size) — the docstring's claim made true.
   (test_lodestar_pyz would go red on mutA1 but only by archive-vs-src bytes, not vs the render.)
P2 "a NEW archive's first run in a NEW folder replaces the old shortcut" — HOLDS on Linux (probe shortcut_premise.py,
   pristine archive as both old and new: step 2 rewrote the entry, Exec -> B). BUT the icon path stays
   data/LODESTAR.png (same name) -> a desktop's icon cache keyed by path may keep the old picture: the new name is needed.
P3 "the same archive path (new LODESTAR.pyz put in the old one's place) replaces it" — REFUTED (step 4: console silent,
   entry mtime unchanged — the marker holds the same path). README lines 149-153 already state this. `--shortcut`
   (step 5) rewrites it. => `--shortcut` becomes the documented step for an in-place upgrade (brief's fallback).
P4 Windows .lnk path (by reading shortcut.py): the marker logic is platform-neutral (same ensure()); write_windows runs
   WScript.Shell CreateShortcut(<Desktop>\LODESTAR.lnk) + Save(), which opens an existing .lnk and overwrites every
   property it sets (Target, Arguments, WorkingDirectory, IconLocation, Description) -> replaced. IconLocation then names
   the NEW file (…\LODESTAR\lodestar-compass.ico,0), so Explorer's cache (keyed by location) has no entry for it.
   UNVERIFIED on a real Windows host (no such host here; ADR-0541 already states Windows UNVERIFIED).
P5 round_site_ledger: desktop_icon.py's two round() sites are ledgered by their TEXT; the census in
   test_audit_report_wp8 counts families. Plan: keep exactly the two expressions, same text (no ledger/report churn).

## Red first (T, src still the star; 21:0xZ)
- Added to tests/desktop/test_desktop_icon.py: _compass_problems (test-own oracle: ring on 72 headings at 0.36-0.45,
  red needle, NOT quarter-turn symmetric, dark ground at left edge), _four_point_star (negative control),
  test_the_compass_reading_refuses_a_four_point_star, test_lodestars_icon_is_a_compass_not_the_old_star[256/128/64]
  (drawn AND committed frame), test_the_committed_lodestar_icon_is_the_drawing_pixel_for_pixel (ADD — P1).
- On the star src: compass test RED x3 by name: 'no bezel ring: gold on 4 of 72', 'no red needle: 0', 'four-fold
  symmetric like a star: 0 pixels move'; negative control green; pixel pin green (star == star; its red comes next).

## Build (21:00Z on)
- desktop_icon.py: _star removed; _compass/_bar/_stroke + new lodestar_rgba (ring, 4+4 ticks, N, two-tone needle at 35deg,
  pivot). The two round() sites kept TEXT-identical (ledger untouched): rgb = round(g + (s - g) * t) with s = the inked
  samples' mean colour, t = inked/ground (== the mean over all samples, exact). Previews looked at (prev1): the N at 32 px
  was a gold blot and the minor ticks grey dots -> _DETAIL_MIN_SIZE = 64 (N + minor ticks at 64/128/256 only; the brief's
  "drop it below 32 rather than smear" read as: drop where it smears — it smears AT 32). prev2 accepted.
- lodestar.ico regenerated (python -m schedule_forensics.desktop_icon lodestar-ico ...). Pixel pin observed RED before
  regenerating ("frames [16, 32, 64, 128, 256] are not the current drawing") and green after: 15 passed.
- Witness margins on the new render: ring 72/72 at all sizes; red 1212/298/72/18/4 vs floors 163/40/10/2/2; turned
  5354/1380/376/79/27 vs floors 655/163/40/10/2; 16 px fails only the left-edge-ground read (ring's AA reaches x=1)
  -> witness parametrized 256/128/64/32.
- shortcut.py: ICON_STEM = "lodestar-compass" for data-folder .ico/.icns/.png and the macOS bundle's Resources icon +
  CFBundleIconFile; docstring: compass, the replace-by-reading Windows note, the in-place-upgrade rule.
- test_lodestar_shortcut.py RE-PINS (anti-weakening, lead note owed; each is a NAME change, same strength or stronger):
  * test_the_macos_bundle_…: CFBundleIconFile 'LODESTAR.icns' -> 'lodestar-compass.icns'; Resources file renamed; ADDED
    the Resources folder holds exactly that one file.
  * test_ensure_writes_once_…: png data/'LODESTAR.png' -> data/'lodestar-compass.png'; ADDED the data folder holds exactly
    the compass png + the marker.
  * test_the_archives_first_run_…: Icon path LODESTAR.png -> lodestar-compass.png.
  * NEW test_an_older_lodestars_star_shortcut_is_replaced_by_the_compass (new folder replaces, pixels == render; same
    path writes nothing; --shortcut brings the compass).
  Red-first on the OLD src (copy red1): all 4 RED by name (CFBundleIconFile; FileNotFoundError lodestar-compass.png;
  Icon == LODESTAR.png != compass; archive Icon=…LODESTAR.png); 5 others green.
- lodestar_rgba refactor: pivot/ring by SQUARED radii (no math.hypot: +,-,* only, IEEE-exact) — pin stayed green with
  NO regeneration (pixels identical); fresh render bytes == committed ico (cmp, 3.13); on Python 3.10.20 the render ==
  committed pixels for all 5 frames (True).
- Statics in T: ruff check . (All checks passed), ruff format --check . (2506 formatted), mypy src/ (195 files, no issues),
  bandit -q -r src exit 0. Guards: test_round_site_ledger + test_audit_report_wp8 + test_intake_manifest + tests/desktop:
  39 passed (the two round() sites text-identical: ledger untouched).
- Archive rebuilt in a COPY ($S/built; 59 members; sha256 45ed9770…; T's committed archive NOT rebuilt: REBUILD NEEDED).
- SHORTCUT PREMISE re-run with REAL archives (old = T's committed star pyz cd95d89d…, new = the copy's build), fresh HOME
  (probes/premise-new.txt): 1 old/A -> Icon LODESTAR.png STAR; 2 NEW/B (new folder) -> REPLACED, Exec B,
  Icon lodestar-compass.png COMPASS (1159 red px); 4 NEW put in A's place -> console silent, entry untouched, STAR stays;
  5 same + --shortcut -> Icon lodestar-compass.png COMPASS. => replacement happens for a new folder; for an in-place
  upgrade `--shortcut` is the documented step (README now says so with the PowerShell / terminal lines).
- test_installers in T: 75 passed, 1 failed = test_embedded_wheel_is_in_lockstep_with_the_source_tree naming EXACTLY
  desktop_icon.py, lodestar/shortcut.py, web/static/lodestar.ico (content drifted) — the expected REBUILD NEEDED (the
  installers embed the wheel; not rebuilt in the lane tree).
- In the rebuilt COPY: test_lodestar_pyz + test_lodestar_shortcut + test_lodestar_launch + tests/desktop: 66 passed (83 s).
- Previews written to $B/icon (preview-256/32/16.png == the committed frames' pixels, checked; sheet-old-star-vs-compass-
  {light,dark}.png: top row the OLD star, bottom the compass; columns 256,128,64,32,16 at 1x, then 64 x4, 32 x8, 16 x16).
  Looked at: a compass at every size; N legible at 64+; 32 = ring + 4 ticks + needle; 16 = ring + red/pale needle.
- Python 3.10 (uv 3.10.20) test_lodestar_py310.py on the rebuilt copy: 11 passed, EXIT 0, no skips.
- MUTANTS (copy $S/mut = built copy; probes/mutate.py; every one RED BY NAME; mut restored, cmp-checked):
  M1 old star drawing + compass ico: compass[256/128/64/32] RED on the DRAWN assert + pixel pin RED (all 5 frames).
  M1b compass drawing + OLD star ico: compass[*] RED on the COMMITTED-frame assert + pin RED.
  M2 needle north half gold: compass[*] 'no red needle' + pin.  M3 no ring: 'no bezel ring' + pin.
  M6 heading 35->36: pin RED (5 frames). M7 detail-min 64->32: pin RED naming frame [32] only. M8 needle north-up: pin.
  M5 ICON_STEM=NAME: macos bundle + ensure_writes_once + older_star_replaced RED. M9 png old name only: 2 RED.
  M10 CFBundleIconFile old name: macos bundle RED. M11 data .ico old name (WINDOWS): compass_under[win32] RED.
  M12 data .icns old name: compass_under[darwin] RED.
- ADDED test_each_desktop_is_handed_the_compass_under_its_new_file_name[win32/darwin/linux] (sys.platform swapped for the
  one ensure() call, writers stood in): red-first on OLD src x3 ('LODESTAR.ico' != 'lodestar-compass.ico'); green on new.
  It is the only Linux-run witness of the WINDOWS branch's icon name (the operator's desktop).
- Witness LIMIT (stated): _compass_problems proves NOT the old four-point star (ring + red + no quarter-turn symmetry); a
  ringed rose with a red north point would pass it — "not a rose" rests on the previews (looked at) + the pin.
- Final: T test_lodestar_server.py 197 passed (36 s; it needs 00_REFERENCE_INTAKE, which the copies omit — a copy run of it
  went red on the MPP-intake tests and was stopped: environment of the COPY, not the change). Copy (rebuilt archive):
  tests/desktop + shortcut + pyz + launch + round ledger + wp8: 80 passed, EXIT 0. Patch: $B/notes/ICON-B.patch (binary).
- 21:25Z done. RETURN: $B/notes/ICON-B-RETURN.md
