# DD-V2 — DD's SECOND verifier (NUMBERS + LAW 1), FABLE. T = $B/wt/DD (f197e16 + DD build + DD-FIX1 tests + DD-FIX2 E8 words).
Started 2026-12-18 00:38Z. Edits nothing tracked. BLIND to DD-V1* / DD-B* / DD-FIX* / DD-RV1* / DDR-* until this plan is on disk.
Read whole before the plan: S19-ROUND2.md, LEAD-RULINGS-A185 (R-175..R-187), LEAD-RULINGS-A186 (R-188, R-189), DD-BUILD.md,
`git -C T diff f197e16` (src + docs whole; tests/reports whole; the new witness file's header + harness + test names).
DESIGN-DD-v3.md is NOT on this machine ($B/dd holds only ATTACK-DDR.md + instr/): the requirement I verify against is
R-178 (the operator) + R-180 (F1-F8) + R-189 (E8 words), not the design text. UNVERIFIED against the design itself.

## CAMPAIGN PLAN (written 00:41Z, before any other DD note is opened)
REQUIREMENT (R-178): (a) the data date follows the CURRENT slot's status date (Timeline: its list's); (b) the computer's date
when a file has none; (c) a TYPED date always wins on both pages; (d) the reversed-roles alert shows even under a typed date.

C1 DIFF (STEP 2 (1)): the 18 files; only DD's seam; POLARIS's app.py:1497 untouched; statics.
C2 WITNESSES (2): test_lodestar_status_date.py + the 4 moved pin files RED on a pristine f197e16 copy (src reverted, tests
   kept), GREEN on T; 3.10 through an archive rebuilt in a COPY.
C3 MY OWN MUTANTS (3), in copies, each run against the DD witness file + the pin files — hunting the ones a first verifier
   would not think of (NUMBERS / LAW 1 flavoured):
   m01 data_date: status date wins over a typed date            m02 data_date: clock before status date
   m03 page_doc: Compare reads PRIOR                             m04 page_doc: Compare reads the Timeline's list
   m05 _get: exports of Compare take the Timeline's date         m06 _preview: date decided from st, not the copy
   m07 document(): status_date = start_date / .date() dropped / +1 day (off-by-one, the 17:00 time part)
   m08 build_payload: PRIOR's status date written too (LAW 1)    m09 build_payload: written under a typed date
   m10 build_payload: written for a non-derived list             m11 _record Title: status of the other slot
   m12 schedule_from_record: a bad status date read as None (not refused)   m13 _iso replaced by a lax parser
   m14 W6: `c < p` -> `c <= p`; `c > p`; guard re-added          m15 swap: status dates not swapped with the docs
   m16 restore: status date applied to the wrong slot            m17 xlsx settings row written for PRIOR
   m18 data_date_basis says "status" when the date is the clock's
   m19 restore_payload: st.onepager_today not cleared by a status-date export (typed date of the old session leaks)
   m20 launch tile: Compare's date taken from the Timeline
   A survivor = TEETH unless shown equivalent / unreachable.
C4 NUMBERS (4): (i) re-run the committed census ($B/dd/instr/census_dd.py) with its pinned clock on T and on pristine;
   (ii) MY oracle, independent of the code under test: for every schedule file the tree carries (tests/fixtures +
   00_REFERENCE_INTAKE: .xml / .xml.gz MSPDI by ElementTree; .mpp through the vendored MPXJ converter then ElementTree;
   .xer by my own PROJECT-table reader if the tool reads XER) read StatusDate's calendar date; then through the LIVE server
   (HTTP, fixed clock) compare: /api/state dataDate; the layout's red-line x recomputed from the axis by hand; the pptx
   legend + caption text; the PDF's drawn text; the takeaway bracket. Timeline for all; Compare (file as CURRENT, a
   different-dated PRIOR) for all; no-status files draw the clock. (iii) edge numbers: StatusDate time part 00:00 / 08:00 /
   17:00 / 23:59, a timezone suffix, a date-only value, an empty element, a leap day, a status date OUTSIDE the task span
   (far before / after), year 9999 / 0001 (R-180's F-8/A-2 conflict: measure what T alone does, name it as known/unknown).
   (iv) round trip: export -> restore (pptx / pdf / xlsx / Title-only) -> the same drawn date; re-export identical.
C5 R-178 (5): a matrix over {Timeline, Compare} x {state, page HTML, preview, pptx, pdf, xlsx, launch tile} x {nothing
   typed, typed, typed == status date, typed then cleared} x {after Swap, undo / redo, after restore of each carrier,
   after a second upload replaces the slot}: typed wins EVERYWHERE; clear returns to status (or clock). W6 with a typed
   date; W6 strictness; W6 never on the slide / in an export.
C6 LAW 1 (6): DIFFERENTIAL — two sessions equal except PRIOR's StatusDate (a sentinel date found nowhere else): every
   export byte (pptx / pdf / xlsx, inflated) identical, and the sentinel in none of its spellings (ISO, m/d/yy, m/d/yyyy,
   Excel serial, compact) — nothing typed AND typed; also after Swap+Swap; also the Timeline's export never carries a
   Compare slot's status date. New messages: no schedule text (a hostile task name / file name / StatusDate text in a
   record never echoed in a refusal, the server log or an error page). The process log (stderr) under those requests.
   POLARIS side: does POLARIS² reach `status_date` through the shared record reader (a LODESTAR export restored in
   POLARIS: what does its page draw, what does its re-export record, what does its toast say)?
