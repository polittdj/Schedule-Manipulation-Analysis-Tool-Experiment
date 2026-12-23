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
