# Brief — independent verification of B11 (the words). You did not build it. Try to REFUTE it.

Read $B/COMMON-S7.md first (B=/tmp/claude-0/s/145695053445/scratchpad/build). Your id: `B11-verify`. Notes: $B/notes/B11-verify.md. Scratch: $B/scratch/B11-verify/.
You change nothing in $B/wt/B11 (the builder's worktree, READ-ONLY to you) and nothing in the main tree. Work on
scratch COPIES: `cp -r $B/wt/B11/src $B/wt/B11/tests $B/wt/B11/tools $B/wt/B11/pyproject.toml` (and what else you need)
into your scratch, and run there with PYTHONPATH=<copy>/src. The pristine side is `git -C /home/user/Schedule-Manipulation-Analysis-Tool-Experiment show 0fa9be0a:<path>`
or a copy made with `git -C /home/user/Schedule-Manipulation-Analysis-Tool-Experiment archive 0fa9be0a src tests | tar -x -C <scratch>/pristine`.

The claim: after B11, no sentence LODESTAR shows or exports about a SCHEDULE document cites a spreadsheet column, "the
status column", "a list carries no calendar", "row N", "the sheet", "No usable rows" or "load a one-pager list first";
an Excel list's sentences keep their BYTES in LODESTAR and in POLARIS²; LODESTAR invites .mpp / .xml and POLARIS² stays
Excel-only. The builder's brief: $B/briefs/B11.md (and the session-5 brief it points to); its notes: $B/notes/B11.md.

Attack, at least:
1. The census can SEE: does it read inside the PowerPoint (every member, notes and alt text), the PDF (inflated
   streams, the attachment), the workbook (every sheet, shared strings)? Plant a false sentence in each carrier by a
   mutant and see the census go red BY NAME. Mutant campaign (10-16, in copies): one per sentence function the builder
   routed through the helper (bypass it), the helper's switch inverted, a "row N" left in one left-off line, the
   control's patterns narrowed, `accept` widened on the risks input, POLARIS²'s EMPTY_SENTENCES given the addition.
   A survivor is a test gap: show it non-equivalent through the REAL route (the studio page or an export).
2. A schedule session of your OWN making (other fixtures than the builder's; a .mpp-derived MSPDI from
   tests/fixtures; a pair with a target; an unmapped upload; a slide that leaves rows off by capacity AND by the
   window; each restored through both doors): grep everything it shows and exports for the patterns AND for any other
   false statement you can find about a schedule (read the sentences as an analyst would).
3. The Excel side: byte-equality of an Excel list's sentences and six exports with the tree before B11 (B0's pins:
   tests/reports/test_record_2_2.py and the six whole-export pins) — run them; then diff the studio page of an Excel
   session before and after, byte for byte, outside the invitations Part 2 changes on purpose.
4. POLARIS²: its One-Pager pages' words unchanged (tests/web/test_onepager_page.py, test_onepager_surface_uid.py);
   `_EXPLAINERS["One-Pager Compare"] is COMPARE_EXPLAINER` still the very object.
5. Law 1 / G35 / G49: no left-out task's NAME, undrawn target's name or file property in anything exported
   (tests/reports/test_deck_fallback_schedule.py's carrier census still green and still able to see).
6. G51's words, B10's, B5's (the owed list in $B/briefs/B11.md): each true on the page you render.
7. The gate the builder reports: re-run its named files (one pytest at a time), whole-tree ruff / format, mypy, bandit,
   node --check; Python 3.10 on the archive members it touched.
Verdict PASS / PASS-WITH-ISSUES / FAIL; each defect with id, severity (blocking | gap | note), the executed evidence,
a proposed fix (a test by name for a gap). Return under 350 words; the detail in your notes.

## ADDENDUM (19:25Z) — a second, independent B11 build was verified by ANOTHER session; its defects are YOUR checklist
Session A172's own B11 build (a different agent, a different worktree; NOT the one you verify) was found NOT READY by
its verifier. That verifier's notes are in the MAIN tree: /home/user/Schedule-Manipulation-Analysis-Tool-Experiment/docs/STATE/lodestar-2.4-build/wip/notes/session6/B11-verify.md (249 lines; the rejected diff is
/home/user/Schedule-Manipulation-Analysis-Tool-Experiment/docs/STATE/lodestar-2.4-build/wip/notes/session6/B11-worktree-NOT-READY.patch, against 1b59ed73). Read B11-verify.md IN FULL first. Each defect it reproduced there
is a failure mode this stage is prone to, so for EACH ONE show by execution whether the build you verify has it:
a B3 pin red on the tree; schedule pairs still citing "row N" on the REAL server; false sentences about an Excel
CURRENT list beside a schedule PRIOR (a regression on an Excel list's words in a mixed pair); a garbled refusal in a
mixed pair; the five sentences that build's census did not see (does THIS census see them?). Report each as
"absent (how shown)" or as a defect of your own with its evidence. Re-use that verifier's probes where they are
written down; trust none of its conclusions about THIS build.
