# Brief — REVISE the plan for the rest of stage C after its attack: rule on every finding, rewrite the plan and the briefs

Read $B/COMMON-S8.md first (B=/tmp/claude-0/s/422178489013/scratchpad/build). Your id: `Crest-revise`. Notes: $B/notes/Crest-revise.md.
Scratch: $B/scratch/Crest-revise/. You may edit ONLY $B/plan8/** (the plan and its briefs). Nothing of the repository.

INPUT: the plan $B/plan8/REST-OF-C-PLAN.md and $B/plan8/briefs/*.md; the planner's brief $B/briefs/Crest-plan.md (the scope and
the rules — they still bind); the two attacks' findings (in your prompt, and in full in $B/notes/Crest-law1.md and
$B/notes/Crest-arch.md); CONTRACT.md and STAGE-RULES.md under docs/STATE/lodestar-2.4-build/; the main tree at `89e70076`
(READ-ONLY; scratch copies by `git archive`).

DO.
1. For EVERY finding: run its evidence again yourself (or read what it cites), then rule ACCEPTED (and change the plan /
   the brief), ACCEPTED IN PART (say which part) or REFUTED (with your own executed line). Never accept or refute unread.
2. Rewrite the plan and the briefs IN PLACE so that they are the revised text (mark what an attack changed with its id);
   keep the briefs stand-alone; keep sub-stages of one group free of shared files (re-check with grep after your edits);
   keep ruling 16, the painters, stage E and stage F OUT.
3. Write $B/plan8/REVISION8.md: a table — finding, ruling, what changed, your evidence line; then "what the lead must
   decide" (each with your default) and "what the operator must answer" (plain words, with options).
4. End the plan with a section "HOW TO RUN IT": the groups in order; per sub-stage the worktree command, the brief's path,
   what the lead carries in and which named test files it re-runs red-then-green; where the LODESTAR regression set runs
   (`tests/reports tests/lodestar tests/web/test_monolith_split_contract.py -k "not pdfdetach"`, once per group).

RETURN (under 350 words): counts (accepted / in part / refuted); the final list of sub-stages (id — one line — group — files
owned); every item marked "LAW 1 — the lead's model checks this"; the lead's decisions with your defaults; the operator's
questions; what is still UNVERIFIED.
