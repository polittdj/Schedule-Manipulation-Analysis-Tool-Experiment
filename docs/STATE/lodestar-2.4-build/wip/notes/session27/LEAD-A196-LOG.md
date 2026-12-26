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
