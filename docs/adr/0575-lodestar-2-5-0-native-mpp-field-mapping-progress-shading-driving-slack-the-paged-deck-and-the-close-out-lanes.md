# ADR-0575 — LODESTAR 2.5.0: a native .mpp with its fields mapped, the finished part of each bar shaded to its Stop date, driving slack to a target Unique ID, as many slides as the tasks need, and six close-out lanes — the unit's record, with its build contract folded in

**Status:** Accepted · **Date:** 2026-12-18 · **Pull request:** #738 (`claude/nice-fermi-vwsjau`) · **Ships:** LODESTAR
2.5.0 (`web/lodestar_shell.py` `VERSION = "2.5.0"`; `lodestar/LODESTAR.pyz` of the frozen head 419c1e0: 2,016,613 B,
60 members, sha256 `4f34c4f2e4e2b186e234f0bb6815053b8711f69e6b569e402268a35b5c55cf1b`) · package: 1.0.321, set by the
close-out (R-202 (b); `main` reads 1.0.320 on 2026-12-18; 419c1e0 still reads 1.0.320) · **Folds in:**
`docs/STATE/lodestar-2.4-build/CONTRACT.md` (the build contract, "folded into the ADR and deleted at close-out" — its
line 1; CONTRACT.md:1071-1072 "The ADR … folds this file in — every flag, what fell on each attack, every UNVERIFIED")
· **Lane ADRs:** 0569, 0570, 0571, 0572, 0573, 0574 (index below) · **Amends:** ADR-0545 (the capacity rule; block at its
head); ADR-0541 and ADR-0543 through ADR-0571 / ADR-0574 and ADR-0569 · **Extends:** ADR-0539 … ADR-0545 (LODESTAR 1.x
to 2.2), ADR-0555 (LODESTAR 2.4.0, the dates at the bar), ADR-0550 / ADR-0553 / ADR-0556 (the converter and Java path),
ADR-0554 (driving slack to two decimals), ADR-0565 / ADR-0566 / ADR-0568 (every printed sheet marked)

> **Why one ADR for the unit.** ADR-0564 decision 8 (`docs/adr/0564-…measured.md`): "One ADR per merged PR from now on";
> CONTRACT.md:1071 names "the ADR" stage F owes; R-194 found that #738 carried NO ADR over `main` — not for lanes S, X,
> C', stages A-D or JOIN either. This ADR is that record; the six lane ADRs hold the close-out lanes in full, each with
> its own "what fell", DISCLOSED LIMITS and UNVERIFIED. ADR numbers 0558, 0560, 0561 and 0562 are claimed by open POLARIS
> pull requests #748, #752, #753 and #751 (read off the API, 2026-12-18) and are not used.
>
> **How to read the evidence.** Every path below is under `docs/STATE/lodestar-2.4-build/` unless it starts with `src/`,
> `tests/`, `docs/adr/` or `lodestar/`. Rulings are the lead's (`wip/notes/session*/LEAD-RULINGS-A*.md`: L-1 … L-16 A176
> session 10, R-1 … R-26
> A177 session 11, R-27 … R-60 A178 session 12, R-61 … R-69 A179, R-70 … R-73 A180, R-74 … R-100 A181 session 15,
> R-101 … R-136 A182, R-137 … R-162 A183, R-163 … R-174 A184, R-175 … R-187 A185, R-188 … R-202 A186 session 20).
> Sessions 1-9 kept their record in `NEXT-SESSION.md` and `wip/notes/session5` … `session9/S*-lead.md`. Where a stage's
> record is thin this ADR says "recorded only in <file>". Every figure is the RETURN's or ruling's as printed; the writer
> re-checked the facts marked "(tree)" against 419c1e0 and re-ran nothing else unless it says so. That is testimony
> carried (QC-2), not a re-verification.

## 1. What LODESTAR 2.5.0 is

The operator's ask of 2026-12-01 (verbatim in Appendix A) and their 28 numbered rulings, built:

- **A native .mpp** (and MS Project XML) loads on either page; the analyst picks the swimlane Text field (Text1-Text30) and
  the include Flag field (Flag1-Flag20) on the page, and may add up to six extra fields (standard or custom); a task is
  known by its Unique ID; Compare matches two schedules by Unique ID and may mix an Excel list with a schedule (an option a
  file cannot support is HIDDEN with one plain line, ruling 15). The .mpp is converted by the vendored MPXJ — ONLY the
  converter LODESTAR was built with, its 25 files hashed before each conversion and named on the page and the console
  (ADR-0573); Java 17+ is needed for a .mpp, nothing but Python for an .xml or an Excel list.
