# ADR-0555 — LODESTAR 2.4.0: a bar's dates stand AT the bar — the start date to its left, the finish date to its right, each inside the bar's own end when the row is tight, the name alone beside them; where neither date has a place the item keeps 2.2's one label, beside the bar and never inside it; a text inside a bar takes whichever of three inks contrasts best with it; one switch restores 2.2's slide — and pull request #738 is split by the operator's ruling — v1.0.307

**Status:** Accepted · **Date:** 2026-12-03 · **Amends:** ADR-0545 (LODESTAR 2.2: an activity's ONE label
`Name (start – finish)` — now the fallback, not the rule; its milestone label, flags F2 and F3, stands) ·
**Relates:** ADR-0526 (the completion check stands beside its shape), ADR-0543 (a logic link never moves a label),
ADR-0546 / ADR-0552 (every release that changes the archive moves LODESTAR's number), ADR-0548 (the Python 3.10
floor, executed), ADR-0554 (whose Consequences left a README sentence to "#738" — see Consequences) ·
**Built on:** pull request #738 (`claude/nice-fermi-vwsjau`), stages D1 and D1c · **Ships:** LODESTAR 2.4.0, v1.0.307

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

The work was built on #738 between 2026-12-01 and 2026-12-03, in stages: a measurement of the rule's cost before any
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
6. **A text inside a bar takes the best of three inks** (flags G9, G19). 2.2 set white on every hue. Now the ink is
   whichever of three candidates has the highest WCAG 2 contrast against the bar's fill: the view's dark label ink,
   white, and a darkest-ink token that is `#000000` where the view is light (`--ink-darkest`; `reports/pptx.py`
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
    "nothing is drawn over anything else", the links' sentence@@ADR-DOCS-README@@), `docs/USER-GUIDE.md` §12c (the same
    sentences, and one saying what LODESTAR 2.4 is) and `docs/DESIGN-SYSTEM.md` §7c (the links' route and halo; rule
    (2), an item's own dates, a bar's AT the bar; rule (3), the places a date run and a label may take; rule (4), the
    data-date line; a paragraph for the inside-a-bar ink; the LODESTAR token sentence). The pages' own explainer
    sentences already follow the switch (`web/onepager_common.py::dates_at_the_bar`) and were not touched.

## The split — what was brought over, and the proof that it is exactly the dates work

Ruling 10 was carried out on a new branch from `main` @ `2fe49955`. The plan was attacked before the first file
moved (QC-3); every assumption below was tested by a command, and each survived:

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

  `main`'s own CI is green on all four.

## Measured

<!--PENDING:MEASURED-->

## Verification

<!--PENDING:VERIFICATION-->

## Deliberately NOT done

* **The oracle's reading of the completion check** (G21). `whose_pdf`'s reading — the check is its item's shape —
  puts no label nearer another item's shape on the PDF of all 648 slides; the oracle's reading puts one,
  timeline-056 item 0, a MILESTONE's 2.2 label, 7.74 pt from another diamond against 8.22 pt from its own —
  identical on `main`: pre-existing, not this release's. Bringing the oracle to G21's reading is #738's work.
* **compare-058** (the re-check's note N3): one fallback label takes a line of its own although the left has room —
  by 2.2's own rule that a side is taken only where the row ENDS with the current shape, and a ghost diamond's
  reserve ends that row 0.9 pt left of the bar. 2.2's semantics, unchanged.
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
* <!--PENDING:UNVERIFIED-->

## Consequences

* A slide holds slightly fewer rows at a slightly larger label than 2.2's did (Measured) — three short texts pack
  differently from one long one. The operator saw the capacity figure before the painters were built.
* About 8 % of bars on the seeded population keep 2.2's label. On a real schedule the share depends on how many
  bars are short and crowded; it is the population's figure, not a promise.
* <!--PENDING:CONSEQUENCES-->
* **#738 next:** it merges `main` once this lands (no conflict is expected in the 37 files — they are the same
  blobs), is retitled as the native-`.mpp` unit, LODESTAR 2.5.0, and drops every "format 3" reservation (ruling 9).
  ADR-0554's Consequences left one sentence for LODESTAR's README to "#738, which owns LODESTAR 2.4": it describes
  driving slack on the slide, which is the `.mpp` unit's — it goes with 2.5.0, not with this release.
