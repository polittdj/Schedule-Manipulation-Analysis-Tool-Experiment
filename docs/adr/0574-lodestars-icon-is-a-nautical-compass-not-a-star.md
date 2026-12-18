# ADR-0574 — LODESTAR's icon is a nautical compass, not a star, kept under new file names; an existing Desktop shortcut takes it from `--shortcut` or a first run from a new folder (amends ADR-0541 §6 and §7)

**Status:** Accepted · **Date:** 2026-12-18 · **Amends:** ADR-0541 §6 ("the ✦ lodestar in gold on a dark rounded
square"; and its claim that "a test decodes the committed file and holds its pixels to a fresh render", which was false
when written) and §7 (the shortcut's icon files) — the amendment block stands at the head of ADR-0541 · **Part of:**
ADR-0575 (LODESTAR 2.5.0, the unit) · **Rulings:** R-186 (the operator's order: "a new unique Icon [on] my desktop, that
is NOT a star"; "A nautical compass"), R-187, R-189, R-190, R-194, R-197, R-200, R-202 · **Version:** LODESTAR 2.5.0
(`lodestar/LODESTAR.pyz` of the frozen head 419c1e0, sha256 `4f34c4f2…cf1b`) · package: 1.0.321, set by the close-out
(R-202 (b); `main` reads 1.0.320 on 2026-12-18)

> Rulings as ADR-0569's note says; ICON-B / ICON-V RETURNs in `session20/lane-notes/` (this session's run) and
> `session19/lane-notes/` (A185's blind run); the previews in `session20/icon/`. Carried in the freeze candidate aba695c
> (R-197) and unchanged to the frozen head 419c1e0. Tree facts marked "(tree)" checked against 419c1e0.

## Context

The operator's order (R-186, ~20:35Z 2026-12-17): finish LODESTAR 2.5.0 and put it on their computer with "a new unique
Icon [on] my desktop, that is NOT a star"; their choice, "A nautical compass". The lead ruled an INSTRUMENT, not a
multi-point rose (a rose reads as a star), shown to the operator as a PNG preview before it ships.

## Decision

1. **`desktop_icon.lodestar_rgba`** (tree: desktop_icon.py :240) draws a compass instrument — **drawing A**: gold #F0C24B
   on the dark rounded square #0B1220; a round bezel; 4 cardinal + 4 minor ticks; an "N" in a gap of the bezel above the
   north tick; an UPRIGHT two-tone needle (north #D9442E red, south #F3EAD2 pale; west halves shaded at >= 128 px); a
   pivot. Per-size geometry: 64 px drops the shading; 32 px drops the minor ticks (keeps the N, bolder); 16 px drops the
   N, the N/S ticks and the pivot (ring + E/W ticks + needle). Same supersampled rasteriser, same five sizes (256 / 128 /
   64 / 32 / 16), std-lib only.
2. **`web/static/lodestar.ico`** regenerated (5,230 -> 11,281 B; tree: 11,281 B) — LODESTAR's favicon too; its NAME is
   unchanged.
3. **The shortcut's icon files are renamed** (`lodestar/shortcut.py` `ICON = f"{NAME}-compass"`, tree :59): the data
   folder holds `LODESTAR-compass.ico` / `.icns` / `.png`; the macOS bundle's `CFBundleIconFile` and Resources name
   follow. The old `LODESTAR.*` files are left where they are.
4. **An existing shortcut is replaced by `--shortcut` or by a first run from a new folder** — NOT by a new
   `LODESTAR.pyz` put in the old one's place (that writes nothing: the once-only marker names the same archive path). The
   delivery's steps therefore run `py -3 LODESTAR.pyz --shortcut` (which also STARTS LODESTAR).
5. **Not changed (the operator's call, default: leave):** the in-page brand mark "✦ LODESTAR" and the launch page's "Take a
   star fix" (R-189).
6. ADR-0541 §6's claim "a test decodes the committed file and holds its pixels to a fresh render" was FALSE (no such test
   existed; only the archive-written png was pinned): the test now exists (`tests/desktop/test_desktop_icon.py`, frame by
   frame, "fails here by its pixels").

## The preview and the operator's choice

- Drawing A (this session's, ICON-B): upright needle, "N" on the bezel. Drawing B (A185's blind run): tilted needle, "N"
  inside. Both were sent (23:33Z, 23:42Z, R-190). Question 1 = which (default A); question 2 = leave the in-page star mark
  (default yes).
- **The operator's answers: NONE recorded.** The candidate aba695c carried drawing A "— the operator had not answered;
  the stated default" (R-197); at R-200 (~12:20Z 2026-12-18) questions 1 and 2 were "still UNANSWERED: the stated defaults
  stand (compass A is in the candidate; star left)"; the hand-over of ~16:25Z (`session20/test-build/TEST-BUILD.md`) went
  out with drawing A. A "B" or a "change the star mark" answer is a src change: it re-opens the byte freeze and the build
  is cut again (R-194). **R-202 (d): questions 1 and 2 stand on their defaults** — drawing A, the in-page star left.
- The lead READ side-by-side.png (R-189): a compass instrument at 256 / 128 / 64 / 32; at 16 a ring with a red / pale
  needle; not a star. Committed previews: `session20/icon/preview-{256,32,16}.png`, `side-by-side.png`. DELIVERY-PROBE read
  the hand-over's written PNG (256x256 RGBA): "a nautical compass … a gold bezel, eight ticks, an "N" on the bezel at the
  top, a red north and pale south needle standing upright, and a gold pivot (drawing A). It is not a star."

## What was measured

| Agent | Model | What |
| --- | --- | --- |
| ICON-B (builder) | Opus | the premise on Linux with TWO real archives: S1 OLD first run -> `LODESTAR.png` (the star); S2 NEW copied over it in place -> NOTHING written (mtime unchanged); S3 same folder `--shortcut` -> `LODESTAR-compass.png`; F2 NEW first run from a new folder -> compass, Exec -> the new folder; F3 -> nothing. Pixel pin red first on the stale static star, green after; the frozen star == the old module's render at all 5 sizes; the not-star witness misses 54 / 54 / 54 / 54 / 63 probes on the star, 0 on the compass; m0-m9 red by name; an independent scratch implementation == the module's render, 0 differing pixels x 5; gate clean; copy with pyz rebuilt (1,963,867 B, 59 members): 63 passed; py310 11 passed; render 1.62 s -> 2.22 s (first run / `--shortcut` only) (ICON-B RETURN) |
| ICON-V (verifier) | Opus (not LAW 1 / NUMBERS: R-187) | 0 PRODUCT, 0 TEETH; previews == the shipped render; its OWN premise probe: S1 STAR, S2 in place STAR (mtime unchanged), S3 `--shortcut` COMPASS, F2 new folder COMPASS, D2 deleted + new folder recreated COMPASS; V0-V11 red by name; mypy 2.5.0 clean; 2 TEXT (ICON-V RETURN) |
| A185's blind ICON-B / ICON-V (duplicate round) | Opus / Opus | drawing B; its ICON-V TEETH-1 (16-px frame in the not-star witness) — already held here (V0 "not_the_old_star[256..16] 5 FAILED") (R-190) |
| Lead (carry-in, aba695c) | — | drawing A by the stated default; ICON-V's two TEXT fixed (the README no longer states the icon-cache premise as fact; the pin test says it fails "by its pixels" (tree: test_desktop_icon.py :147-149)); LODESTAR.pyz 2,014,061 B at aba695c (R-197) |
| DELIVERY-PROBE (the hand-over zip, Linux) | not recorded | over session 17's TEST-CONV archive (its first run wrote `Icon=…/lodestar/LODESTAR.png`, the star): a new archive in a DIFFERENT folder rewrites the shortcut by itself (`Icon=…/LODESTAR-compass.png`); copied OVER the old one, no flag: the console says nothing, `Icon=` stays the star; then `--shortcut`: "A Desktop shortcut “LODESTAR” was created …", `Icon=…/LODESTAR-compass.png`. The old `LODESTAR.png` (the star) stays on disk (DELIVERY-PROBE §2) |

## What fell (QC-3)

- **"A new archive in the old one's place replaces the shortcut"** FELL (measured twice, two real archives each, and a
  third time on the hand-over): it writes nothing. The delivery's steps carry `--shortcut` (PLAN-APPROVED step 6).
- **ADR-0541 §6's committed-file pixel test** did not exist (above).
- **"Rename the static favicon too, for the cache"** — not done: the brief's cache reason is the Desktop's; renaming the
  static file touches the server's MIME map, two pages, the pyz MEMBERS and the intake-manifest count (ICON-B NOTE).
- **THE LEAD'S ERROR (R-190): two drawings exist because a whole round ran twice** — session 20 re-ran round 2 while A185's
  container was alive (about 2.1 M subagent tokens of duplicate work). The two blind runs agreed on the shortcut premise.

## DISCLOSED LIMITS / UNVERIFIED

1. **Windows .lnk refresh — UNVERIFIED** (no Windows host): that `CreateShortcut` + `Save()` rewrites the existing
   `Desktop\LODESTAR.lnk` with `IconLocation '<data>\LODESTAR-compass.ico,0'` (read in the code) and that Explorer shows the
   new picture at once. Explorer may need a Desktop refresh (F5). The operator's test settles it.
2. **The icon-cache premise is UNVERIFIED**: a new file path should not hit a cached picture of the star; not measured on a
   Windows icon cache (the README says so).
3. macOS Finder's bundle icon refresh — UNVERIFIED; a macOS bundle keeps a stale `Resources/LODESTAR.icns`.
4. A browser that cached the star's favicon (`/static/lodestar.ico`, `Cache-Control: no-cache`, fixed port) may show it
   until it revalidates — UNVERIFIED in a real browser.
5. At 16 px the E/W ticks merge into the ring and the needle reads as a red-over-pale blob — a compass badge, not a star.
6. No 48-px frame (Windows "medium icons" at 100 %): Windows scales the 64 frame (previewed, reads as the compass).
7. The old star's icon files stay in the per-user data folder.
8. **The operator has not chosen between drawings A and B, nor said whether the in-page star mark stays** (above): the
   shipped picture and words are the stated defaults, which stand by R-202 (d).

## Default words, the operator's to change

The README paragraph "The compass icon (LODESTAR 2.5)"; the in-page "✦ LODESTAR" and "Take a star fix" (left by default).

## POLARIS behaviour changes

None (`desktop_icon.lodestar_*` and `lodestar/shortcut.py` are LODESTAR's; POLARIS's installer icon is untouched).

## Consequences

- `tests/desktop/test_desktop_icon.py` +6 (pixel pin of the committed file; not-star witness x 5 sizes, the 2.4 star frozen
  in the test); `tests/lodestar/test_lodestar_shortcut.py` +3 (the premise per platform) and 4 asserts re-pinned by name
  (LEAD NOTE); `tests/guards/round_site_ledger.tsv` 2 rows re-worded.
- Rebuilt with the freeze: LODESTAR.pyz, the wheel and nine installers (419c1e0: LODESTAR.pyz 2,016,613 B, 60 members).
