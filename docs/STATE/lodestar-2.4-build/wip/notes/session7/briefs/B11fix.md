# Brief B11fix — close what B11's verifier found (V1, V2, V3). Sentences and tests; no layout, record, route or number.

Read $B/COMMON-S7.md first (B=/tmp/claude-0/s/145695053445/scratchpad/build). Your id: `B11fix`. Notes: $B/notes/B11fix.md. Scratch: $B/scratch/B11fix/.
YOUR CHECKOUT: $B/wt/B11fix, detached at 9c7c25f4 (B11 and B10fix are IN; the archive is current). Edit only there.
Read: the verifier's notes $B/notes/B11-verify.md IN FULL (its findings V1-V4, every surviving mutant with its
real-route proof and the tests it proposes by name), the builder's notes $B/notes/B11.md (the helper `words()` in
src/schedule_forensics/reports/onepager.py, the census in tests/lodestar/test_lodestar_schedule_words.py and its typed
table), CONTRACT.md G30 / G48 / G34 / G35, STAGE-RULES.md. You OWN, for their SENTENCES only: the files B11 changed
(`git -C /home/user/Schedule-Manipulation-Analysis-Tool-Experiment show --stat 9c7c25f4`) and tests/lodestar/test_lodestar_schedule_words.py. Not yours: any control or
card (stage C), reports/pptx.py's generic left-off lead, web/onepager_common.py.

1. **V1** — three sentences of a PURE schedule pair still use a sheet's nouns on the real server: "... prior and ...
   current row(s) matched by Unique ID" (reports/onepager_compare.py ~:723), "N row(s) run past the date window's
   edge" (~:1721), the DATA caption "... a matched task had in the prior list" (web/lodestar_studio). Reproduce each
   on the real server FIRST (your red), route it through the helper, add the verifier's
   `test_a_schedule_pair_never_counts_its_tasks_as_rows` (red before, green after). An Excel pair keeps its bytes.
2. **V2** — the census does not hold what it claims: 15 of the verifier's 91 mutants survive and are non-equivalent.
   For EACH survivor in its notes: re-apply the mutant in a scratch copy, see today's tests green (your red), write the
   test the verifier names (or a better one), see it red under the mutant and green on the tree. Mutants it marked
   equivalent or not shown non-equivalent: say so, do not chase.
3. **V3 — RULED by the lead:** a schedule document is not "a list" and holds no "rows". Where one of these is said
   of a schedule document ALONE, it takes the schedule's own words through the helper, each seen in the census first:
   "List cleared." ; "Parsed rows —" ; "▦ DATA and the Excel list:" ; "(the list does not fit one page)" ; and the
   loose forms the builder listed as left ("N rows left off", "Rows left off the slide — N", LEFT_OFF_REASON /
   left_off_note) WHERE the function can know the document is a schedule (where it cannot — the Layout carries no
   `derived`, G43 forbids a new layout field in stage B — leave it and list it for stage D2 / F). In a MIXED pair the
   Excel side keeps an Excel list's words and the schedule side takes its own: a tie's advice must not tell the analyst
   to edit "rows" of a schedule. Extend the census's patterns so each of these is HELD (red first), and keep the
   Excel CONTROL finding them in an Excel session.
4. **V4** — nothing to build (the moved pin is accepted; G51's dash form waits for stage C's card): say so.
Mutants: at most 3 of your own. Gate: tests/lodestar/test_lodestar_schedule_words.py + every file B11's gate named
(its notes list them) + tests/reports/test_record_2_2.py (tripwire) + tests/reports/test_deck_fallback_schedule.py,
one pytest at a time; whole-tree ruff check / ruff format --check; mypy src/; bandit -q -r src; node --check on the
script if touched. You MAY rebuild the archive inside YOUR worktree to see the lockstep tests green; say "REBUILD
NEEDED" all the same. RETURN (under 250 words): per item the red line, the green line, the test's name; pins moved
(old -> new); files changed; what you left and why; UNVERIFIED.
