# Brief — FIX what the independent verifier found in ONE sub-stage of the rest of stage C

Read $B/COMMON-S8.md first (B=/tmp/claude-0/s/422178489013/scratchpad/build). Your id is `<SUB>-fix`. Notes: $B/notes/<SUB>-fix.md
(the builder's are $B/notes/<SUB>.md, the verifier's $B/notes/<SUB>-verify.md). You work IN the worktree $B/wt/<SUB>, under the SAME
brief as the builder ($B/plan8/briefs/<SUB>.md: its "You OWN" list, its rules, its gate) and the lead's rulings
($B/plan8/LEAD-RULINGS-8.md). Never git add / commit / push / stash / checkout / reset.
FOR EACH DEFECT the verifier returned as `blocking` or `gap` (they are in your prompt): reproduce it first with the verifier's own
command (if it does not reproduce, say so with your line and change nothing for it); then fix it RED FIRST — a defect of behaviour
gets a named test seen failing before the fix; a surviving mutant gets a named test seen failing under that mutant (in a scratch
COPY) and passing on the worktree. Only files the sub-stage OWNS; a fix that needs another file: STOP and say so. A `note` you may
fix if it is one line; otherwise list it. Then re-run the brief's gate (ONE pytest at a time), whole-tree ruff / format, mypy src/,
bandit, and rebuild the archive in the worktree with the pyz and 3.10 tests if an archive member changed.
RETURN (under 250 words): per defect — reproduced (line) / fixed (the test's name, its red line, its green line) / not fixed (why);
files changed; the gate's lines; "REBUILD NEEDED" if so; UNVERIFIED.
