# Fix notes, fix round 1 (LODESTAR 2.9.0), 2026-12-23
## F1: R-A193-24, 25, 26 and the 3.10 upload mutation (84b8df01)
- **R-A193-24.** `OnePagerDoc.unread` (last field): the Unique IDs of the selected tasks the reader withheld, in row order. Record: a list's `unread`: `["210"]`, only where there is one; no format number. Excel: sheet
  "Work not read (restore)" (List, Unique ID) and the count `{slot} tasks whose work could not be read` in the settings, held by `check_sheets`. `unshaded_named` answers from it where the document holds no schedule: same two notices, same
  sentences, "not read" without the reader's reason (the reason does not travel). Refused by name: an empty list, a stranger, a number, one twice, one on an Excel list, and one that is a milestone, split or shaded.
  - A schedule the session let go past its bound of eight now names those bars too (before: nothing).
  - A deck that lost its record loses `unread` with it; the README says so.
- **Released 2.8.1** (`git show efa90cea:lodestar/LODESTAR.pyz`, sha256 1f469392bbfe6fe0, run as a program): Hard_File_updated2 with its two split tasks taken out (format 4, `unread` ["210"]) and the pair with Hard_File_updated, each
  as pptx, pdf, xlsx and stripped pptx: 8 of 8 opened with every item. With the split tasks in (format 8): 4 of 4 refused by name. So `unread` needs no format 8.
- **The three new digests in `RECORDS_OF_2_8_1`** were written by that archive (test-only modules it lacks came from the clean `efa90cea` tree); the same script gives the eight old digests again.
- **R-A193-25.** `RESTORED_PRIOR_STOPS`, in the notice `restored-stops`, where CURRENT's own sentence is not said, PRIOR is a restored list with no pieces, and a PRIOR bar is on the slide (the outline of a moved bar, a REMOVED task's; not a
  diamond, not a row that did not move). Both sides restored: the one sentence that was there ("This slide was restored ..."): no stop is drawn, so none looks new.
- **R-A193-26.** Witnesses: Compare, a summary above its NEW and REMOVED own tasks, under a new outer summary, and not above a task that left it (c3 to c6, o6); the window's next summary out (o24); 7.0 pt from both sides at 7.14 and 6.94 pt
  (o20, o21); the old seam past one slide (o26); a Timeline split in its second schedule only (r3); `parents` on an Excel list (r5); the cap over two lists (r8). Lead notes at the seven changed counts of V1-6. The file name V1-6 names in
  `tests/conftest.py` was already right.
- **3.10 module:** `ConnectionResetError`. The healthy archive under the same `raises`: "DID NOT RAISE". Module: 23 passed on CPython 3.10.20.
- **Red first.** On 158f1101's `src/` with the new tests: record_pieces 64 of 167 red; restored_shading and stopped_tasks 19 red. **Mutants**, each in a copy, red by name: 9 (order), 17 (record), 9 (page). One lived at first (an unread task that is
  split: its witness was shaded as well); its witness has the done part taken off now.
