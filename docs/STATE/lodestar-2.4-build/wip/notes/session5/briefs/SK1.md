# Brief SK1 — attack the stage-B plan: Law 2 and architecture (READ-ONLY; probes in /tmp/claude-0/s/681654402863/scratchpad/attack/sk1/)

Read /tmp/claude-0/s/681654402863/scratchpad/plan/PLAN-COMMON.md, CONTRACT.md (as amended; `git diff -- docs/STATE/lodestar-2.4-build/CONTRACT.md`
shows what changed), STAGE-RULES.md, /tmp/claude-0/s/681654402863/scratchpad/plan/STAGE-B-PLAN.md and every brief in /tmp/claude-0/s/681654402863/scratchpad/plan/briefs/B*.md. ASSUME THE
PLAN IS WRONG and try to show it, with executable reproducers:
- NUMBERS: the slack comparator and its rounding (does LODESTAR's shown figure equal the product's Path page on the
  same input, ties and negatives included?), the change as a difference of SHOWN values, percent, the milestone rule
  (G28) against what the product draws, duration extras across day lengths.
- THE RECORD: format 4 across its four carriers, the round trip, what the RELEASED 2.2.1 / 2.2.2 / 2.4.0 archives do
  with a format-4 export (the 2.4.0 archive is main's: `git show bb33bd23:lodestar/LODESTAR.pyz`; G24 names only
  2.2.x — is 2.4.0's behaviour planned for?), G25's oracle independence.
- THE CUT: a sub-stage that needs a symbol a LATER one builds; a file owned twice; a pin moved by two sub-stages; a
  red-first test that cannot fail; a sub-stage too big for one context; POLARIS² gaining an attribute (G11, G23);
  a new module or static file nobody registers in the archive; Python 3.10.
Write /tmp/claude-0/s/681654402863/scratchpad/attack/SK1.json: a list of findings {id, severity (blocker / major / minor), claim, evidence (command and
its output, or file:line), reproducer path, the change to the plan or contract it calls for}. A claim you could not
test is UNVERIFIED, not a finding. RETURN (under 150 words): counts by severity and the blockers in one line each.
