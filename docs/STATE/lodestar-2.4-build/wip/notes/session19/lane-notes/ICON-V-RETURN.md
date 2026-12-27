# ICON-V RETURN (verify of ICON-B; T = $B/wt/ICON on #738 head 8771201d, uncommitted; 22:14Z)

STATUS: FINDINGS (no PRODUCT finding; 2 TEETH, 2 TEXT, notes). lead_ruling_needed: none.
Notes: $B/notes/ICON-V.md. Probes: $B/iconv/probes/ (decode_pil.py, premise.py, mut.py + runmuts.sh, witness16.py).
Nothing in T was edited; every mutant ran in the copy $B/iconv/mut (restored and cmp-checked).

## Verified
- DIFF read whole (7 files). The previews ARE the committed frames: PIL decodes all 5 frames of lodestar.ico, and the
  probe parses the ICO directory itself. Each frame == lodestar_rgba(size), and preview-256/32/16.png == those frames.
- LOOKED AT (upscaled, light and dark: $B/iconv/view/): 256/128/64 show a ring, 8 ticks, an N, a needle (red north half,
  pale south half) at 35 degrees, and a pivot. That is a compass. 32 shows the ring, 4 ticks and the two-tone needle.
  16 shows the ring and a red/pale diagonal needle. At no size does it read as a star.
- SHORTCUT PREMISE, re-run with REAL archives in a fresh HOME. The old archive is T's committed star pyz (cd95d89d…).
  The new one was rebuilt in a copy (45ed9770…, the same bytes as ICON-B's build). Each Icon= file was classified by
  EXACT pixels against the star (HEAD's code) and the compass (T's code); results in iconv/premise.txt.
  * A new archive from a NEW folder REPLACES the shortcut: Exec points at B, Icon is lodestar-compass.png, the compass.
  * A new archive put in the old one's place writes nothing (same mtime), and the STAR stays.
  * Running that archive with `--shortcut` gives the COMPASS. The next plain start leaves it alone.
  This confirms ICON-B's P2 and P3. The README/docstring step (`--shortcut`) is right. I read the Windows .lnk path in
  code only (CreateShortcut + Save, IconLocation = the new .ico); on a real Windows host it is UNVERIFIED.
- RED FIRST, re-run. In the copy red1, HEAD's desktop_icon.py, shortcut.py, lodestar.ico and the old pyz were put
  under T's tests:
  * The compass witness went RED for [256/128/64/32]: no bezel ring / no red needle / four-fold symmetric.
  * The negative control stayed green. The pixel pin stayed green, as it should: star drawing == star ico.
  * test_lodestar_shortcut went RED on 7 tests: the bundle, ensure_writes_once, older_star_replaced, each_desktop
    (win32, darwin, linux), and the archive first-run test.
- MY MUTANTS. Each ran on tests/desktop/test_desktop_icon.py + test_lodestar_shortcut.py:
  * V1b, one channel +1 on one pixel of the committed 64 frame: the pin went RED.
    (V1 is VOID: it re-encoded the frame with PIL, and di's decoder refuses PIL's filtered PNG, so it went red for the
    wrong reason.)
  * V2, opaque alpha with the ico not regenerated: the pin and the archive test went RED.
  * V7, the Windows branch writes LODESTAR.ico: each_desktop[win32] went RED.
  * V8, force ignored: 2 tests went RED. V9, an in-place always-rewrite: the same 2 went RED.
  * V10, the needle pointing north-up (ico regenerated): equivalent, it is still a compass.
  * V5, V11 and V4 survived: see TEETH below.
- ANTI-WEAKENING. git diff shows 5 removed lines in tests/, and every one is a file-NAME change: 3 lines in the macOS
  bundle test, the png in ensure_writes_once, and the png in the archive first-run test. Assert counts went 13->19 and
  45->57. Tests went 8->11 and 8->10, and no test was removed. The 3 re-pins ICON-B named match this, and each gained a
  stricter assert. The ADR-0564 LEAD NOTE is still owed.
- GATE. In T: ruff check (clean), ruff format --check (2506 files), mypy src/ (195 files, clean), bandit (exit 0).
  tests/desktop + test_lodestar_shortcut: 27 passed and 1 failed. The failure is the archive first-run test, because the
  committed pyz is still the star (REBUILD NEEDED, expected). In the COPY with the archive rebuilt: tests/desktop +
  test_lodestar_shortcut + test_lodestar_pyz gave 64 passed. test_lodestar_py310 on 3.10.20 gave 11 passed, no skip.
  On Python 3.10, T's lodestar_rgba == the committed frames at all 5 sizes.

## Findings
- ICON-V-T1 TEETH (survivor): the 16-px frame is never checked against the old star.
  * Mutant V5 draws lodestar_rgba(16) as the OLD four-point star and regenerates the ico: 28 passed, all green. The
    witness is parametrized 256/128/64/32 only, and the pin only checks the ico is not stale.
  * V11 (no ring at 16 or 32) went red at [32] only.
  * 16 px is the favicon's browser-tab size. The reason ICON-B gave for skipping 16 does not hold: at x=1 the 16 frame
    reads (240,194,75), which is the ring itself.
  * FIX, shown by probe witness16.py with the test NOT edited: read the ground at x=0 instead of x=1, and add 16 to the
    parametrize. Then the compass passes at all 5 sizes, and the old star at 16 goes red on all three star readings.
    The change is two lines in tests/desktop/test_desktop_icon.py. Recommended in this loop, since the brief asks for a
    not-star witness.
- ICON-V-T2 TEETH (low, survivor V4): nothing pins that the RED half of the needle points north. Swap the colours and
  regenerate the ico: the only red test is the archive test, and only because the archive is stale. It would go green
  after the rebuild. Possible witness: the red ink's centroid lies above the centre and the pale ink's below. Backlog.
- ICON-V-X1 TEXT (nit): desktop_icon.py's comment says "squared radii … IEEE-exact on every platform, so the committed
  frames' pixels are the same wherever the pin re-draws them". That holds for the ring and the pivot only. The ticks,
  N and needle vertices come from math.sin/cos/hypot (libm, which not every platform rounds correctly). Measured equal
  only on Linux 3.10 and 3.13. Scope the sentence to the radii.
- ICON-V-X2 TEXT (low): two problems in lodestar/README.md.
  * It says the new icon name means "the Desktop shows the new picture rather than one it remembers for the old name".
    That is stated as fact, but it is shown only on Linux (where the entry is rewritten). On Windows (the operator's)
    and macOS it is UNVERIFIED, so say so or soften it.
  * The rewrap left a line over 100 characters ("…so keep the folder where it is (move it and make the shortcut again).
    On Windows…").
- NOTES (no action asked):
  * `--shortcut` on a replace still prints "was created" (wording that predates this change).
  * On macOS, write_macos into an existing LODESTAR.app leaves Contents/Resources/LODESTAR.icns beside the new file
    (the plist names the new one). Whether Finder refreshes the bundle icon is UNVERIFIED.
  * The favicon keeps its URL /static/lodestar.ico, so a browser that cached the star favicon may show it for a while
    (UNVERIFIED, cosmetic).
  * Stage F ADR: ADR-0541 still says ✦.
  * REBUILD NEEDED: lodestar/LODESTAR.pyz and the installers' embedded wheel.
