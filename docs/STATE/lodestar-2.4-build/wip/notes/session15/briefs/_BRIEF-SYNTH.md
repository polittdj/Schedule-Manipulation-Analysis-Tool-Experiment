# Brief: turn the inventory into stage E's work-list (LODESTAR 2.5.0, lead A181, 2026-12-10) — read this WHOLE

You change nothing in the tree `/tmp/claude-0/s/563901153162/scratchpad/wt-738` (no edit there, no git, no test run). You write only under `/tmp/claude-0/s/563901153162/scratchpad/build/`.
INPUT: `/tmp/claude-0/s/563901153162/scratchpad/notes/inv/*.jsonl` — one JSON object per line, written by seventeen readers (fields: id, cat, group, area, src, quote,
claim, pointers, status; the brief they followed is `/tmp/claude-0/s/563901153162/scratchpad/notes/inv/_BRIEF-INVENTORY.md`, read it first). `src` is a path relative to
N = `/tmp/claude-0/s/563901153162/scratchpad/wt-738/docs/STATE/lodestar-2.4-build` plus a line number. Everything in the input is TESTIMONY copied from notes of
sessions 5-14; the tree at `/tmp/claude-0/s/563901153162/scratchpad/wt-738` (head b8ac3528, CI green) is the truth about what exists today.

## What stage E is (ruling R-48, `wip/notes/session12/LEAD-RULINGS-A178.md` :142-144, and
## `wip/notes/session14/NEXT-LEAD-PROMPT.md` — read both passages yourself)
The lead's own model re-checks every NUMBERS and LAW 1 line that groups G1-G6 built (and the print guard merged from main),
then: ruling 16, ZF-09's final word, the slack numbers on the real pair, the costed backlog; then stage F closes out.

## Your job
1. LOAD every JSONL with python (do not read them by eye): print counts by cat, by group, by reader. Lines that do not parse:
   list them (file:line) — never drop one silently.
2. DEDUPE. The same line appears in a builder's RETURN, its fix rounds (r1, r2 …), a verifier's RETURN and a lead note.
   One canonical entry per distinct claim, keeping EVERY src. Two claims that differ in a number, a name or a condition
   are NOT the same claim.
3. STATUS, later wins: session14 > session13 > … > session5; inside a session a ruling (LEAD-RULINGS-*) wins over a brief or a
   RETURN. An entry is CLOSED or SUPERSEDED only on a src that says so in words; go and READ that passage in N before you
   mark it (quote it). Closed and superseded entries are KEPT, in an appendix, with the passage that closed them.
   A line a builder listed "for stage E" is NOT closed by a verifier of the same group passing it: only the lead's model
   (Fable, stage E) closes a NUMBERS / LAW 1 line. Say "verified in-group by <src>" instead.
4. POINTERS: for every function, constant, test, file, CSS id an OPEN entry names, check it exists today:
   `grep -rn --include='*.py' --include='*.js' --include='*.css' -F '<name>' /tmp/claude-0/s/563901153162/scratchpad/wt-738/src /tmp/claude-0/s/563901153162/scratchpad/wt-738/tests /tmp/claude-0/s/563901153162/scratchpad/wt-738/tools /tmp/claude-0/s/563901153162/scratchpad/wt-738/lodestar | head -3`.
   Record "found: path:line" or "NOT FOUND" (renamed or removed: the verifier must locate it by behaviour).
5. GROUP the open NUM and LAW1 entries into CHECK AREAS: one area = the lines ONE verifier can re-check together on the
   final tree because they live at the same seam (for example: the done part's rounding and shading; the deck's page
   count and "slide k of K"; the headline's counts (ZF-09); the source line on every sheet; the marking strips on every
   printed sheet; what a sink may carry of an unselected field; the record's cells; the exports' K slides; driving slack's
   value and its formatting; POLARIS²'s pages). Aim for 8-14 areas, none above ~40 lines. For each area give: an id
   (E-01 …), a title, the entry ids, the src / test files involved (verified in step 4), which LAW it is (1, 2 or both),
   and the INDEPENDENT ORACLE a verifier should use — never the rule under test: hand arithmetic from printed dates; the
   product's own value on the same input (LAW 2 for LODESTAR: a number equals the product's or is refused by name); a
   reference export under `00_REFERENCE_INTAKE/`; a rendered page read back; a hostile feed (the five marks
   `Area & "Team" <b>'s` and the sentinel `S1<b>&"'`) for LAW 1.
6. THE OTHER LISTS, each deduped, later-wins, with srcs: R16 (state in ONE sentence what ruling 16 is, whether any of it
   is built today — grep the tree — and what the notes say stage E owes for it); ZF09; SLACK (which files are "the real
   pair", which numbers were seen, by which probe, what "right" would be measured against); BACKLOG (with costs; sum them);
   ATTACK; RECORD (the questions for the operator: each ONE plain sentence a non-programmer can answer, with the default
   the notes propose, if any); STAGEF; UNVER.
7. CONFLICTS: where two srcs disagree about an open entry (a number, a name, whether it is built), list both. Do not pick.

## Output
- `/tmp/claude-0/s/563901153162/scratchpad/build/STAGE-E-WORKLIST.md` — the areas (step 5), then the other lists (6), the conflicts (7), the closed /
  superseded appendix (3), and the counts (1, 2). Every entry keeps its srcs. Plain words; no line longer than 160 chars.
- `/tmp/claude-0/s/563901153162/scratchpad/build/worklist.json` — {"areas":[{"id","title","law","entries":[ids],"files":[…],"tests":[…],"oracle":"…"}],
  "r16":[…],"zf09":[…],"slack":[…],"backlog":[…],"attack":[…],"record":[…],"stagef":[…],"unver":[…],
  "closed":[…],"conflicts":[…]} with the canonical entries (id, cat, claim, srcs, pointers_found, pointers_missing, status).
- Your answer (under 450 words): the counts (raw, canonical, open by category); the areas as "E-nn title — N NUM / M LAW1";
  ruling 16 in one sentence with its src; the real pair in one sentence with its src; the backlog's summed cost; how many
  questions for the operator; pointers NOT FOUND (count, worst five); conflicts (count); what you could not do (UNVERIFIED);
  `lead_ruling_needed` (empty unless the lead must rule before stage E's plan can be written).
