# DESIGN-H-v2 — POLARIS hotfix (R-100 / R-104): every printed sheet carries the marking at every dialog margin

Designer, second pass: H-D2 (Opus, A182's session 16), 2026-12-11. Tree `wt/HOT` = origin/main a6e81648, READ-ONLY (no
tracked file edited). Builds nothing. Probes, copies and PDFs: `hot/probes/H-D2/` (my OWN driver `drvB.py`, reader
`rdB.py`, server `srvB.py`, remedy applier `apply.py`; nothing of H-D1's or H-A1's scripts run, except that I READ H-A1's
census PDFs with MY reader, named where used). Notes: `notes/H-D2.md`. Every number below was printed by a command I
ran in this container unless it is marked "(H-D1)" / "(H-A1)" = testimony from DESIGN-H / ATTACK-H.

Ground read whole: _COMMON-S16, R-91's last paragraph, R-100, R-104, DESIGN-P-v2 §1, DESIGN-H, ATTACK-H, notes/H-A1.md,
ADR-0565, ADR-0566 (with R-70 / R-71 / R-72), `base.css` print blocks, `printguard.js`, `chrome._LAYOUT` (script order:
`printguard.js` first; bars at `_LAYOUT` :105 / :146), the guard module's `_STRIP` / `_OUT_AND_BACK` / `_FORCE_UNLAYERED` /
`_force_id_removed`, `.github/workflows/ci.yml` (`browser` job; `check: needs: [test, floor, cui-guard, lodestar-py310]`),
LESSONS 2026-12-09 (two entries). Import proof: `PYTHONPATH=protoV3/src python -c "import schedule_forensics as s;
print(s.__file__)"` -> `.../H-D2/protoV3/src/schedule_forensics/__init__.py`.

## 1. The measurement (three drivers now) and what it means

Driver `drvB.py`: full Chromium 158.0.8127.88 HEADED under `xvfb-run -a -s "-screen 0 1500x1000x24"`, flags `--no-sandbox
--disable-background-networking --disable-component-update --no-first-run`, a fresh HOME per run; the page calls
`window.print()` (or a real Ctrl+P by XTEST with scripting off); paper / layout / margins through the dialog's OWN
`<select>`s; "Background graphics" / "Headers and footers" by a click on the checkbox when shown, else the model's
`setSetting` (the boxes sit under the collapsed "More settings"); the model read back at Save; Save clicked; the GTK
chooser accepted by an XTEST Return. Reader `rdB.py`: `pdftotext -bbox`; a line = words on one baseline (yMax within
1 pt); a marking line ON the sheet only when yMin >= 0 and yMax <= height; TOP = an on-sheet line ending in the top 15 %,
BOTTOM = starting in the bottom 15 %; `under` = any other word whose box meets an on-sheet marking line's box.

| run (main a6e81648, `/help`, Letter) | ticket at Save | printed |
| --- | --- | --- |
| H-D1 (DESIGN-H §2), 48 runs | m0..m3 | None / Minimum / Custom 4: sheets 2..n-1 unmarked on every page x paper; Default all marked |
| H-A1 (ATTACK-H, own driver) | m0..m3 | the same table, sheet for sheet |
| **H-D2 `m-help-L-None`** | `margins 1, NA_LETTER, hf false (available false)` | 23 sheets; sheet 2's only marking line `y -3.2..10.4, on: false`; no bottom line on any sheet; crop LOOKED AT (`crops/s2-main-none_v2-none_v2-minhf.png`, left): "Metric dictionary" at the top edge, the sysmon HUD at the bottom, no marking |
| **H-D2 `m-help-L-Min-hfoff`** | `margins 2, hf false (available TRUE)` | 23 sheets, = None sheet for sheet (`-3.2`, off) |
| **H-D2 `m-help-L-Min-hf`** (hf never touched: Chrome's default) | `margins 2, hf TRUE (available true)` | 24 sheets; bottom margin-box line ON every sheet (`777.5..791.2`); top line glyph box `-1.0..12.7` (1 pt above the edge: off for the strict reader) |

**What it means.** The defect REPRODUCES on main by a third driver. And the "Minimum is route-dependent" puzzle (DESIGN-P-v2:
"Minimum marks through the select"; DESIGN-H / ATTACK-H: "Minimum = None") is **explained: it is the "Headers and
footers" box.** The dialog offers it ONLY at Minimum (H-A1 read `isHeaderFooterAvailable_`: NO_MARGINS false, MINIMUM
true, else margins > 0, and POLARIS's document margins read 0 — confirmed here: `hfAvailable` false at Default / None /
Custom 4, true at Minimum), it is ON by default in a fresh profile (my `v-help-L-Min` never touched it and read `hf
true`), and when on Chrome gives the page area room for a header, so the margin boxes get room too. H-D1 and H-A1 set it
off (both drivers clicked or set `false`), DESIGN-P-v2's select route left the default: its Letter Minimum numbers
(`-1.0 / 777.5`) equal my `m-help-L-Min-hf` exactly (its scripts are gone: this match is the only evidence; NOT RE-RUN as
its route). With hf on, NO Chrome header / footer text prints (no URL, title or date word on any sheet: `pdftotext |
grep -E '127\.0\.0\.1|https?:'` 0): the page's own margin boxes replace it.

