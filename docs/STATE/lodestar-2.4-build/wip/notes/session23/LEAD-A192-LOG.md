# Lead A192 log (LODESTAR 2.8.1), started 2026-12-22
- `main`'s own CI for `932d0e8e` (run 50927098039): red. 23 jobs passed, `lodestar on Python 3.10 (macos-latest)` was cancelled with 0 steps
  ("not acquired by Runner"), `check` skipped for it. Re-run once, 2026-12-22, under the operator's standing OK of 2026-12-04.
- Plan: PLAN-A192.md, approved by the operator (ExitPlanMode). Three Opus attackers first: PLAN-ATTACK-A192.txt.
- Fable's week: "Under 60 %" (the operator's answer, 2026-12-22). Verifier = Fable 5.2, effort high.
- Pictures shown before any build (scripts beside this file). The operator (verbatim): "Build with light grey".

## Rulings (R-A192-N) — the builders follow these
1. **Grey is the neutral `E2E2E2`** in Bright, print, PowerPoint and PDF; White is `FFFFFF`. On the page White paints NO band and Grey is an
   alpha over the ground (black .1137 over white is E2E2E2 exactly), so the month and year lines still show. Dark views: White = the slide's
   ground; Grey = Dark `181E29`, High contrast `121212`, Console `101B1D` as SEEN (each lane hue stays at 3:1 or more).
2. **The whole swimlane** takes the background: band, name block and Compare's CHANGE SUMMARY box. The 3-pt edge, the bars and the legend
   chips keep the swimlane's colour.
3. **Divider** in the exports: a hairline (`_LINE`) in the 2-pt gap under a White lane whose next lane is White or that is the last one; it
   runs to the chart's right edge (on Compare to the summary's). The page shows the same.
4. **Pushed by / Why, ON:** every slipped line the box shows carries its reason; other changes may move into "+N more", whose count stays
   exact. Per box: full sentences when all of them fit at 4.5 pt or more with nothing left to the log; else short forms.
5. **Words.** `; pushed by UID 22, 23` (with `(logic added)` as today), never a bare number: "+21 cal d; pushed by 15" reads as days. "UID" and the
   first number never part at a line's end. One short form per reason, beside `reason_sentence`, from that sentence's own words; a
   constraint's short form is its `detail` phrase.
6. **A Compare that holds no two schedules** (restored, let go, or a list in it): the boxes are the OFF boxes; one note says why.
   The record carries the switch only, never the traced text.
7. **Format 7** is written only when a background is on THIS page or `push` applies (Compare, both sides schedules, switch on). One helper
   decides the number after every key is in. The Title's alt text names format 7 so a later program can refuse it.
8. **Clear** keeps backgrounds, as it keeps colours. "Default" clears both. A restored page takes its own file's backgrounds; a
   restored Compare sets the switch to its file's value (absent = off); a restored Timeline leaves it alone.
9. **One verifier (Fable), with a Fable re-verify**, on the operator's instruction: a deviation from ADR-0564's second verifier, for ADR-0581.
10. No pinned digest changes. The new lane key is named in `ADDED_2_8_1_LANES` and stripped by name.

## Progress
- 14:16Z: main's CI re-run (attempt 2) died the same way (no Mac, 0 steps); PR #767's own macOS job too. The one allowed re-run of main's job is spent.
- 14:10Z: the operator's six new One-Pager requests: PART-G-ONEPAGER-REQUESTS.md. The lead's order: 2.9.0, 2.10.0, 2.11.0, then Parts E and F.
- Builder 1 returned (7323937c..ada074ce, no ruling needed). The lead read the record diff whole and re-ran the two caption reds on both trees: they fail the same
  way on 932d0e8e. No existing assert was deleted; the format lists, two menu labels and the by-name strips were updated.
