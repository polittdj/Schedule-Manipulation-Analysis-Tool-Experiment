# RS-B RETURN — lane RS builder (R-160), Opus 5.5, 2026-12-12 13:46Z. Status: DONE. Notes: notes/RS-B.md.
QC-3: the hole is RED on T, measured fresh. Pre-C' archive (f258dcdc's pyz) and July-class records (the head
archive fed the twin's XML with TimephasedData stripped) give 9 done parts each. All 18 exports restored on T: shaded, no sentence.
Premise that fell: "schedule is None = restored" is false on its own, because a doc let go past MAX_HELD also has no
schedule. The rule is: restored = schedule None AND schedule_digest "" (a let-go doc keeps its digest). Nothing else changed.
BUILT (web/lodestar_studio.py only, +40): RESTORED_SHADING (R-160's words, one source), restored_shading(doc), a page-only
notice in page_model.
New tests/lodestar/test_lodestar_restored_shading.py (48). RED FIRST: 31 failed / 16 passed on unchanged src, every failure
at a sentence assert. The predicate test errored before the change (no restored_shading). GREEN: 48 passed.
Mutants (copies): 12 of 12 red by name. M1/M1b: the sentence on a non-restored doc. M2a-c: missing on Compare / scripted /
no-script. M3a/b: leaks into the layout JSON / doc.notes. M4: shown with no done part. M5: survives reading the file
again. M6: a let-go doc looks restored. M7: either Compare slot.
Built archive (scratch only) under python3.10 -I: 18 of 18 restores show the sentence (head archive: 0 of 18).
Rendered, 4 views, looked at.
Pins moved: none. REBUILD NEEDED.
Gate: 24 lodestar files green; 2 browser files green; ruff/format/mypy/bandit clean.
READING for the lead: on Compare the sentence follows the CURRENT slot (the only bars shaded). A restored PRIOR next to a
re-read CURRENT shows nothing until Swap moves it into CURRENT. Both directions are tested.
UNVERIFIED: the .mpp door itself (tested with MSPDI through the same path); the notice title ("Shading from a restored
file") is my default.
