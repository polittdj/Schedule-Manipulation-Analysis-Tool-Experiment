# ATK-Pj RETURN — `planR/briefs/G5/Pj.md` attacked on a copy of the G4 head (`scratch/ATK-Pj/t`, import printed under it)
**Verdict: SOME-REFUTED — nothing blocking.** Probes `scratch/ATK-Pj/probes/`, printed lines `scratch/ATK-Pj/out/*.out`, notes `notes/ATK-Pj.md`.

SURVIVED (my own code): every anchor (axis call L162 / L220); P1 (t005 `[58, 52]`, t017 links `[1, 0]`, t014 `[0, 1]`, c068 `[35, 30, 32]`); `#opPages` = `continued, more, pages, size`, page 1 == `#opData`, From options == every deck key; one `.cf-bar`, zoom holds; one `wire` links across slides, a second toggles the pick off; P8, P9, P10; print prototype: sheets Letter / A4 `2, 3, 1, 1`, marking 2 and source 1 per sheet, twin `1 / 2`.

| id | kind | brief's claim | PRINTED evidence | amendment |
|---|---|---|---|---|
| 01 | REFUTED | Q-Pj3: storage holds `at`, K, title; restored when K and title match; "an integer only" | `after Clear: id=opHost False`; `Clear + upload of the SAME list: title equal True, K 2` (restores slide 2; T7 wants 1); `NEW title … == the old one: False` (drops to 1) | ONE-SHOT: on `submit` of the page's `/title`, `/window`, `/today`, `/links` forms store the integer `at` only; boot reads, REMOVES, clamps; any other arrival = slide 1 |
| 02 | GAP | T6 by `pdfinfo` / `pdftotext` | `grep -c poppler ci.yml` → `0`; `browser modules: 73`, none uses poppler; that job fails on any skip; banner prints uppercase, letter-spaced (literal match `[0, 0, 0]`, folded `1 0 1`) | Pb's pattern: dispatch `beforeprint` twice, `emulate_media("print")`, DOM facts per `.op-print-page`, sheets by the `/Type /Page` regex. Pe too |
| 03 | GAP | strips reuse `.cui-banner` classes | `STRIP INK … ink (171,171,171) contrast 2.30:1`; with `print-color-adjust:exact` `10.37:1` | add the rule (the studio's); T6 asserts it |
| 04 | REFUTED | `[daylight-dense-var(--panel)-5]`; "ONLY R-34's three" | G4 :807 `("daylight", "dense", "var(--ink)", 4)`; page 2 `MUTANT var(--panel): --lane-5: 6`, page 1 `0`; inside texts lanes `[3, 4]` / `[4, 5]` | ADD `var(--panel)`-5 on slide 2, keep `-var(--ink)-4`; `test_every_text_inside_a_bar…` walks every page |
| 05 | GAP | every page "as Pq judges page 1" | compare-dense page 2: `_page_one as is: KeyError: ('closeout(continued)'…`; bare lane `report 5 item_missing`; lane as painted `report 0 []` | page k's Expect as `deck_oracle._page_expect` builds it |
| 06 | GAP | ← / → page unless in a field | `'195%'`: click, ArrowRight x2 → `.cf-scroll` `0 → 80` (H pans) | no paging while `.cf-scroll` overflows sideways; T3 adds it |
| 07 | GAP | T1 census literal | `census t0 600 … 2nd load 598`: `div.notice ok` (one-shot "Loaded…"), `div.cf-tip` (pointer) | second GET, fresh context, no pointer move |
| 08 | NOTE | sessions "as page_space_browser's fixture" | `_open` uploads only; t017 `links 2`, t014 `links 4` | `create_app(pop.session(case))` per case |
| 09 | NOTE | P6 | G4: t008 Letter `1 0 1`, A4 `1 1`; Compare K 1 `7 sheets 1 0 0 0 0 0 1`, both sizes; fixed banners `1 2 2 1 0 1 1` | no CSS-only cure; Compare loses 6 sheets under Q-Pj2 |
| 10 | NOTE | UNVERIFIED lines | `page.pdf` fires `[2, 2]`; full screen `'cf-frame'`, pager covered, Escape stays; landscape `792 x 612` x3 | leave by ✕; `.cf-btn` by `aria-label`; P4's grep now hits `lodestar_studio.js` (not loaded here) |
| 11 | NOTE | BUILD 1 "no listener" vs BUILD 5; T5 / T9 twinless | read | print hosts without `.chart-host`; build off-screen as the studio; two more mutants |

LEAD DECISIONS
- **Q-Pj1 / R-39.** Chip (default): no server byte; a sheet reads `SOURCE: list-005.xlsx · DATA DATE …` plus the slide's own `Prepared … · 110 items · slide 2 of 2` — the export line minus "by POLARIS²". Export string: producer local to `onepager_actions.py`, `"POLARIS²"` a literal in frozen `app.py`; needs `web/onepager*.py` (archive members), moves K = 1 HTML and the studio's digests — no G5 owner. R-39's last sentence leans there.
- **Q-Pj2.** One marked sheet (prototype `1`) vs today's unmarked slide sheet.
- **Q-Pj3.** 01.
- **Q-Pj5.** Portrait leaves half the sheet empty (LOOKED); landscape verified, the studio's choice.
- **06.** Pan or page on a zoomed slide.

UNVERIFIED: poppler on GitHub's runner image; a real print dialog; the built pager's look.