So on main, at Chromium 158: None, Custom <= ~9 pt and Minimum-with-hf-off print sheets 2..n-1 unmarked; Minimum with the
default hf-on marks the bottom of every sheet and puts the top line 1 pt over the edge. LAW 1 finding stands.

## 2. Premises (each attacked by an executed probe; printed line)

| # | premise | probe (mine unless named) | printed | verdict |
| --- | --- | --- | --- | --- |
| H1 | a `position:fixed` bar prints on every sheet at every dialog margin | every lifted dialog run on v2/v3/v4 (§4) | 0 unmarked sheets in 20 lifted runs (Default 37, None 26, Minimum hf on 27 / off 26, Custom 4 26, Legal landscape 29, A5 200 % 40, A4 Minimum hf 25, UNC 26, daylight 26) | SURVIVED |
| H2 | `box-decoration-break:clone` keeps content out from under the bars on every sheet | `under` over every run | 0 words under a bar in every run; the no-clone twin NOT re-run by me (H-D1 mF2: 204 glyph runs under) | SURVIVED as to the outcome; the twin is testimony |
| H3 | print `vw` = the page area's width after margins, scale, shrink | the bar's glyph box / 1.706 | Letter None 20.88 -> 12.24 pt = .02 x 612; Legal landscape 34.4 -> 20.16 = .02 x 1008; A5 200 % 14.3 -> 8.4 = .02 x 210 x 2; A4 Minimum hf 20.29 -> 11.9 = .02 x 595 | SURVIVED |
| H4 | the cheap route (headless shell `page.pdf`, margin 0 + injected `@page{margin:0!important}` for the default and both named pages) is a faithful witness of the dialog's None | `witB.py` vs the dialog PDFs | main: 23 = 23 sheets, marking lines equal on every sheet, words equal 23/23; v3: 26 = 26, 26/26; plain `page.pdf`: 21 sheets all marked (NOT faithful) | SURVIVED (+ H-D1's 6/6 pairs) |
| H5 | nothing but the HUD is fixed and printed into the bars' bands | `under`; H-A1's 44-page census PDFs read by MY reader | 0 in my runs; census 44 + mx 17 PDFs: 0 faults, 0 under | SURVIVED |
| H6 | the guard still prints ONE marked sheet (no `userAgentData`; scripting off) | dialog `v3-help-L-None-guard`, `-nojs`; guard module | 1 sheet: bar `57.5`, notice `99.8 / 116.3`, bar `190.2`; nojs the same; module **113 passed** on v4 | SURVIVED (v4: see §4 b4) |
| H7 | the screen does not move | `test_the_screen_is_untouched` (R-56 block toggle) and `test_the_screen_is_unchanged` on v4 | marking module **30 passed**, guard module **113 passed** on `protoV4` | SURVIVED |
| H8 | no existing assert moves | the two print modules on v3, then v4 | v3: **4 failed, 109 passed** (3 x `test_mutation_the_force_without_its_id_goes_red_by_name`: "the id is not where expected" + 1 cascade `test_a_page_print_rule_cannot_show_what_the_guard_hides[/help-type-only-Letter]` goto timeout); **v4: 113 passed, 30 passed** | v3 FELL; v4 SURVIVED for the two modules; the 23 non-browser readers and the other browser modules: H1's gate (UNDECIDED) |
| H9 | `!important` ink / ground beat every theme | dialog console, daylight; jarvis + backgrounds | console / daylight 26 all, under 0; jarvis + bg: my driver failed twice (`no pdf`), NOT RE-RUN — H-D1 F2 (26, HUD only) and the marking module's themes x bg tests (30 passed on v4) | SURVIVED for 2 themes in the dialog; jarvis UNDECIDED in the dialog |
| H10 | #738's deck composes (padding scoped `body:not(.op-paged)`) | #738 head 40419ef2 (`b738B`, base.css byte-equal to main's) vs + v2/v3/v4 | lifted deck: 3 sheets, words AND positions identical b738 vs b738V2 (`True`) | SURVIVED (scoped); unscoped NOT re-run (H-D1 lsF: sheets 2 and 4 unmarked) |
| H11 | a printer's unprintable band <= the 2.6vw inset | — | no printer | UNVERIFIED |
| H12 | Chromium 131..157 paints fixed repeat, block clone, print vw | — | only 158 here | UNVERIFIED |
| H13 | "Headers and footers" unavailable on POLARIS pages | dialog model | available at Minimum, ON by default; with it on the bars mark every sheet (v2 `v-help-L-Min-hf` 27 all, A4 v3 25 all), with it off too (26 all) | **FELL** (H-A1's finding, RE-RUN by me) — R-104's "on or off" is now measurable and MET at Minimum |
| H14 | script cannot see the dialog's margin setting | — | the design uses no script | UNVERIFIED, nothing built on it |
| N1 (new) | DESIGN-H's fixed bars are harmless in the GUARDED print | #738's guarded deck (noUAD) | v2 (bars in flow, no room): top bar glyph box `-1.0` (off the sheet); landscape `-1.8`; #738 today: `1.0` (on) | FELL -> v3 / v4 give the bars a margin in the guarded state: `14.7` / `18.5` (on). DESIGN-H's own form (`b738H1`, bars fixed in the guarded print) ALSO fails: landscape `under 14` — the top bar's ground covers the notice line ("browser cannot mark every printed sheet…"); crop LOOKED AT `crops/guarddeck-L-h1-vs-v4.png` (left H1: the notice clipped under the bar; right v4: bar, notice, bar, clear) |
| N2 (new) | the remedy holds against a page print rule that un-fixes or hides the bars (lifted) | `hostB.py` on v3 (margin 0 simulated) | holds `body>div{position:static!important}` (0,0,2): 26 all; FALLS `body>.cui-banner{position:static!important}` later (1..26), `body .cui-banner.cui{position:absolute!important}` (2..26), `body.X>:not(main){display:none!important}` (1..26), `visibility:hidden` (1..26) | FELL as a CLASS; census of shipped CSS (main and #738): the ONLY rule that touches the bars is #738's `body.op-paged>:not(.op-print-pages){display:none!important}` (the deck, which prints its own marked sheets) -> lead ruling Q7 |

## 3. What fell, and how the design changes (DESIGN-H §9 -> v4)

1. **H13 fell** -> no rule changes; R-104's "headers and footers on or off" becomes a measured line (§5), and the witness
   brackets it with margin 0 and 4 pt (hf on only ADDS room).
2. **N1 fell** (H-A1's new_false #2, measured on the real #738 head): in the guarded print the bars keep ADR-0566's in-flow
   form, with a margin -> ONE new rule in ADR-0566's block (§4, rule G).
3. **v3's rule G carried `:not(#sf-print-guard)`** and broke the guard module's R-72 mutant locator (`_force_id_removed`
   asserts the id appears once after its edit) -> v4 writes rule G WITHOUT the id (0,2,2 beats rule B's 0,1,1 / 0,2,1; a
   page rule can only make the guarded bars fixed again, never hide them: R-70's force still holds display).
4. **N2 fell as a class** (H-A1's new_false #3) -> v4 makes `position:fixed` `!important` (holds every type-only page rule);
   the rest of the class is a ruling (Q7), not built.
5. **Minimum explained** (hf) -> no rule change; the ADR must say so (DESIGN-H §2's "UNVERIFIED cause" is resolved).

## 4. THE REMEDY (v4) — precise enough to build from

ONE product file: `src/schedule_forensics/web/static/base.css`. Byte-exact prototype: `hot/probes/H-D2/protoV4/src/
schedule_forensics/web/static/base.css` (`python apply.py <copy> v4` re-creates it from main; `cmp` checked for v2 / v3).

**In ADR-0565's R-56 `@media print{…}` block**, directly after its rule
`.cui-banner{-webkit-print-color-adjust:exact;print-color-adjust:exact;position:relative;z-index:2}` (kept):

```css
  #sysmonDock{display:none!important}                                         /* rule H */
  body>.cui-banner{position:fixed!important;left:0;right:0;margin:0!important;z-index:2147483000;
    font:700 2vw/1.25 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;letter-spacing:.12em;
    padding:.35vw 1vw;white-space:nowrap;color:#000!important;background:#fff!important;
    border:0!important;box-shadow:none!important}                                  /* rule B */
  body>.cui-banner:not(.bottom){top:2.6vw}                                          /* rule T */
  body>.cui-banner.bottom{bottom:2.6vw}                                             /* rule U */
  body:not(.op-paged){-webkit-box-decoration-break:clone;box-decoration-break:clone;
    padding-top:7vw!important;padding-bottom:7vw!important}                         /* rule R */
```

**In ADR-0566's `@media print{…}` block**, directly before `  @layer sf-print-guard{` (so `_STRIP`'s count of top-level
`sf-print` rules stays 2 and `_FORCE_UNLAYERED` / `_force_id_removed` still find exactly what they expect):

```css
  html:not(.sf-print-marks) body>.cui-banner{position:relative!important;
    top:auto;bottom:auto;margin:2.6vw 0!important}                                 /* rule G */
```

(The builder writes the full why in each comment, as ADR-0565 / 0566 do; the comments must not contain `sf-print` in
ADR-0565's block, or `_STRIP` counts that block.) Nothing else: no markup, no script, no `printguard.js` change, no CSP.

Each piece, and what it is for: B = the bars are boxes Chromium paints on EVERY sheet at every margin (H1), `2vw` = one
line on any paper at 2 % of the page area's width (H3; px fell on narrow pages, H-D1 B), black on white `!important` =
no theme wins (H9), `!important` on `position` = a type-only page rule cannot un-fix them (N2); T / U = 2.6vw inside the
paper's edge (H-D1 D0: inset 0 pokes out); R = the bars' room on every sheet, cloned (H2), scoped off #738's paged deck
(H10); H = the one fixed overlay that would print in the bottom band (H5; ADR-0565 had left it "a separate task": Q2);
G = in the GUARDED print (one sheet) the bars stay in the flow with a margin, as ADR-0566 measured them, whatever the
page's room (N1).

**What prints, case by case** (measured on v2 / v3 / v4, whose LIFTED rules are byte-identical — `diff` shows they differ
only in rule G):

| case | what each sheet shows |
| --- | --- |
| lifted, Default | the 8 pt margin-box line at the paper's top and bottom (as today) AND the bar inside the page area, top and bottom (twice per edge, Q1) |
| lifted, None / Custom <= ~9 pt / Minimum hf off | the two bars (12.24 pt on Letter), plus today's cut margin-box sliver above the paper's top edge (off the sheet) |
| lifted, Minimum hf on (Chrome's default there) | the margin-box line at the bottom and (1 pt over the edge) the top, AND the two bars |
| guarded (no `userAgentData`, or scripting off) | ONE sheet: bar, notice, bar, in the flow |
| #738's deck, lifted | its own page-high marked sheets, unchanged (identical words and positions) |
| #738's deck, guarded | ONE sheet: bar `14.7`, notice, bar `147.5` (v4 dialog, portrait); landscape `18.5` / `140.0`; under 0 |

## 5. R-104's acceptance lines, one by one

1. "EVERY physical sheet of every POLARIS page carries the session's marking at Margins Default, None, Minimum and Custom"
   — **MET** for the pages measured: `/help` (Default 37 / None 26 / Minimum hf on 27, off 26 (v4 too: 26) / Custom 4 26 — all
   sheets top and bottom ON the sheet), `/analysis/TP5` (Minimum hf 12 all), #738's deck (3 all), and H-A1's 44-page
   census at None (every route of the app incl. `/`, `/launch`, `/onepager`, `/compare`, `/groups`, `/settings`, UNC and
   empty sessions) read by MY reader: 0 unmarked. The census ran DESIGN-H's rules, whose lifted form equals v4's but for
   `!important` on `position` (no shipped rule contests it: N2 census). UNVERIFIED: every page at every margin (the census
   is None only).
2. "on every paper and scale measured, portrait and landscape" — **MET**: Letter, A4, A5, Legal (H-A1 mx 17 runs: Legal /
   A4 / A5 / Letter x Default / None / Minimum / Custom, 0 faults by my reader); A5 at 200 % (40 all, mine); Legal
   landscape (29 all, mine); 50-200 % on Letter (H-D1, testimony).
3. "with Background graphics OFF" — **MET** (every run above is bg off; ticket `bg false`). ON (not an acceptance line):
   H-D1's jarvis + bg run (testimony); my two attempts failed in the driver (`no pdf`).
4. "with Headers and footers on or off" — **MET**: it exists only at Minimum; on (the default) 27 / 25 (A4) all marked,
   off 26 all marked; at Default / None / Custom the dialog reports it unavailable (`hfAvailable false`), so off is the
   only state there. With it on no header / footer text prints (0 URL / title / date words).
5. "no content row is covered by a marking" — **MET**: `under` = 0 in every run (word boxes meeting a marking line's
   box) and in the 61 H-A1 PDFs; crop LOOKED AT. Depends on rule H (the HUD, Q2).
6. "ADR-0566's guard still prints ONE marked sheet in a browser that cannot mark every sheet, and with scripting off" —
   **MET**: dialog, guarded `/help` 1 sheet (bar, notice, bar), Ctrl+P with scripting off 1 sheet; guarded #738 deck 1
   sheet with both bars on the sheet (v4: `14.7` / `147.5`; v4 `/help` guarded `57.5` / `190.2`, nojs the same); the guard
   module 113 passed on v4.
7. "POLARIS²'s and the One-Pager deck's own print rules still hold" — **MET** on #738 head 40419ef2: lifted deck
   identical; guarded deck one marked sheet (better than v2, equal in kind to #738 today). LODESTAR does not load
   `base.css` (H-A1: 24 responses sha1-equal; `/static/base.css` 404) — testimony, NOT RE-RUN.
8. "nothing of a schedule is added to any sheet" — **MET**: no new text (the bars' own DOM text); hf on adds no URL;
   rule H removes machine telemetry from the paper.
9. "the CSP stays as it is" — **MET by construction** (only `base.css` changes; H-A1: header byte-equal on DESIGN-H's
   proto, testimony); the builder re-runs `tests/web/test_airgap.py` and `tests/web/test_sec_hardening.py`.
10. "a witness that is RED on main and that CI can run" — **MET, with a ruling**: the cheap route is faithful (H4) and
    runs in CI's `browser` job (headless shell, `page.pdf`, the module's std-lib `_Paper`, no poppler); that job is NOT
    in `check`'s `needs` (Q4). The headed dialog (xvfb + full Chromium + XTEST) runs only here: the verifiers re-run it.
11. MERGE-AHEAD — **MET as measured, the git merge UNVERIFIED**: `base.css` is byte-equal on main and #738's head, so the
    merged file is v4's; I printed #738's deck lifted and guarded under it. The lead's trial `git merge` in scratch, then
    the deck (K = 1, 2, 3) and LODESTAR's deck and studio, is close-out.

## 6. Sub-stages, files owned, oracle, red-first witness, where it runs

- **H1 BUILD** (Opus high). OWNS `src/schedule_forensics/web/static/base.css` (rules H, B, T, U, R, G — §4, verbatim
  from `protoV4`), `tests/web/test_cui_marking_every_sheet_browser.py` (W1-W7, W9), `tests/web/test_print_guard_non_chromium_browser.py`
  (W8 only: new tests, no existing assert touched). ORACLE: the PRINTED PAPER read by the modules' own std-lib `_Paper`
  (independent of the DOM), the dialog's None simulated by the injected `@page{margin:M!important}` (faithful: H4).
  RED FIRST on a `git archive` of main (W1-W8) or on a named mutant copy (twins); each red BY NAME:
  - W1 every sheet: a marking line wholly on the sheet in the top 15 % and the bottom 15 % — `/help` and the no-slide
    One-Pager x Letter / A4 / A5 (dialog sizes 612x792, 594.96x841.92, 420x594.96) x margin 0 / 4 pt. Main: red
    ("sheet 2 of 23: no marking wholly on the sheet at the top"; H-D1 scratch 14 failed, mine: 23 sheets, s2 `-3.2` off).
  - W2 no glyph run under a bar — twin: rule R removed (H-D1 mF2: 204 glyph runs).
  - W3 printed size >= 7.5 pt at scale 0.5 and 2.0 and under `/help`'s shrink — twin: `2vw` -> `11px` (H-D1 mF3: 6.7 pt).
  - W4 the bar is fixed — twin: `position:fixed!important` removed (H-D1 mF1: sheet 2 no marking).
  - W5 inset: the glyph top >= 0 and >= 2 % of the sheet's width from the edge at margin 0 — twin `top:0`, red BY THAT
    NAME (exclude the marking's own runs by its x-extent and a 1 pt baseline tolerance first: H-D1 §7 mF4).
  - W6 the HUD does not print — twin: rule H removed (H-D1: 11 glyph runs under the bottom marking).
  - W7 UNCLASSIFIED (no CUI text), Spanish (bar text standard), four themes x backgrounds off / on — at margin 0.
  - W8 (guard module) the GUARDED print with `body.op-paged` added in the page, margin 0, portrait AND landscape: ONE
    sheet, both bars wholly on the sheet, bar / notice / bar, no notice glyph under a bar — red on v2 (rule G without the
    margin: top `-1.0`, mine `guardsim.py`, = the dialog's `-1.0`), green on v4 (`14.7`, = the dialog); and red with rule G
    removed (DESIGN-H's form: in the real dialog, landscape, 14 notice words under the top bar — the cheap route of that
    twin NOT RUN by me: the builder records the name it goes red by).
  - W9 a type-only page rule `body>div{position:static!important}` (adopted) cannot un-fix the bars — twin: `!important`
    dropped from `position` (NOT RUN by me: the builder sees it red first).
  WHERE: both modules are in CI's computed browser census (`tools/browser_modules.py`), job `browser`. THE GATE: statics,
  the two modules, the 23 non-browser `base.css` readers (DESIGN-H §11 list), the other browser modules that load
  `base.css` (`test_boot_screen_chromium.py`, `test_r10_*`, `test_r11_*`, `test_r12_*`, `lodestar/test_lodestar_frame_browser.py`).
- **H1 VERIFY**: a Fable first verifier and a Fable second verifier (LAW 1), each re-creating a dialog driver from §1 and
  re-running: the red on main; v4 at Default / None / Minimum hf on and off / Custom; guarded `/help` and nojs; #738's deck
  lifted and guarded (a `git archive` of #738's head + the built `base.css`); and the twins. One fix / re-verify loop.
- **H2 DOCS** (Sonnet, anti-weakening): NEW `docs/adr/0568-…md`; dated amendments to ADR-0565 (its "None is UNVERIFIED"
  line REFUTED; the HUD now hidden; Minimum = hf) and ADR-0566 (rule G); LESSONS (a 2026-12-11 entry: "measured through
  page.pdf" is a claim about page.pdf — the dialog's margin type and its hidden hf default are different inputs);
  optionally `docs/DESIGN-SYSTEM.md` §6 (the print form of the bars) — the lead's call.
- **CLOSE-OUT** (the lead): `pyproject.toml` 1.0.318 -> 1.0.319, the wheel and the nine installers
  (`installer/install-tier{1,2,3}.{sh,ps1,command}`), `docs/STATE/HANDOFF.md`, `SESSION-LOG.md`; then MERGE-AHEAD.
  Enforced by: `tests/test_state_docs.py::test_handoff_top_section_pins_the_current_pyproject_version`,
  `::test_adr_numbers_are_unique`, `::test_handoff_references_latest_adr`, `::test_session_log_references_latest_adr`,
  `::test_handoff_stays_one_pass_readable`; `tests/installer/test_installers.py::test_embedded_wheel_is_in_lockstep_with_the_source_tree`,
  `::test_embedded_wheel_decodes_byte_exact_with_static_assets`, `::test_all_families_embed_the_same_wheel`,
  `::test_rendered_banner_carries_the_embedded_wheels_version`; `tests/web/test_version_chip.py`. LODESTAR: `base.css`
  is not a member -> no rebuild.

## 7. Pins that move, BY NAME

**None measured** in the two print modules on v4 (`113 passed in 153.64s`, `30 passed in 107.43s`). Named so it is not
re-introduced: rule G WITH the id `:not(#sf-print-guard)` (v3) moves
`tests/web/test_print_guard_non_chromium_browser.py::test_mutation_the_force_without_its_id_goes_red_by_name[*]` (its
helper `_force_id_removed` asserts one id) and cascades into the next test; a rule in ADR-0565's block naming
`sf-print-…` would move `_STRIP`'s `(rules, notes) == (2, 1)` in `test_chromium_prints_every_sheet_as_before` and the
screen check's `rules == 2`. The non-browser and other browser readers: the builder's gate.

## 8. Still UNVERIFIED

A physical printer (its Minimum = its hardware margins; whether 2.6vw clears its unprintable band); Firefox, Safari, Edge,
Chrome stable, Windows; any Chromium but 158 (the guard lifts from 131); a profile whose sticky settings hold hf off at
Minimum other than the fresh one (covered: v4 marks both); the twins W8 (rule G removed) and W9 (not run by me); H2's
twin (testimony); the unscoped-padding merge break (testimony); the real `git merge` with #738 and LODESTAR's pages under
it; A6 / B5 (Save as PDF lists none); every page at every margin (the census is at None).

## 9. Rulings the lead must make (yes / no; my default)

- Q1 Keep ADR-0565's margin boxes beside the bars (marking twice per edge at Default / Minimum-hf / Custom >= ~9 pt)? [YES]
- Q2 Hide the sysmon HUD (`#sysmonDock`) in print — beyond the defect; ADR-0565 had left it to a separate task (its
  ruling 4)? [YES: it prints machine telemetry under the bottom bar on every sheet]
- Q3 Scope the bars' room `body:not(.op-paged)` on MAIN (a class only #738 brings)? [YES: measured composes; unscoped
  breaks the deck at the merge (H-D1)]
- Q4 Put CI's `browser` job (or a job running the two print modules) into `check`'s `needs`, so the LAW 1 witness blocks
  a merge? [YES for a job running ONLY the two print modules; the whole `browser` job stays out for its render flakes]
- Q5 Accept `2vw` / inset `2.6vw` / room `7vw` as designed? [YES]
- Q6 Accept the split: CI runs the faithful simulation; the headed dialog battery runs only on this machine, re-run by
  each verifier? [YES, written in ADR-0568]
- Q7 Leave the lifted-state class "a page print rule hides or un-fixes the bars" (N2) as a DISCLOSED limit, held only by
  `position:fixed!important` against type-only rules — no shipped rule other than #738's own deck touches the bars —
  rather than an R-70-style force (which would have to exempt `.op-paged` and would move ADR-0566's `_STRIP` pins)? [YES,
  disclosed in ADR-0568; a full force is its own item]
- Q8 Rule G (the guarded bars in the flow with a 2.6vw margin) lives in ADR-0566's block and amends ADR-0566? [YES]

## 10. For the operator (plain words)

- Until the fix ships: print POLARIS pages with Margins at "Default". (At "Minimum" the marking prints only because
  Chrome's "Headers and footers" box is ticked by default; unticked, "Minimum" is as bad as "None".)
- After the fix, at "Default" every printed sheet shows the marking twice at the top and twice at the bottom (a small line
  at the paper's edge and a larger bar inside). Is that acceptable? (yes / no)
- The small CPU / RAM / GPU / DISK panel at the bottom right of the screen will no longer print. Is that acceptable?
  (yes / no)
- Do you print POLARIS pages on a physical printer at Margins "None" or "Minimum"? (yes / no — we could not test a
  printer here.)
