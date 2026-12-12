# Brief — REVISE the plan for stage D2 after its attack: rule on every finding, rewrite the plan and the briefs

Read $B/COMMON-S8.md first (B=/tmp/claude-0/s/422178489013/scratchpad/build). Your id: `D2-revise`. Notes: $B/notes/D2-revise.md.
Scratch: $B/scratch/D2-revise/. You may edit ONLY $B/plan9/** (the plan and its briefs). Nothing of the repository.

INPUT: the plan $B/plan9/D2-PLAN.md and $B/plan9/briefs/*.md; the planner's brief $B/briefs/D2-plan.md (the scope and the rules —
they still bind); the two attacks' findings (in your prompt, and in full in $B/notes/D2-truth.md and $B/notes/D2-build.md);
CONTRACT.md and STAGE-RULES.md under docs/STATE/lodestar-2.4-build/; the main tree at `254ea1f9` (READ-ONLY; scratch copies by
`git archive`). LOAD: ONE python process at a time, no whole test directory.

DO.
1. For EVERY finding: run its evidence again yourself (or read what it cites), then rule ACCEPTED (and change the plan / the
   brief), ACCEPTED IN PART (say which part) or REFUTED (with your own executed line). Never accept or refute unread.
2. Rewrite the plan and the briefs IN PLACE so that they are the revised text (mark what an attack changed with its id); keep the
   briefs stand-alone; keep sub-stages of one group free of shared files (re-check with grep after your edits); keep ruling 16,
   stage E and stage F OUT; keep every "NUMBERS" and "LAW 1" mark.
3. Write $B/plan9/REVISION-D2.md: a table — finding, ruling, what changed, your evidence line; then "what the lead must decide"
   (each with your default) and "WHAT THE OPERATOR MUST ANSWER" — plain words for a scheduler who is not a programmer: each
   question in one or two short sentences, the options as A / B / C with what the slide would LOOK like under each, and your
   default. No more than five questions; only what is truly theirs (how the slide reads), never a programming choice.
4. End the plan with "HOW TO RUN IT": the groups in order; per sub-stage the worktree command, the brief's path, what the lead
   carries in and which named test files it re-runs red-then-green; where the LODESTAR regression set runs (`tests/reports
   tests/lodestar tests/web/test_monolith_split_contract.py -k "not pdfdetach"`, once per group); what waits for the lead's own
   model (every NUMBERS and LAW 1 item) and so cannot merge before it is re-checked.

RETURN (under 350 words): counts (accepted / in part / refuted); the final list of sub-stages (id — one line — group — files
owned); every item marked NUMBERS or LAW 1; the lead's decisions with your defaults; the operator's questions as you worded them;
what is still UNVERIFIED.