- **The finished part of each bar is shaded** to the task's Stop date, where MS Project's own progress line ends (ruling
  24, measured on the operator's own file, R-80); a bar whose recorded work stops before that point is drawn unshaded and
  the page names it (C', below); a restored slide says its shading comes from the file (ADR-0572).
- **Driving slack to a target Unique ID** on Compare with two schedules: each drawn task's slack to the target along its
  predecessor paths, working days, two decimals, half up, equal to POLARIS's engine (G5, G23, ruling 6, ruling 17), the
  change from PRIOR signed, shown by switch and always carried in the exports (rulings 8, 11).
- **The paged deck**: as many slides as the tasks need at a readable size (labels never below 5.0 pt), no task left off
  for room, the same for an Excel list (rulings 23, 25-28); every export writes every page; the studio shows the deck a
  slide at a time; every printed sheet carries its marking (ADR-0569).
- **The close-out lanes**: P (print, ADR-0569), R (reader and record bounds, headings, drawn dates, ADR-0570), DD (the
  data date starts at the schedule's status date, ADR-0571), RS (a restored file's shading, ADR-0572), CONV (the converter
  pin, ADR-0573), the compass icon (ADR-0574); and, before them in the stage-E fix round, lanes S, X, C' and JOIN
  (recorded here, §4).
- **Not in 2.5.0, by the operator's word**: the delta basis (ruling 16, "Don't do this now", R-74), dragging bars and
  hand-added tasks (ruling 18, "LODESTAR 2.6"), drawing the work gaps (R-84 (1), "save this for later"), an .xml saved by
  MS Project itself (R-84 (4), "in the future"). §7 lists every item ruled out of 2.5.0.

## 2. The lane ADRs

| ADR | Lane | One line | Carried |
| --- | --- | --- | --- |
| ADR-0569 | P (print, LAW 1) | each slide on a sheet of its own between two strips, or ONE marked sheet that says it cannot; POLARIS's `printguard.js` served unchanged; a deck printed before its slides arrive is that one sheet; CI's `print-marking` floor 456 at 419c1e0, 485 with WP-3's tests | d02bbcb; R-199's print fix in 419c1e0 |
| ADR-0570 | R (R1-R4) | MS Project XML read as UTF-8 only; record depth / row / width / grid bounds; each Compare side headed by its own file, a duration's day named; a slide draws 0002-01-01 … 9998-12-31 only | f135412 (R1 + R2); aba695c (R3 + R4 and the last src loop) |
| ADR-0571 | DD (NUMBERS) | the data date starts at the drawn schedule's status date (Compare: CURRENT's); a typed date wins; the reversed-roles alert | 9ac9c8b |
| ADR-0572 | RS (LAW 2) | a restored slide says its shading comes from the file | 2a9e2f7 |
| ADR-0573 | CONV (LAW 2) | only the converter LODESTAR was built with converts a .mpp, and it is named | ace4c94 |
| ADR-0574 | the icon | a nautical compass, not a star (drawing A, the stated default); `--shortcut` rewrites an existing shortcut | aba695c |

## 3. The earlier stages, each with where its evidence lives

The stage plan is CONTRACT.md's ("Stage plan", folded in §9 and Appendix A). Commits are #738's, first-parent, read off
`git log origin/main..419c1e0`.

- **Stage A — the schedule core** (sessions 1-3, 2026-12-01/02): `reports/schedule_read.py` (an std-lib MSPDI reader),
  `reports/schedule_slack.py` (a replica of the engine's driving slack), `lodestar/mpp_bridge.py` (the Java bridge);
  oracles the product importer field for field, the engine minute for minute, the committed SSI goldens (D2). Built,
  attacked, fixed and re-checked three times (commits ff85d5f, b75e380, 5298a91; G13-G22 are its readings). Evidence:
  `wip/notes/A1.md`, `A2.md`, `A3.md`, `A-verify.md`, `A-verify2.md`, `V.md` (the stage-A attack's findings), `F.md`,
  `F-bridge.md`, `F-reader.md`, `F2-bridge.md`; `NEXT-SESSION.md` "Session 2" / "Session 3". The reader prototype's "0
  mismatches in 116,443 values on 29 fixtures" (assumption 1) is CONTRACT.md's; stage A's own figures are recorded only
  in those notes.
- **D1 / D1b — the dates at the bar**: split out by the operator (ruling 10) and SHIPPED as LODESTAR 2.4.0 (#744,
  ADR-0555; `main` @ bb33bd23, merged into #738 as e2a21b0). Not this unit's (CONTRACT.md D1). Evidence of its build:
  `wip/notes/D1-*.md`, `D1b-*.md`, `D1c-*.md`, `closeout-744/`.
- **R10** (session 5): the bridge refuses by name when the working folder is gone; the unit named 2.5 (0c43192).
- **Stage B — B0 … B11 and G51** (sessions 5-7, 2026-12-04): B0 pinned an Excel list's record and six exports to the
  RELEASED programs (f029700); B1 the model (62bb8c5); B2 a schedule becomes the document (495392e); B3 a file-marked
  milestone at its finish (a957f0c); B4 the record, format 4 (e5f8725, dee654a); B5 a deck that lost its record comes
  back as the schedule it was (b7a2c58); B6 the tables' slack columns and extras (cdd083c, 85a6359); B7 / B7b one
  conversion at a time, never a Java from the working folder (fc0fb8c, b239747); B8 intake sniffs and caps (a281479,
  f9bbc3e); B9 the actions (24e70cb, 1b59ed7); B10 bounds — four schedules, task and element caps (f508df1, c912b3e); B11
  the words (9c7c25f); G51 task 0 left out (2e995b5). Evidence: `wip/notes/session5/` (B0-B3, B7, the plan, `attack/`,
  `probes/`), `session6/` (B4-B11 briefs and `*-verify.md`), `session7/` (B7b, B10fix, B11fix, `maps/`, `plan/`); the
  plan `wip/notes/session5/plan/` (STAGE-B-PLAN, its attacks SK1 / SK2 and REVISION, per CONTRACT.md :880-896).
- **Stage C — the studio** (sessions 7-8, 2026-12-04/05): the core (ced1bfd: a schedule's fields and the target chosen
  by plain forms) and groups 1-5 (0739926, 2a174f9, 4425f07, 254ea1f, ab48e3e); "STAGE C IS BUILT BUT FOR RULING 16"
  (`wip/notes/session8/S8-lead.md` :379). R-L1 (no per-session key; the GET routes; the target picker narrowed) was ruled
  first (CONTRACT.md :785-810). Evidence: `session7/plan/` (STAGE-C-PLAN), `session7/maps/`, `session8/` (Ccore.md, wave1,
  wave2, workflows, TEST-BUILD.md — the operator's first test build of 2026-12-05).
- **Stage D2 — progress, extras and slack on the slide, and the paged deck** (sessions 9-13, 2026-12-06 … 09), built in
  groups after the operator's answers of 2026-12-05 (rulings 19-28) and a reconciled plan (`session9/planR/`): G1 the
  finished part (D2a), the deck oracle (P0), the done tones (D2t) (e3c2e81); G2 the deck (Pa), the progress oracle (D2b),
  the finished part in both exports (D2c) (5243514); G3 every export writes every page (Px), the screen draws the
  finished part (D2p) (d20f393); G4 the studio shows the deck a slide at a time (Pb), POLARIS²'s page lays out the deck
  (Pq) (584fba9); G5a one home for the slides' source line (Ps) (7c0fed1, cd05350); G5 POLARIS²'s pages page the deck and
  print one marked sheet per slide (Pj), LODESTAR's page says what the slide draws (D2e) (e60ccf4); G6 the deck render
  judge across both programs (Pe, tests only) (24dd5a9). Evidence: `session10/notes/` (D2a, D2t, P0), `session11/notes/`
  (D2b, D2c, D2p, Pa, Px, the G2 / G3 joins), `session12/` (G4, Ps, G5, `STAGE-E-G5.md`, `RULES-AUDIT-2026-12-08.md`),
  `session13/` (G6 / Pe), with R-1 … R-73.
- **Merges of `main` into #738** carried POLARIS's print work in: #756 (ADR-0565, 83b5637), #757 (ADR-0566, the print
  guard, 8bdeb67 with the deck guard tests 811be59), #758 (ADR-0567), the print hotfix (ADR-0568, 13054b3), #760 (the
  mypy 2.5.0 fix, 8771201). Each was a merge commit; #738 was never rebased (ADR-0564).
- **Stage E — the whole-unit re-check** (session 15, 2026-12-10): a work-list of 2,516 inventory lines -> 2,371 canonical
  entries (`wip/notes/session15/worklist/STAGE-E-WORKLIST.md`, `worklist.json`), attacked twice and folded
  (`ATTACK-plan.md`, `ATTACK-complete.md`, `FOLD.md`); ONE Fable verifier per check area E-01 … E-21, a second Fable
  verifier on each PRODUCT finding (R-76). **R-91: "21 of 21 areas, 335 lines (26 Fable agents, 9.2 M tokens) … 306 HOLD
  · 11 FAIL · 9 MOOT · 9 UNVERIFIED. PRODUCT findings: NINE"** — LAW 1: E-04-F1, E-07-F1, E-08-F1, E-14-F1, E-14-F2; LAW 2:
  R-80 (shading across a recorded no-work period), E-08-F2, E-11-F1, E-11-F2. R-48's three named items closed: the slack
  numbers on the real pair RIGHT (target 5603: 186 rows, 0 off the engine; every task as target 211,513 values, 0
  differences; against SSI's exports PRIOR 783 of 783, CURRENT 782 of 783 — the one is the product's own A0923-IMP-010);
  ZF-09 RIGHT (E-12, 18 of 18); ruling 16 not in 2.5.0. Evidence: `session15/verify/E-*-v1*`, `E-*-v2*`. The nine
  PRODUCT findings went to the fix-round lanes S, P, X, R, DD and C' (R-89, R-91).

## 4. The fix-round lanes recorded here (S, X, C', JOIN) and the last src loop

- **Lane S — server, start-up, restore (LAW 1)**, carried with X as c0ecd6b (+89e791a, 10b8852), R-115: E-07-F1 (a page
  of another origin took the state and an export, and a WebSocket handshake), E-07-T1 (the listening address pinned),
  E-08-F1 (tools — `gio`, `xdg-open`, the browser opener — looked up by the bridge's own PATH rule, never the working
  folder; on win32 `os.startfile` itself, never the bare-name fallback, R-98), E-14-F1 (a record's data date read before
  the session is touched), E-14-F2 (the restore's sentence on the landed page), E-06-F1; a restore may RAISE the marking,
  never lower it (the operator, R-105); a marking the reader cannot read, or none, is CUI (R-98, R-103); every date read
  from a record is yyyy-mm-dd on every interpreter (R-94). Verifiers: LS-V1 (Fable), LS-V2 (Fable second, R-110: one
  PRODUCT + six LAW 1 survivors fixed), RV2 59 of 59 mutants red (R-115). Evidence: `session15/lanes/LS.md`,
  `session16/lanes/LS.md`, `session16/verify/LS-*`. N6 settled by measurement: LODESTAR's process opened one socket,
  bound 127.0.0.1, 0 connect() calls over 18 starts (R-98).
- **Lane X — exports follow the session's marking (LAW 1; the operator's R-77 answer 2)**: `render_xlsx(tableset, *,
  marking=None)` — `None` writes ADR-0113's bytes, so every CUI workbook is unchanged and a caller that forgets
  over-marks; an UNCLASSIFIED session's workbook header / footer carry the session's sentence (R-92). Never carried before
  lane S (its over-marking masked S's restore bug, R-97). Verifiers LX-V1 / LX-V2 (Fable), R-108. Evidence:
  `session15/lanes/LX.md`, `session16/lanes/LX.md`, `session16/verify/LX-*`. **A POLARIS behaviour change** (below).
- **Lane C' — a bar whose recorded work stops before its done point is drawn unshaded (LAW 2; R-80, R-83, R-84 (1),
  R-86, R-90)**: the reader learns each task's worked segments (`SchedTask.segments`, `segments_withheld`, R-85); the
  rule (R-90 1, restated on what is DRAWN; R-99: a hole is a gap when ALL the working time of some day of the task's own
  calendar lies inside it; R-114: a pause is judged only on a calendar of an ALLOWED shape, every other shape WITHHOLDS);
  the studio page names the drawn treated bars, never the slide (R-90 2-3). Built S0 + S1 + C2A; verifiers SPL-V1 / SPL-V2
  (Fable), re-verifies; carried 22614e1 (R-127, R-129); the operator's own file probed by C-OPFILE: the four unshaded,
  the four shaded as before. **Who read what (R-127):** the lead read the web side whole; `schedule_read.py`'s 1,162-line
  reader diff was read whole by two Fable verifiers and four Opus re-verifiers, NOT line by line by the lead. Evidence:
  `session15/splits/` (DESIGN-v2, maps M1-M4, attacks PA1-PA3), `session16/lanes/SPL.md`, `session16/verify/SPL-*`,
  `session15/operator-probe/` (PROBE, CHECK, splitprobe.txt). The operator's early test build: `session16/test-build/`
  (R-130).
- **Lane JOIN — one ink rule for the printed strips (R-149, R-151, R-152)**: `main`'s print hotfix (rule B) met #738's deck
  strips (32 deck print tests red on CI, R-149); `static/base.css` (POLARIS's) gained ONE shared rule
  `body>.cui-banner,.cui-banner.op-print-mark{color:#000!important;background:#fff!important;border:0!important;
  box-shadow:none!important}` so the One-Pager deck's strips print in the page banner's ink, black on white, every theme
  (3af3cf2). JOIN-RV (Opus): m1 -> the same 24 deck tests red by name; screen 0 CSS-caused differences (3 pages x 4 themes
  x 4 states); the real dialog 84 of 84 strips black on white over 19 runs. The bottom strip prints 1 px shorter (the
  theme's border removed). WP-2 added the positive witness JOIN-1 (`test_the_bars_print_black_on_white_in_every_theme`).
  Evidence: `session17/lanes/JOIN.md`, `session16/verify/JOIN-*`. **A POLARIS print change** (below).
- **The last src loop before the byte freeze (R-195 … R-198; SRC-FIX Opus, SRC-RV Fable; RVT-FIX Sonnet, RVT-RV Opus)**:
  - R34-V2's P1, P2, X1 and X2 (as re-ruled) — ADR-0570.
  - **E-10-F1 (NUMBERS, pre-existing): `shade_shows` decides "whole days, half up" exactly.** It decided on a float
    product, so an exact decimal tie fell a day low (part 0.58 of 25 days, cut at day 14: no span, no legend entry; WP2-A
    / WP2-RV: red on T and on the archive). Reach: a part off the k / days grid = a hand-edited record. Ruled BUILD (R-195:
    the docstring, the ruling — L-16, A176 — and the tests' own oracle all said half up) with the REQUIRED proof that no on-grid
    decision moves. Built: `(Decimal(repr(part)) * days).to_integral_value(ROUND_HALF_UP) > cut` (tree: onepager.py
    :3374) — a part is what `repr` writes, so its decimal is exact; `Fraction(0.58)` would be the binary value and still a
    day low (mutant mF2). **Proof (SRC-FIX): every bar 1..2,000 days, every k, every cut: 2,670,668,000 decisions compared,
    differ = 0**; the real `shade_shows` of T0 and T over days 1..250: 5,334,250 decisions, digest `c2749a29bd5031e0…` on
    BOTH; 5,200 exact two-decimal ties: NEW == hand half-up on all, OLD a day low on 100. **SRC-RV (independent):**
    9,018,011,000 decisions over bars 1..3,000, old != new 0, new != exact oracle 0; off-grid ties T 0 wrong of 6,083,388,
    TB 1,497 wrong. **RVT (R-199):** SRC-RV's T-1 — a mutant rounding the part to three places survived every test (the
    witnesses used bars of 3-25 days; 34 tasks of the Large Test File family are long enough to move, up to Large Test
    File2's UID 7376, 2,762 days) — now red by name; T-2 (a one-decimal day suffix) and T-3 (note order) likewise.
  - **Two DISPLAYED sentences changed (default words, the operator's to change)**: E-12-F4, under a date window only — the
    K-slides sentence "… every row of the list is drawn once." becomes "… every row of the list not wholly outside the
    date window is drawn once." (and "every flagged task …", "every compared row / task …"); E-13-X1, the Timeline
    workbook's Notes (POLARIS-shared) — "date window A to B: N item(s) wholly outside it left off the slide and this
    workbook" becomes "… left off the slide and off this workbook's One-Pager items table — each is named below". With no
    window the bytes are unchanged. SRC-RV's LAW 2 run: every difference over 3,456 pairs is ONLY a ruled wording; with a
    window that leaves nothing off the workbook says "0 item(s) … — each is named below" (X-1, disclosed). Three tests
    re-pinned BY NAME, the old line kept as a comment (LEAD NOTES).
  - Text made true (comments / docstrings, AST equal): E-08-T3's bridge comment, E-09-F1's "to its sixth digit"
    (`_shading`, `OnePagerItem`), the subtitle docstring's re-wrap. E-07-F3 and E-14-F6 were MOOT on the tree (lane S had
    already made them true).
  - STOPPED to the lead and ruled (R-197): D's label half — keep the build, G34 stays; E-08-T3's DISPLAYED refusal — NOT
    changed in 2.5.0 (it refuses, the safe direction), follow-up, disclosed (ADR-0573 (g)); E-21-T1's rail words ("1 · The
    list", "Clear list", "Compare two lists" said of any slot) — the earlier L-d ruling stands, not changed (R-194 had
    over-included them).
- **The freeze and the hand-over**: the freeze candidate aba695c (R3 + R4, the icon, the last loop, WP-2's tests,
  VERSION 2.5.0, pushed 10:17Z; LODESTAR.pyz 2,014,061 B; local gate 6,999 passed, 2 failed (this image's pdfdetach), 3
  skipped, R-197) -> CI's red print witness diagnosed as a real short print (R-199) -> 96097ce (tests) -> 419c1e0, THE
  FROZEN HEAD (R-201). The operator chose "A" (finish the print fix, then cut) when asked "Is this stuck in a loop?"
  (R-200). The hand-over zip `session20/test-build/LODESTAR-2.5.0.zip` holds the frozen archive byte for byte and `mpxj/`
  (the 28 tracked files of tools/mpxj), handed at the operator's word ("Yes, hand me the zip and PowerShell steps now",
  ~16:25Z) while CI on 419c1e0 was still running (`session20/test-build/TEST-BUILD.md`).

## 5. POLARIS² behaviour changes that ride #738 (POLARIS is otherwise paused, R-142)

1. **Lane X** — `web/app.py` `_export_response` hands the session's marking to `render_xlsx`: every POLARIS workbook
   exported in an UNCLASSIFIED session changes its printed header and footer; a CUI session's bytes are unchanged
   (ADR-0113's words stand). (R-89 named the .docx beside the workbook; #738 does not change `reports/docx.py` —
   `git diff origin/main 419c1e0` holds no line of it.)
2. **Lane JOIN** — `static/base.css`: the One-Pager deck's strips and the page banner print from one rule, black on white,
   every theme; the bottom strip 1 px shorter.
3. **Lane R, R4** — through FOUR shared modules (`reports/onepager.py`, `reports/onepager_risks.py`,
   `web/onepager_actions.py`, `reports/session_payload.py`; R-193 X2, measured by `sys.modules` after importing
   `web.app`): a list / risk row dated outside 0002-01-01 … 9998-12-31 is skipped by name, a typed data date or window
   outside it refused, a record's data date outside it refused (ADR-0570). R1 + R2's record bounds and fixed refusal
   words reach POLARIS's One-Pager restore and list readers (same modules).
4. **The last src loop** — `_read_sheet` (a skipped row keeps no "how it is drawn" note); E-13-X1's Timeline workbook
   Notes sentence; E-12-F4's K-slides sentence under a window; `shade_shows` (exact half up — on POLARIS² it decides only
   for a done part a restored record carries; UNVERIFIED on POLARIS's own pages: driven at LODESTAR's doors only).
5. **Stage D2 (G4, G5, G6)** — POLARIS²'s One-Pager pages lay out the deck, show it a slide at a time and print one marked
   sheet per slide (Pq, Pj), and carry the slides' source line (Ps); the paged deck replaces "left off the slide, named
   below" there too (ADR-0545's amendment).
6. **Lane DD** edits shared modules but POLARIS² never holds a status date: no change measured (ADR-0571).
The POLARIS items deferred to after 2.5.0 are in §7.

## 6. What fell — the attacks and the lead's own errors (QC-3)

The per-lane falls are in each lane ADR. CONTRACT.md recorded the earlier ones; folded here by pointer:
- **The contract's first attack (v1, 2026-12-02)**: G29 REFUTED (rows written as v1 ruled came back as FABRICATED items
  through `list_from_record`: "January 2027" read as a month; v1's proof population was empty — `guess_mapping` selects
  nothing on 29 of 29 fixtures); G23-G37 each re-ruled; the attack's own claim about the SSI goldens fell (795
  fractional values meet the two decimals). CONTRACT.md :811-852.
- **The rulings and maps of 2026-12-04**: G23's comparator, G28, G34, G24's format 3, "one pull request"; G25's one-key
  mutant; G29's "verbatim, untrimmed" and "10,763 task names"; G31's UTF-16 file (READ and garbled, not refused) and
  "9.7 MB -> 23.8 MB"; G33's red-first pair green today; G34's complete column; G36 (MPXJ's XML not deterministic:
  `<CurrentDate>`). CONTRACT.md :853-879.
- **The stage-B plan's attack (SK1 / SK2, 21 findings, 21 accepted)**: CONTRACT.md :880-896, `wip/notes/session5/plan/`.
- **Stage D2 / G1-G6**: R-6 … R-26 (oracles out of date while the product stood: R-6, R-7, R-16; R-9's time bound fell at
  its source; R-20 "the test's clock measures the product" fell), R-56 (the A/B replay of ADR-0564's gate FELL: Opus,
  blind, found 0 of the 2 PRODUCT defects Fable's Pj-v1 found — the first verifier stays on the strongest model).
- **Stage E / C'**: R-90 (three of the lead's own premises for "says so" FELL: one seam feeds every painter; the record
  keeps the why; `doc.notes`); R-99 (the rule's arithmetic and its oracle's generator shared one blind spot: a whole-day
  stop between 08:00 and 17:00 stamps — QC-1's own warning, an oracle not independent of the rule); R-102 … R-124 (a
  calendar shape the reader does not read: "stop chasing shapes", R-114).
- **THE LEAD'S OWN ERRORS, recorded where they happened**: R-133 (a refutation from the wrong version: R-132's story was
  right, R-135); R-189 (an equivalence ruled from one byte-identical pair — refuted by DD-V2, R-192); R-190 (a whole round
  re-run while the predecessor's container was alive: about 2.1 M subagent tokens of duplicate work; RULE: read the
  predecessor's session status and fetch once more before re-running its in-flight work); R-191 (the lead changed the
  repository under its own running gate: its `git fetch --depth 1` made 163d1942 a graft boundary and three converter-pin
  guard tests went red in lane P's carry-in gate — the guard was right, the instrument had been changed; `--depth 2`);
  R-193 (the same class again: a `git reset` under a running gate, DD's first local gate void; and the card's "applies
  with -3" was only `--check`); R-196 (R-195 ruled from a RETURN still being written;
  RULE: a RETURN is read only after its agent's notification); R-198 -> R-199 (a refutation by renderer CPU throttling,
  which cannot slow the in-process server — the check could not refute the claim). Also R-183's slip ("Green on Friday";
  2026-12-12 was a Saturday) corrected in the merge.

## 7. Ruled OUT of 2.5.0 — the follow-up list (each disclosed where it bites)

- **By R-194** (none a regression of 2.5, each reachable only through a crafted file or cosmetic, each a src change that
  would cost a verify loop and a re-cut; the operator's priority was the working program first): OLD-1 (R-110 H2: a
  register cell's render quadratic, 32,767 characters 71 s); OLD-2 (R-110 P1: a POST with neither fetch metadata nor
  Origin switches the marking — A182's ruling stands); OLD-3 (R-96: an unreadable record window restores with no window
  and no word); OLD-4 (R-93 N4: a record's data date that is a JSON number means the computer's date); OLD-5 (R-93 N3: the
  risks upload answers 500 on a 400-digit figure — measured first in the follow-up); OLD-7 + E-16-T1 ("1 items" / "1
  rows" / "1 swimlanes": seen on the hand-over, "1 swimlanes, 0 milestones and 18 activities"); OLD-9 (a one-slide list on
  screens wider than ~1436 px); R-7 (a record KEY echoed, 20 characters); R-8 (a workbook row of 4,301+ digits or a
  non-ASCII digit -> HTTP 500 at three doors); R-9 (a Compare record's file order depends on the carrier); R-10 (a
  3,000-deep alt text restores 3 of 4 items with no word); R34-4 (`today_or`) and `left_off_block` (dead code); P-7 (a
  138-character CSS comment line); X-2 (a README limit: one LODESTAR per temporary folder when clocks differ).
- **By R-197**: E-08-T3's displayed refusal (ADR-0573 (g)); E-21-T1's rail words stay by the earlier L-d ruling.
- **By the operator**: ruling 16 (the delta basis, R-74); ruling 18 (drag / hand-added items, 2.6); the work gaps drawn
  (R-84 (1)); an .xml saved by MS Project itself (R-84 (4)); the Spanish banner "Clasificada" (R-77 Q5, its own POLARIS PR
  after 2.5.0); a per-session key (R-L1 (1), offered as a unit of its own).
- **POLARIS items after 2.5.0** (R-142, R-156, R-157, R-182): the installed POLARIS runs the July converter (no work
  records) and its Java lookup trusts `JAVA_HOME` without asking its version; `tools/mpxj/setup.sh` / `setup.ps1` compile
  without `--release 17`; POLARIS's print guard has no position force; the CP audit (session19/CP-AUDIT/PLAN-APPROVED.md)
  only after the operator types "GO", in a new session (R-186). **The product's UTF-16 defect (CONTRACT.md 3a, G46 a)**:
  POLARIS²'s MSPDI importer reads a UTF-16 file with NO mark and garbles its non-ASCII text — RE-RUN by this ADR's writer
  on 419c1e0 (`importers.mspdi.parse_mspdi`, `tests/fixtures/mspdi/commercial_construction.xml` with its first task named
  "Café", re-encoded): UTF-8 -> "Café" (the control), UTF-16-LE with no mark -> "Caf뿯½", READ without a word; LODESTAR's
  own reader refuses the same bytes by name ("The file's bytes are not UTF-8 text …", R1). POLARIS's open PR #748
  (ADR-0558, "an MSPDI file's text is established from its bytes or refused by name") is in the frozen POLARIS queue.
- **The stage-E backlog** (TEETH / TEXT, tests only): `session20/stageF/STAGE-E-BACKLOG.md` and EF-SCOPE.md B-TEETH-OTHER,
  taken by WP-3 before the merge (no archive byte; WP3-RETURN: 0 PRODUCT) — PRT-V's T1-T8 (ADR-0569 limit 12) and RVT-RV's
  X-a / X-b / X-c among them. WP-3 DEFERRED two rows to the follow-up: P-5's s1 / s2 / s5 / g4a-d (UNVERIFIED, ADR-0569
  limit 13) and E-20-F2 (the swap bound; it needs the lead's bound on NUM-038 — the page it lands on measured 5.1-5.9 s
  against the standing 5.0 s).
