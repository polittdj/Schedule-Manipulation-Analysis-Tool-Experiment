# Brief — PLAN stage D2 (LODESTAR 2.5.0): progress shading, the extra fields and driving slack on the slide

Read $B/COMMON-S8.md first (B=/tmp/claude-0/s/422178489013/scratchpad/build). Your id: `D2-plan`. Notes: $B/notes/D2-plan.md.
Scratch: $B/scratch/D2-plan/. You write a PLAN and BRIEFS under $B/plan9/; you build nothing and edit no file of the repository.

INPUT. The two maps $B/maps9/D2-map-paint.md and $B/maps9/D2-map-data.md (TESTIMONY: re-run what your plan rests on); the contract
docs/STATE/lodestar-2.4-build/CONTRACT.md — the operator's ask and rulings 1-18 whole, "### D6", D7, the stage table, G34, G38, G43,
G49, R-L1 — and STAGE-RULES.md; how the rest of stage C was planned and what its attacks changed ($B/plan8/REST-OF-C-PLAN.md,
REVISION8.md, and one brief as the model of a brief that stands alone: $B/plan8/briefs/P2.md); the lead's record of what went wrong
at each carry-in (docs/STATE/lodestar-2.4-build/wip/notes/session8/S8-lead.md: every "LESSON"). The tree: the main tree at
`254ea1f9`, READ-ONLY (scratch copies by `git archive`). LOAD: a builder is running tests on this machine: ONE python process at a
time, no whole test directory, nothing in the background.

SCOPE. IN: D6 whole EXCEPT what needs ruling 16. OUT, and say so: ruling 16 in every form; every control of the page (stage C: done);
stage E; stage F (version, README, installers); any new NUMBER — the painters PAINT what the document already holds. Where D6 needs
a quantity nobody holds yet (for example `progress_x`, the place where the completed span ends), that is a DERIVATION: write its
exact definition, its edge cases (0 %, 100 %, a milestone, a summary, an item cut by the window, elapsed durations, a bar one
pixel wide) and mark it "NUMBERS — the lead's model checks this"; give the builder nothing to guess.

DO, IN THIS ORDER.
1. Re-run the maps' load-bearing facts yourself (one line each). Read the five painters' bar and label code whole.
2. Write `$B/plan9/D2-PLAN.md`: (a) what D6 asks, sentence by sentence, against what the tree holds: BUILT / PARTLY / NOT BUILT /
   NEEDS A RULING; (b) THE DESIGN: the layout fields (in `ADDED_2_5`, never `ADDED_2_4`), exactly what each painter draws for the
   completed span, the extras' run and the slack run (inks, order, truncation when the row is too short, what gives way first —
   the dates at the bar, the extras, the slack?), the legend entries and when each shows, the tokens per hue and view and the
   table for the painters that are not CSS; (c) the sub-stages — id, one line, files OWNED (one owner at a time), dependencies,
   GROUPS whose members share no file; aim for four to six, each a few hours of one builder; the layout first, then painters in
   parallel only where they share no file; (d) THE ORACLE: the rule each new mark gets, written so that it can FAIL (the five
   painters agree with the layout and with one another; contrast computed for every hue, view and tone against a stated
   threshold; what a painter that drew nothing would trip); (e) QC-3: every load-bearing assumption of YOUR plan, each attacked
   with an executed check and its printed line; (f) THE BYTE PINS: prove on a scratch copy, with a quick prototype of the layout
   change, that an Excel list's six exports and its record do not move, and that a schedule with no percent, no extras and no
   target draws exactly what it draws today (say which tests are the tripwires and run them against the prototype);
   (g) UNVERIFIED; (h) questions for the LEAD (design choices, each with your default) and for the OPERATOR (plain words, with
   options and a picture-in-words of each option: they are a scheduler, not a programmer).
3. One brief per sub-stage, `$B/plan9/briefs/<id>.md`, that STANDS ALONE (checkout; files owned; IN numbered and exact — the
   function, the field, the words, the ink; OUT; red-first tests BY NAME in a named file, each with the state in which it is red;
   pins that move by name; the gate; the renders to save and look at in the four views and in print; the return shape under 300
   words). Mark "LAW 1 — the lead's model checks this" on every item that puts a name or a field's value on the slide, and
   "NUMBERS — the lead's model checks this" on every item that formats or derives a number.
4. LAW 1 in the design: an extra's VALUE and LABEL go on the slide only for a field the analyst selected; the target's NAME only
   while the target is drawn, else "Unique ID N" (G49); nothing of a left-out or unflagged task; and whatever the slide carries the
   exports carry — say what that means for the record and for a deck opened by someone else.
5. RULES THAT SHAPE THE PLAN (re-check each): the slack run and its legend entry are drawn only while "show driving slack" is on;
   the change always signed, U+2212, `+0.00 d`; a neutral ink, never the date-status colours; two day lengths never subtracted
   (G35); driving slack to two decimals (ruling 17); a change of slack alone is no change-log entry; an option the files cannot
   support is hidden with one plain line (ruling 15: the page already says "the slide draws none of this yet" somewhere — find
   that line and plan its removal); the archive is std-lib only and runs on Python 3.10; the tour stays 7; no new session
   attribute; `/api/state` gains no key unless the script painter cannot draw without it (then say exactly which and why it is
   allowed by R-L1).

RETURN (under 350 words): the path of the plan; the sub-stages (id — one line — group); the design choices you made where D6 was
silent; what needs a ruling; the three assumptions you trust least; the questions for the lead and for the operator.
