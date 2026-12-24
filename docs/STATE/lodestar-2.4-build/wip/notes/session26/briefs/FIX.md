# The fixer of LODESTAR 2.10.0: verifier 2's findings (rules: COMMON.md; rulings R-A195-24 withdrawn, 27 to 30)
Work in the main checkout on `claude/amazing-archimedes-78n7r7`, alone in it. Notes: `../FIX-NOTES.md`. Commit small, never push; trailer lines as in B1.md. Read VERIFY-A195-opus2.json; its scripts are in `/tmp/claude-0/s/136670852619/scratchpad/v2w/`.
1. Each finding first as a RED test on the tree as it is, then the fix: R-A195-27 (page, PowerPoint, PDF; the population of all possible data dates on the long list, calendar and fiscal, half years / quarters / months on top; the second calendar judges the names), R-A195-28 (for
   every pair and triple of rows, on 832, 730, 709 and 607 pt: a slide of exactly the stated length draws the row, from at least 400 start dates; one unit longer may not), R-A195-29, R-A195-30.
2. Witnesses for the living mutants of verifier 2 named in R-A195-27 to 30's section, each red on its mutant.
3. `test_a_slide_printed_after_the_demo_restored_it_says_the_states_line[deck of a list, all dates]` races a 2.4 s demo step against the layout (Builder 4's timing note; verifier 1 met it too). Find out whether the PROGRAM or only the test depends on the machine's speed. Make the test wait
   for the state it needs; weaken no assert. If the program itself misbehaves on a slow machine, say so in `lead_ruling_needed`.
4. README, USER-GUIDE, DESIGN-SYSTEM 7c: every sentence the fixes touch, the untrue one of verifier 2 ("The row under it still says its period"), and "A choice is drawn at once".
5. Mutants on every changed line that carries a rule. Statics, `python tools/lodestar/build_lodestar.py`, the timescale and percent files, tests/lodestar and tests/reports in parts under 4 minutes, at most 3 processes at once.
Return: commits, each finding with its red and its fix, mutants, tests changed with their lead notes, defaults taken, lead_ruling_needed.