- **By R-202 (a): DELIVERY-PROBE's two PRODUCT findings on the hand-over, both pre-existing, are OUT of 2.5.0 and
  DISCLOSED as known issues** — told to the operator with the hand-over (TEST-BUILD.md), who took the build with them
  listed: (1) a data date TYPED digit by digit commits a date the person never typed (measured the same on `main`'s
  released 2.4.0; workaround: the calendar button or the slider; the operator's next-build request asks for the fix;
  ADR-0571 limit 8); (2) a list cell's year 0002-0099 is drawn with an m/d/yy label that reads like 20yy, and "3/28/0026"
  is read as 2026 with no word — the released 2.4.0 does the same for all three spellings (WP-4: "1/15/0099" -> 2099;
  WP4-V: the ISO / "Mar 28 0026" cells read as year 26 and labelled "3/28/26" on 2.4.0; ADR-0570 limit 14).
- **Not placed by a ruling**: DELIVERY-PROBE's TEXT 3 — the stopped page names launchers the hand-over does not contain
  ("LODESTAR.bat, LODESTAR.command, or sh lodestar.sh"; tree: `lodestar_shell.py` :380-381, an archive member, so
  frozen); and its NOTES 7 / 8 — the hand-over zip carries no README (its Windows / .lnk steps reach the operator only if
  sent), and the workbooks download under one fixed name per page ("one-pager-list.xlsx" / "one-pager-compare.xlsx")
  while the PowerPoint and PDF are named after the slide title. Follow-up items unless the lead rules otherwise.

