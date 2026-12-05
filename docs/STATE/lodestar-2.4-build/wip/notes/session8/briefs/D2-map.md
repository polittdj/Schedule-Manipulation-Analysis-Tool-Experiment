# Brief — MAP the ground for stage D2 (LODESTAR 2.5.0): progress shading, the extra fields and driving slack ON THE SLIDE

Read $B/COMMON-S8.md first (B=/tmp/claude-0/s/422178489013/scratchpad/build). Your id and your PART are in your prompt. You write ONE
map file, $B/maps9/<your id>.md, and edit nothing of the repository. Scratch: $B/scratch/<your id>/ (copies by `git archive`).

WHY. Stage D2 is the contract's unit D6 (docs/STATE/lodestar-2.4-build/CONTRACT.md, "### D6 — progress, extras and slack on the
slide"; the stage table's row D2; G34, G38, G43, G49, rulings 8, 11, 15, 17; R-L1; NEXT-SESSION.md's "Stage D2 (D6) owes"). Stages
A, B and C built the schedule reader, the document, the record, the tables and the studio's controls: the DATA is held, the slide
paints none of it yet. A planner (not you) will plan D2 from your map; its builders run on a model that is not the lead's. A map
is FACTS WITH EVIDENCE: for each fact the file and the NAME (function, constant, test), and for each behaviour the command you
ran and the line it printed. Never a line number alone. Say UNVERIFIED where you did not run it.

THE TREE: the main tree at `254ea1f9`, READ-ONLY. Run code only on a scratch copy or with `PYTHONPATH=<main tree>/src` and no
write. LOAD: a builder is running tests on this machine: ONE python process at a time, each under about a minute, NO browser
test file, NO whole test directory, nothing in the background.

PART `paint` — everything that DRAWS. (1) The layout: `reports/onepager.py` (`Placed`, `Layout`, the function that lays out, the
label runs after a name, `ADDED_2_4` and `ADDED_2_5` and what reads them, the legend's rows and how a legend entry is added, the
density floors and what a longer label run does to them, the left-off cap) and `reports/onepager_compare.py` (the pair's layout,
what a compared item carries). (2) THE FIVE PAINTERS — name each (the page's script painter, PowerPoint, PDF, Excel, print or
whatever the fifth is: establish it, do not assume), its file, its entry function, how it paints a bar, a milestone, a label run
with more than one ink, a legend entry; where the hue of a bar comes from in each. (3) The tokens: `sf-themes.css` and the studio's
stylesheet — the four views, the hue tokens of the bars, how a painter that is not CSS (pptx, pdf) gets the same colours ("a table
for print"?). (4) THE ORACLE: what tests hold the five painters to one another and to the layout today (name the files and the
rule functions), how a new mark would be added to it, and how contrast is computed anywhere today. (5) The byte pins: which tests
hold an Excel list's six exports byte-equal to 2.4.0's and its record to 2.2's; which released archives are run against 2.5
exports; what in a layout change would move them. (6) Print and the four views: how the slide is shown in each.

PART `data` — everything the painters would READ. (1) Percent complete: where the schedule reader reads it, what the document
holds per item (field name, type, None when the file has none), what an Excel list holds (has it a percent column? run the
template and an example), whether a summary or a milestone carries one, what reaches `Layout` today. (2) The extra fields: how the
selected extras' labels and values are held (`extra_fields`, per item values), their order, empty values, long values, values with
markup characters, what the TABLES already do with them (stage B/C) and with an extra the other slot lacks. (3) Driving slack:
where it is computed and held (`slack`, `per_day`, the target, `same_slack_day`, the switches `show` and `change`), in what unit,
how the tables format it today (two decimals, U+2212, `+0.00 d`, "(working days)" — find the formatter by name and say whether a
painter could call the SAME function), what the target row reads, what happens across two day lengths, with a target that is a
summary / not drawn / left out / not in PRIOR, and after a restore from the record (is the slack in the record or re-derived?).
(4) G49 and Law 1: which names the slide may carry (a selected field's label; the target's name only while it is drawn) and where
the code already decides "drawn". (5) Ruling 16 (the delta basis — NOT built, and OUT of D2): say exactly which of D6's sentences
would need it, by reading the contract's ruling 16 and what stage B built of the "change" — if the change of slack shown in the
tables today is already computed and held, say so with the function's name and one executed example; if any part is missing, say
which. (6) What the record (format 4) and `/api/state` carry of these today, and what the script painter receives (the model the
page's script draws from: its keys).

RETURN (under 300 words): the path of your map; the ten facts a planner most needs; every place where the contract's D6 and the
tree DISAGREE or where D6 is silent and a choice must be made; what you did not reach.
