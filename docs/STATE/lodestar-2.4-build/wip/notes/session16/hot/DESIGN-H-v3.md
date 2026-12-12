# DESIGN-H-v3 — POLARIS hotfix (R-100 / R-104): every printed sheet carries the marking at every dialog margin

Designer, third pass: H-D3 (Opus, A182's session 16), 2026-12-11 04:58Z-05:15Z. Builds nothing. Tree `wt/HOT` = origin/main
a6e81648, READ-ONLY (`git -C wt/HOT status --porcelain | wc -l` -> `0`, at the start and at 05:14Z). Probes, copies, PDFs,
logs: `hot/probes/H-D3/` (`main/`, `v4/`, `v5/` = `git archive HEAD` + `applyv4.py` / my `applyv5.py`; `m738v5/` = H-A2's
merged #738 tree with v5's `base.css`; `mt5/` = a scratch repo, objects by alternates, for the real merge-tree). I REUSED
H-A2's driver `drvC.py`, witness `wtC.py`, reader `rdC.py` and servers `srvC.py` / `srvP7C.py` (H-A2 ran them against v4,
the design DESIGN-H-v2 states; I ran them against v4 AND my v5). Import proof: `cd v5 && PYTHONPATH=v5/src:v5/tests python
-c "import schedule_forensics as s; print(s.__file__)"` -> `.../H-D3/v5/src/schedule_forensics/__init__.py`.
Read whole: _COMMON-S16, R-104, R-112, DESIGN-H, ATTACK-H, DESIGN-H-v2, ATTACK-H2. Every number below is a line printed in
THIS pass unless marked "(H-A2)" / "(H-D2)" / "(H-D1)" = testimony.

## 1. What fell in the second attack, and how the design changes

| ATTACK-H2 verdict | re-run by me (command -> printed line) | design change |
| --- | --- | --- |
| **N3 FELL / H6 FELL = FINDING Z** (PRODUCT, LAW 1): the UI "Size" menu (`theme.js` sets `document.documentElement.style.zoom` from `localStorage sf-scale`; `chrome.py` `#uiScale` offers 0.9 .. 1.75) multiplies v4's `2vw` + `.12em` + `nowrap` bar to 102 % of the page width at 175 %: the end ("CUI") leaves the sheet, lifted AND in ADR-0566's one guarded sheet (a REGRESSION: main's guarded bar wraps and is whole) | cheap route on v4 (`wtC.py v4 … cases-v4zoom.json`, `wit-v4z.log`): `zoom175-L-0 n 43 nt 1..43 nb 1..43 hgt []`, `zoom175-A5-0 n 82 nt 1..82`, `zoom175-tp5-L-0 n 23 nt 1..23`, `zoom175-guard-L-0 n 1 nt 1 nb 1`, guarded lines `CONTROLLED UNCLASSIFIED INFORMATION • C` (twice). REAL dialog (`drvC.py runs-D3.json`, ticket `m 1 Letter sc 100 hf False bg False`): `v4-z175-help-L-None n 43 nt 1..43 nb 1..43`; `v4-g-z175-help-L-None n 1`, lines `… INFORMATION • C`. **FELL CONFIRMED** | **ADD rule Z** `html{zoom:1!important}` in ADR-0565's R-56 block: the print ignores the screen's Size (Q9). |
| N2 FELL (as a class): a page print rule can still un-mark the lifted bars (layered type-only `position`, type-only `display` / `visibility` / `opacity` / `transform` / `clip-path` / `filter` / `contain` / `will-change` / `font-size` / `zoom`, later same-specificity `!important`) | NOT re-run as a class (H-A2's `host-v4.log`, 23 shapes); re-run the two that bear on v5: `hostile-type-L-0` (`body>div{position:static!important}`) on v5 `n 26 nt - nb -` (holds), and NEW `hostile-zoom-html-L-0` (`@media print{html{zoom:1.75}}`, a page rule) on v5 `n 26 nt - nb - hgt [20.88]` (rule Z holds it) | none beyond Z; Q7's DISCLOSED-limit wording corrected (DESIGN-H-v2's "holds every type-only page rule" is FALSE: it holds ONE unlayered type-only `position` rule). No shipped rule is in the class (H-A2 `cssscan.py`: only #738's deck rule touches the bars) except the root zoom, which Z now holds. |
| H13 FELL as worded (hf is offered at Minimum, on by default) | v5 dialog `v5-z175-help-L-Min-hf` ticket `m 2 hf True True` -> `n 27 nt - nb -` | none (the R-104 line it carried is MET) |
| H-A1's `wit.py` / `hostile.py` never ran (route-handler bug, H-A2) | — | none: ATTACK-H's H2 / H4 / hostile items are void; ATTACK-H2 re-did them |
| four v4 mutants red only by ONE specific check (H-A2: mInk by ink, mPx by size, mImp by the hostile type rule, mG by the LANDSCAPE paged guard); now a fifth: **mZ** (rule Z removed = v4) is red ONLY at Size 175 % | v4 = mZ: 30 / 113 passed in the two print modules (H-D2, H-A2): no existing test sees Z | the builder's witness list (§4) carries each of the five by name |

**Alternatives to Z, measured and refuted** (cheap route on v4 + an injected rule, `wit-v4z.log`): `white-space:normal` ("WRAP")
— `zoom175-L-0-WRAP n 43 nt 1..43`, `zoom175-guard-L-0-WRAP n 1 nt 1`, `zoom175-A5-land-0-WRAP n 110 nt 1..110`: the bar wraps
to `CONTROLLED UNCLASSIFIED INFORMATION •` / `CUI` on two lines (no line carries the marking whole) -> FELL. A smaller `vw`
(<= 1.7vw to fit 175 %): NOT MEASURED; by arithmetic from the measured `zoom0.9-A5` glyph 12.9 at 2vw (H-A2, = 7.56 pt, at
the 7.5 pt floor) it would print ~6.4 pt at Size 90 % on A5 — rejected on arithmetic, not measurement.

**What Z costs and buys (measured).** At Size 100 % (`sf-scale` unset or "1": the default) Z is identity: my v5 witness on
H-A2's 17 Size-100 % cases equals H-A2's v4 witness on every field (sheets, no_top, no_bot, under, band, glyph height, ink,
sheet-2 lines): `zoom-1 cases identical v4 vs v5: 17 differ: 0`; dialog `v5-help-L-None n 26` and `v5-help-L-Custom4 n 26`
(= v4's 26 / 26, H-A2 B3); guarded nojs `57.5 / 190.2` (= v4). At Size != 100 % the PRINT is the 100 % print:
- `/help` (cheap route, plain `page.pdf`, words = every printed word but the marking, HUD and bare numbers): main 100 % 5912
  words; **main 175 % 4067 (`lost 2037`, cut at the right edge: `count(inco`, `count(dist`, `((EarlySta`)**; v5 175 % 5912
  (`lost 0 gained 0` vs main 100 %). So main's own print at Size 175 % already drops content; Z ends that.
- `/analysis/TP5`: main 100 % 3212, main 175 % 3168, v5 175 % 3188 (vs main 100 %: `lost 26` = `Jun` 8, `Jul` 8, `June` 2,
  `July` 2, `Qtr` 2 and a `complet`+`e` split — the timeline header's tick labels, drawn by script at the zoomed SCREEN
  width before printing; v5 100 % = main 100 %: `lost 0 gained 0`). Named, not chased (the screen drawing is not this fix).
- Sheets at 175 %: dialog Default main 62 (`m0-z175-help-L-Default`), v5 37 (= v5 at 100 %).
- **#738's deck at Size 175 % TODAY** (b738, dialog None): `n 6`, sheets 2 / 4 / 6 carry no text and no ink (`non-white 0`):
  blank, unmarked sheets — every 100vh slide pushed over by the zoom. Under the v5 merge (m738v5): `n 3`, every sheet marked
  `(1.0, 15.0) / (481.7, 495.8)`, words 1808 = 1808. Z repairs #738 at the merge (a NOTE for #738's owners).

## 2. THE REMEDY (v5 = DESIGN-H-v2's v4 + rule Z) — precise enough to build from

ONE product file: `src/schedule_forensics/web/static/base.css`. The patch: **`hot/H-v3.patch`**
(`git -C wt/HOT apply --check -v hot/H-v3.patch` -> `Checking patch src/schedule_forensics/web/static/base.css...`, exit 0;
tree untouched). Byte-exact prototype: `hot/probes/H-D3/v5/src/schedule_forensics/web/static/base.css` (`python applyv5.py
<copy> v5` re-creates it from main). `diff` of v4 and v5 with comments stripped: ONE line, `html{zoom:1!important}`.

**A. In ADR-0565's R-56 `@media print{…}` block**, directly after its kept rule
`.cui-banner{-webkit-print-color-adjust:exact;print-color-adjust:exact;position:relative;z-index:2}`:

| name | rule | for |
| --- | --- | --- |
| H | `#sysmonDock{display:none!important}` | the one fixed overlay in the bottom band (machine telemetry off the paper; Q2) |
| **Z (new)** | `html{zoom:1!important}` | the screen's Size (`theme.js` root zoom, inline, not important) never reaches the paper (Q9) |
| B | `body>.cui-banner{position:fixed!important;left:0;right:0;margin:0!important;z-index:2147483000; font:700 2vw/1.25 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;letter-spacing:.12em; padding:.35vw 1vw;white-space:nowrap;color:#000!important;background:#fff!important; border:0!important;box-shadow:none!important}` | painted on EVERY sheet at every margin; 2 % of the page area's width; black on white in every theme |
| T | `body>.cui-banner:not(.bottom){top:2.6vw}` | off the paper's edge |
| U | `body>.cui-banner.bottom{bottom:2.6vw}` | the same, bottom |
| R | `body:not(.op-paged){-webkit-box-decoration-break:clone;box-decoration-break:clone; padding-top:7vw!important;padding-bottom:7vw!important}` | the bars' room on every sheet; #738's paged deck left alone (Q3) |

**B. In ADR-0566's `@media print{…}` block**, directly before `  @layer sf-print-guard{` (so `_STRIP` still counts 2
top-level `sf-print` rules and `_FORCE_UNLAYERED` / `_force_id_removed` find what they expect):

| G | `html:not(.sf-print-marks) body>.cui-banner{position:relative!important; top:auto;bottom:auto;margin:2.6vw 0!important}` | guarded: the bars stay in the flow, the notice uncovered (Q8) |
| --- | --- | --- |

Constraints the builder keeps: no `sf-print` string in any comment in the R-56 block; no id in rule G (v3's `:not(#sf-print-guard)`
moved `test_mutation_the_force_without_its_id_goes_red_by_name[*]`, H-D2); no markup, script, `printguard.js`, `theme.js` or
CSP change. Every added line sits inside `@media print` (my enclosing-at-rule walk over v5: `added lines 17 outside @media
print: []`).

## 3. R-104's acceptance lines on v5, one by one

Transfer rule (measured, §1): at Size 100 % v5 prints exactly what v4 prints, so H-A2's v4 dialog batteries (B1 census 44 routes
at None, B2 44 at Default, B3 61-run matrix, B5 merge-ahead) stand for v5 at Size 100 %; Size != 100 % is my runs.
1. **Every physical sheet of every POLARIS page at Default / None / Minimum / Custom — MET** (pages measured). Size 100 %:
   (H-A2) census 44/44 None and 44/44 Default all `no_top[] no_bot[]`; `/help` x Letter/A4/A5/Legal x Default/None/Minimum hf
   on+off/Custom 4 all marked. Mine, v5 dialog: `v5-help-L-None n 26 nt - nb -`, `v5-help-L-Custom4 n 26 nt - nb -`; Size
   175 %: `v5-z175-help-L-None n 26`, `v5-z175-help-L-Default n 37`, `v5-z175-help-L-Min-hf n 27`, `v5-z175-tp5-L-None n 12`,
   `v5-z175-help-A5-None n 45`, Size 90 %: `v5-z09-help-A5-None n 45` — every one `nt - nb - u 0 band 0 0`. UNVERIFIED: every
   page at every margin at every Size (census is None and Default at 100 %).
2. **Every paper and scale measured, portrait and landscape — MET**: (H-A2) Letter/A4/A5/Legal, 50/150/200 %, 4 landscape;
   mine (cheap route v5, faithful H4): Letter/A4/A5 4pt/Legal, s50 `n 9`, s200 `n 69`, land `n 45`, Size 1.1/1.25/1.5/1.75
   `n 26` each `hgt [20.88]`, A5 landscape at 175 % `n 55 hgt [20.29]`, all `nt - nb -`.
3. **Background graphics OFF — MET** (every run above `bg False`; H-A2: bg ON also marked).
4. **Headers and footers on or off — MET**: on only at Minimum: `v5-z175-help-L-Min-hf` (`hf True`, available `True`) `n 27`
   all; (H-A2) hf on and off x 4 papers + landscape at 100 %; unavailable (`hfAvail False`) at Default / None / Custom.
5. **No content row covered by a marking — MET**: `under 0` and `band 0 0` in every v5 run (36 cheap-route cases, 11 v5 dialog
   runs, 5 merged-tree dialog runs); twins mR / mClone `under 330 / 329` (H-A2). Rests on rule H (Q2).
6. **ADR-0566's guard prints ONE marked sheet (browser not shown Chromium 131+; scripting off) — MET, regression closed**:
   dialog `v5-g-z175-help-L-None n 1` bars `(57.5, 78.4) / (190.2, 211.1)` whole (`… INFORMATION • CUI`), landscape
   `(74.0, 101.0) / (195.5, 222.5)`, nojs `(57.5) / (190.2)`; the guard module `113 passed in 122.29s` on v5; (H-A2) 10
   guarded dialog runs at 100 %. v4 at Size 175 %: `… • C` (FELL, above).
7. **POLARIS²'s and the One-Pager deck's own print rules hold — MET**: merge-ahead below (deck lifted identical; guarded deck
   bars `(14.7, 35.6) / (147.5, 168.4)`, landscape `(18.5, 45.5) / (140.0, 167.0)`, `under 0`). LODESTAR does not load
   `base.css` (H-A2: 13 of 13 responses sha1-equal b738 vs merged; `/static/base.css` 404).
8. **Nothing of a schedule is added to any sheet — MET**: no new text (the bars' own DOM text); guarded sheets carry only the
   bars and the notice (lines above); rule H takes machine telemetry off; Z adds nothing (it restores the 100 % layout).
9. **The CSP stays as it is — MET by construction** (only `base.css` changes); `test_airgap.py 5 passed`,
   `test_sec_hardening.py 9 passed` on v5; (H-A2) CSP header sha1-equal main vs v4.
10. **A witness RED on main that CI can run — MET as a design, the CI gate a RULING (Q4)**: the injected-margin `page.pdf`
    route is faithful to the dialog sheet for sheet (H-A2: main 9 of 9 `differ 0`, v4 3 + 6 `differ 0`; H-D1 6/6 pairs) and is
    red on main (mine: `main-zoom175-L-0 n 35 nt 2..34 nb 1..35`; H-A2 `wit-main.log` every case), green on v5 (36 of 36: `wit-v5.log` + `wit-v5b.log`).
    CI's `browser` job is NOT in `check`'s `needs` (`ci.yml` :446 `needs: [test, floor, cui-guard, lodestar-py310]`).
11. **MERGE-AHEAD — MET**: #738's head is now `2abbacab` (branch `claude/nice-fermi-vwsjau`; 40419ef2 is its ancestor;
    `git diff --stat 40419ef2 2abbacab` over `src/**/*.css`, `chrome.py`, `printguard.js`, `theme.js`: empty). Real
    `git merge-tree --write-tree <v5 on a6e81648> 2abbacab` -> exit 0, `merged(2abbacab) base.css == v5`, `1 file changed,
    17 insertions(+)`. Printed (dialog, `out-dlg-ma/`): deck None b738 `n 3` = m738v5 `n 3`, lines equal, `1808 vs 1808 lost
    0`; deck at Size 175 % b738 `n 6` (2/4/6 blank) vs m738v5 `n 3` all marked, `1808 vs 1808 lost 0`; guarded deck 175 %
    portrait/landscape above; m738v5 `/help` 175 % None `n 26` all marked. The lead's own trial merge in scratch + LODESTAR's
    deck and studio printed under it remain close-out (R-104).

## 4. The builder's sub-stage, files owned, red-first witnesses, where they run

- **H1 BUILD** (Opus high). OWNS `src/schedule_forensics/web/static/base.css` (rules H, Z, B, T, U, R, G — verbatim from
  `H-v3.patch`, the builder writes each comment's full why), `tests/web/test_cui_marking_every_sheet_browser.py` (W1-W7, W9,
  W10), `tests/web/test_print_guard_non_chromium_browser.py` (W8, W11: new tests only). `.github/workflows/ci.yml` ONLY if Q4 is
  YES. ORACLE: the printed paper read by the modules' std-lib `_Paper` (independent of the DOM); the dialog's None simulated
  by the injected `@page{margin:M!important}` for the default page and both named pages, the dialog's paper sizes
  (612x792, 594.96x841.92, 420x594.96, 612x1008 pt), Size by `localStorage sf-scale` set before load.
  RED FIRST on a `git archive` of main (W1-W7, W10) and on named mutant COPIES (each red BY NAME):
  - W1 every sheet: a marking line wholly on the sheet in the top 15 % and bottom 15 % — `/help`, no-slide One-Pager x
    Letter / A4 / A5 / Legal x margin 0 / 4pt. Main red (`sheet 2 of 23: no marking wholly on the sheet at the top`).
  - W2 no glyph run under a bar — twins mR (rule R dropped) AND mClone (clone dropped, padding kept): (H-A2) `under 330 / 329`.
  - W3 printed size >= 7.5 pt at scale 0.5 and 2.0 and under `/help`'s shrink — twin mPx (`11px`): (H-A2) `hgt 11.39` (6.7 pt).
  - W4 the bars are fixed — twin mFix: (H-A2) `no_top[2..26]`.
  - W5 inset: glyph top >= 0 and >= 2 % of the sheet's width at margin 0 — twin mInset (`top:0` / `bottom:0`), red BY THAT
    NAME (exclude the marking's own runs by x-extent + 1 pt baseline first: H-D1 mF4).
  - W6 the HUD does not print — twin mH: (H-A2) HUD glyphs `8.2%`, `DISK` in the band.
  - W7 UNCLASSIFIED (no CUI text), Spanish, four themes x backgrounds off/on, legible ink (the module's contrast check) —
    twin mInk (bar ink `#fff`): red ONLY by ink (H-A2: pdftotext alone passes it).
  - W8 (guard module) guarded print with `body.op-paged`, margin 0, portrait AND LANDSCAPE: one sheet, both bars whole on
    it, no notice glyph under a bar — twin mG (rule G dropped): red ONLY landscape (H-A2 `guard-paged-L-0-land under 14`).
  - W9 `body>div{position:static!important}` (type-only page rule) cannot un-fix the bars — twin mImp: red only here (H-A2).
  - **W10 (new) Size: `sf-scale` 1.75 and 0.9, `/help` Letter and A5, margin 0, lifted: every sheet's marking whole and >= 7.5
    pt** — red on main (`main-zoom175-L-0 n 35 nt 2..34`) and on twin **mZ** (rule Z dropped = v4: `zoom175-L-0 n 43 nt 1..43`).
  - **W11 (new, guard module) Size 1.75 guarded: one sheet, both bars carry the marking word for word** — GREEN on main
    (main's bar wraps: H-A2 B6 `1.5..26.1 / 229.5..254.1`); red on twin mZ (`zoom175-guard-L-0 n 1 nt 1`, `… • C`). A twin
    witness, not a main-red one: named so.
  WHERE: both modules are in CI's computed browser census (`tools/browser_modules.py`), job `browser` (Q4). The headed-dialog
  battery (xvfb + full Chromium 158 + XTEST) runs ONLY on this machine: each verifier re-runs `drvC.py` / `rdC.py` (or its own
  driver) on the built tree: red on main; v5 at Default / None / Minimum hf on and off / Custom 4; Size 175 % and 90 %;
  guarded `/help` lifted-off and nojs; #738's deck (merged tree) lifted, guarded and at Size 175 %.
- **THE GATE** (statics + one file per run): the two print modules; `test_ui_scale.py`, `test_ui_chrome_controls_browser.py`
  (Size on screen), the 23 non-browser `base.css` readers and the 12 browser files H-A2 ran on v4 (ATTACK-H2 §e, §g); the
  ENVIRONMENT-ONLY reds of _COMMON-S16 (`test_r10_performance_contract …[jarvis]`) named, not chased.
- **H1 VERIFY**: a Fable first verifier, a Fable second verifier (LAW 1); one fix / re-verify loop each (ADR-0564).
- **H2 DOCS** (Sonnet, anti-weakening): ADR-0568 + the amendments (§6).

## 5. Pins that move, BY NAME

**None measured on v5**: `test_cui_marking_every_sheet_browser.py` `30 passed in 86.03s`; `test_print_guard_non_chromium_browser.py`
`113 passed in 122.29s`; `test_ui_scale.py 2 passed`; `test_airgap.py 5 passed`; `test_sec_hardening.py 9 passed`;
`test_print_noprint.py 1 passed` (`pin-v5-*.log`). The other 33 files: (H-A2) all pass on v4; v5 = v4 + Z, identity at
Size 100 % — NOT re-run on v5 (builder's gate). Named so they are not re-introduced: an id in rule G moves
`test_print_guard_non_chromium_browser.py::test_mutation_the_force_without_its_id_goes_red_by_name[*]` (H-D2); `sf-print` in a
comment of the R-56 block moves `_STRIP`'s `(2, 1)` in `test_chromium_prints_every_sheet_as_before` and the screen check.

## 6. Close-out obligations (the lead) and the tests that enforce them

- Version `pyproject.toml` 1.0.318 -> 1.0.319: `tests/test_state_docs.py::test_handoff_top_section_pins_the_current_pyproject_version`,
  `tests/web/test_version_chip.py`.
- Wheel + the nine installers (`installer/install-tier{1,2,3}.{sh,ps1,command}`; `base.css` is a static asset in the wheel):
  `tests/installer/test_installers.py::test_embedded_wheel_is_in_lockstep_with_the_source_tree`,
  `::test_embedded_wheel_decodes_byte_exact_with_static_assets`, `::test_all_families_embed_the_same_wheel`,
  `::test_rendered_banner_carries_the_embedded_wheels_version`.
- NEW `docs/adr/0568-…md` (the remedy, rules H/Z/B/T/U/R/G, the split CI-simulation / headed dialog, the disclosed N2 class
  as worded in Q7, Minimum = the hidden "Headers and footers" default, Size ignored in print, Chromium 158 only); dated
  amendment to ADR-0565 (its "None is UNVERIFIED" line REFUTED; the HUD hidden; Z) and to ADR-0566 (rule G);
  `docs/STATE/HANDOFF.md` + `SESSION-LOG.md` name ADR-0568: `tests/test_state_docs.py::test_adr_numbers_are_unique`,
  `::test_handoff_references_latest_adr`, `::test_session_log_references_latest_adr`, `::test_handoff_stays_one_pass_readable`.
- `docs/STATE/LESSONS-LEARNED.md` Part VIII, a 2026-12-11 entry (CLAUDE.md standing rule; no test): "measured through
  page.pdf" is a claim about page.pdf; the dialog's margin type, its hidden hf default and the screen's Size are three more
  inputs; a one-line nowrap marking must be measured at the largest zoom the product offers.
- LODESTAR: `base.css` is not an archive member -> no rebuild (`tools/lodestar/build_lodestar.py` MODULES: no match, H-D1).
- MERGE-AHEAD (R-104): the lead's trial merge into #738's head in scratch; print the deck (K = 1, 2, 3; None, Default, A5;
  Size 100 % and 175 %; guarded portrait AND landscape) and LODESTAR's deck and studio.

## 7. Rulings the lead must make (yes / no; my default) — DESIGN-H-v2's Q1-Q8, amended, and Q9

- Q1 Keep ADR-0565's margin boxes beside the bars (marking twice per edge at Default / Minimum-hf / Custom >= ~9 pt)? [YES]
- Q2 Hide the sysmon HUD in print (beyond the defect)? [YES]
- Q3 Scope the bars' room `body:not(.op-paged)` on MAIN (a class only #738 brings)? [YES — merge-ahead measured on 2abbacab]
- Q4 Put a job running ONLY the two print modules into `check`'s `needs` (the builder then owns `ci.yml`), so the LAW 1 witness
  blocks a merge? [YES; the whole `browser` job stays out for its render flakes. Note ADR-0564 puts process changes in their
  own PR: the lead may split it.]
- Q5 Accept `2vw` / inset `2.6vw` / room `7vw`? [YES — now measured at Size 90-175 % too, with Z]
- Q6 Accept the split: CI runs the faithful simulation (Chromium 158 only); the headed dialog runs here, re-run by each
  verifier? [YES, written in ADR-0568]
- Q7 Leave the lifted-state class "a page print rule hides, un-fixes, shrinks or clips the bars" as a DISCLOSED limit —
  CORRECTED wording: `position:fixed!important` holds an UNLAYERED type-only `position` rule only; a layered one, type-only
  `display` / `visibility` / `opacity` / `transform` / `clip-path` / `filter` / `contain` / `will-change` / `font-size` / a
  body `zoom`, or a later same-specificity `!important` rule un-marks (H-A2 `host-v4.log`); none is shipped; the shipped root
  zoom is held by Z — rather than an R-70-style force? [YES, disclosed in ADR-0568; a full force is its own item]
- Q8 Rule G lives in ADR-0566's block and amends ADR-0566? [YES]
- **Q9 (new) Rule Z: print ignores the screen's Size menu — a behaviour change beyond the defect (at Size != 100 % the paper
  is the 100 % print)? [YES: without it the bars lose "CUI" at 175 %, lifted and guarded (a regression vs main); main's own
  175 % print already cuts 2037 of /help's 5912 words at the right edge and #738's deck prints blank unmarked sheets;
  the dialog's own Scale still works (H3). The alternatives measured (wrap) or computed (smaller vw) fail.]**

## 8. Still UNVERIFIED

A physical printer (its Minimum; whether 2.6vw clears its unprintable band); Firefox / Safari / Edge / Windows fonts (the
nowrap line is 58.5 % of the width in Chromium's system-ui here, H-A2: a much wider font is unmeasured); any Chromium but 158 (the
guard lifts from 131; `zoom` standardisation, block clone, print `vw` below 158 are unmeasured); every page at every margin at
every Size; the TP5 timeline-header tick labels at Size != 100 % (screen-drawn, named in §1); the class of Q7 beyond the
shapes H-A2 ran; v5 on the 33 other gate files (v4 passed them); the lead's own merge + LODESTAR's pages printed under v5
(LODESTAR bytes equal: testimony H-A2).

## 9. For the operator (plain words)

- Until the fix ships: print POLARIS pages with Margins "Default" AND the page Size at 100 %.
- After the fix: every sheet shows the marking bar at the top and the bottom at any margin; at "Default" also the small edge
  line (twice per edge) — acceptable? (yes / no)
- The CPU / RAM / GPU / DISK panel will no longer print — acceptable? (yes / no)
- The page "Size" menu will no longer change the printout (print uses 100 %; the print dialog's own Scale still works) —
  acceptable? (yes / no)
- Do you print POLARIS pages on a physical printer at Margins "None" or "Minimum"? (yes / no)