## 8. The work-list lines never re-checked one by one — counted

`wip/notes/session15/worklist/worklist.json` `counts` (read and recomputed by this ADR's writer): 2,516 raw lines, 2,371
canonical entries; by status open 1,506, merged 458, closed 225, awaits-operator 112 (ruling 16's list, closed by R-74:
"not in 2.5.0"), superseded 70. Of the 1,506 OPEN:
- **335 were re-checked** by stage E's 21 areas (R-91): NUM 200 + LAW1 135 (the areas' `entries`, recomputed: 335).
- **69 ride two areas as R-48's named items** — SLACK 34 (area E-11: "the slack numbers on the real pair") and ZF09 35
  (area E-12) — both found RIGHT (R-91), not ruled line by line.
- **1,102 were NEVER re-checked one by one**: ATTACK 306, UNVER 282, BACKLOG 242, RECORD 134, STAGEF 132 (= 1,096), plus 6
  NUM lines filed in the STAGEF list (its 138 entries = STAGEF 132 + NUM 6). Some were taken up later by lanes or by stage
  F (EF-SCOPE.md traces several: STAGEF-002 / -016 / -020 / -026 / -041 to the README, the S / P / R lanes' items); that
  tracing is NOT a re-check of the list and this ADR does not count it as one. They are CARRIED, unverified, in the
  work-list itself, which stays in the branch's notes.

## 9. The build contract, folded (CONTRACT.md: D1-D7, G1-G51, R-L1)

**Design (CONTRACT.md "Design")**: D1 shipped as 2.4.0. D2 the schedule core (stage A). D3 the document carries its
schedule (`OnePagerItem.percent / shape / extras`; `OnePagerDoc.schedule / mapping / slack / derived / extra_fields /
left_out / schedule_digest`, each defaulting to "draws nothing", so an Excel list's world is unchanged). D4 the record,
format 4: written exactly when a list is schedule-derived; readers take formats 1, 2 and 4 and refuse every other number,
3 included; an Excel list's record stays byte-equal to 2.2's. D5 the studio (the doors take .xlsx / .mpp / .xml decided
by the BYTES; the schedule card; Compare's driving-slack section; options a file cannot support hidden with one line,
ruling 15). D6 progress, extras and slack on the slide (the legend's "Shaded: % complete" became "Shaded: work done
through the Stop date", ruling 24; WP-2's E-10-F3 witness pins it). D7 LAW 1: the bridge's private temporary folder,
removed on every path; no network; error messages carry no content.

**The readings taken as flags** — CONTRACT.md's text is the record of each; this index says which the operator RULED and
which later lanes CHANGED. None was re-checked line by line against 419c1e0 by this ADR's writer: stage E's 21 areas
checked the NUMBERS / LAW 1 lines built from them (R-91).

| Flag | Reading (CONTRACT.md) | Status at 2.5.0 |
| --- | --- | --- |
| G1-G3, G12, G19-G21 | the dates at the bar (D1) | shipped with 2.4.0 (#744) |
| G2 | an item with no room keeps one label `Name (start – finish)` beside the bar | the operator's ruling 5 |
| G4, G28, G42 | a file-marked Milestone is drawn at its FINISH; a Summary also marked Milestone is a milestone | ruling 7; built B3 |
| G5, G13, G23, G34, G40 | driving slack: the engine's default, two decimals half up, refusal kinds, identical copies of the pair's state, 0.00 never −0.00, columns and signs | rulings 6, 8, 11, 17; built B4 / B6 / C; stage E: RIGHT on the real pair (R-91) |
| G6, G16 | a .mpp needs Java 17+ and an `mpxj` folder beside LODESTAR (or a checkout / POLARIS² install) | NARROWED by lane CONV: only the converter LODESTAR was built with (ADR-0573) |
| G7, G35, G49, G50, G51 | only selected fields leave; left-out tasks by count and Unique ID; an undrawn target's name never leaves; flagged tasks left off by window leave as today; task 0 left out | rulings 3, 11, 12, 13, 14 (G35's duration extras keep 2 decimals: a NAMED Law-2 exception, 1.88 against the product's 1.9) |
| G8 | % complete shaded on bars, CURRENT only | changed by ruling 24 (to the Stop date) and C' (stops) |
| G9, G19 | contrast ink inside a bar (three candidates) | shipped with 2.4.0 |
| G10 | the record carries the drawn rows, never the logic network | built B4 |
| G11 | the .mpp controls are LODESTAR's; POLARIS²'s One-Pager pages gain none | holds |
| G14 | LODESTAR reads exactly what POLARIS² reads, refusing more where it must | holds; R1 refuses more (non-UTF-8, ADR-0570) |
| G15, G17, G22, G33, G47 | Java pins refused by name; a stopped LODESTAR's folders; every link judged; the stopped page names what is left | built stage A / B7; ADR-0550 / 0553 |
| G18 | every day figure half up to 0.01 | holds |
| G24-G27, G29, G44, G45 | format 4; RECORD_2_2 pinned to the released programs; the Excel carrier; a deck that lost its record; the positional reader | built B0 / B4 / B5 |
| G30, G48 | no sentence about a schedule cites a sheet column or "row N" | built B11 |
| G31, G46 | intake sniffs the bytes; caps; one schedule upload at a time; UTF-16 with no mark refused by the sniff | built B8; R1 now refuses every non-UTF-8 MS Project XML (ADR-0570) |
| G32 | LODESTAR's own words invite .mpp / .xml; POLARIS²'s stay Excel-only | built B11 |
| G36 | the schedule interned by digest, at most four alive, the digest never exported | built B10 |
| G37 | the custom part's `format="1"` is the PART's | holds |
| G38, G39, G41 | what leaves with "show driving slack" off; with no target; a one-day task's two dates | ruling 12 (defaults) |
| G43 | `ADDED_2_5`, a tuple of its own | built D2 |
| R-L1 | no per-session key; no standing list of task names served; the exposure named in plain words | ruled by the lead 2026-12-04; the README's "serves its pages only to this computer's own browser" (false since 2.2.1; EF-SCOPE STAGEF-041; still in `lodestar/README.md` at 419c1e0) is replaced in this pull request by WP-4 with the exposure in plain words (WP4-RETURN, probe P8) |

**The QC-3 assumptions (CONTRACT.md :1076-1090), their status at 2.5.0**: 1 the std-lib slack replica matches the engine
— stage E: 211,513 values, 0 differences (R-91); 2 MPXJ carries Text / Flag definitions with aliases — executed; 3 the
archive runs on Python 3.10 — CI's `lodestar-py310` job, 3 platforms; 4 a conversion is quick and bounded — executed; 5 a
document that carries its schedule keeps swap / undo / cache — executed, built; 6 / 7 D1's, shipped with 2.4.0; 8 the
released readers refuse a real format-4 export by name — RUN by WP-4 on the released 2.2.1, 2.2.2 and 2.4.0 archives
(identical in all three: a schedule export refused by name, "the record is format 4; this program reads formats 1 and
2"; WP4-RETURN) and written into the README (EF-SCOPE STAGEF-007 / -008); 9 a 23 MB MSPDI within time and memory — executed; 10 CI has Java
17+ — the `browser` and `print-marking` jobs carry a JDK step (ADR-0569); 11 the slack comparator — executed (G23).

## 10. UNVERIFIED (carried from CONTRACT.md and added since)

- Microsoft Project's own "Save As XML": every MSPDI in the corpus was written by MPXJ, none by MS Project (the operator
  does not load one today, R-84 (4)). A second slot's mapping reused by field ID, for MS Project's own XML (G35).
- Windows and macOS: Java discovery, the no-console flag, temporary-folder removal, the output watch and the folders named
  at exit (G47), the `.lnk` and its icon (ADR-0574), the browser opener and `py` / `powershell` look-ups under lane S's
  rule, macOS 3.10's `osascript` by bare name (OLD-6) — executed on Linux only, except what the operator's own Windows
  runs showed: the converter named and the Large Test File deck right in real PowerPoint (R-158, R-159), the same port on
  a quick restart (CONTRACT.md's port note beside rulings 25-27), the opener and the translate opt-out (R-131).
- Real PowerPoint and Acrobat on this unit's exports beyond the operator's one deck (R-159); real Calibri.
- Whether SSI floors a negative sub-day slack as the engine does (ADR-0306's standing ask); ADR-0554's figures (3,163 of
  3,181 rows agree; 11 exact half-hundredths round the other way; 7 differ in the minutes) — testimony, not re-run;
  target 5603 against SSI or MS Project (no export of it exists, R-91).
- Memory and caps at their limits beyond B8 / B10's measurements (CONTRACT.md :1101-1117).
- MPXJ beyond the two ProgID alterations tried; real .doc, .ppt and .msg files (G46 e); MPP8 / 9 / 12 files (ADR-0573).
- Where the product's five views place a milestone ON SCREEN (G28); MS Project's own default milestone bar style.
- Real Firefox / Safari / Chrome and Edge stable prints; a real printer. Local browser checks ran Chromium 158.0.8127.88;
  CI runs Chrome for Testing 160.0.8195.19 under playwright 1.66.0 (ADR-0569).
- The operator's own files: no tracked Large Test File carries their Text4 / Flag13 (DELIVERY-PROBE); their test is the
  first run of 2.5.0 on them.
- The full suite on the frozen head: CI on 419c1e0 had 7 of 11 check runs green and 4 running when this was written
  (2026-12-18 16:27Z), and 9 of 11 green with `test (3.11)` / `test (3.13)` running at 17:26Z (the ADRs' verifier's
  read of the check-runs API); CI's final word is read off the pull request. WP-3's and WP-4's changes ride the next push
  and have not run on CI.
- The operator's test of the hand-over: its result is the operator's own word, read in the session record (the lead
  asked for an explicit pass / fail before the merge, `session20/NEXT-BUILD-REQUEST.md`), not here.

## 11. How the build was verified — ADR-0564's routing, as actually run

| Phase | Lead (model) | Builders | First verifier | Second verifier | Where it fell short of ADR-0564 |
| --- | --- | --- | --- | --- | --- |
| Stage A, B, C (sessions 1-8) | the strongest available (ADR-0240; CONTRACT.md :1134) | per briefs in `session5`-`session8` | per stage `*-verify.md` | — | ADR-0564 (2026-12-08) post-dates them; their NUMBERS / LAW 1 lines were re-checked by Fable in stage E (R-75) |
| D2 / G1-G6 (sessions 9-14) | not on Fable, by the rulings files' own headers: A176 "the lead NOT on Fable", A177 / A178 "lead on Opus, NOT Fable" (R-49: one turn "the lead on Fable"), A179 / A180 Opus 5.5; session 9's lead not on Fable (S9-lead :5); Fable's week spent 2026-12-08 ~07:20Z (R-54) | per the G briefs | Fable where its week allowed | one independent second check per stage (R-41) | every NUMBERS / LAW 1 line held for stage E's Fable re-check (R-48, R-75); R-56's A/B replay kept the first verifier on the strongest model |
| Stage E (session 15) | Fable 5.2 (A181) | — | 21 Fable verifiers | Fable on each PRODUCT (R-76) | met |
| Lanes S, X, C' (sessions 15-16) | Fable 5.2 (A181, A182), then Opus 5.5 from ~00:28Z 2026-12-11 (R-107) | Opus | Fable | Fable (LS-V2, LX-V2, SPL-V2) | the POLARIS hotfix's second verifier ran on Opus (R-128) |
| CONV, RS, JOIN (session 17) | Opus 5.5 (A183) | Opus | **Opus** (Fable spent until 2026-12-17 05:00Z) | CONV-V2 **Opus**; RS none | Fable first / second verifier NOT met (ADR-0572 / 0573 say so) |
| Lane P (sessions 18-20) | Opus 5.5 (A184, A185); A186 served Fable 5.2 | Opus (P-B, P-FIX3); Sonnet fixers | P-V1 **Opus** (Fable spent) | P-V2 Fable | first verifier not on Fable |
| R1 + R2, DD, icon (session 19-20) | Opus 5.5 (A185); A186 served Fable 5.2 (R-188) | Opus | R12-V1 / DD-V1 Fable; ICON-V Opus (not LAW 1 / NUMBERS, R-187) | R12-V2 x 2 / DD-V2 Fable | met |
| R3 + R4 and the last src loop (session 20) | A186 (Fable 5.2 served) | Opus (R34-B, SRC-FIX); Sonnet fixers (R34-FIX1, RVT-FIX) | R34-V1 Fable | R34-V2 Fable; SRC-RV Fable (re-verify of a src fix) | met |
| PRT (R-199) | A186 | PRT-B Opus | PRT-V Fable | none: the lead's stopping rule (R-200) | the second verifier not run before the cut; PRT-V's TEETH go to WP-3 before the merge |
| WP-2 (stage E's LAW / NUMBERS teeth) | A186 | WP2-A / WP2-B Sonnet | WP2-RV Opus | — | tests only; its PRODUCT (E-10-F1) went to SRC-FIX / SRC-RV (Fable) |

CI per carry-in (read off the check-runs API by the lead, as ruled): d02bbcb 12 of 12 (R-192); f135412 12 of 12 (R-193);
9ac9c8b CANCELLED, not re-run — covered by the freeze head's run (R-195); aba695c `print-marking` 1 failed / 444 passed
and `browser` 1,796 passed / the same 1 failed — the short print (R-198, R-199); 419c1e0 in progress at this writing
(read 17:26Z: 9 of 11 success, `test (3.11)` / `test (3.13)` running — CI's final word is read off the pull request).
Local gates: lane P 1,152 passed / 6 failed none PRODUCT (R-191); DD 918 passed / 2 skipped (R-193); aba695c 6,999
passed / 2 failed / 3 skipped (R-197); 419c1e0 3,958 passed / 2 skipped (TEST-BUILD.md). Known environment-only reds
on this image: the two `pdfdetach` tests (this pdfdetach cannot save) and
`tests/web/test_onepager_caption_browser.py` [3] / [40] (red on pristine f197e16 too; cause UNVERIFIED, R34-B N4).

## 12. Open for the operator (defaults stand until answered)

At R-201 and at the hand-over (TEST-BUILD.md), unanswered: **question 1** — the compass, drawing A (shipped) or B;
**question 2** — leave the in-page "✦ LODESTAR" / "Take a star fix" (default: leave); **question 3** — a chosen duration's
day in its bar label (+10 characters per duration extra on every bar; the slide count moved 2 -> 3 on 3 of 58 files under
one mapping, R-193 N1 / R-195) — keep as ruled (default) or "table headings only" (a src change: re-opens the freeze).
**R-202 (d): questions 1-3 stand on their defaults** (drawing A; the in-page star left; the day on duration labels kept);
the operator's request for the next build moves added fields to the Excel export only
(`session20/NEXT-BUILD-REQUEST.md`), which takes those labels off the slide in that build. Still open: the **F-1 words** (R-178 answer 4: "I don't understand your question") — re-asked in plain words with a screenshot; R-180
F8 (with a status date, the only way back to today's date is typing it). Every "default words, the operator's to change"
list in ADR-0569 … ADR-0574, and C''s notice words (R-95 4), are theirs at close-out. **Their test of the hand-over is
the gate before the merge** (R-186: "After my test passes").

## 13. Consequences

- `tests/test_state_docs.py` requires the highest ADR on disk (0575) in BOTH `docs/STATE/HANDOFF.md` and
  `docs/STATE/SESSION-LOG.md`, and DOC-014 requires "Highest ADR 0575." in `docs/STATE/NEXT-SESSION-PROMPT.md`: the
  state documents are written last by the lead (WP-6); until then those tests are red on a tree holding only these ADRs.
- CONTRACT.md is folded here (the operator's words verbatim in Appendix A; D1-D7, the flags, what fell and the UNVERIFIED
  list above). R-202 (c): the build folder `docs/STATE/lodestar-2.4-build/` STAYS where it is, because the ADRs point into
  it (`wip/notes/` included). Whether its working files (CONTRACT.md, STAGE-RULES.md, NEXT-SESSION.md,
  NEW-SESSION-PROMPT.md) are deleted is not ruled by R-202 (EF-SCOPE B-ST6); this ADR cites CONTRACT.md by line, so a
  deletion would leave those citations pointing into git history only.
- The stage-E backlog, the follow-up list (§7) and the POLARIS items are the next units' inputs; none blocks the merge
  except WP-3's tests-only items the lead ruled in before it (R-194, R-201).

## Appendix A — the operator's words, verbatim (CONTRACT.md lines 22-185, copied unchanged but for one heading level)

> The build contract's three operator sections and the operator's later answers to it, exactly as CONTRACT.md holds
> them (they are the authority; CONTRACT.md :13 "The three sections that follow are the operator's words, verbatim, and
> are the authority"). The lead's "READ AS" readings inside them are CONTRACT.md's, kept with the words they read. The
> operator's later answers in sessions 15-20 are in the rulings, quoted where they bear — among them R-74, R-77, R-78, R-84, R-87,
> R-105, R-142, R-145, R-157, R-164, R-165, R-170, R-178, R-186, R-200.

### The operator's ask (2026-12-01, verbatim)

> 1. I want the start date for tasks to be to the left of the bar or at the very worst inside the bar closest
> to the left most side of the bar and in a contrasting font color to the bar so that it is easily visible.
> 2. I want you to add functionality to the program so that the user can still use the functionality that
> currently exists by dragging or selecting either excel files or powerpoint files previously created but I
> want to add the the ability for the user to be able to load native .mpp files and have the program give the
> user the ability to select the text field in the .mpp file that correlates to the swimlane name, as well as
> Flag field which would indicated whether that task should be included in the one-pager or not. The start
> date and finish date are standard fields in MS Project and you should have no difficulty finding those for
> tasks. For tasks that are pulled from .mpp files I want you to indicate progress made on tasks by shading
> them in a way to show that work has been completed based on the % complete filed in the .mpp file. I also
> want the user to be able to choose to add other fields such as Baseline Start or Baseline Finish by
> selecting from a dropdown menu that lists the standard fields in the .mpp file as well as the custom fields
> in the .mpp file. When doing a comparison between two .mpp files you will always match tasks by matching the
> Unique ID's. I also want to be able to load information in the Excel Template format for one project and a
> .mpp file for the other project. When this occurs I will leave it to you to decide how to best handle how
> the UI displays options that would be possible if both were .mpp files but are not possible if it a mix of
> an excel file and a .mpp file due to lack of information. In the case where you have two .mpp files loaded
> for comparison I want to be able to pick a target UID that exists in the schedule as well, even if it is not
> displayed on the One-Pager and for tasks that are displayed on the One-Pager that are logically linked to
> the target UID I want you to calculate the Driving Slack for that tasks and then give the user the ability
> to display that information as well as the delta between the previous month and the current months
> schedules.

### The operator's four rulings (2026-12-01, answered to the lead's questions, verbatim)

1. **Where the finish date goes once the start moves left:** "The task name can go either on the right or
   the left of bar but the start day for a task should always be to the left and the finish to the right of
   the bar, or inside the bar extents if necessary."
2. **Where Driving Slack and its delta are shown:** "Beside each item + tables" — text after the item's label
   on the slide with a show/hide switch, plus columns in the DATA drawer and the Excel export.
3. **Where the extra fields are shown:** "Show them in the program and have only the changes selected in the
   downloadable PowerPoint output and MS Excel and PDF deliverables." READ AS (flag G7): the fields the
   operator selects are shown on the slide and in the tables; the PowerPoint, Excel and PDF carry the
   SELECTED fields only — no unselected field of the schedule ever leaves the program.
4. **Sequencing against the 2.3 unit:** one pull request, the date placement behind one named switch.
5. **(2026-12-02) The bars with no room for a date on the left or inside** (about 8 % of the bars on the
   seeded population, 1,025 of 13,183 — the lead's question offered: keep 2.2's label, pad the time axis, or a
   line of its own): "for the roughly 8% of bars that have no room for the start date on the left or inside put
   the start and finish next to the title one whichever side works". READ AS (flag G2): such an item keeps ONE
   label, its name with both dates — `Name (start – finish)`, 2.2's text — set BESIDE the bar on whichever side
   it fits (right first, then left, 2.2's order), never inside the bar; only when neither side has room does it
   take 2.2's last resort, a line of its own just under the bar (the lead's reading: the ruling names no case
   for "neither side"; the count of such items is reported).

### The operator's rulings of 2026-12-03 on session 3's lead defaults (verbatim; they override the defaults in G23–G37 v2)

6. **The driving-slack comparator (G23):** "don't truncate the driving slack" — LODESTAR shows the engine's value to two
   decimals. (The product's Path page now shows two decimals too, "as SSI does": #743, ADR-0554, v1.0.306.)
7. **A Summary the file also marks Milestone (G28):** "yes" — it is a milestone.
8. **Slack leaving the program only while shown (G34):** "no - when you export I want all the data" — every export
   (PowerPoint, PDF, Excel, the record) carries the driving-slack values, the target and both switches whether or not
   "show driving slack" is on. Whether "all the data" reaches past slack — the names of flagged tasks left off the
   slide (G35 exports counts and Unique IDs only) and fields the operator did not select (G7: none leave) — was put
   back to the operator as a question; until answered, G7 and G35 stand.
9. **The 2.3 unit (G24), clarified and answered 2026-12-03:** "Shelve it" — `claude/lodestar-app-updates-q4xos3` is shelved;
   nothing here reserves "format 3" for it any more: readers take formats 1, 2 and 4 and refuse every other number,
   3 included, by today's sentence. If its features (pagination, a 7-pt floor, 11 x 17) return, they are rebuilt on top.
10. **How #738 is handled (lifts ruling 4's "one pull request"):** "Split dates out" — the dates at the bar (D1, with
   N1) ship as their OWN pull request, LODESTAR **2.4.0**; this branch continues as the native-.mpp unit, LODESTAR
   **2.5.0** (stage A's schedule core, then stages B-F).
11. **The scope of ruling 8:** "Slack data only" — exports always carry the slack values, the target and both switches;
   for everything else ruling 3 stands: only the selected fields leave (G7), and left-out tasks by count and Unique ID
   (G35).

### The operator's rulings of 2026-12-04 on session 5's open flags (verbatim; session 6)

The operator's words, typed 2026-12-04 ~10:40Z: "My rulings: G38, G39, G41, G49, G50 — take the defaults; G51 — (a),
leave task 0 out; G35's duration extras — keep 2 decimals."

12. **G38, G39, G41, G49, G50:** "take the defaults" — each flag's default, as its text below states it, is the ruled
    behaviour.
13. **G51:** "(a), leave task 0 out" — the project summary task (Unique ID 0) is left out by `select()` under a reason of
    its own, named on the page only; never drawn, so the Title it carries as its name never enters a document.
14. **G35's duration extras:** "keep 2 decimals" — the veto is not exercised: a duration extra shows stage A's
    `display()` at two decimals where the product shows one (the exception STAGE-RULES.md names stands).

### The operator's rulings of 2026-12-04 on the asks of 2026-12-04 (answers to the lead's questions, verbatim; session 6, ~17:30Z)

Asked by the lead as four questions with options; the option each answer chose is quoted verbatim.

15. **Options a file cannot support** — asked: "When the loaded files can't support an option (for example, an Excel list has
    no driving-slack data, but a .mpp does), what should LODESTAR's screen do with that option?" — answered: "Hide it + one
    plain line (Recommended)": the option disappears, and one short line says what loading a .mpp would add. This replaces
    stage C's planned DISABLED states (D5) for options a file type cannot execute.
16. **The delta basis** — asked: "Your new 'delta' (for example Baseline Finish versus the current Finish). Which version do
    you want in 2.5.0?" — answered: "MS Project's way (Recommended)": the analyst picks a date field of the same schedule
    (like Baseline Finish); LODESTAR shows Finish minus it in working days, exactly like MS Project's own 'Finish Variance',
    in the tables and every export. In 2.5.0.
17. **Driving slack** — asked whether the plan (how far each task can slip before it pushes the target task to the right,
    computed from the .mpp's links and calendar to 2 decimals, matching POLARIS's engine, the reason shown where it cannot be
    exact) is what the operator means — answered: "Yes, that's it (Recommended)". The edge cases (finished tasks, constraints,
    lags, different calendars, summary links) are to be checked by test and listed for the operator.
18. **Release plan** — asked when dragging bars up and down and adding tasks or milestones by hand should come — answered:
    "LODESTAR 2.6, right after (Recommended)": 2.5.0 ships without them; 2.6 is their own unit and design.

### The operator's answers of 2026-12-05 to the six questions asked with the test build (verbatim; session 8, 23:38Z)

The whole message, verbatim: "1.  A (however in MS Project a Flag field is a Yes/No choice) 2.  I need you to make me a desktop
icon for the new version in order to accomplish this.  Make the icon custom.  3.  I haven't tried using Edge yet.  Google Crome
is my default.  4.  A  5.  B (I don't want tasks dropped.  If you can't fit all the tasks onto one page then go to two but only
if you have too.  6.  I want you to match how Microsoft project does it."

19. **How the real schedules mark the One-Pager tasks** — asked: a Flag field (A), another Yes / No field (B), a Text field (C),
    not marked yet (D) — answered: "A (however in MS Project a Flag field is a Yes/No choice)". The include flag as built
    (Flag1-Flag20) is the right door. THE LEAD'S READING (a flag, cheap to reverse): the operator thinks of it as a Yes / No
    choice, so the page's words may say both ("the Yes / No (Flag) field"); nothing else is asked.
20. **A Desktop icon for the new version, custom** — said in answer to the port question: "I need you to make me a desktop icon
    for the new version in order to accomplish this. Make the icon custom." THE LEAD'S READING: the TEST BUILD gets its own
    Desktop shortcut with its own picture, beside the released LODESTAR's and never in its place (the test build is started
    with `--no-shortcut`, so it cannot re-point the released shortcut). Done the same day: `wip/notes/session8/test-build/`.
    Whether 2.5.0 itself should carry a new picture at release is NOT asked here and is not assumed.
21. **The browser** — "I haven't tried using Edge yet. Google Crome is my default." The laptop notes and every browser check
    of stage E are re-aimed: CHROME first (its translate offer, enhanced spell check, "Help me write", history / sync), Edge
    second. The translate question stays open, now about Chrome.
22. **How the finished part of a bar looks (D2's O1)** — answered: "A": a lighter shade of the bar's colour (darker for the
    dark colours in PowerPoint and PDF) plus a thin line where "done" ends.
23. **What gives way when labels are long (D2's O2) — and NO TASK IS DROPPED** — answered: "B (I don't want tasks dropped. If
    you can't fit all the tasks onto one page then go to two but only if you have too." So: a task loses its extra fields
    before anything else gives way; a task is NEVER left off; when all the tasks cannot fit one page the output goes to TWO
    pages, and only then. THIS IS NEW SCOPE — more than one slide — and it replaces "left off the slide, named below"
    (ADR-0545) wherever it applies. OPEN, asked back the same day: (a) the order (extras off first, then a second page — or a
    second page before any label is shortened); (b) what happens when two pages are still not enough; (c) whether an Excel
    list does the same or keeps 2.4.0's behaviour.
24. **Where the finished part of a bar ends (the lead's O3)** — answered: "I want you to match how Microsoft project does
    it." LAW 2: the finished part ends where MS Project's own Gantt progress bar ends for that task. To be ESTABLISHED before
    the layout is built (UNVERIFIED today): what MS Project draws to (its documentation), which fields of the file give that
    date (`Stop`? Actual Start + Actual Duration in the task's calendar?), and one bar compared by the operator's own eye in
    MS Project. Percent x calendar length is NOT the rule.

### The operator's answers of 2026-12-05 (the second message, ~23:55Z) on the second page, and the port (verbatim; session 8)

The whole message, verbatim: "http://127.0.0.1:47810/launch / http://127.0.0.1:47810/launch / The port is the same number. /
7.  B / 8.  A / 9.  A".

25. **A slide is too full — what happens first** — asked: labels lose their extra fields and only then a second slide (A), or
    a second slide first and every label stays whole (B) — answered: "B". **A LABEL NEVER LOSES A FIELD; the output goes to
    another slide.** THIS SUPERSEDES the "extra fields give way first" half of ruling 23 (the operator's "B" there chose that
    option's letter while their own words asked for no task dropped; asked again as question 7, they chose whole labels). The
    lead said so to the operator the same hour, to be corrected if wrong.
26. **Two slides are still not enough** — asked: keep adding slides until every task is drawn (A), or stop at two and name the
    tasks that did not fit (B) — answered: "A". **AS MANY SLIDES AS THE TASKS NEED; no task is ever left off.**
27. **Excel lists** — asked: the same rule (A: "This changes what 2.4 does today for big Excel lists"), or leave Excel lists as
    they are (B) — answered: "A". **AN EXCEL LIST THAT DOES NOT FIT ONE SLIDE ALSO GOES TO MORE SLIDES.** So "an Excel list's
    world does not move" now holds for a list that FITS one slide (its six exports byte-equal to 2.4.0's, its record to
    2.2's); a list that does not fit changes by this ruling — "left off the slide, named below" (ADR-0545) ends for every
    document.
- **THE PORT (the lead's question 2, an OBSERVATION by the operator on their Windows laptop, test build `ab48e3ec`):** started,
  quit, started again from the Desktop icon: `http://127.0.0.1:47810/launch` both times — "The port is the same number." So
  with `SO_EXCLUSIVEADDRUSE` and no `SO_REUSEADDR` (group 1, L-i) a quick restart re-opens the SAME port on Windows; the
  carried UNVERIFIED "a quick restart may open on another port" is settled for that machine. It also shows the two PowerShell
  lines of the test build's icon ran on Windows.

### The operator's answer of 2026-12-05 (the third message, ~00:00Z of 12-06) on the size of the text (verbatim; session 8)

28. **How small the text may get before a new slide starts** — asked: "A (what 'only if you have to' says) shrink to the
    smallest size first. One slide then holds about 115 rows, but the text is very small (about 3.4 pt). / B stop at a
    readable size (5 pt). One slide holds about 59 rows, and you get more slides sooner." — answered: "10.  B". **THE TEXT
    STOPS SHRINKING AT A READABLE SIZE (a label of 5.0 pt); what does not fit at that size goes to another slide.** A
    CONSEQUENCE THE LEAD TOLD THE OPERATOR THE SAME HOUR: with ruling 27, a DENSE Excel list that 2.4.0 squeezes onto one
    slide below that size will now come out on more than one slide — so "a list that fits one slide stays byte-equal to
    2.4.0" holds for a list that fits AT THE READABLE SIZE. The "Dense" / "Extremely dense" size sentences lose their cases
    accordingly. Which step of the size ladder is "5.0 pt" exactly is the plan's to define and the lead's to check (NUMBERS).
