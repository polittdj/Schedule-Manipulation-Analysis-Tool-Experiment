# Lead A196 log (LODESTAR 2.10.0: the one look of the % complete, test 2, Fable, close-out), started 2026-12-26 01:13Z
- The app titles this chat A197; the operator names the lead A196. Meter 20.6 % at the start; `get_session`: 1,000,000 tokens, effort extra high, Ultracode on. Branch `claude/amazing-archimedes-78n7r7` at d97671d, `main` still `bee6f306`.
- The operator (2026-12-26), verbatim: "My test 1: everything passed. My one wish: % complete must look the same in all swimlanes, in the same color. I pick Look 1 of picture 7." Fable's weekly meter came back blank ("___ %"): asked again.

## Look 1, attacked before building (mock: `uniform/proto-*.py.txt`, PowerPoint through LibreOffice, the 18 tasks in ten colours, names crossing the end of the finished part)
- FELL: "over a black finished part the names must be white, so the name must move, or one ink for all ten colours". Neither is needed. Coloured letter by letter, a name that crosses the end reads well in Orange, Gold, Teal and Purple, and no layout changes at all.
- FELL: "only names are at risk". The START DATE inside a bar goes black on black in Orange, Gold and Teal: every text set inside a bar follows the rule, not the name alone.
- FELL: "the tag needs its own shape in PowerPoint". A highlighted run (`a:highlight`) keeps the label one text, moves with it, and needs no width table; LibreOffice draws it. UNVERIFIED in real PowerPoint until test 2.
- FELL (kickoff §1): "the byte check needs a constant in the product that puts the old look back". The layout does not change, so equal layouts prove that nothing moved, and the exports are compared shape by shape. No dead code ships.
- HELD: at 85 % the tag fits in the width the label already reserves. At a 5-pt label that would be 4.25 pt, under LODESTAR's smallest label.

## Rulings (R-A196-N)
- **R-A196-1 One colour.** The finished part has ONE colour in all ten swimlane colours: `1A1A1A` in Bright, print, PowerPoint and PDF; one light neutral in each dark view. Its 1-pt end mark is the opposite colour (white in Bright, print and the exports). A split bar's finished pieces and the legend's key too.
- **R-A196-2 Every letter takes the ink of the ground it stands on.** A text inside a bar (name, start date, finish date, slack or delta run) is written in the opposite colour over the finished part and in the bar's own ink beyond it. The page cuts exactly at the edge; the exports go letter by letter, and a letter that touches the finished part, or stands within the
  face's tolerance of it, is white (white on Gold is 3.25 : 1 at worst; black on the finished part is 1.2 : 1).
- **R-A196-3 The number is one tag.** The opposite of the finished part: ground = the end mark's colour, ink = the finished part's colour; bold everywhere; size the larger of 85 % of the label's and the smaller of the label's and 5 pt; after the name, inside or beside the bar, on rows of its own, before the dates of a one-piece label. In PowerPoint a highlighted run
  of the same text. The legend's "%" key is a small tag.