- Builder 2 returned (158e7671..206dad03, no ruling needed); the lead read the whole src diff. Frozen tree for the verifier: 206dad03.
- CI on 8a0fb0bf (builder 1's work): the browser job and every shard green but the installer lockstep test (red by design); macOS never got a runner.
- Running side by side: the lead's own byte comparison (all 761 cases, and every third again with chosen colours and a hand item) and the Fable 5.2 verifier.
- The lead's byte check (lead-byte-check.py.txt; generator held equal): 1,015 slides (761 cases, 254 of them again with chosen colours and, on the Timeline,
  a hand item), 5,075 files and layouts, 0 differ from 932d0e8e. A planted name-block tint of 29 % is seen in 27 of 27. The sessions are POLARIS²'s `SessionState`, so
  its exports are covered by the same run.
- README, USER-GUIDE and DESIGN-SYSTEM §7c written for 2.8.1 while the verifier ran on the frozen tree.

## Verifier round 1 (Fable 5.2, effort high, frozen 206dad03; VERIFY-A192-fable.json): 7 findings. Ruling R-A192-11
F1 and F2, F3 (LAW 1, ordinary use) REOPEN the stage under the stopping rule. F4, F5, F6 (constructed inputs) are cheap and are fixed in the same round.
- **F1** (PRODUCT, LAW 1: the foot marking bar leaves a narrow AND short window, e.g. 360-581 px wide under about 400 px high; 2.8.0 showed it): both marking
  bars are PINNED (sticky, top and bottom of `.ls-root`), so no content can push one out at any height; the credit strip also gives way in a narrow window.
  Whatever does not fit goes under the foot bar, never the bar itself. Held at 360-1,440 px wide and from 200 px high.
- **F2, F3** (TEETH): the marking text is held on every export that uses a background or push, both markings, PowerPoint and PDF; an Unclassified file of
  format 6 or 7 never lowers a CUI session, on each carrier. F3's gap is 2.8.0's own.
- **F4** (TEETH): a swimlane name over 40 characters on the Excel carrier; a menu's overflowing items; both bars named by their own test.
- **F5** (TEXT): the short form becomes `not traced: the date of its {detail} constraint or its start`.
- **F6** (PRODUCT, constructed): the stripped deck's Title obeys the record's two rules.
- **F7**: the test build carries its own version line; `VERSION` moves to 2.8.1 at the close-out.
Then one Fable re-verify of the fix diff, F1-F6 and the LAW 1 mutants.

