# LANE RS — the restore route (R-139 Q6, R-160; LAW 2). T = `$B/wt/RS` (detached at #738's head 16e742d). Lead A183.
THE HOLE (CONV-D's M4, `$B/notes/CONV-DESIGN.md` lines ~42-46 — re-measure, it is testimony): a record (deck / PDF / workbook /
JSON) written by an earlier LODESTAR — pre-C' (f258dcdc's tracked pyz) or with the July converter — restores its done-part cells
as written: the bars come back shaded across a stop and the page says NOTHING. A record carries no build identity, so LODESTAR
cannot tell which build wrote it.
WHAT MUST BE TRUE AFTER (R-160): whenever the page shows a document RESTORED from a record (every door: the JSON record, the
workbook form route scripted AND with JavaScript off, the PPTX and PDF carriers, each of Compare's two slots) and that record
carries at least one done part, the page shows ONE sentence (the default words in R-160, from ONE source); a document read from
the schedule itself (the .mpp / MSPDI / workbook list loaded, not restored) never shows it; a restored record with NO done part
never shows it. PAGE-ONLY: never in an export (PPTX / PDF / XLSX), the record, doc.notes, a repr or the page's JSON block; the
record format unchanged; restore behaviour otherwise unchanged (the shading itself is NOT removed — the sentence says what it is).
After a later load of the .mpp into the same slot, the sentence is gone. Find the seams BY NAME (grep): the restore path
(`reports/session_payload.py` restore_payload / its callers), how the page knows a document is restored (CONV's D4 used
`doc.schedule is None` after a restore — check it, and a held-schedule release past MAX_HELD, which must NOT look like a restore:
STOP if it cannot be told apart), the notices of `web/lodestar_studio.py` (`_unshaded_notices` and friends), Compare's slot lines.
THE BUILDER (RS-B, Opus high) OWNS in T: the page side (web/lodestar_studio.py and any small helper it needs), the minimum in the
restore path to carry a page-only "restored" fact if none exists (STOP first if that means a field on a type a writer reads), new
tests under tests/lodestar/. QC-3 FIRST: measure the hole RED on T by building a pre-C' record (build the pre-C' archive from
f258dcdc into scratch, write a deck with it on the committed twin 00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp), restore it on
T: shaded, no sentence. RED FIRST per door; mutants in copies, each red BY NAME (the sentence on a non-restored doc; missing on
one door; leaking into an export / JSON block; shown for a record with no done part; surviving a reload). Gate per _COMMON-S16;
REBUILD NEEDED if an archive member changed. Run every tests/lodestar/*browser* file that names a function you changed.
THE VERIFIER (RS-V1, Opus high; edits nothing): every door through the BUILT archive (build it into scratch) under python3.10 -I,
RENDER and LOOK (screenshot) with a pre-C' deck and a July-converter deck; the LAW 1 / page-only checks with your own scan (teeth
shown); a held-schedule release (MAX_HELD + 1 loads) never shows the sentence; your own mutants; the lane's files whole. Findings
PRODUCT / TEETH / TEXT / NOTE.

# LOOP 1 (R-161). THE FIXER (RS-FIX1; tests ONLY in tests/lodestar/test_lodestar_restored_shading.py — NO src edit, no existing
# assert changed): add tests that kill RS-V1's V6 (Timeline READ from its file + Compare holding a RESTORED record -> the Timeline
# shows NO sentence, Compare shows it), V7 (after a restore, choosing a date window keeps the sentence) and V11 (after a restore,
# typing a data date keeps it). Re-create V6 / V7 / V11 from `$B/notes/RS-V1.md` in COPIES; each new test red BY NAME on its
# mutant, green on T. ruff / format; the file whole.
# THE RE-VERIFIER (RS-RV1, Opus; edits nothing): the diff tests-only and no existing assert changed; V6 / V7 / V11 and RS-B's 12 and
# RS-V1's 8 mutants each red BY NAME; the file whole. PASS / REOPEN.