- **R-A196-4 Nothing moves.** The layouts (every key) stay equal to d97671d's. The exports differ only in the colours of those texts, the finished parts and marks, the tag and the two legend keys; all is listed by name.
- **R-A196-5** The old tone rule (CONTRACT ruling 22's "a shade of the bar's own colour") ends, on the operator's word: `LANE_TONE`, `--lane-N-done` and any `--viz-N-done` nobody paints go out of both programs' sheets, with their tests rewritten to the new rule.
- A finished task's bar is now wholly the finished colour, with its check, as picture 7's own caption said. A finished milestone keeps its swimlane's colour. A summary keeps its number and no finished part (ruling 24).

## Built, and looked at by the lead: every sheet, every colour (Builder 5: 02cb4d6; 2026-12-26 02:20Z)
- The operator's word on Fable's week, 2026-12-26: "Fable is under 70%". Two agents, effort high, last.
- All ten colours in Bright, three dark views, print, PowerPoint (LibreOffice) and PDF, Timeline and Compare: one finished colour, one tag, names readable. Two flaws seen: a lone white "B" just past the finished part in Orange, Gold and Teal in the exports; a letter or a date's digit that stands on the white end mark is lost, in every colour (2.9.0 did it too).
- **R-A196-6** The bar has three grounds: finished part, end mark, bar. Each letter takes the ink that leaves most of it readable; the page cuts exactly at both edges.
- **The proof on 02cb4d6** (the prover's instrument, 37 planted faults named): 1,267 cases, 113,365 layout keys, 177,693 painted elements, every record and Excel cell EQUAL to d97671d. What differs: the colours, tags and legend key of R-A196-4, and one meant sentence of the page's help. One alarm was the instrument's own (it read the number in an unpainted copy; mended by the lead).
- Builder 6 (a7541ec) merged as 05ef4ca: four witnesses, a truer sentence at the red line, and with scripting off the page says that an exported file still holds the numbers.

## Verifier 5, blind, on 3e8ff90 (VERIFY-A196-opus5.json): PASS, nothing holds the merge
- Read by pixels: one finished colour and one mark in 36 of 36 places; 143 layouts of 74 decks equal; 572 marking strips byte-equal; with the % hidden the PowerPoint's parts and the PDF are byte-equal to d97671d's. 52 mutants, 4 alive that matter.
- The lead's instrument, mended, on 02cb4d6: **EQUAL** (the page help's one new sentence allowed by name).
- **R-A196-7** The end mark is never more than half of the finished run it closes: on a very short finished part it hid all of it, and a bar seemed to start a day late. Not called a blocker by the verifier; the lead fixes it, because it is a false start on a slide.
- **R-A196-8** After a name written right to left, the number's run stands between two left-to-right marks in the PowerPoint: it was torn into two white boxes.
- Two guards had holes (the PDF tag's height and place; a finish date over the end of the finished part): closed with it.
- Fixer 5 (3254301, e204a20): R-A196-6 in the exports; swept in tenths of a letter through names and dates in ten colours: 1,344 to 1,376 wrong letters of about 4,000 in each file before, none after; 42 of 42 mutants red.
- **R-A196-9** (Fixer 5's question) The dark ink counts on the bar only where it is the bar's own ink: as R-A196-6 was written, a lone dark letter stood among white ones in Green, Steel and Brown. All seven white-ink colours now choose alike. What stays: a wide letter on the mark loses up to the mark's width (as in 2.9.0, in every colour); said in the README.
- CI on 3e8ff90: beside the installer test, two reds in the browser job: the census of ids did not know builder 6's new line. Named with the next fix.
- Fixer 6 (1c5c524, 1c29885, 0f1b715): R-A196-7, 8, 9 built; 49 of 50 mutants red, one equivalent and its line taken out. The bar's half-point edge is left off a finished run under 2.5 pt that a mark closes, or less than half of it would be seen: accepted. The lead looked at the short bars and the ten colours again: right.
- Fable runs beside the packager, on the frozen tree, before the operator tests: what it finds is mended before that test, not after.

## The last verifier: Fable 5.2, effort high, two agents on 39642c9 (VERIFY-A196-fable.json), and the packager, 2026-12-26 06:30Z
- **A, numbers and doors: PASS.** 26 real .mpp files on Python 3.10 through the archive: 16,051 row names, 14,248 bars, 24,374 dates, 1,849 percents, 0 wrong against MPXJ and its own calendar; 444 of 444 restores; 1,964 hostile files; 44 of 45 mutants red.
- **B, what people see and read: PASS**, 29 of 29 mutants red; 36 PowerPoint parts valid against the ISO schema; the marking on every slide, page, sheet and printed sheet.
- CI on 39642c9: every job green, macOS too, but the installer lockstep test. The proof on 0f1b715: every difference is one of R-A196-6 to 9's own.
- **R-A196-10** (Fable B's LAW 2 finding; it does not hold the merge by its verdict, the lead cures it all the same): "11/6/25" could read "1/6/25" in the PowerPoint and the PDF. The end mark is left out there where a letter crosses it, and a letter has two grounds only. It replaces R-A196-6 and 9 in the exports. After it one narrow Fable check, so that Fable stays the last verifier.
- **R-A196-11** (Fable A) A line of format 9 written twice with two values: the last one wins, as for every line since the first format. Backlog, disclosed: no date or percent comes out false, and it is what editing one line does.
- **R-A196-12** (Fable B) The tag is a text highlight. Test 2 shows it in the operator's own PowerPoint; the README says it. Keyboard: Ctrl+Z after Enter in a list of the Timescale box waits until the focus leaves the list: backlog.
- Test 2 was packed from 39642c9 (171 of 171 and 25 of 25 by script, 5 of 5 by eye) and NOT handed over: it is packed again after R-A196-10.

## No digit lost (Fixer 7: f6a5403, e477419) and Fable's last check on it (VERIFY-A196-fable-last.json), 2026-12-26 09:20Z
- R-A196-10 built: in the PowerPoint and the PDF the white line is left out under a letter, and a letter has two grounds. Red first: a "1" kept 27 % of its ink. 45 of 46 mutants red, one unreachable. A pixel oracle runs in CI's LibreOffice job.
- **Fable: PASS**, 585,036 parts of date digits and 2.9 million of names by pixels: none lost; 598 slides equal but for single letters' inks and the marks; 18 of 18 mutants red. Two small findings:
- **R-A196-13** A white letter less than half a point from the white line melts into it: "Phase II" showed as "Phase I" and a thick line (rare, as in 2.9.0). The line is left out there too. Not a blocker by its verdict; a common name, so it is cured.
- The README's sentence on programs without text highlight promised a number that is not there: corrected.

## The close (2026-12-26, 09:40Z to the merge)
- R-A196-13 built (1bbe1f9): Fable's own script says 48 of 48. The proof on a437b5f: layouts, records and Excel equal; what differs is the ruled colours, end lines and tags. No further run of Fable after it.
- Two fact checkers: about 340 statements true, 21 faults, all mended. The one a user feels: the Excel export keeps the percents in an open sheet, not a hidden record.
- Test 2 (a437b5f): packed again, 171 of 171 and 25 of 25. The operator: "steps 1 through 5 all PASS". The PowerPoint they sent is equal to what the finished 2.10.0 writes, all 23 parts but the day.
- ef49b96: every shard, the browser job and the three 3.10 jobs green; the coverage report red on a mutant compiled under a bare name. Seen red here, mended in the test. `src/` and the installers did not change after it.
