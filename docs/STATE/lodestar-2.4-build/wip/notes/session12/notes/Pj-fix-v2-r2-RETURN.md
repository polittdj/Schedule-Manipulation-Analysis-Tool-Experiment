# Pj-fix-v2-r2 RETURN (fixer of Pj after Pj-v2-r1; Opus 5.5 per R-54) · 2026-12-08 13:47Z · STATUS: FIXED (D1)
wt/Pj @ H5 7c0fed12 (printed); import under wt/Pj/src (printed). Nothing staged or committed. Notes notes/Pj-fix-v2-r2.md; scratch
scratch/Pj-fix-v2-r2/{probes,out,pre,h5static}. No run of mine alive. Memory: not used. No OWNS-CHANGE. Nothing refuted.
FILES CHANGED (both Pj's): src/.../static/app.css (sha 464ec7c7 -> b9e43c64), tests/web/test_onepager_deck_browser.py (fb632c02 ->
9ce35c7f; still 57 tests). The three .js and the page-space test are byte-equal to the start.

D1 (PRODUCT) — the full-screen rule now reaches a DECK only:
  app.css `.cf-frame:fullscreen:has(+ .op-pager) .op-host,.cf-frame.cf-max:has(+ .op-pager) .op-host{max-width:none}` (the pager is
  inserted at frame.nextSibling, onepager_links.js section 4). Its comment now says: on a deck the host gives up its cap; a list of ONE
  slide has no pager, so its full screen is drawn as before stage Pj (cap kept; past ~1436 px the slide still hangs past its host and
  the frame scrolls sideways — an older defect left as it was).
  QC-3 (probes/fs3.py, out/fs3.out; H5's four static files vs the build vs the fix, served by route; K1 T/C, K2, K3; native and
  fallback; 1920x1080 and 1500x950): every premise SURVIVED — K>=2 frame.nextElementSibling = `op-pager`, K1 none; `:has` works in this
  Chromium; FIX at K1 == H5 on sw, cw, host max-width / width / left, svg style / width / left (e.g. 1920 native `2077/1884, 1400px,
  host 1400 @242, svg 1835 @242`; fallback `2064/1880 … @240`); FIX at K>=2 == the build (`1884/1884, none`) and → pages (True).
TEST, RE-PINNED BY NAME AND RENAMED (the old name claimed what H5's picture is not):
  test_one_slide_in_full_screen_stands_inside_its_frame[timeline|compare|timeline-fallback|compare-fallback] ->
  test_one_slide_in_full_screen_is_drawn_as_before_the_deck[same ids]: new helper `_drawn_as_before_the_deck` over `_HOST_IN_FRAME`
  (host max-width 1400px in full screen; host width == min(1400, frame); host centred; svg drawn at its fitted width from the host's
  left edge) + the old picture's sideways scroll; keys / pager / after-✕ legs unchanged. Default-state twin: the blob-does-not-parse
  test (no pager) gains the same full-screen leg at 1920x1080. Docstrings (module: "one slide stands inside its frame too" removed, a
  fifth-verify paragraph; the K>=2 full-screen test; the red-first paragraph) made true.
  RED (scratch/pre = H5 archive + the build as judged, static sha == start): -k "one_slide_in_full_screen or does_not_parse or
  full_screen_pages" "5 failed, 7 passed" (K1 x4 + blob: `'none' == '1400px'`) -> GREEN on wt "12 passed".
  ORACLE: on H5's own four static files the 5 PASS (out/h5_picture.out) — they pin H5's picture. Docstring "every test fails on H5
  except EIGHT" EXECUTED: whole file on the H5 copy "49 failed, 8 passed in 446.77s", PASSED == pdf_reader, census x2, blob, K1 x4.
MUTANTS (scratch copy, app.css restored by cmp; out/mut.out; each red BY NAME): MU1 fallback unscoped -> K1 [*-fallback] x2; MU2 native
  unscoped -> blob + K1 [timeline],[compare]; MU4 scope inverted -> 10 (wide K>=2 x5, blob, K1 x4); MU5 svg max-width:100% at every K
  -> blob + K1 x4; MU6 scoped by the blob's presence (`body:has(#opPages,#opcPages)`) -> blob; MU7 host margin:0 at every K -> blob + K1 x4.
  (MU0 = the build as judged: the RED run above.) 6 mutants.
RE-RUN (one pytest per file): deck "57 passed in 123.13s"; page-space "44 passed in 430.35s"; tripwire record_2_2 "22 passed"; the
  27 app.css readers green except r10 `[jarvis]` (ENV-ONLY, named in the A178 BLOCK); onepager_browser 4, compare_browser 9, links_browser
  45, caption "2 failed, 1 passed" = [3]/[40] ENV-ONLY; print_noprint 1, chartframe_load_order 8, render_throw 10, deck_page 19, source 25,
  dd_line_ledger 36, r11 25, terminal_catch 8, inline handlers 7, csp_strict_scripts 5, airgap 5, control census 59, accessibility 12,
  axis_titles "35 passed, 3 skipped", intake_manifest 12, browser_resolver 5, page_hygiene 13, lodestar_pyz 36, lodestar_server 197,
  audit tst "12 xfailed", doc "1 passed, 16 xfailed". REBUILD NEEDED (expected): installer lockstep names exactly app.css + onepager.js +
  onepager_compare.js + onepager_links.js (as before my fix).
GATE: ruff "All checks passed!"; format "2069 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0;
  node --check x3 ok (untouched). No new .catch( / setInterval( / static file.
STAGE E: NUMBERS none new; LAW 1 none new (CSS layout only; no data, no marking, no source line touched).
RECORD for the lead / operator: K = 1 full screen keeps H5's old clipping on screens wider than ~1436 px (the slide hangs past its host;
  the frame scrolls sideways: 193 px native / 184 px fallback at 1920). If the lead RULES the cure in at K = 1 (Pj-v2 FINDING), revert
  the `:has(+ .op-pager)` scope and re-pin the K1 test by name to "inside its frame" (fix-v1-r1's version).
UNVERIFIED: `:has()` in browsers other than this Chromium (CI's playwright Chromium is the same family); a real (headed) full screen.