## Round 2 (fixer Opus c272d995; Fable re-verify, VERIFY-A192-fable-round2.json): F1-F6 hold; 5 new. Ruling R-A192-12
- **N1** (TEETH, LAW 1: the marking on slides 2+ of a deck that uses an option was held by no test) REOPENS: fixed now, tests only (three slides, the option on each).
- **N2** (PRODUCT, LAW 1: messages over the top bar for 4 s; 2.8.0's too): fixed now, in the sheet. The stack is fixed to the window and stops under the bar at every
  height; the oldest message is cut, the newest stays. Not a lower z-index: a message must still show over the full-screen slide.
- **N3**: no export writes such a record (dismissable), but one cheap test holds it. **N4**: three tests; the first found the open notice 1.25 px under the foot bar at
  1,020-1,080 px wide: its limit is 170 px, was 165.
- **N5**: DISCLOSED, not fixed: under about 330 px high the open notice is a sliver, and at 200-220 px high a focus scroll leaves the switch under the top bar (Enter works).
- The lead's mutants on a scratch copy: L09, L09p, L10, L14, Y7, X7, X12 and three of the message rule, 10 of 10 red by name.
- One narrow Fable check of this last diff, then the test build.

## Round 3 (Fable, narrow, 24f2a695; VERIFY-A192-fable-round3.json): the product is right everywhere measured (13,440 message checks, 9,024 notice sizes, 72 prints). R-A192-13
- **N6** (TEETH, LAW 1): the push deck of the new test never said "pushed by UID". Fixed, tests only: TP4 v3 to v4 twelve times over, four slides, the words on each. P9 (= L09p) and
  P10 (= L10p) red by name, **lead ran**. No further verify round: no product byte changed after 24f2a695 (`src/` and the archive are identical), and the finding's own mutants are red.
- **N7**: ADR-0581 is written at the close-out.
- Test build 1 (24f2a695) goes to the operator.
- Test 1's result: 9 of 10 PASS; line 2 asks for a plainer pane (test-build/TEST-BUILD-1.md). The lead's proposal, shown as a picture and waiting for the operator's yes: two panes,
  Format > Swimlane backgrounds… (name and background) and Format > Swimlane colours… (2.8.0's, so the bar colours stay choosable), each with one heading row
  and its own Default. Then test build 2 for lines 1, 2 and 5.
- LESSON for the close-out: ask for a screenshot of the version line with a PASS; a quick-reply button can say PASS for a build that never ran.

## Ruling R-A192-14 (2026-12-22, after test 1): two panes, each named for what it colours
The operator, verbatim: "If one is for the swimlane color and the other is for the bar color or milestone color I want you to call that out as such. They are two different
things." So the one pane becomes TWO, each a plain two-column list with ONE heading row (no label repeated per row):
| | Pane 1 | Pane 2 |
|---|---|---|
| Format entry, in this order | `Swimlane background colour…` | `Bar and milestone colour…` |
| Pane title | `Swimlane background colour` | `Bar and milestone colour` |
| One line under it | "The colour behind each swimlane, on both pages and in every export. Its bars and milestones do not change." | "The colour of each swimlane's bars and milestones, and of its left edge, on both pages and in every export. A swimlane's light tint follows it." |
| Heading row | `Swimlane` · `Background colour` | `Swimlane` · `Bar and milestone colour` |
| Choices | `Light tint of its bar colour` (was "Swimlane's own tint") · `White` · `Grey` | `Default (Blue)` … and the ten names, as 2.8.0 |
| Reset | `Default background colours` clears the backgrounds ONLY | `Default bar and milestone colours` clears the colours ONLY |
| Form, landing, route | `#lsGrounds`, `/onepager(-compare)/grounds`, action `grounds`, pane `lsPaneGrounds` | `#lsColours`, `/onepager(-compare)/colours`, action `colours`, pane `lsPaneColours` |
| Log | "Swimlane background colours changed" / "… back to default" | "Bar and milestone colours changed" / "… back to default" |
The same two names wherever a user reads them: command palette, toasts, refusals, the restore's sentences, tour and help if they name it. Record keys, format 7, session attributes, painters and exports
do not change by one byte. Spelling stays "colour", as everywhere in the program. Then a narrow Fable check, and test build 2.
- Builder 3 returned (eb6ffe96..97664614, no ruling needed); the lead read the whole src diff. Fable's narrow check is running.
- CI on ed518096: macOS PASSED (a runner at last); the browser job's one red is a CONTROL of `test_the_credit_and_the_handling_notice_are_in_reach_at_every_width`: 2.8.0's credit
  strip is 126.5 px there and 143 px here. Cause, reproduced here with the web fonts blocked: its keys (⌘, ⇧) wrap by the font the machine has for them. The product's
  own figure is 65 px in both. The control now asks for more than 100 px (the limit it stands against is 70).
- Fable's check of the two panes (VERIFY-A192-fable-round4.json): no defect the diff introduces; 480 layouts, 22,880 window sizes with a pane open, 3,000 fuzzed posts, 270 exports. R-A192-15:
  V4-1, V4-2, V4-3 (TEETH) closed, tests only, each red on its mutant (**lead ran**). **V4-4** (scripting OFF and a refused form: the sentence lies under the open pane; the old
  pane did the same) → BACKLOG and disclosed. V4-5: README done; the Excel settings sheet's `swimlane colour N` rows and the legend note's "swimlane colour chips" stay (export bytes).
- Test build 2 (f18470c7) goes to the operator. No `src/` byte has changed since.
- Close-out: ADR-0581, VERSION 2.8.1, pyproject 1.0.325, state docs, wheel and nine installers. `src/` differs from test 2 (`f18470c7`) by the version line alone. An agent left `src/schedule_forensics/.mypy_cache`; the lockstep test named it; removed.