C7 MOVED PINS (7): each changed assert in tests/reports/* read against f197e16: weaker or equal? Any assert deleted?
C8 GATE (8): ruff / ruff format --check / mypy 2.3.1 (+ 2.5.0 if a venv is cheap) / bandit / node --check; the test
   files naming a changed thing, one per run; py310 + pyz on an archive rebuilt in a COPY.
ORDER: C4 + C5 + C6 probes (my own scripts over HTTP; cheap, no pytest) FIRST, then C2 / C3 (pytest, one at a time), C8.

## LOG (times UTC, `date -u`)
00:41 plan on disk. Then opened DD-V1-RETURN / DD-RV1-RETURN (testimony): DD-V1 already ran a 72-file oracle, a 108-check R-178
      probe and a LAW 1 differential; DD-RV1 sampled mutants. My campaign stays my own (scripts $B/runs/DD-V2/p/*.py).
00:45 p2 (C4 ii) DONE — $B/runs/DD-V2/p2.out: my population = every tracked *.mpp + every tracked *.xml / *.xml.gz whose ROOT is
      MSPDI <Project> (ET) = 72 (29 .mpp + 43 MSPDI; 3 fieldmap.xml are not MSPDI; 1 tracked .xer — the door reads no XER).
      ORACLE: ElementTree on the file's own XML, direct child <StatusDate> of the root; the 29 .mpp through the vendored
      converter run by MY subprocess, then ElementTree. 67 with a status date, 5 none; all 67 raw texts are YYYY-MM-DDTHH:MM:SS.
      Through the LIVE server (HTTP reads; clock fixed 2026-09-01), per file: raw upload -> /api/state dataDate / dataDateStatus /
      chosen; mapped (40 tasks, one lane) -> layout.today_iso, today_x RECOMPUTED by hand from t0/t1/x0/x1, today_label, the
      takeaway bracket + its words, prov, the pptx legend on EVERY slide, the record, the PDF caption; typed (+11 d) -> state,
      legend, record (today set, no status_date); clear -> back. COMPARE (PRIOR = LTF 2025-02-07, CURRENT = the file): dataDate,
      status key, layout, pptx legend, record {"current": sd}; the alert EXPECTED BY THE ORACLE (sd < 2025-02-07) vs seen;
      typed on Compare (alert stays; Timeline follows the one setting); Swap -> 2025-02-07 + the mirrored alert.
      RESULT: TOTAL {'files': 72, 'with_status': 67, 'none': 5, 'alerts_expected': 3, 'alerts_seen': 3}; 14 mismatches, ALL in
      three checks of MINE that were wrong, each explained by p6.py: 8 x "status ISO text absent under a typed date" (the text
      is a TASK's own start / finish equal to the status date — record keys list has no status_date); 5 x "subtitle names the
      data date" (the 5 no-status files: data date == prepared date, the subtitle says it once); 1 x PDF caption (TP5: the date
      lies outside the plotted window of the 40 mapped tasks: "… lies outside the plotted window and is not drawn").
      TEETH of p2: on mutant X4b (a 07:00 stamp read as the day before) TP2_Bridge goes red on 10 checks by name.
00:47 p3 (C4 iii) — $B/runs/DD-V2/p3.out: 23 StatusDate texts on LTF; 22 match the hand rule (calendar date of the text;
      absent / empty / unreadable / pre-1985 -> the computer's date), the 23rd (two <StatusDate> elements) takes the first.
      00:00:00, 23:59:59, date-only, Z, -08:00, +14:00, .123, leap day: the text's calendar date. 1985-01-01, 2019, 2031,
      9998, 9999-03-01, 9999-12-31: drawn as the data date, no 500 at /onepager, /launch, 3 exports ("lies outside the plotted
      window and is not drawn" — the 500 of R-180 needs data NEAR the edge: R3 + R4's bound, not re-measured here).
00:50 p4 / p5: THE EXCEL EXPORT IS A FUNCTION OF THE DATA DATE (see FINDING T-1).
00:52 p7 (C6 LAW 1 differential) — $B/runs/DD-V2/p7.out: HOLDS (see below). p8 (C5) — p8.out: TOTAL {'ok': 92, 'bad': 0}.
      TEETH: p8 on mutant X3 -> FAIL by name (the Compare page's html date / words); p7 on mutant X5b -> A==R False x3 and
      the sentinel found in pptx / pdf / xlsx.
00:53 chain: T control `62 passed in 205.80s`.
00:57 3.10: the archive REBUILT IN A COPY ($B/mut/DD-V2/PYZ: `wrote lodestar/LODESTAR.pyz (1,966,662 bytes, 59 members)`,
      --check current), extracted, driven by `python3.10 -I` (3.10.20): p8 `TOTAL {'ok': 92, 'bad': 0}`; p7 (LAW 1) every
      line after IMPORT identical to the 3.13 run; stderr empty.
01:00 gate statics on T (no cache in T): `ruff check .` All checks passed; `ruff format --check .` 2504 files already
      formatted; bandit rc=0; node --check static/*.js rc=0; mypy 2.3.1 `Success: no issues found in 195 source files`;
      mypy 2.5.0 (DD-FIX2's isolated venv, `mypy 2.5.0 (compiled: yes)`) the same line.

## FINDING T-1 (TEETH on a NUMBERS seam; refutes R-189's "the xlsx draws no data date ... pinned as an equivalence")
THE CLAIM REFUTED: DD-FIX1 showed mutant V4 (a Compare EXPORT route takes the Timeline's date) byte-identical on the Excel
export for ONE pair (LTF -> LTF2) and pinned it as an equivalence (test_the_compare_excel_export_names_the_current_status_
date_only_in_its_record: "V4 ... changes NO byte of it"). It is not one: the workbook's Notes sheet states the DECK's slide
count, and the deck's K moves with the data date.
 p5.out: Timeline Hard_File: K=1 at its status date 2026-07-07, K=2 at 2026-12-12 -> the Excel differs in sheet "Notes":
   only@status ['none'] / only@clock ['This schedule needs 2 slides so that its labels stay readable (at least 5.0 pt)…'].
   Compare decks, the four Hard_File goldens, 12 ordered pairs x 7 dates: K moves with the date on 6 of 12
   (e.g. Hard_File_updated -> Hard_File_updated2: K=3 at the CURRENT's 2026-09-10, K=2 at 2026-12-12).
 p9 (reproducer over HTTP, clock 2026-12-12; PRIOR Hard_File_updated, CURRENT Hard_File_updated2, no Timeline list):
   T : state 2026-09-10 | pptx 3 slides | xlsx dfb090abe3e4 Notes "This comparison needs 3 slides…"
   X1: state 2026-09-10 | pptx 3 slides | xlsx e9e6c5b2b120 Notes "This comparison needs 2 slides…"   (workbook != its own deck)
   Timeline Hard_File: T xlsx 86d49c471447 Notes 'none' (1 slide) | X2 xlsx 225db7b3849e "This schedule needs 2 slides…"
 THE PRODUCT IS RIGHT on T (the workbook follows the page's date and agrees with its PowerPoint). The witness is missing:
   X1 (server._get: `actions.compare_workbook(st, self._dates("timeline")[0], made, NAME)`)  -> `62 passed in 200.48s`
   X2 (server._get: `actions.onepager_workbook(st, made, made, NAME)`)                        -> `62 passed in 216.19s`
01:04 X4a (lodestar_schedule.document: `(status_date - 1 minute).date()` — a 00:00 stamp read as the day before) -> `62 passed in 205.19s`.
01:07 X4b (`- 8 hours` — a 07:00 stamp read as the day before; TP2_Bridge_4x10_Calendar's stamp, 2 tracked files) -> `62 passed in 193.58s`.
      => FINDING T-2 (TEETH, NUMBERS): no witness for a StatusDate whose time is not 17:00. The module's five document cases
      are all 17:00 or absent; `OnePagerDoc.status_date` is asserted nowhere else (grep tests/: the DD module + the 4 pin files,
      all on LTF / TP1 / Hard_File_updated = 17:00). T itself is right: p2 (TP2_Bridge 07:00, NEGFLOAT 08:00 draw their own
      day) and p3 (00:00:00, 23:59:59, date-only, offsets). My p2 / p11 go red on X4b / X4a by name.
01:06 CENSUS (C4 i), the committed $B/dd/instr/census_dd.py (== census_dd.py.txt, sha256 b6d9fae2d09595da…), run by me on T,
      PYTHONHASHSEED=777, private TMPDIR, 329 s: every line but IMPORT / the converter path IDENTICAL to census_dd-T.txt:
      TOTAL files 72 / read 72 / status 67 / seam_eq_status 67 / differ 0 / shaded 10375 = 10375 / named 274 = 274 /
      K_moves [Hard_File.mpp 2->1, golden Hard_File.mspdi.xml.gz 2->1] / stamps 17:00 x64, none x5, 07:00 x2, 08:00 x1;
      DIGEST 3b43c04825fb6117…. Its status column vs MY ElementTree oracle (p2): 72 of 72 agree, same stamps.
01:05 p11 (C5, a seeded random walk vs a HAND MODEL of R-178: typed, else the page document's status date, else the clock;
      alert iff both known and CURRENT < PRIOR; undo / redo by snapshots; form + /api doors; files with 17:00 / 08:00 / 00:00
      stamps, none, an Excel list): seeds 20261218, 7, 99 x 300 ops x 2 pages x 4 facts -> BAD 0 each. TEETH: on X26
      (`c != p`), X17 (alert on the Timeline too), X4a -> MISMATCH by step.
01:08 p12 the launch tile over 11 slot combinations (hand words): BAD 0.  p13 Compare slide: the red line's x recomputed by
      hand on EVERY page of 4 decks (K = 2, 3, 3, 1), the legend on every slide, the alert vs the oracle: BAD 0.
01:10 X5b (LAW 1: the PRIOR's status date recorded ONLY for a reversed pair) -> `3 failed, 59 passed`: test_a_restored_reversed_pair_
      shows_no_alert_and_no_export_carries_the_priors_date[pptx|pdf|xlsx]. X5 (PRIOR's recorded always) -> `11 failed, 51 passed`
      (test_the_record_carries_only_the_drawn_slots_status_date first). X3 (the Compare PAGE route takes the Timeline's date)
      -> `1 failed, 61 passed`: test_compare_starts_at_the_current_schedules_status_date_and_swap_follows.
01:12 CENSUS on PRISTINE src (f197e16 by `git archive`, status date TYPED = the typed-date geometry), 288 s: == the committed
      census_dd-pristine.txt; TOTAL and DIGEST 3b43c04825fb6117… the same as T's; the 72 per-file lines equal T's (the
      doc.status_date column cut). F4's line HOLDS: 72 / 67 / differ 0 / named 274 / K moves exactly the two Hard_File.
01:16 p10 (C4 iv, POPULATION restore): 72 files x (Timeline, Compare) x (pptx, pdf, xlsx, Title-only) = 576 restores into a
      FRESH session: `TOTAL {'files': 72, 'restores': 576, 'ok': 576, 'reexport_same': 432, 'reexport_checked': 432, 'bad': 0}`
      — each restored page draws the ORACLE's date (or the clock for the 5 without one), says it ("(this page: <date>)" /
      "computer's date"), the PRIOR gets no date back and no alert shows, and the re-export of the same carrier is byte-identical.
01:11 p14 (a real Chromium, print media, a DRAWN reversed pair): screen shows the alert and the PRIOR's 2026-06-18; PRINT shows
      neither ("earlier than" False, PRIOR's date False) and still shows the CURRENT's data date (positive control). On T only:
      lane P changes the print sheet — re-check at the join (UNVERIFIED there).
01:18 p9b on T (clock 2026-09-01; Timeline Hard_File, PRIOR Hard_File_updated, CURRENT Hard_File_updated2): the Excel export's
      slide sentence follows the page's data date and equals its PowerPoint's slide count in all 10 cells — nothing typed
      (T 7/7 1 slide 'none' | C 9/10 3 slides "needs 3"), typed 2026-12-12 (2 | 2), typed 2027-03-01 (2 | 3), cleared (1 | 3),
      swapped (1 | C 8/11 2 slides "needs 2"). So "typed wins" and "the CURRENT's" hold on the Excel export too — on T.
01:20 X14 (lodestar_studio._status_key: `page_status_date(st, "timeline")`) -> `62 passed in 184.59s`.
01:23 X15 (main_region: `model_status=page_status_date(st, "timeline") is not None`) -> `62 passed in 187.19s`.
      => FINDING T-3 (TEETH, words gate): the per-page `dataDateStatus` key (the palette's / the demo's sentence) and the clear
      button's label ("File's status date" / "Computer's date") are witnessed only where the Timeline and Compare agree.
      p15: T right on both mixed sessions (BAD 0); X15 BAD 2 (Compare's button says the Timeline's), X14 BAD 2 (the key).
      p8 on X14: `FAIL 7 Excel CURRENT`, `FAIL 7 no-status CURRENT`.
01:26 X17 (W6 on the Timeline page too) -> `1 failed, 61 passed`: test_the_reversed_roles_alert_shows_under_a_typed_date_too.
01:29 X26 (W6: `c < p` -> `c != p`) -> `2 failed, 60 passed`: …alert_shows_under_a_typed_date_too, …needs_a_strictly_earlier_current_with_both_dates.
01:32 C2: PRISTINE src (f197e16, `git archive`; 11 src files differ from T = the diff's 11) + T's tests, the witness module:
      `58 failed, 4 passed in 155.64s`; T: `62 passed in 205.80s`. The 4 that pass on pristine are negatives of unchanged
      behaviour: …compare_with_an_excel_current_starts_at_the_computers_date, …excel_lists_page_gains_no_status_key…,
      …typed_export_restored_says_the_data_date_it_carries…, test_polaris_reaches_none_of_the_data_date_seam.
01:31 p16 (the studio's LIVE path: the JSON ANSWER of 18 POST /api/<action> / JSON uploads / undo / redo / restore carries the
      PAGE's date, layout.today_iso included): `TOTAL {'ok': 18, 'bad': 0}`; on mutant Z2a (server._studio takes the Timeline's
      date when it answers an action) 5+ FAIL by name. Z2a vs the witness module: queued (W2).
MUTANT TABLE (witness module, 62 tests, whole): T 62 passed | X1 62 passed (SURVIVES) | X2 62 passed (SURVIVES) |
  X4a 62 passed (SURVIVES) | X4b 62 passed (SURVIVES) | X14 62 passed (SURVIVES) | X15 62 passed (SURVIVES) |
  X5b 3 failed | X5 11 failed | X3 1 failed | X17 1 failed | X26 2 failed | P (pristine) 58 failed.
01:46 Z2a (server._studio: an action's JSON ANSWER takes the Timeline's date) -> witness module `62 passed in 184.91s`; and
      test_lodestar_studio_api + schedule_actions + schedule_page + studio_browser `690 passed in 147.12s`. SURVIVES.
      => FINDING T-4 (TEETH, NUMBERS seam): the studio repaints from that answer; no test reads its date on Compare.
01:48 X4b on the 4 pin files + test_schedule_read.py -> `550 passed`. X1 / X2 on the six tests/lodestar files that call an
      xlsx export route: the five small ones passed in the first run; test_lodestar_server.py `197 passed` each (re-run:
      the first run's 34 / 7 failures there were MY copy's missing tools/ folder — the .mpp upload tests — not the mutant).
GATE (C8) on a full copy of T (one file per run, ONE pytest at a time), every run printed IMPORT …/mut/DD-V2/T/src/…:
  deck_exports 30, schedule_model 6, session_payload_schedule 94, pptx_libreoffice_interop 21 (the 4 moved pin files: 151;
  on PRISTINE src `14 failed, 126 passed, 11 skipped`, reds in all four), lodestar_data_date 1, lane_s_marking 16,
  lane_s_marking_doors 100, lane_s_restore 13, launch 5, schedule_actions 44, schedule_page 539, studio_api 27,
  session_payload 18, web onepager_compare_page 18, onepager_data_date 7, onepager_page 10, onepager_source 61,
  lane_s_fail_closed 86, lane_s_dates 39, lodestar_server 197, join_restore_marking 12, studio_browser 80 — all passed.
  The archive rebuilt in a COPY: test_lodestar_pyz.py `36 passed` (first run 2 failed: MY copy lacked .githooks),
  test_lodestar_py310.py `11 passed` (LODESTAR_PYTHON310 = 3.10.20).
T untouched: `git status --short` 18 lines; private-index `add -A` tree a8d19f9500fe352f8caeee199c20db927c16c014 (== DD-RV1's).
C7 (moved pins), read against f197e16: 5 old lines replaced, each kept in a comment with R-180 named and re-pinned at least as
  strongly (the restore equality now ALSO asserts the live status date, that nothing is recorded under a typed date, and the
  restored None); no assert deleted; F3_DIGESTS / F3_MOVED_NOW untouched; NEW_DOC gains the field.
01:55 RETURN written: /tmp/claude-0/s/633146967856/scratchpad/build/notes/DD-V2-RETURN.md
