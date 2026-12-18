# DD-V1 RETURN — DD (the data date starts at the file's status date), STEP 2 first verifier, session 19 (lead A185)

Verifier DD-V1, Fable 5.2 (effort high), 2026-12-17 16:42Z-__END__ (`date -u`). Brief: $B/lanes/DD-BUILD.md. Verified against
DESIGN-DD-v3 + R-178 + R-180; the builder's notes were read only after my campaign was written ($B/notes/DD-V1.md §1).
Nothing tracked was edited; nothing committed or pushed. T = $B/wt/DD (f197e16 + the build; `git diff f197e16` sha256
d8697b3c…). All runs used copies under $B/scratch/DD-V1/copies (BUILD = T's diff on `git archive f197e16`, checked equal to
T; PRIS = pristine f197e16; PRISW = pristine src + the build's tests; PYZ = the archive rebuilt there; mut_* = one mutant
each). Every run printed its IMPORT path. Probes: $B/scratch/DD-V1/probe/; logs: $B/scratch/DD-V1/runs/.

STATUS: FINDINGS. 0 PRODUCT. The NUMBERS line holds (re-run, and by an independent oracle). 8 TEETH, 2 TEXT, 5 NOTES.

## What holds (each executed)
1. **The diff is only DD's**: 17 modified + 1 new test module; DESIGN §5's files plus docs/DESIGN-SYSTEM.md (one sentence,
   R-97's class). web/app.py untouched; lodestar/LODESTAR.pyz untouched (REBUILD NEEDED stands).
2. **Witnesses**: BUILD `40 passed in 115.39s`; pristine src + the build's tests `37 failed, 3 passed` (the 3 are the
   guards G1, G2 and the POLARIS² import guard). __W310__
   The archive rebuilt in a copy, run AS A PROGRAM under `python3.10 -I` and 3.13 `-I` by my own HTTP probe through DD's
   paths: 42 facts, `DIGEST 10dad68b82f2f9de16c35e8fd96ef291` on both, stderr empty on both.
3. **The NUMBERS line** (the committed census, clock pinned 2026-12-12), re-run by me on BUILD:
   `{'files': 72, 'read': 72, 'status': 67, 'seam_eq_status': 67, 'differ': 0, 'shaded_clock': 10375, 'named_clock': 274,
   'shaded_default': 10375, 'named_default': 274, 'K_moves': [(…/mpp/Hard_File.mpp, 2, 1), (…/fuse_hardfile/Hard_File.mspdi.xml.gz, 2, 1)]}`;
   on pristine f197e16 with the status date TYPED: the same TOTAL, and all 72 per-file lines identical (`diff` empty).
   **Independent oracle** (each file's `<StatusDate>` by ElementTree — the 29 .mpp through the converter run by my probe —
   against the date the product DRAWS: /api/state, the legend text on EVERY slide of the exported PPTX, the record and the
   Title; Timeline, then Compare with the file in both slots):
   `{'files': 72, 'oracle_status': 67, 'oracle_none': 5, 'state_ok': 72, 'legend_ok': 72, 'legend_absent': [], 'legend_bad': [],
   'record_ok': 72, 'cmp_state_ok': 72, 'cmp_legend_ok': 72, 'stamps': {'17:00': 64, 'none': 5, '07:00': 2, '08:00': 1}}`.
4. **R-178** (my probe, 108 checks, 0 failed): a typed date wins on both pages — the form door and /api/today, earlier than
   both dates and later than the clock, equal to the status date (still "set with the Data date control"), after a new
   load, Swap, Undo / Redo, a reload, a preview, and after a restore of every carrier (pptx, pdf, xlsx, Title-only; both
   pages); clearing returns to the status date, or to the clock with W4u. The alert shows for a reversed pair, mapped or
   not, typed or not (words without the clause), never for equal dates, a missing date, after Swap, or on the Timeline.
   Default words W1, W1u, W2, W3, W4 (both forms), W4u, W6 (both), W7, W7u, W7c, W8, W9 (five forms), W10: character for
   character as DESIGN §3 / R-180. The two JS sentences (palette, demo line) read in a headless Chromium: as designed.
5. **LAW 1** by DIFFERENTIAL (only the named `<StatusDate>` differs between two sessions; every zip member and PDF stream
   inflated): the PRIOR's status date changed or removed -> the Compare pptx, pdf and xlsx are byte-identical; under a TYPED
   date the drawn slot's status date changed or removed -> identical (Timeline and Compare); positive control (nothing
   typed, the CURRENT's changed) -> they differ in exactly the record, the slide and the settings sheet. No new message
   carries schedule text (dates only); the one new refusal echoes no value; server stderr empty in every probe.
6. **Moved pins**: P1-P4 keep the old line in a comment with R-180 named; no assert deleted. BUILD `151 passed`; pristine
   + the build's tests `19 failed, 132 passed`. Teeth: M4 -> P1 3 red; M7 -> P1[pptx]; M12w -> P1[xlsx]; M5 -> exactly P2's two.
7. **Gate**: ruff check . clean; ruff format --check . 2504 files; mypy 2.3.1 strict 195 files clean; bandit exit 0;
   node --check every static js. test_lodestar_pyz.py `36 passed` and test_lodestar_py310.py `11 passed` on the rebuilt copy.
   __GATE__
8. **A10 executed** (was "by reading"): pristine f197e16 restores DD's nothing-typed exports on all six carriers.

## Findings
__FINDINGS__

## UNVERIFIED
__UNVERIFIED__