- **For the lead, not changed.** (1) The restored-stops question is asked of each LIST. A Compare exported whole by 2.9 whose CURRENT has splits and whose PRIOR has none comes back with PRIOR's sentence, though that file is format 8 and does say where
  work stopped (`doubt.py`: live 0, restored 1). CURRENT's sentence and a Timeline of several do the same since builder 2. Cure: the restore marks a schedule list of a format-8 record as told. (2) A live PRIOR whose bar could not be read has a whole
  outline and no notice (the page names CURRENT's bars only, pinned by a test): in the README's limits.
- **Looked at,** Bright: the restored Timeline (both notices, "not read") and a Compare with a restored PRIOR (outline whole, CURRENT in two pieces, the new sentence). Other views, print, PowerPoint and Edge: not looked at.
- **Byte check, 84b8df01:** 1,015 cases, 5,075 cells, 0 differ from `efa90cea` with 2.8.1's rules put back (the helper now drops `unread` too).
- **Gates, 84b8df01,** a frozen clone, a module at a time, four side by side: the 143 modules that are touched or name what changed, then the other 67 of `tests/lodestar`, `tests/reports`, `tests/guards`, the One-Pager's web tests and the
  root. Red: the four known ones (2 `pdfdetach`, 2 `test_onepager_caption_browser`). `test_mutation_schedule_forms_left_to_navigate_are_counted` timed out once under load; its module passed whole on the second run (162). Statics clean, archive current.
  `tests/installer` not run (red by design until the close-out). The full suite: not run.

## F2: the second verifier's V2-1 to V2-6 and V2-8, and the test caches (30c31eb2, aac9256b)
- **Reproduced first, all of them:** V2-1 with the verifier's own `wp.py` on 9a0e0910 (h2 -> h1: 210 outlined whole, no notice); V2-2 and V2-3 by the new tests on that source; V2-4 to V2-6 by his mutants (below).
- **The test caches.** `with old_rules():` is a context now (four callers changed) and `as_2_8_1` stands on it: `forget_test_caches` empties every `functools` cache a loaded module under `tests/` holds, as the old rules begin and when they are over. Counted as
  a class: `old_rules` had the same leak as `as_2_8_1` (4 modules use it). `put_back_2_8_1(setattr)` stays for the lead's script. Three tests in `test_onepager_waterfall.py`, in one process; red with no clearing (2), none at the start (2), none at the end (2).
  - CI's order, `shard4.txt` (158f1101) up to `test_onepager_progress_exports`, 42 modules in one process: 1,572 passed. That module is in shard 3 now: its 46 modules in order: 2,009 passed, 1 red, the installer lockstep test (by design).
- **V2-1.** Notice `prior-stops-unread`, title "Work stops that could not be read": "LODESTAR could not read where work stopped on this prior outline, so it is drawn whole. A stop that looks new beside it may not be." Each by Unique ID and name, with the reader's reason
  while the schedule is held; asked of `OnePagerDoc.unread`, so a restored or let-go PRIOR is named too. Only where an outline is on the slide (moved, or REMOVED). A CURRENT Excel list with no Unique IDs is asked by the row's place. Page only. The README limit is gone.
- **V2-2, shaded, not disclosed.** A piece that ended (its own instant) on or before the Stop is finished: the done day is never before the day it ended (`_piece_over`). Where that is the bar's first day the done part is `LEAST_PART`, 0.000001, the least six places
  can say: it rounds to day 0, so the one-day piece is shaded whole, nothing else, no mark; it comes back from all three exports. Of the 196 split tasks in the 15 golden files exactly one changed: File2's 4593, None to 0.000001.
  The tests' two truths learned the rule from MPXJ's instants and the raw Stop (lead notes; File2's shaded split bars 95 to 96).
- **V2-3, by the log's own ruling** ("never at another piece's end"). Where a window opens on the day a piece resumed (as drawn), a bar carries one label with both dates, off its pieces, as any bar whose date has no place (`opens_on_resumed_work`, both slides). The stop
  stays out of view (V2-4 pins it: no dots, no legend entry). A window that opens a day later cuts the piece and keeps the plain bar's dates, as before.
  - Cost, every resume day shared by three or more tasks, windows of 60 and 180 days: Large_Test_File 0 slides, once smaller type (9.61 to 8.92 pt); File2 from 2025-03-11, where 82 of 92 tasks resume: 2 slides to 3 at 60 days, 2 and 2 at 180. Else no change.
- **V2-5, V2-6.** Hand cases for the dots under a check and under a NEW tag in a stop; the split prior outline's dash, emptiness, ink and alt text in the PowerPoint, its paint in the PDF, its fill, stroke and dash on the page.
- **V2-8** said in the README, with V2-2 and V2-3 in a sentence each; V2-3 also in DESIGN-SYSTEM 7c.
- **Red first.** On 9a0e0910's `src/`: V2-1 4 of 4 tests; V2-2 the shading truths of File2 in the layout, the PowerPoint and the PDF; V2-3 5 tests. **Mutants**, each in a copy: 30, 29 red by name, the verifier's s10, o12, o13, c14, x7, x8, f5 and j11 among them. Two of
  the 29 lived at first (the first piece over, not the last; the task's last piece counted) and have a case each now. The one alive is equivalent (`opens_on_resumed_work` asked of a stop's start too: the piece in view has no width, so no date fits it either way).
- **V2-7 not done:** the lead's list says backlog (o9, j9, j10, u5, u6; one assert each).
- **Looked at,** the page in Bright only: 4593 (its first piece shaded), 6997 and the other three from 2025-01-06 (one label each, no dates at a resumed piece), 6997 REMOVED in its stop. Other views, print, PowerPoint and Edge: not looked at.
- **Byte check, aac9256b:** 1,015 cases, 5,075 cells, 0 differ from `efa90cea` with 2.8.1's rules put back (the helper now drops `_piece_over` too; its own test, red without that line).
- **Gates, aac9256b,** a frozen clone, a module at a time, four side by side: the 210 modules of round 1 (every one that is touched or names what changed among them). Red: the four known ones (2 `pdfdetach`, 2 `test_onepager_caption_browser`) and one true change,
  `test_onepager_progress_layout`'s witness 4593, pinned None: 0.000001 now, with a lead note, and a finished 3-pt piece is asked to end at its own end exactly; that module is green again (120). Statics clean, archive current. `tests/installer` and the full suite: not run.
