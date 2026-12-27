# Brief — ATTACK the plan for stage D2. You did not write it. Try to REFUTE it, by execution.

Read $B/COMMON-S8.md first (B=/tmp/claude-0/s/422178489013/scratchpad/build). Your id and your LENS are in your prompt. Notes:
$B/notes/<your id>.md. Scratch: $B/scratch/<your id>/. You edit nothing of the plan or the repository: you return findings.

THE PLAN: $B/plan9/D2-PLAN.md and its briefs $B/plan9/briefs/*.md (the planner's brief: $B/briefs/D2-plan.md; its notes
$B/notes/D2-plan.md; the maps $B/maps9/*.md). The authority: docs/STATE/lodestar-2.4-build/CONTRACT.md (the operator's ask and
rulings 1-18, D6, D7, G34, G38, G43, G49, R-L1) and STAGE-RULES.md. The tree: the main tree at `254ea1f9`, READ-ONLY (scratch
copies by `git archive`). LOAD: other agents run on this machine: ONE python process at a time, no whole test directory.

A plan is wrong until it survives (the repository's rule QC-3). For EVERY load-bearing claim of the plan — a function it says
exists, a behaviour it says holds today, a test it says can fail, two sub-stages it says share no file, a byte it says does not
move, a default it gives the lead — look for the observation that would contradict it and try to PRODUCE it on a scratch copy.
Count the class beside the case the plan was written for. A check that only agrees with the plan is not a check.

LENS `truth` — what the slide SAYS and what may leave. NUMBERS: every derivation the plan defines (where the completed span
ends; a percent of a milestone, of a summary, of an item cut by the window; rounding; 0 and 100) — build the smallest schedule
that makes the plan's definition say something FALSE on the slide, and say what the slide would then claim; the slack run against
the tables for the same item (same function? same rounding? the sign; two day lengths; a target that is a summary, left out, not
in PRIOR; a restored deck). LAW 1: a name or a field's value reaching the slide, an export or the record that the analyst did not
select; the target's name while it is NOT drawn; an extra's value of a left-out task; what a deck sent to someone else now
carries that 2.4.0's did not, and whether the plan says so. THE BYTES: an Excel list's six exports and record, a mixed pair, and
a schedule with nothing new to paint — prototype the plan's layout change and diff.

LENS `build` — will the builders succeed and will the result hold: file ownership (grep every file each brief names AND every
file its tests must touch); the order; each red-first test (can it fail? is its oracle independent of the painter it judges?);
the oracle's design (would it pass if all five painters were wrong in the same way? if one drew nothing?); contrast (is the
threshold stated, computed how, for which pairs — and what does it print for the worst hue in each view today?); what gives way
on a crowded row and whether the density floors and the left-off cap move; the script painter against the page's CSP and the
no-reload swap of stage C; print; the archive's allowlist and Python 3.10; the released archives 2.2.1, 2.2.2 and 2.4.0 opening
a 2.5 export with the new layout fields (`ADDED_2_5`); the size of each sub-stage; whether each brief stands alone for a builder
on a weaker model.

RETURN (under 400 words) a numbered list. Each finding: id (`D2T-nn` for truth, `D2B-nn` for build), severity (blocking | gap |
note), the claim attacked (quote the plan's words and where), the EXECUTED evidence (the exact command and the line it printed
— or "READ: <file>:<name>" where reading is the evidence), and the change you propose. Then: what you tried to refute and could
NOT (it held), and what you did not reach. The detail goes in your notes file.
