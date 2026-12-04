# ADR-0555 — LODESTAR 2.4.0: a bar's dates stand AT the bar — the start date to its left, the finish date to its right, each inside the bar's own end when the row is tight, the name alone beside them; where a date has no place the item keeps 2.2's one label, beside the bar and never inside it; a text inside a bar takes whichever of three inks contrasts best with it; one switch restores 2.2's slide — and pull request #738 is split by the operator's ruling — v1.0.307

**Status:** Accepted · **Date:** 2026-12-03 · **Amends:** ADR-0545 (LODESTAR 2.2: an activity's ONE label
`Name (start – finish)` — now the fallback, not the rule; its milestone label, flags F2 and F3, stands) ·
**Relates:** ADR-0526 (the completion check stands beside its shape), ADR-0543 (a logic link never moves a label),
ADR-0546 / ADR-0552 (every release that changes the archive moves LODESTAR's number), ADR-0548 (the Python 3.10
floor, executed), ADR-0554 (whose Consequences left a README sentence to "#738" — see Consequences) ·
**Built on:** pull request #738 (`claude/nice-fermi-vwsjau`), stages D1, D1b and D1c · **Ships:** LODESTAR 2.4.0,
v1.0.307

## Context — the ask, the rulings, and why this is a pull request of its own

The operator's ask of 2026-12-01, item 1, verbatim:

> 1. I want the start date for tasks to be to the left of the bar or at the very worst inside the bar closest
> to the left most side of the bar and in a contrasting font color to the bar so that it is easily visible.

and the rulings that shaped it, verbatim:

* **Ruling 1** (2026-12-01, where the finish date goes once the start moves left): "The task name can go either on the
  right or the left of bar but the start day for a task should always be to the left and the finish to the right of
  the bar, or inside the bar extents if necessary."
* **Ruling 5** (2026-12-02, the bars with no room for a date): "for the roughly 8% of bars that have no room for the
  start date on the left or inside put the start and finish next to the title one whichever side works".
* **Ruling 9** (2026-12-03, the 2.3 unit): "Shelve it" — the pagination / 7-pt floor / 11 x 17 unit built on
  `claude/lodestar-app-updates-q4xos3` was never released. **No LODESTAR 2.3 exists**: this release follows 2.2.2 as
  2.4.0, and the number 2.3 is not reused.
* **Ruling 10** (2026-12-03, how #738 is handled): "Split dates out" — the dates at the bar ship as their OWN pull
  request, LODESTAR 2.4.0; #738 continues as the native-`.mpp` unit, LODESTAR 2.5.0.

The work was built on #738 on 2026-12-01 and 2026-12-02, in stages: a measurement of the rule's cost before any
painter was touched, the layout, the page-space oracle's new rules, the five painters, an adversarial attack (eight
findings, F1–F8), a second pass that fixed what the attack found (D1c), and an independent re-check of that pass.
Those stages' notes stay on #738 (`docs/STATE/lodestar-2.4-build/wip/notes/D1*.md`) until that pull request closes
out. **They were written in other containers, by other sessions, with scratch instruments that no longer exist: they
are testimony.** This record says, figure by figure, what was re-derived on this branch and what is carried.

## Decision

1. **Three runs, not one label.** On both slides — the Timeline and the Compare — and in all five painters (the
   two POLARIS² pages, the LODESTAR studio, the PowerPoint export, the PDF export), an ACTIVITY draws its start date,
   its finish date and its name as three separate texts (`reports/onepager.py::place_runs`). Each date takes the
   first place that holds it: BESIDE the bar — the start end-anchored `DATE_GAP` (5.0 pt) left of the bar's start,
   the finish 5.0 pt right of its end — inside the chart and by the three rules `place_label` already kept for a
   label (that side only where the row ends with this bar; a ghost's free span otherwise; clear of the ghost); else
   INSIDE the bar at that end, `DATE_PAD` (2.0 pt) in, `DATE_SPLIT` (4.0 pt) between two runs inside one bar — a
   solid bar only, wide enough, and never across a connector that runs too low.
2. **The name alone, by 2.2's own order.** `place_label` places it with the bar PLUS its outside dates as the shape
   it stands beside and the room the inside dates leave as the bar it may stand inside. The completion check stays
   with the name (ADR-0526). Where the name ends the item's extent beyond an outside date it keeps a little more
   air (`name_air`): a date's cell is sized in the widest face the painters use, so in a narrower one (Helvetica in
   the PDF, Arial on a POLARIS² page) the date's ink ends short of its cell and the name would otherwise stand
   nearer the next item's shape than its own date (the attack's F5).
3. **The fallback is 2.2's label, beside the bar** (flag G2, ruling 5). Whenever a date has no place — or a mark of
   the item's own (its check, its tag) would have to stand on a date — the item is drawn as 2.2 drew it: ONE label,
   `Name (start – finish)`, so nothing is ever dropped. Ruling 5 places it: beside the bar on whichever side fits
   (right first, then left — 2.2's order), **never inside the bar**; on a line of its own under the bar only when
   neither side has room. "Neither side" is the lead's reading — the ruling names no case for it — and its count is
   reported below.
4. **Bars only, both slides** (flag G1). A milestone keeps `Name (m/d/yy)`. On Compare the dates are the CURRENT
   shape's; a REMOVED row, whose only shape is its ghost, shows its prior dates.
5. **The gaps** (flags G3, G12). A date stands 5.0 pt from its bar so that a logic link's 4.2-pt arrowhead fits in
   the gap; heads and type tags stay advisories, and no link moves a label (ADR-0543). An outside date that ends an
   item's extent keeps `DATE_AIR` = 2.0 pt beyond itself, so the next item of the row stands one point further from
   the date than the date's own bar does — the margin a label already had. `DATE_AIR = 0.0` restores the contract's
   letter; its cost and what the letter costs are under Measured.
6. **A text inside a bar takes the best of three inks** (flags G9, G19). In the two exports and the three light views
   2.2 set white on every hue; in the six dark views it set the view's own dark ink (`--accent-contrast`, `--panel`).
   Now the ink is whichever of three candidates has the highest WCAG 2 contrast against the bar's fill: the view's
   dark label ink (the darker of its label ink and the ink 2.2 set inside a bar), white, and a darkest-ink token that
   is `#000000` where the view is light and that same dark ink where it is dark (`--ink-darkest`; `reports/pptx.py`
   `_DARKEST`, `contrast_ink`, `inside_ink`). A hue on which no candidate reaches 4.5:1 fails a test by name
   (`tests/web/test_onepager_bar_ink.py`); none is accepted silently. The palette's hues do not change.
7. **One switch, and it means the whole slide** (flag G20). `reports.onepager.DATE_RUNS = True`. With `False` every
   layout equals 2.2's key for key once the eleven names of `ADDED_2_4` are removed (ten per item — the eight of
   the contract and the two reserved widths `start_w` / `finish_w` — and the slide's own `date_runs`), and every
   painter paints what 2.2 painted, geometry AND colour: the painters read the switch from the layout they are
   handed (`Layout.date_runs` / `CompareLayout.date_runs`), never from the module at paint time.
8. **What the exports call the new texts.** PowerPoint: shapes named `Start date: <name>` and `Finish date: <name>`.
   PDF: the marks `% Start date: …` / `% Finish date: …`. Browser: `lss-start-date` / `lss-finish-date` in the
   studio, `op-start-date` / `op-finish-date` on the POLARIS² pages.
9. **The oracle judges the runs.** `tests/reports/page_space_oracle.py` gains twelve fault kinds for a bar's two
   date runs (`DATE_FAULT_KINDS`; 38 fault kinds and 11 advisory kinds in all): on the page, on no other item's
   ink, an outside run beside its OWN shape, an inside run within its own bar, never across the ghost.
10. **A label's completion check belongs to its item** (flag G21) — it is the item's state mark, not part of the
    label's text. The oracle still takes the other reading; see Deliberately NOT done.
11. **The number.** LODESTAR 2.4.0 (`web/lodestar_shell.py::VERSION`, `lodestar/README.md`, the two pins in
    `tests/lodestar/`, each re-derived by name with a dated comment); product v1.0.307; `lodestar/LODESTAR.pyz`
    rebuilt from this branch's sources; the wheel and nine installers rebuilt last.
12. **The documents say what the slide now shows.** Three living documents still described 2.2's one label; two sweeps
    of the tree (one by container, one by content) and a probe of the layout found the sentences, and each was
    corrected in the document's own voice: `lodestar/README.md` (the Timeline and Compare bullets, the paragraph
    "nothing is drawn over anything else", the links' sentence; and, written from the runs under Verification,
    "Across versions": the 2.1 paragraph now sends a Unique-ID export to "LODESTAR 2.2 or 2.4" and says what 2.1 does
    with a 2.4 export, a new paragraph says what 2.2 and 2.4 do with each other's exports, and the Desktop-shortcut
    section says that "once" is once for each place the archive is kept), `docs/USER-GUIDE.md` §12c (the same
    sentences; and, in the LODESTAR section after it, one saying what LODESTAR 2.4 is and one on what 2.1, 2.2 and
    2.4 do with each other's exports) and `docs/DESIGN-SYSTEM.md` §7c (the links' route and halo; rule (2), an
    item's own dates, a bar's AT the bar; rule (3), the places a date run and a label may take; rule (4), the
    data-date line; a paragraph for the inside-a-bar ink; the LODESTAR token sentence). The pages' own explainer
    sentences already follow the switch (`web/onepager_common.py::dates_at_the_bar`) and were not touched.

