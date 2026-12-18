# ICON-V RETURN (verifier, lane ICON; T = $B/wt/ICON = 8771201 + ICON-B's build, uncommitted) — 2026-12-17 ~22:20Z
$B = /tmp/claude-0/s/633146967856/scratchpad/build. Notes: $B/notes/ICON-V.md. Runs: $B/runs/ICON-V/. Copies: $B/mut/ICON-V/.
Nothing committed, nothing pushed, T not edited, no pyz / installer rebuilt in T.

## Verdict: 0 PRODUCT, 0 TEETH. The compass ships as built; two TEXT nits; NOTES for the delivery.

## What was checked, with the printed lines
1. DIFF read whole (8 files). Code matches its docstrings (_Compass size rules: shading >= 128; minor ticks + gold pivot ring >= 64;
   N / N-S ticks / pivot >= 32; paint() layer order; lodestar_rgba mean-of-inside-samples, alpha = inside share).
2. PNGs READ (preview-256, preview-32, preview-16, the x4 zooms, side-by-side; my own 64x4 zoom mut/ICON-V/v-64-x4.png):
   256 / 128 / 64 = a compass INSTRUMENT (gold bezel, 8 ticks, "N" in a gap of the bezel, red-north / pale-south needle, pivot);
   32 = ring + small N + red/pale needle + dark pivot — a compass; 16 = gold ring + red-over-pale needle (the E/W ticks merge into
   the ring; the needle's points are not distinct) — a ring badge with a needle. NOT a star at any size.
   probe1.txt: "preview-256.png (256, 256) == T render: True" (also 32, 16) — the previews ARE the shipped render.
3. Pixel pin + not-star witness (probe1.txt): "frozen==pristine-module True" at 256/128/64/32/16 (the test's frozen star == git
   HEAD's desktop_icon.lodestar_rgba); witness misses on the star 54/54/54/54/63, on the compass [] x5; "T ico bytes ==
   lodestar_ico_bytes(): True"; OLD ico frames == old render; T ico frames == new render.
   RED-FIRST, my own mutants (all red BY NAME, run against T's tests; runs/ICON-V/mut-*.txt):
   V0 whole 2.4 state (old module + old ico): not_the_old_star[256..16] 5 FAILED, the pin PASSES (consistent) — roles separate.
   V1 old ico, new module: "the committed 256-pixel frame is stale". V2 only the 32 frame spliced stale: "the committed 32-pixel
   frame is stale". V5 PALE 0xF3->0xF2 not regenerated: "256-pixel frame is stale". V3 needle gone at 16 only: [16] "no red needle
   north of the centre". V4 bezel north half only: x5 "no bezel at 95 degrees" (+31). V9 needle all pale: x5 "no red needle".
   V10 TEST mutant (witness gold() always true): x5 — its self-check on the star goes red. V6 Windows branch old name:
   premise[win32] "'LODESTAR.ico' == 'LODESTAR-compass.ico'". V7 macOS Resources copied under the old name: macos_bundle +
   premise[darwin] FileNotFound .../Resources/LODESTAR-compass.icns. V8 ensure() deletes the star's old file: premise x3.
   V11 ledger's old rows: "round() sites the ledger does not classify: [('desktop_icon.py', 'round(255 * inside / n)', 1), ...]".
4. SHORTCUT PREMISE re-run with my OWN probe (mut/ICON-V/premise_v.py; runs/ICON-V/premise.txt), two REAL archives (OLD = T's
   committed pyz == HEAD 1,952,514 B; NEW = rebuilt in a copy 1,963,867 B, 59 members, --check current), fresh HOMEs, icon
   classified by decoding the png against the OLD and the NEW module's render:
   S1 OLD first run -> "Icon=LODESTAR.png [STAR]"; S2 NEW copied over it in place -> "[] | Icon=LODESTAR.png [STAR]" (mtime
   unchanged); S3 same folder --shortcut -> "Icon=LODESTAR-compass.png [COMPASS]" (Exec unchanged); S4 again -> nothing;
   F2 NEW first run in a NEW folder -> [COMPASS], Exec -> the new folder; F3 -> nothing; D2 shortcut deleted, NEW in a new folder
   -> recreated [COMPASS]. SURVIVED: replacement happens from a new folder or with --shortcut, NOT in place.
   Windows .lnk by reading: ensure -> data/LODESTAR-compass.ico -> CreateShortcut(existing LODESTAR.lnk) ... IconLocation
   '<data>\LODESTAR-compass.ico,0' ... Save(). UNVERIFIED on a Windows host.
5. ANTI-WEAKENING: removed test lines = exactly ICON-B's 4 named re-pins (plist icon name, Resources name, two png paths) + the 2
   ledger rows (call text of the rewritten round() sites); '-' assert lines 1 (re-added split with the new name), '+' 21. No assert
   deleted or weakened.
6. GATE. T: ruff check . "All checks passed!"; format "2506 files already formatted"; mypy 2.3.1 "Success ... 195"; mypy 2.5.0
   (CI's version, isolated venv) "Success ... 195"; bandit exit 0. T: tests/desktop + test_lodestar_shortcut + ledger 29 passed,
   1 FAILED (committed-archive harness = REBUILD NEEDED); tests/guards + test_state_docs + tests/installer 582 passed, 5 skipped,
   1 FAILED (wheel lockstep = REBUILD NEEDED); README corpus test 1 passed. COPY with pyz rebuilt: tests/desktop + shortcut + pyz
   63 passed (2 needed .githooks copied in); test_lodestar_py310 on 3.10.20: 11 passed.

## Findings
- TEXT (minor): lodestar/README.md's new paragraph states as fact "a path no desktop has ever seen the star under, so its icon
  cache has no old picture for it" — shortcut.py's own comment marks that cache premise UNVERIFIED (no Windows host). Say
  "should have" / UNVERIFIED, or keep only the true half (a new path).
- TEXT (nit): the pin test's docstring "A redraw that is not regenerated into the committed file fails here by size" — it fails
  by PIXELS, the message naming the frame's size ("the committed 256-pixel frame is stale").
- NOTE (delivery): the operator's shortcut is replaced only by a first run from a NEW folder or `py -3 LODESTAR.pyz --shortcut`
  (that command also STARTS LODESTAR — the PowerShell steps should say so). Explorer may need a Desktop refresh (F5) — UNVERIFIED.
- NOTE: the browser-tab favicon keeps the URL /static/lodestar.ico (Cache-Control: no-cache) and LODESTAR prefers a fixed port, so a
  browser that cached the star's favicon may show it until it revalidates — UNVERIFIED in a real browser.
- NOTE (carried from ICON-B): the in-page marks are still the ✦ (header "✦ LODESTAR", "Take a star fix"); ADR-0541 §6 still
  describes the star; old LODESTAR.* icon files are left in the data folder. Lead / operator call; stage F's ADR.
- NOTE: at 16 px the E/W ticks merge into the ring and the needle reads as a red-over-pale blob — legible as a compass badge, not
  a star; cosmetic only.
- REBUILD NEEDED in T: LODESTAR.pyz, the wheel + nine installers.
- UNVERIFIED: the Windows .lnk rewrite and Explorer's icon refresh; macOS Finder's bundle icon refresh (no such hosts here).
