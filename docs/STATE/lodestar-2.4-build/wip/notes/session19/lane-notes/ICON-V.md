# ICON-V notes (verify of ICON-B; T = $B/wt/ICON on 8771201d). Started 21:44Z.
- 21:45Z brief read whole (S19-ROUND2.md); ICON-B RETURN + notes read; diff read whole (7 files; ico binary).
- Previews viewed (preview-256/32/16, sheet light): 256 a clear compass (ring, 8 ticks, N, red/pale needle at 35deg,
  pivot), N close to the needle's north half but not overlapped. Next: decode the COMMITTED ico independently (PIL),
  upscale, look; prove the previews are those frames.
- 21:50Z probe iconv/probes/decode_pil.py (PIL 13.0.0 decodes the PNG frames; ICO dir parsed by the probe, NOT di's
  decoder): 5 frames 256/128/64/32/16, each == lodestar_rgba(size) (True x5); preview-256/32/16.png == the committed
  frames (True x3). Upscaled views iconv/view/committed-{16,32,64}-x*-{light,dark}.png + committed-actual-sizes.png LOOKED AT:
  256/128/64 = ring + 8 ticks + N + red/pale needle + pivot -> a compass; 32 = ring + 4 ticks + two-tone needle; 16 =
  ring + red/pale diagonal needle. Not a star at any size (no four-fold points; diagonal two-tone needle; ring).
- 21:47Z copy iconv/copy (tar of T minus intake/.git). Rebuilt archive there: sha256 45ed9770… (== ICON-B's: reproducible),
  --check exit 0. old-star.pyz = T's committed cd95d89d….
- PREMISE re-run (my probe iconv/probes/premise.py, fresh HOME, real archives, Icon= file classified by EXACT pixels via
  PIL vs HEAD's star render / T's compass render; iconv/premise.txt): 1 old/A -> STAR; 1b again -> untouched;
  2 NEW from NEW folder B -> REPLACED (Exec B, lodestar-compass.png == COMPASS); 3 reset old/A -> STAR; 4 NEW in A's
  place -> console silent, mtime unchanged, STAR stays; 5 same + --shortcut -> COMPASS; 6 plain again -> untouched, COMPASS.
  => ICON-B's P2 HOLDS, P3 REFUTED (in-place upgrade needs --shortcut) — confirmed independently. Old LODESTAR.png stays.
- 21:48Z RED-FIRST (copy iconv/red1 = copy with HEAD's desktop_icon.py, shortcut.py, lodestar.ico, old pyz; module path
  printed = red1/src): compass witness RED x4 [256/128/64/32] ('no bezel ri…quarter turn'); negative control green;
  pixel pin GREEN (star ico == star drawing: the pin is a staleness pin, red only when drawing != ico); shortcut file RED x7
  (macos bundle CFBundleIconFile; ensure_writes_once png; older_star_replaced Icon LODESTAR.png; each_desktop win32/darwin/
  linux; archive first-run Icon). Tracebacks show wt/ICON paths: copied __pycache__ co_filename only (module path checked).
- 21:50Z ANTI-WEAKENING: git diff -U0 tests/ removed lines = 5, all file-NAME changes (macOS plist/Resources x3 lines,
  ensure_writes_once png, archive first-run png); assert counts 13->19 and 45->57; tests 8->11, 8->10; no test removed.
  The 3 re-pins ICON-B names are exactly these; each gained a stricter assert (folder holds only the new file). LEAD NOTE owed.
- 21:51Z probe iconv/probes/witness16.py (the test's own _compass_problems, exec'd with the ground read at x=0 instead of
  x=1; test NOT edited): at 16 px x=1 reads (240,194,75) = the RING (not only its AA); with x=0 the compass passes at all 5
  sizes AND the OLD star at 16 is red on all three star readings. => the 16-px frame can be witnessed; it is not today.
- V1 (PIL re-encoded 64 frame +1) INVALID as designed: di.png_pixels refuses PIL's filtered PNG ("a row uses a filter other
  than 0") -> red for the wrong reason. Replaced by V1b (re-encoded with di.png_encode), queued.
- MUTANTS (iconv/probes/mut.py on iconv/mut; runner probes/runmuts.sh; outputs iconv/mutout/; module path printed = mut/src):
  V2 alpha opaque, ico NOT regenerated: pin RED + archive test RED. OK.
  V4 needle colours swapped (north pale, south red), ico regenerated: ONLY the archive first-run test red = archive STALE
     vs src (would go green once the archive is rebuilt) -> SURVIVES semantically: no test pins "north half red".
  V5 the 16-px frame drawn as the OLD four-point STAR, ico regenerated: 28 PASSED -> SURVIVOR. The not-star witness skips
     16 and the pin is a staleness pin; the favicon's tab size can be the old star with every test green.
  V7 Windows branch old name LODESTAR.ico: RED each_desktop[win32] by name. V8 force ignored: RED ensure_writes_once +
     older_star_replaced. V9 always rewrite (in-place refresh): RED same two (the documented in-place rule is pinned).
  V10 needle north-up, regen: only archive staleness red -> semantically survives, but EQUIVALENT (still a compass).
  V11 no ring at 16 and 32, regen: RED compass[32] only — 16 again unseen (same gap as V5).
  mut restored, cmp-checked (runner.log empty).
  V1b one channel +1 at (32,32) of the committed 64 frame (di.png_encode): pin RED by name (1 failed). mut restored (cmp).
- 22:06Z statics in T: ruff check . All checks passed; ruff format --check . 2506 formatted; bandit -q -r src exit 0.
- 22:08Z mypy src/ in T: no issues in 195 files. Python 3.10.20 (uv): T's lodestar_rgba == the committed frames for 16/32/64/128/256 (all True; module loaded from T src by path).
- 22:12Z rebuilt COPY: tests/desktop + test_lodestar_shortcut + test_lodestar_pyz: 64 passed EXIT 0 (iconv/gate-copy.txt);
  test_lodestar_py310 (3.10.20): 11 passed, no skip. T: tests/desktop + test_lodestar_shortcut: 27 passed, 1 failed =
  the archive first-run test (T's committed pyz is the star) -> REBUILD NEEDED, as expected.
- 22:14Z RETURN written: notes/ICON-V-RETURN.md