## The split — what was brought over, and the proof that it is exactly the dates work

Ruling 10 was carried out on a new branch from `main` @ `2fe49955` — `claude/zealous-hamilton-4ldkzt`, pull request
#744, a draft until the operator merged it (squash `bb33bd23`, 2026-12-04 03:51:43Z; see Verification, "The three
snapshots, and the merge"). In this record "this branch" and "this pull request" are that branch and #744, and `main`
is `main` @ `2fe49955` unless a commit is named. The plan was attacked before the first file moved (QC-3); every
assumption below was tested by a command, and each survived:

* The dates work on #738 is the 37 files of `git diff 639840f 3262dfc` (plus the archive, which is rebuilt, not
  copied): 14 under `src/`, 23 under `tests/`.
* None of the 37 changed on #738 after `3262dfc`, and none changed on `main` since `78685917`; the 37 as they stood
  at `639840f` are `main`'s. So checking the 37 blobs out of #738 onto `main` reproduces the patch byte for byte —
  the two diffs hash alike (sha-256 `b8bef34e…1433b6`).
* No file of the 37 names anything of #738's stage A (`schedule_read`, `schedule_slack`, `mpp_bridge`, `SchedTask`,
  `BridgeError`, `read_mspdi`, `driving_slack`).
* The archive was stale before the rebuild (the lockstep's red) and current after: 1,275,244 bytes, 54 members —
  `main`'s member list, none of stage A's three.
* ADR-0555 and v1.0.307 were free on every remote branch when this was written.
* **Red first:** the dates' own non-browser test modules, run against `main`'s untouched `src`: 228 failed, 482
  passed, 4 errors — the tests cannot pass without the feature.

* **The stand-alone battery.** The transfer commit `5038c56d` was frozen in a detached worktree and tested there, one
  process at a time, while the checkout was being edited (`PYTHONPATH` naming the frozen `src`;
  `LODESTAR_PRISTINE_SRC` naming `main`'s; a Python 3.10 named for the tests that need one):

  | shard | result |
  | --- | --- |
  | `tests/reports` | 1,677 passed, 2 failed |
  | `tests/lodestar` | 462 passed |
  | `tests/web/test_onepager*.py` | 319 passed, 2 failed |
  | `tests/guards`, `tests/ai/test_txlog_law1.py`, `tests/test_state_docs.py` | 480 passed, 2 skipped |

  2,938 passed, 4 failed, 2 skipped (the two skips are `test_loopback_allowlist.py`'s own). The four failures are
  this container's, not the tree's, and each was shown so in this session:
  * `tests/reports/test_pdf_export.py::test_pdfdetach_lists_the_attachment_and_saves_the_same_bytes` and
    `::test_the_reader_agrees_with_pdfdetach_on_the_hand_built_variants` — this image's `pdfdetach` is a wrapper that
    lists only: it prints the attachment's name in quotes and refuses `-saveall`. The transfer does not touch either
    test, and both fail with the same two lines in the red control on `main`'s untouched `src`.
  * `tests/web/test_onepager_caption_browser.py::test_the_data_date_captions_box_clears_the_last_band_on_both_pages[3]`
    and `[40]` — the caption's box stands 0.52 px over the last band (`495.978 > 496.5` fails). The test file is
    `main`'s, and run against `main`'s untouched `src` here the same two cases fail on the same two numbers.

  CI is not green on all four: it passes the caption pair, in its browser job only, and it runs the pdfdetach pair in
  no job at all — the jobs' own lines are under Verification.

## Measured

All of it is over the seeded page-space population (`tests/reports/page_space_population.py`): 648 slides, 324
Timeline and 324 Compare. Two instruments re-derived the stages' figures on this branch, each in scratch, and they
agree wherever both produced a figure:

* **M — the re-measurement** (2026-12-03 23:21Z to 2026-12-04 00:07Z). Scripts of its own against three trees: the
  frozen transfer commit `5038c56d`, `main`'s untouched `src` in a second worktree, and a copy of the frozen `src`
  with the one line `DATE_RUNS = True` made `False`. Every script asserted that the package it had imported sat
  under the tree it was told to measure. It counted by the layout's flags and again by its geometry. "Second route"
  below means counted once more from the exported decks and PDFs with no product import (zip, XML, content streams).
* **W — the close-out's count on the checkout**: `pop.build` over the 648 cases with code of its own, the switch or
  one constant changed in memory for a variant, the repository's oracle run on every layout. It was run twice, before
  and after the container restart, with equal output. The checkout's `src` differs from `5038c56d` in one line (the
  number, in `web/lodestar_shell.py`), and its 648 layouts digest to the frozen commit's (`c18662f6…5ef9`).

**Carried** means read in the stages' notes on #738 and NOT re-derived on this branch. The stages built the layout
twice: D1, a first build that is on no commit (the work reached #738 as one commit, `3262dfc4`, already D1c's), and
D1c, the build that was brought over. Where a stage's figure and this branch's differ, the table gives both.

| what it is | the stages' value | this branch's value | how re-derived, or carried |
| --- | --- | --- | --- |
| slides in the population | 648 = 324 Timeline + 324 Compare | 648 = 324 + 324 | W, M |
| rows drawn by `main` (2.2's slide) | 16,813 | 16,813 (Timeline 7,708, Compare 9,105) | M on `main`'s `src`; W with the switch off; second route: as painted in `main`'s decks, 648 of 648 slides |
| rows drawn by 2.4 | D1: 16,612 · D1c: 16,637 (7,649 / 8,988) | **16,637** (7,649 / 8,988) — 176 fewer than `main` | W, M; second route: as painted in the decks, 648 of 648 slides. D1's 16,612 is carried |
| label size, median / mean | 8.72 / 9.03 → 9.14 / 9.22 pt | 8.7156 / 9.0253 → **9.1415 / 9.2178** pt | W, M; second route: the size written in the decks, 9.145 / 9.2178 (the exporter rounds to 0.01 pt) |
| slides with rows left off / rows left off | 36 / 682 → 37 / 678 | 36 / 682 → **37 / 678** (Timeline 18 / 338, Compare 19 / 340) | W, M; second route: the decks' own notes and subtitle. The 678 are 675 schedule rows and 3 risks of one slide's register (682 = 679 + 3) |
| slides at the 14-pt cap / below 5.0 pt / at the 3.4-pt emergency size | 195 / 126 / 64 → D1: 210 / 121 / 65 · D1c: 209 / 122 / 65 | 195 / 126 / 64 → **209 / 122 / 65** | W, M; second route: the sizes written in the decks. D1's three are carried |
| bars | 13,183 | **13,183** (Timeline 6,447; Compare 6,736, of which 182 are a prior shape alone); `main` draws 13,179 | W, M |
| bars drawn as three runs | 12,158 (92.2 %) | **12,158** (92.2 %; Timeline 6,084 = 94.4 %, Compare 6,074 = 90.2 %) | W, M; second route: 12,158 `Start date:` and 12,158 `Finish date:` texts in the decks, the same marks in the PDFs |
| bars that keep 2.2's one label (the fallback) | 1,025 — Timeline 363 = left 332 / right 26 / a line of its own 5; Compare 662 = 252 / 263 / 147; inside 0 | **1,025** (7.8 %), the same split; **inside 0**, by the flag and by geometry; each of the 1,025 carries both dates | W, M |
| start date beside / inside its bar | 11,332 / 826 (D1; D1c's notes do not give it again) | **11,331 / 827** | W, M; second route: decks and PDFs. The stage's pair is carried |
| finish date beside / inside its bar | 10,436 / 1,722 (D1) | **10,437 / 1,721** | W, M; second route: decks and PDFs. The stage's pair is carried |
| both dates inside the bar | 198 | 198 | W, M |
| slides on which no bar draws a run | 613 of 648 slides change with the switch | 35 — 32 hold no bar; on 3 every bar keeps the one label | W, M |
| oracle faults / advisories on the 648 layouts | 0 / 719 | **0 / 719**; `main` 0 / 708 | W and M, each with the repository's oracle called as its own test calls it; M a second time over the dumped layouts |
| `DATE_AIR` 2.0 against 0.0 | on D1's build: 2 oracle faults on 2 of 648 slides without the air; the air costs 15 rows (Timeline 2, Compare 13) on 17 slides, one more emergency slide (64 → 65), one more row left off | on this tree: the same 2 faults without the air, 0 with; the air costs 15 rows net (16,622 → 16,637; Timeline 4, Compare 11; 18 slides move); **no** emergency slide (65 either way); one more slide below 5.0 pt (121 → 122); one more row left off (677 → 678) | W, the constant set to 0.0 in memory. The stage's figures are carried — they are D1's build's |
| the name's air (`name_air`) against none | "+25 rows (Timeline 11, Compare 14) on 28 slides; the label smaller on 10" — D1's build against D1c's: two builds, not the air alone | the air alone: 23 rows net (16,614 → 16,637; Timeline 11, Compare 12) on 27 slides (24 up, 3 down); the label smaller on 9 slides, by 0.66 pt at most; one slide fewer at the cap (210 → 209), one more below 5.0 pt (121 → 122); 0 faults either way | W, the function made to return 0.0 in memory. The stage's comparison is carried |
| lowest contrast of a text inside a bar, exports | 4.78 (white on `8C6D46`); black on `C55A11` 4.84, on `B8860B` 6.45, on `1F8A8A` 5.06 | **4.7825**; 4.8446 / 6.4529 / 5.0606; 4,506 texts inside a bar, on all ten hues, none under 4.5 | M: WCAG 2 arithmetic of its own (the product's function never called) over the layouts, then the decks' XML, then the PDFs' content streams |
| lowest contrast per view, the pages' tokens | LODESTAR Bright 4.85, print 4.85, Dark 7.07 in one note and 7.11 in another, Contrast 8.37, Console 7.07; POLARIS² daylight 4.78, console 5.73, apollo 7.89, jarvis 5.17 | Bright **4.8526**, print 4.8526, Dark **7.1055**, Contrast 8.3712, Console 7.0733; daylight **4.7825**, console 5.7273, apollo 7.8907, jarvis 5.1667 | W: the two token sheets read through the helpers of `tests/web/test_onepager_bar_ink.py`, 70 hue-and-view pairs, each ratio computed a second time by arithmetic of its own (equal on all 70) |
| layout time against `main` | +9.5 % on D1's build (34.46 → 37.74 s for 648 layouts), then "+4 %" for the name's air on 120 slides — composed, about +13.9 % | **about +14 %** (first layout +14.4 %, re-layout +13.6 %) | M, approximate — see "The layout cost". The stages' two steps are carried |

**The switch off is `main` — what was compared.**

* *Layouts.* M: the 648 layouts of the switch-off copy against `main`'s, as canonical JSON with the eleven names of
  `ADDED_2_4` removed — 648 equal, 0 differ. With nothing removed, the only keys one side holds and the other does not
  are those eleven, each at its own level and each at its draw-nothing default. The comparison can fail: the switch ON
  differs on 613 slides and equals on 35, exactly the 35 that draw no run; leaving `date_runs` or `start_w` in the
  comparison differs on 648 of 648; one float moved by one unit in the last place differs on exactly 1. On the
  checkout, at the close-out, the repository's own two tests (`tests/reports/test_onepager_date_runs.py`
  `::test_switch_off_is_the_pinned_2_2_population` and `::test_switch_off_is_the_pristine_checkout`, with
  `LODESTAR_PRISTINE_SRC` naming `main`'s `src`): 2 passed. The digest the first one pins, `e20e78d6…1681`, is what
  `main`'s own code produces in a process of its own (M, and again at the close-out).
* *Exports.* Every slide exported five ways by each tree — the deck with its record, the PDF with its payload, the
  deck with its record under POLARIS²'s generator name, the bare deck, the bare PDF — and the 3,240 files compared
  byte for byte: 0 differ (M, on `5038c56d`, where the number was still 2.2.2; and again at the close-out on a
  scratch copy of the checkout's `src`, number 2.4.0, with the one switch line off — the two collections are
  48,916,063 bytes with one sha-256, `8e891d91…3d3c`, in both runs). The comparison can fail: the switch ON differs
  on 3,065 files, 613 slides × 5 (M); one byte flipped in memory names exactly that file (both runs).
* *Carried, not re-derived on this branch:* the browser's DOM (the stages: 432 slide-views — 48 slides in 9 views —
  200,440 elements, 0 differences; the re-check's own 37 slides, 98,145 + 67,640 elements, none); the Excel export
  (648 of 648 equal; the switch ON differs on 15); the windowed slides (622 slides: no one label inside a bar, lowest
  ink 4.78). No browser comparison of the two trees was run here.

**`DATE_AIR` = 0.0** (W; the constant's only readers are in `reports/onepager.py`). The oracle then names two slides,
both `date_run_nearer_other_shape`: on timeline-095-dense the finish date of item 62 stands 4.7 pt from another
item's diamond and 5.0 pt from its own bar; on compare-300-long-lanes+dense+long-tasks+renames the start date of item
46 stands 4.2 pt from another item's prior bar and 5.0 pt from its own. They are the two slides the stage named. With
the air the oracle names none. "One more emergency slide" was true of D1's build and is not true of this tree.

**The oracle's own controls** (M). Five breaks, each made in memory on a copy of one slide whose unbroken layout was
judged fault-free first, each named by the oracle: an outside start run moved 3 pt off its bar
(`date_run_not_beside_bar`); a fallback label robbed of its dates (`dates_not_once`); a row dropped and not listed
as left off (`item_missing`); one of `main`'s labels robbed of its dates (`dates_not_once`); an item moved onto
another's row (`text_on_text`, `date_run_on_text`, `label_on_glyph`, `label_not_by_own_shape`). Five sampled breaks
show that the oracle is not inert on these layouts; they do not show that it catches every class of fault. The
stages' mutation battery — 12 of 13 layout mutants red by name, the 13th an equivalent mutant pinned by a new test,
every sheet and painter mutant named — is carried; it was not run again here.

**The ink minimums** are the table's two rows. Their controls: white on every hue, which is what `main` and the
switch-off exports paint, leaves 645 texts under 4.5:1 (white on `B8860B` 3.2543 × 214, on `1F8A8A` 4.1497 × 178, on
`C55A11` 4.3347 × 253), and white inside LODESTAR Bright's bars is named on all six of its hues (lowest 2.7635). Not
measured: the ink a browser actually paints on this branch (the tokens were computed, not the pixels), and a hollow
prior bar, which holds no text inside it anywhere in this population (0 of 182).

**The layout cost** (M; approximate). Only the page's own layout call was timed, on all 648 slides, the two trees in
three interleaved rounds, one process at a time: the first layout of a slide is +14.4 % against `main` (rounds
+11.9 … +15.7 %), a re-layout +13.6 % (+13.4 … +13.7 %) — Timeline +17.7 %, Compare +11.2 % — and 2.4 is slower on
566 of the 648 slides. Best time per slide, summed: 26.34 s → 30.10 s, about 41 ms → 46 ms a slide on this machine.
Two processes of the SAME tree differed by up to 4.6 % within a round, so the figure carries a few points of noise;
a known 5.0 ms burned inside every call read back as 4.84 ms (120-slide runs). The stages' +9.5 % and "+4 %" are two
steps, the first measured on a build that is on no commit: they cannot be measured apart any more, and composed
(+13.9 %) they agree with this reading. The timing was not run again at the close-out.

## Verification

* **The split.** The proof above was run again at the close-out, each count beside a control. `git diff --name-only
  639840f 3262dfc` gives 38 names, the 37 and the archive (7,360 insertions, 256 deletions). Of the 37, none changed
  on #738 between `3262dfc` and `6b60a180`, its head when this pull request was merged (24 other files did), none
  changed on `main` between `78685917` and `2fe49955` (61 others did), and none differs between `639840f` and `main`
  (69 others do). The patch over the 37 hashes to `b8bef34e…1433b6` on #738 and on this branch; with one file left out
  of the list it hashes otherwise. No stage-A name stands in the 37 (23 files under #738's `src/` carry one). The
  commits after the transfer change none of the 37 (`git diff --name-only 5038c56d 2067c991`: 23 files — nine
  documents, the number's file and its two pins, the archive, `pyproject.toml`, the nine installers — none of them).
* **Red first.** The dates' non-browser test modules against `main`'s untouched `src`: 228 failed, 482 passed, 4
  errors in 105.61 s — the run's own last line. LODESTAR's two version pins failed on 2.2.2 before the number moved
  and passed after (67 passed with the archive rebuilt): the lead's record, not run again at the close-out.
* **The stand-alone battery** (the table above; finished 2026-12-03 23:01Z): 2,938 passed, 4 failed, 2 skipped on the
  frozen commit `5038c56d`. The four failures are this container's:
  * the pdfdetach pair — `/usr/local/bin/pdfdetach` in this image is a 1,740-byte shell wrapper that lists and
    refuses to save. Both tests fail on the same two lines against `main`'s untouched `src` (the red control's log),
    and the transfer's four hunks in `tests/reports/test_pdf_export.py` touch neither test;
  * the caption pair — `495.978 > 496.5` fails by 0.52 px, with the same two numbers on `main`'s `src` here, and the
    test file is `main`'s.

  What CI says about the four, read in the jobs' own logs: the `test` and `floor` jobs install neither poppler nor a
  browser, so they SKIP the three tests that call pdfdetach ("poppler's pdfdetach is not on PATH") and the caption
  module ("playwright not installed"). The caption module runs in the `browser (measured-box proof)` job alone, where
  a skip fails the job, and it passed there on `main` (CI #2088: 770 passed, 2 xfailed) and on this branch's
  `a9ff8845` (804 passed, 2 xfailed). No CI job runs the pdfdetach pair: about those two tests CI is silent, on
  `main` as on this branch (see UNVERIFIED).
* **CI on `a9ff8845`** (run 47221944111, CI #2089 — the transfer and the number, before the close-out's documents):
  `cui-guard` success; LODESTAR on Python 3.10 on ubuntu, macos and windows success; `browser (measured-box proof)`
  success (job 144666195297); `floor` failed (job 144666194780) and `test (3.13)` failed (job 144666195260: 4 failed,
  7,726 passed, 605 skipped, 104 xfailed in 59:56) on the same four tests —
  `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_014_next_session_prompt_version_and_pointers_are_the_trees`,
  `tests/installer/test_installers.py::test_embedded_wheel_is_in_lockstep_with_the_source_tree`,
  `tests/test_state_docs.py::test_handoff_references_latest_adr` and `::test_session_log_references_latest_adr`;
  `test (3.11)` was cancelled by the next push. All four are the close-out's own checks — an ADR on disk that the
  state documents and the kickoff did not name yet, and a wheel not rebuilt yet. None is a test of the feature.
* **The three snapshots, and the merge.** The close-out was committed three times while unfinished, and the third of
  them, `2067c991` (#744's fifth commit), is the one that was merged. The first, `b09bcf17` (2026-12-03 23:55Z; run
  47231715250, CI #2091), could not be green: it carries v1.0.307 while its nine installers still embed the 1.0.306
  wheel. Its `floor` job (144700361706), `test (3.11)` (144700361808) and `test (3.13)` (144700361807) each failed on
  four embedded-wheel checks of `tests/installer/test_installers.py` and on nothing else (4 failed, 7,726 passed, 605
  skipped, 104 xfailed — in 30:58, 1:01:48 and 1:00:29); the two state-document guards and DOC-014 are not among the
  failures. `cui-guard`, the three Python 3.10 jobs and the browser job (144700361967) succeeded. The second, `0e2dd346`
  (2026-12-04 00:59Z), carries the nine installers regenerated from the 1.0.307 wheel, and this record half-written. The
  same four checks run here in one scratch copy of the tree: 4 failed with `b09bcf17`'s installers, 4 passed with
  `0e2dd346`'s. Its run (47241723226, CI #2093) was cancelled by the next push with no job red: `floor`, `test (3.13)`,
  the browser job, `cui-guard` and the Python 3.10 jobs on ubuntu and windows had succeeded, `test (3.11)` had not
  finished, and the Python 3.10 job on macOS had been cancelled by GitHub before a step ran ("The job was not acquired
  by Runner of type hosted even after multiple attempts"); it was not run again. The third, `2067c991` (2026-12-04
  02:13Z), changes seven documents and nothing else: the measured sections and the cross-version sentences as their
  writers left them, before the audits. Its run (47249972412, CI #2094) and installer-smoke #875 succeeded — eleven
  checks, the last of them (`check`) at 03:51:15Z. The operator marked the pull request ready at 03:51:38Z and
  squash-merged it at 03:51:43Z as `bb33bd23` (parent `2fe49955`); the squash's tree, `86161b14`, is `2067c991`'s.
  `main` @ `bb33bd23` took the product whole and these documents as that snapshot held them: the audits' findings not
  applied, three placeholders where the gate's result belonged. The record as it reads now is the correction's (below).
* **The converter pin.** The pre-flight for the installers ran `git fetch --depth 1 origin
  163d1942030851cae63bbf6cb50e8ed37795bb5a` in the clone. That made the pin itself a shallow boundary there, and
  `tests/installer/test_installers.py::test_the_converter_pin_is_a_real_touch_not_a_shallow_graft_artifact` went red
  in this clone, three cases (found 2026-12-03 23:00Z). Fixed 2026-12-04 00:15Z by deepening that fetch to depth 2:
  the boundary moved to the pin's parent `66d98c33`, the pin measurably touches `tools/mpxj` (2 files, 10 insertions,
  1 deletion), its `tools/mpxj` tree `ce261eff` is HEAD's, and the test went from 3 failed to 3 passed (read again at
  the close-out: 3 passed).
* **Across versions** (2026-12-04, after the restart). LODESTAR installs nothing and has no save file: what one
  version leaves for another is its exports, its Desktop shortcut and whatever a browser tab still holds. Three
  archives were started as programs on loopback, one at a time, and driven over HTTP: `main`'s 2.2.2 (`git show
  2fe49955:lodestar/LODESTAR.pyz`, sha-256 `3e0a0898…`), this branch's 2.4.0 (sha-256 `5dd622eb…`, the 1,275,244
  bytes the branch carries) and the 2.1.0 of commit `64643f37`. Two instruments. **P**, the compatibility probe
  (00:21Z to 00:53Z): two seven-row lists, each with and without the Unique ID column; its figures are read in its
  logs and were not run again. **X**, the second writer's own run (01:15Z to 01:34Z): a seeded list of 180 rows and
  one of 750 — crowded short bars, long names, a PRIOR list with renames, slips, new and removed rows, three and two
  links, a two-risk register — each with and without the column, chosen so that 2.4 keeps the one label on some bars
  and the slide leaves rows off (93 checks a list, none failed).
  * *One record.* The record's writer and its three readers (`reports/session_payload.py`, `pptx_read.py`,
    `pdf_read.py`, `xlsx_read.py`) are `main`'s files, unchanged on this branch (`git diff 2fe49955`: empty). For
    the same slide the two versions write a byte-identical record into the deck (its custom XML part) and into the
    PDF (X: 8 pairs of each; P: no data part differs), format 1 without the Unique ID column and 2 with it. Its keys
    are `format`, `links`, `lists`, `marking`, `page`, `program`, `risks`, `title`, `today` and `window`: no layout
    and no version (X: neither program's number stands anywhere in its 48 exports, inflated). The Excel export is
    byte-identical whole where the slide holds every row (P; X at 180 rows, 4 pairs); where rows are left off one
    part differs, the Notes sheet, which counts and names the rows the EXPORTING program's slide left off (X at 750
    rows, 4 pairs) — the settings sheet and the "(restore)" sheets do not differ. The comparison can fail: a deck
    exported after one change of title carries another record (P, X), and X's first form, which asked for a
    byte-identical workbook, failed on those four.
  * *Each restores the other's exports and draws the slide its own way.* X, on each of its two lists: 2.4.0 restored
    the twelve exports of 2.2.2 (with and without the column × two pages × PowerPoint, Excel, PDF) and 2.2.2 the
    twelve of 2.4.0 — 24 restores a list, 48 in all. Each opened with every item, link and risk; its layout was the
    restoring program's own layout of the same lists; its three re-exports were byte-identical to that program's own
    exports. So 2.2's slide restored by 2.4.0 has its dates at the bar (750 rows with Unique IDs: Timeline 390
    bars, each with three runs; Compare 364, of which 7 keep the one label), and 2.4's slide restored by 2.2.2 has
    one label on every bar (396 of 396; 375 of 375). At 750 rows the two programs leave a different number of rows
    off the same list — Timeline 278 (2.2.2) against 284 (2.4.0); Compare 307 against 318 with Unique IDs, 425
    against 426 without — and a restored slide leaves off what the RESTORING program leaves off; at 180 rows
    neither leaves a row off. The comparison can fail: a deck whose title was changed is not the restoring
    program's own layout, in either program. P found the same on its lists (12 of 12 each way) and with the
    archives of 2.2.0 and 2.2.1 (12 of 12 each way; their exports are byte-identical to 2.2.2's).
  * *2.1 treats a 2.4 export as it treats a 2.2 export.* X, on both lists, for each of the twelve kinds of file: the
    2.1.0 program gave one reply and one layout whether 2.2.2 or 2.4.0 had written the file — a Unique-ID PowerPoint
    or PDF refused by name ("the record is format 2; this program reads format 1."), a Unique-ID Excel export
    opened as "0 item(s)" with nothing drawn, the six files without the column drawn with every item. P: the same on
    its lists.
  * *Read in P's logs only.* A deck stripped of its record is rebuilt from its alt text by either program, whichever
    wrote it (4 of 4 each way; the risk register does not come back, as the README says of such a deck). A record
    marked format 3 is refused by both, by name; a record doctored to carry layout keys is restored with those keys
    ignored and dropped. A 2.0.0 export carries no record, and both say so. 2.4.0's exports on CPython 3.10.20 are
    byte-identical to its exports on 3.13. LibreOffice 24.2.7.2's headless conversion of the four decks kept the
    record part and none of the alt text, and both programs restored all four re-saves (8 restores). Chromium 158,
    painting pages captured from the programs, drew 4 + 4 date texts on the Timeline and 5 + 5 on Compare after
    2.4.0 restored 2.2's deck, and none after 2.2.2 restored 2.4's.
  * *LibreOffice 26.2 on this branch's decks* is CI's reading: the browser job on `a9ff8845` (144666195297)
    installed `libreoffice-impress` 4:26.2.7.3 and ran `tests/reports/test_pptx_libreoffice_interop.py`, where a
    skip fails the job — 19 passed (the job's own log, read at the close-out).
  * *The Desktop shortcut* (X: Linux, a scratch HOME, 25 checks, none failed; P's two runs agree). The marker in
    LODESTAR's data folder holds the archive's PATH, and `src/schedule_forensics/lodestar/shortcut.py` is the same
    file in both versions. From one path the shortcut is made once, is not written again, and stays deleted once
    deleted. 2.4.0 started from ANOTHER folder made the deleted shortcut again, pointing at itself; 2.2.2 started
    again from its own folder re-pointed it, and 2.4.0 once more pointed it back. A 2.4.0 file put at the path a 2.2.2
    file had held wrote nothing: the shortcut went on naming that path, and stayed deleted once deleted. `--shortcut`
    made it again; `--no-shortcut` made none.
  * *The archive holds no README.* `lodestar/LODESTAR.pyz` has 54 members and none is the README (its builder never
    names the file): with the README's new sentences in the tree, `tools/lodestar/build_lodestar.py --check` still
    answers "is current (1,275,244 bytes)".
* **The correction (2026-12-04; documents only, from `main` @ `bb33bd23`).** Two independent audits had read the third
  snapshot's documents: 16 findings on the numbers (2 wrong, 3 unsupported, 10 imprecise, 1 nit) and 18 on the prose
  (1 wrong, 1 unsupported, 8 imprecise, 8 nits) — all 34 ask for wording, none for a change under `src/`. A first
  re-derivation had ruled on the 16 (ten stood, three stood with a corrected fix, three fell: the time at which
  DOC-014 was found stands as written) and on ten of the 18 when the work was stopped after the merge; no fix had
  reached a commit, and neither the gate nor the lead's review had run. At the correction each of the 31 findings that
  stood was re-derived from the tree, git history and the API before it was applied — 18 as the audits asked, 11 with
  the offered fix corrected, 2 left as they are — and the three that had fallen were left. What no audit had
  covered was brought up to the merge at the same time: the three placeholders, the count of snapshots, the sentences
  that called later steps done, this pull request's and #738's state, and two commands that named `origin/main` where
  they meant `2fe49955`. Nothing under `src/`, `tests/`, `tools/` or `installer/` changed, so nothing was rebuilt: the
  archive is still the 1,275,244 bytes of sha-256 `5dd622eb…`.
* **The gate** (2026-12-04). The close-out's own full gate did not run before the merge. What had read the merged tree
  is CI: run 47249972412 (CI #2094) and installer-smoke #875 on `2067c991` — eleven checks, success, on the tree that
  became `bb33bd23` — and then `main`'s own runs for `bb33bd23`, CI #2096 (run 47262301969, nine jobs) and
  installer-smoke #876: success. The gate that ran is the correction's, in its own container, on
  `claude/modest-bell-r39bw3`: `bb33bd23`'s sources, tests and artefacts untouched and the eight documents corrected,
  before the gate's own lines were written (`git diff` sha-256 `10c6c8b1…`; what was written after is in these documents
  only). Statics (06:11Z): `ruff check .` and `ruff format --check .` exit 0 under ruff 0.16.9 and 0.16.10 (1,472 files
  already formatted); `python -m mypy src/`, no issues in 190 source files; `bandit -q -r src`, exit 0 (nosec warnings
  only); `node --check`, file by file, 69 of 69. The whole suite (06:12Z to 07:29Z): 8,568 tests collected from 616
  files, run in 45 pytest processes over a partition of those files, one at a time, nothing deselected (one process was
  interrupted and its files run again) — 8,449 passed, 106 xfailed, 8 skipped, 5 failed, no xpass and no error. The five
  are that container's: each failed with the same assertion on `bb33bd23` untouched, run in the same worktree before the
  first edit (their three modules: 5 failed, 62 passed) — `tests/reports/test_pdf_export.py`'s two pdfdetach tests (the
  container's `pdfdetach` quotes names and refuses `-saveall`), `tests/web/test_onepager_caption_browser.py`'s caption
  box `[3]` and `[40]` (its top at 495.98 px where more than 496.5 is asked) and
  `tests/web/test_r10_performance_contract.py`'s panelkit click `[jarvis]` (two heights, 20 and 19, where one is asked).
  The eight skips: two loopback-allowlist cases and three axis-title cases, by design, and the converter pin's
  tree-equality leg, three cases (the pin is not in the correction's clone). `python -m pytest -m parity` (07:29Z to
  07:37Z): 280 passed. No coverage is collected locally: the 85 % / 70 % gates are CI's.

## What fell (QC-3)

Which assumptions were tested, which survived and which were replaced:

* **Survived — the split's assumptions** (the 37 files, their blobs, one patch hash, no stage-A name, the archive's
  member list), each tested by a command before the first file moved and again at the close-out.
* **Survived — the stages' figures for D1c's build**: rows, label size, rows left off, the three size counts, bars,
  three runs, the fallback's split with none inside a bar, the oracle's 0 / 719, the exports' ink minimums. Two
  instruments reproduced each of them here.
* **Replaced — four of the stages' figures**, which described D1's first build and not the tree that was brought
  over: the start date beside / inside its bar (11,332 / 826; here 11,331 / 827); the finish date (10,436 / 1,722;
  here 10,437 / 1,721); `DATE_AIR`'s "one more emergency slide" (none here: 65 either way); the name's air as "+25
  rows on 28 slides" (the air alone: 23 rows net on 27 slides). LODESTAR Dark's lowest ink, 7.07 in one stage note
  and 7.11 in another, is 7.11 by the sheet.
* **Replaced — "+9.5 %, then +4 % more"** as two measured steps: only their sum can be measured now, about +14 %.
* **Fell — the prediction of three red tests in CI on `a9ff8845`** (the two state-document guards and the wheel's
  lockstep). CI showed four. The fourth, DOC-014 — the kickoff's closing line "Highest ADR … Version …" — was
  found by the close-out's first writer at 2026-12-03 22:57Z, before CI reported it at 23:24Z.
* **Fell — "`main`'s CI is green on all four container-only failures."** The jobs' logs show the caption pair green
  in the browser job only, and the pdfdetach pair run by no job.
* **Fell — a writer that waits.** The close-out's first writer was built to wait, polling for up to an hour, for the
  re-measurement and for a compatibility probe. A container restart at about 2026-12-04 00:08Z ended all three: the
  writer was in its fourth task of six, the re-measurement had written its notes but never reported, and the probe
  left nothing. The plan was replaced: no agent waits for another, the order of work lives in the orchestration
  script, and work is handed over by file. This record was taken up again from the running notes the writer and the
  re-measurement had kept on disk.
* **Fell — the installers' pre-flight**, a depth-1 fetch of the converter pin into the clone (Verification);
  replaced by a depth-2 fetch.
* **Survived — "2.2 and 2.4 restore each other's exports"**, the sentence the README was about to carry. It was
  attacked with what the probe's two seven-row lists did not hold: crowded bars, so that 2.4 falls back to the one
  label, and 750 rows, so that the slide leaves rows off. No check failed, and the control deck was told apart.
* **Replaced — "the Excel export is byte-identical between the two versions"**, true of the probe's lists, which fit
  their slide. On a list that leaves rows off, the workbook's Notes sheet names what the EXPORTING program left off,
  and the second writer's first check failed on exactly those four workbooks. What is the same in every case is the
  record; the README's sentence is about the record.
* **Replaced — the README's "delete it and it stays deleted"** as a sentence about the computer. It is true of one
  place the archive is kept (ADR-0541's "once per archive"); a newer version started from another folder makes the
  shortcut again.
* **Fell — "a README edit makes the archive stale."** The plan for the close-out's last documents expected the
  archive's tests to go red on the README until the archive was rebuilt. The archive holds no README: the builder's
  check answers "is current", and `tests/lodestar/test_lodestar_pyz.py` passed with the new sentences in the tree.
* **Could not be tested:** the figures of D1's first build; a 2.4.0 export re-saved by PowerPoint; a browser tab
  left open from 2.2, live — one server and one browser were never run together here (UNVERIFIED).
* **Fell — a close-out finished before the merge.** The order of work put two audits, a re-derivation, the fixes, the
  gate and the lead's review after the third snapshot, on a branch whose pull request was an open draft titled work in
  progress, with CI running on that snapshot. CI went green at 03:51:15Z; the operator marked the pull request ready 23
  seconds later and merged it 28 seconds after the green (Verification, "The three snapshots, and the merge"). The plan
  was replaced: the record was finished as a documents-only correction from `main` @ `bb33bd23`, and whatever is pushed
  to a branch with an open pull request has to be true as it stands, whatever its title says.
* **Fell at the correction — five things the audits or their first re-derivation had offered**, each re-derived before
  it was applied. "Staleness is not the reason the wording under `src/` waits": one word changed in a docstring there
  turned the wheel's lockstep check and the archive's byte-identity check red in a scratch copy, so the reason stands.
  "Four more labels with a side free of all ink": by the rule's own two tests no own-row fallback label has room on a
  side; set beside the bar all the same, nine would stand on no ink (compare-192's exactly at its prior diamond's tip),
  four of them clear of every halo too, and compare-058 alone has nothing drawn on that side (Deliberately NOT done).
  "The timeline-056 figure is carried, not re-derived": it was re-derived, on the merged tree and on `2fe49955`. "#738's
  head is `6b60a180`": it had moved again and merged `main`, so the sentences name events and not a head. "The work ran
  on to the full gate": the merge came first.
* **Could not be read again at the correction** (the transcript of the session that closed the release out is not on
  the machine that corrected it): the 22:57Z at which the first writer found DOC-014 (CI's 23:24Z was read again, in
  the `floor` job's log: 23:23:45Z); the session meter's "360,869" and the number of compactions; and, as before, the
  figures of D1's first build.

## Deliberately NOT done

* **The oracle's reading of the completion check** (G21). G21's reading — the check is its item's shape, as the attack
  stage's scratch script `whose_pdf.py` on #738 took it (a file in no tree; #738's `wip/notes/D1-attack.md` names it)
  — puts no label nearer another item's shape on the PDF of all 648 slides; the oracle's reading puts one,
  timeline-056 item 0, a MILESTONE's 2.2 label, 7.74 pt from another diamond against 8.22 pt from its own — identical
  on `main` @ `2fe49955`: pre-existing, not this release's. Re-derived at the correction, the stages' scripts being
  gone: the product's own PDF export of the 648 slides, read by poppler through the repository's reader and judged by
  the repository's oracle and by a replica of its rule under each reading. Of 20,281 labels beside a shape, 4,167 of
  them with a check, the oracle faults this one label and nothing else on any slide; the replica finds it under the
  oracle's reading and none with the check read as its item's shape; `2fe49955` (20,533 labels, 4,138 with a check)
  gives the same label at the same two distances. On each tree two texts that the reader did not match, on two slides,
  are outside the count. Bringing the oracle to G21's reading is #738's work.
* **compare-058** (the re-check's note N3) **and its class**: a fallback label takes a line of its own although, set
  beside its bar, it would stand on no ink — by 2.2's own rule that a side is taken only where the row ENDS with the
  current shape and the label fits the chart. On Compare, 142 fallback labels of a current bar stand on a line of
  their own, and the rule's two tests fail on both sides for every one of them. Set beside the bar all the same, 133
  would fit the chart on a side: 124 on other ink, nine on none. In compare-058 nothing is drawn on that side: a ghost
  diamond's reserve ends the row 0.9 pt left of the bar. In compare-024 and -095 (right) and compare-218 (left) the
  item's own prior shape reaches 1.7, 0.7 and 0.6 pt past the bar's end; in compare-192 (right) the label would start
  exactly at its prior diamond's tip; compare-138's three and compare-174's one would stand directly under their own
  move's connector, inside its halo. 2.2's semantics, unchanged: compare-024, -058, -095 and -218 take a line of their
  own with the switch off too, compare-192's does not.
* **The attack's scratch checkers** (note N4) are not adopted as gates: on the whole population they report
  artefacts — wrapped labels joined without a space, an inside run over its own prior diamond that the opaque bar
  covers, link tags — that are not product faults.
* **No new control.** `DATE_RUNS` is a module constant, not an operator setting; the POLARIS² pages gain nothing but
  the new drawing.
* **Nothing of the native-`.mpp` unit** (schedule intake, progress shading, extra fields, driving slack on the
  slide): that is #738, LODESTAR 2.5.0. Nothing of the shelved 2.3 unit either.

## UNVERIFIED

* **Real PowerPoint, real Acrobat, real Calibri.** Every render here is LibreOffice 24.2, Chromium, and Carlito /
  IBM Plex / Helvetica metrics. The name's air is computed over the two faces the layout sizes for.
* **Windows and macOS browsers**, and any Chromium but this container's.
* **Python 3.10 on Windows and macOS** is CI's `lodestar-py310` job; here it ran on Linux only.
* **The pdfdetach pair, on any tree.** No run of this branch, here or in CI, executed
  `test_pdfdetach_lists_the_attachment_and_saves_the_same_bytes` and
  `test_the_reader_agrees_with_pdfdetach_on_the_hand_built_variants` against a real poppler: this image's wrapper
  refuses to save, and no CI job installs poppler. The same holds for `main`. One run of
  `tests/reports/test_pdf_export.py` on a machine with poppler's own `pdfdetach` would settle it.
* **The switch off, in a browser.** That a page painted with the switch off is 2.2's DOM is the stages' finding
  (Measured, "Carried"); their instruments are gone and no browser comparison of the two trees was run on this
  branch. The same goes for the Excel export's equality and for the windowed slides.
* **The ink as a browser paints it.** The per-view minimums are computed from the two token sheets, not read off a
  rendered page. A hollow prior bar holds no text inside it in the population, so its case is not measured at all.
* **The stages' mutation battery** (12 of 13 layout mutants red by name, every sheet and painter mutant named) was not
  run again here; the oracle's five controls under Measured are a sample, not that battery.
* **The figures of D1's first build** (rows 16,612; 210 / 121 / 65; start 11,332 / 826; finish 10,436 / 1,722; the
  air's "one more emergency slide"; "+25 rows on 28 slides"; +9.5 %) cannot be re-derived: that build is on no commit.
* **The layout cost** was measured once, on a machine shared with other work, and reads within a few points; it was
  not measured in a browser session or on a real schedule.
* **A 2.4.0 export re-saved by Microsoft PowerPoint, Excel or a PDF editor.** The operator's check of 2026-10-02 —
  an export re-saved by PowerPoint restores — was made before a deck carried date text boxes, and no run here had
  PowerPoint. The README's sentence keeps its date and says nothing of 2.4. Beside it stand only the measurements
  under Verification: the record part is the part 2.2 wrote, and LibreOffice's re-saves of a 2.4.0 deck kept it.
  Saving a 2.4.0 PowerPoint export in PowerPoint and dropping it on **Restore a slide**, in 2.4.0 and in 2.2, would
  settle it; the same with Excel for the workbook.
* **A browser tab left open from 2.2 once 2.4.0 answers at its address.** Both versions try port 47810 first. P
  could only REPLAY the case — a server and a browser were never run together: 2.2's page and scripts as captured,
  `/api/state` answered with the replies 2.4.0 had given. After a click on the page's Compare or Timeline tab 2.2's
  script drew 2.4.0's layout with the names alone — no date at any bar, no error on the page; answered with
  2.2.2's replies it drew 2.2's labels (the control). Not run live, and nothing is said of it in the README.
  Starting 2.2, loading a list, stopping it, starting 2.4.0, loading the list again and clicking a page tab in the
  tab left open would settle it. A reload of that tab should fetch 2.4's page and scripts (the page is served
  `no-store`, the scripts `no-cache`, read in P's logs); that was not run either.
* **The Desktop shortcut on Windows and macOS.** The once-per-path rule is decided before one of the three writers is
  chosen (`src/schedule_forensics/lodestar/shortcut.py::ensure`), but only Linux's writer was run — by X, by P and by
  the repository's own test. ADR-0541 says the same of the two writers themselves. The sequence under Verification,
  run on a Windows and on a macOS machine, would settle it.
* **Across versions, not covered by P or X:** a real schedule's list (theirs are seeded); LibreOffice's interactive
  *Save As* (only its headless conversion was run); a browser other than this container's Chromium 158 and a view
  other than Dark, for what a restored slide paints; whether a One-Pager export of POLARIS² restores in LODESTAR
  2.2 or 2.4 (not run in either).

## Consequences

* A slide holds slightly fewer rows at a slightly larger label than 2.2's did (Measured) — three short texts pack
  differently from one long one. The operator saw the capacity figure before the painters were built.
* About 8 % of bars on the seeded population keep 2.2's label. On a real schedule the share depends on how many
  bars are short and crowded; it is the population's figure, not a promise.
* **A slide takes about 14 % longer to lay out than 2.2's** (Measured, approximate): about 46 ms against 41 ms a
  slide on this machine, more on the Timeline (+17.7 %) than on Compare (+11.2 %). The switch-off path was not timed
  on its own.
* **Wording left as it is in `src/` and in two tests.** Twelve places still speak 2.2's language or carry a figure off
  by 0.01, ten of them under `src/` and two under `tests/`. None changes what is drawn, and no test pins the words
  quoted here (two find a note by other words of it: `tests/reports/test_onepager_window.py:121` the Timeline note by
  "cut at it", `:552` the Compare note by "run past the date window"). An edit under `src/` makes the wheel and the nine
  installers stale (and the archive, for a file it carries), so none of the ten can be reworded without a rebuild of
  those artefacts; and the two notes are part of the layout, so a new wording has to follow the switch. The two under
  `tests/` stale nothing — the wheel is built from `src/` alone and the archive holds no test — and this correction
  leaves them only because it changes documents alone. The twelve:
  * two notes a reader sees on a windowed slide — `reports/onepager.py:3209` ("each label keeps its true finish
    date") and `reports/onepager_compare.py:1536-1537` ("every label and move keeps its true dates"); on 2.4 the true
    date may stand in a run of its own, not in the label. The docstrings above them say the same (`onepager.py:3102`,
    `onepager_compare.py:1394-1395`);
  * six comments or docstrings — `reports/onepager_links.py:267-268` (an obstacle's names are "its label, and a NEW
    / REMOVED / DUPLICATE NAME tag": silent on a bar's two date runs, which both layouts pass among the names);
    `web/static/onepager_links.js:5-6` ("bars, diamonds, ghosts, tags and their haloed labels");
    `reports/onepager.py:2140-2141` (an inside label is "white on the bar's colour": now the best of three inks);
    `reports/onepager.py:7-8` ("labelled with its name and its dates"); `web/static/lodestar_tokens.css:1` ("copied
    VERBATIM" from the design handoff: 2.4 added `--ink-darkest` and `--viz-1-contrast` … `--viz-6-contrast`);
    `reports/pptx.py:193` (white on `C55A11` "gives 4.34": the ratio is 4.3347, which rounds to 4.33);
  * two under `tests/` — `tests/reports/test_onepager_painters.py:1417` repeats the "4.34";
    `tests/lodestar/test_lodestar_py310.py:7` dates a finding to "LODESTAR 2.4, pull request 738"; the release it
    names is now this pull request's.
* **Exports pass between 2.2 and 2.4 in both directions, and the drawing is the restoring program's** (Verification,
  "Across versions"). A 2.4 deck sent to someone still on 2.2 restores there as 2.2's slide of the same lists — one
  label a bar, and on a list too long for one slide a different count of rows left off — and nothing in a file says
  which version wrote it. 2.1 does with a 2.4 export what it does with a 2.2 export. The studio's own sentence
  under **Restore a slide**, "The slide comes back as it was exported" (`web/lodestar_studio.py:1566`, unchanged), is
  exact within one version only; the README now says what happens across two.
* **A tab left open from 2.2 can draw 2.4's slide without its dates** — in P's replay; not run live (UNVERIFIED).
  Nothing guards against it: the page's scripts carry no version, and `/api/state` names none.
* **The Desktop shortcut follows the folder** (measured on Linux). ADR-0541 made it "once per archive", and the
  README said "delete it and it stays deleted": true of one place, and the README now says so. Unpacking 2.4.0
  beside 2.2 and starting it makes the shortcut again, pointing at 2.4.0, also where it had been deleted; starting
  the older one again points it back.
* **Seen in passing, the same in 2.1.0, 2.2.2 and 2.4.0:** after a Compare restore the message names the two lists
  in one order from a PowerPoint or a PDF ("April.xlsx and March.xlsx") and in the other from an Excel export
  ("March.xlsx and April.xlsx") (X). Not this release's; left as it is.
* **What LODESTAR 2.5.0 inherits on #738.** The 37 files as the same blobs; the oracle's other reading of the
  completion check (Deliberately NOT done); the wording above; a layout that already costs about 14 % more than 2.2's,
  before anything of the `.mpp` unit is drawn on the slide; and the stages' notes, which stay the only source of every
  figure this record marks carried. Its own hand-off (`docs/STATE/lodestar-2.4-build/NEXT-SESSION.md`) still described
  this close-out as unfinished at `6b60a180`, #738's head when this pull request was merged, and still prescribed the
  depth-1 fetch of the converter pin that Verification records as a trap; an older section of it still carried that
  fetch at `ddecafcb` (read 2026-12-04 05:09Z). Both are #738's to correct.
* **#738 next:** it merged `main` @ `bb33bd23` on 2026-12-04 (`e2a21b07`, pushed 04:19:56Z; the 37 files are the same
  blobs on both sides) and was retitled at 04:19:57Z as the native-`.mpp` unit, LODESTAR 2.5.0; dropping every "format
  3" reservation (ruling 9) is its own work. ADR-0554's Consequences left one sentence "For #738's LODESTAR 2.4
  README": it describes driving slack on the slide, which is the `.mpp` unit's — it goes with 2.5.0, not with this
  release.
