# Brief — the stage-C PLAN (LODESTAR 2.5: the studio — every control, rulings 15 and 16). Planner, skeptics, reviser.

Read $B/COMMON-S7.md first (B=/tmp/claude-0/s/145695053445/scratchpad/build). You edit NOTHING in any tree; you write
under $B/plan/. Read: $B/plan/CONTRACT-with-S7-amendments.md (ALL of it; the operator's ask and rulings 1-18 are the
authority), docs/STATE/lodestar-2.4-build/STAGE-RULES.md, NEXT-SESSION.md's "Session 6" section, the four maps
$B/maps/C-M1.md ... C-M4.md (TESTIMONY from today: verify what you build on in $B/wt/Cmaps), docs/DESIGN-SYSTEM.md's
Definition of Done, and — as the model of a plan that survived its attack —
docs/STATE/lodestar-2.4-build/wip/notes/session5/plan/STAGE-B-PLAN.md (shape only) with one of its briefs
(wip/notes/session5/briefs/B9.md).

## The PLANNER writes $B/plan/STAGE-C-PLAN.md and one brief per sub-stage, $B/plan/briefs/C<n>.md
- Sub-stages small enough for ONE agent each, in an order where each starts from a green tree; say which may run at
  the same time in separate worktrees (they share no file) and which must follow which. Every sub-stage: the files it
  OWNS, what it builds, the red-first tests BY NAME (red on the tree before it), the pins that MUST HOLD (B0's
  byte pins: an Excel list's world does not move — tests/reports/test_record_2_2.py and the six whole-export pins; the
  2.4.0 census pins), the pins that move by name, the mutants (at most 3 for the builder; the verifier runs the
  campaign), the gate, what is rendered in the four views, what it returns.
- It must cover D5 whole: the schedule card; the driving-slack section with the target picker (under the lead's
  provisional Law-1 ruling R-L1 quoted in $B/briefs/C-maps.md, as C-M2 left it standing or amended: say which);
  ruling 15 everywhere (hidden + one plain line; the actions' refusals stay the backstop); ruling 16 end to end (the
  rule C-M3's parity experiment supports, the item field, tables, record, exports, restore; what it shows on Compare
  — if the operator's words do not settle it, plan the SAFE default and list the question for the operator); B9's
  five open items; G51's words; every control a working form without scripting, each action undoable and logged;
  the script as an enhancement; all four views; the tests by form and by script.
- A QC-3 table: every load-bearing assumption of the plan, how it was tested TODAY (a command run in $B/wt/Cmaps or a
  scratch copy) and what fell. An assumption you could not test is UNVERIFIED and no sub-stage builds on it blind.
- The open questions: for the LEAD (design choices one place each, with your default) and for the OPERATOR (only
  what truly is theirs: what leaves the machine, what the slide shows, a number's meaning) — each as one plain
  question with 2-3 options and your recommendation.
Return under 350 words: the sub-stages (id, one line, files, depends on), the parallel groups, the open questions.

## A SKEPTIC attacks the plan (three lenses, one agent each; you did not write it)
`law1` (Law 1, security, what leaves the machine or sits on disk, the picker, hidden-vs-refused, hand-made requests),
`law2` (numbers: ruling 16's rule against MS Project's own figure, rounding, units, Compare, the record round trip,
the released readers, byte-equality of an Excel list's world), `arch` (architecture and UX: the no-script rule, undo
and the log, the four views, accessibility, state that can get stuck, sub-stage order and file ownership, test
feasibility, what the plan forgot from the CONTRACT — check EVERY sentence of D5, rulings 15-16 and "Stage C owes").
Each finding: id (SKC1-nn / SKC2-nn / SKC3-nn), the plan's claim, an EXECUTED refutation (a probe in
$B/scratch/<your id>/, run against $B/wt/Cmaps) or a quoted contradiction in the CONTRACT / the code, severity
(blocks | changes a sub-stage | note), a proposed correction. Write $B/plan/attack-<lens>.md. Findings you could not
execute are marked so. Return under 300 words.

## The REVISER rules on every finding and rewrites the plan
Re-run or re-read each finding first (a skeptic can be wrong: a refuted finding is recorded as refuted, with why).
Rewrite $B/plan/STAGE-C-PLAN.md and the briefs in place; keep a list "what fell in the plan's attack" in
$B/plan/REVISION-C.md (finding -> accepted / refuted -> what changed). Return under 350 words: the final sub-stages
and parallel groups, the findings accepted / refuted (counts and the three that matter most), the open questions
for the LEAD and for the OPERATOR as they now stand.
