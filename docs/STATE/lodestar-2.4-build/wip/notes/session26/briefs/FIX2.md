# Second fixer of LODESTAR 2.10.0: the box gets Apply (rules: COMMON.md; R-A195-32, 33)
Work in the main checkout on `claude/amazing-archimedes-78n7r7`, alone in it (verifier 3 judges bc98710 in its own clone). Notes: append to `../FIX-NOTES.md`. Commit small, never push; trailer lines as in B1.md.
1. **Apply.** The four lists of "Timescale…" no longer commit themselves (no `data-ls-auto`); one "Apply" button, looking and behaving as "Apply dates" of the Date window pane does, with and without scripting, reachable by keyboard (Enter in a list does what it does in the Date window pane). After Apply the lists show the rows
   as they stand (longest on top), focus stays on Apply, a refusal is said in the box and the lists KEEP what the person had chosen, so that one list can be put right. A box with choices not yet applied must not lose them when the page redraws for another reason (scrubber, window, toast), nor show them as applied: do what the
   Date window pane does with unsent dates, and say what that is. Undo is one step per Apply.
   Red first: from years / quarters / months to months / weeks / days, set in every one of the six orders, then Apply: one step, no refusal, the right rows.
   The tests of the old way (each list commits itself, fast second choices) are replaced, not loosened: each with a `lead note:`.
2. **The toast** (R-A195-33), red first: days that do not fit.
3. **Two sentences of verifier 3's early notes:** on Compare the explanation says "a number after a name is the CURRENT schedule's own % complete" while the numbers are hidden; the README says Hide takes the number "off its PowerPoint and PDF", but the PowerPoint's alt text and the hidden record still carry the percent for Restore: say so plainly
   (LAW 1: a person who hides a number must know that the file still holds it), in the README and the USER-GUIDE.
4. Documents that say a choice is drawn at once. The box's look in the four views at 1440 and 360 px: look at each shot.
5. Statics, `python tools/lodestar/build_lodestar.py`, tests/lodestar in parts under 4 minutes, at most 2 processes at once; mutants on the changed lines.
Return: commits, what was built, mutants, tests changed with their lead notes, what you saw, defaults taken, lead_ruling_needed.
