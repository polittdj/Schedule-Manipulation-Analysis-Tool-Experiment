# DD-V1 — first verifier of DD (Fable 5.2, effort high), session 19, lead A185
Started 2026-12-17 16:42Z (date -u). Brief $B/lanes/DD-BUILD.md read whole. Design DESIGN-DD-v3.md read whole; R-178, R-180 read;
ATTACK-DDR.md read whole. Builder's notes NOT read until the campaign below is written.
Tree T = $B/wt/DD (f197e16 + the builder's uncommitted diff). I edit nothing tracked; all work in $B/scratch/DD-V1/.

## 0. Read (QC-2), 16:42Z-16:55Z
- `git -C T diff f197e16` read WHOLE: 17 modified + 1 new test module (666 lines, read whole). HEAD of T = f197e16, nothing staged;
  lodestar/LODESTAR.pyz NOT in the diff (REBUILD NEEDED stands). docs/DESIGN-SYSTEM.md is in the diff but not in DESIGN §5 (R-97 class).
- POLARIS² (web/app.py) has no restore door (restore_export is called only from lodestar_actions.py:219) and never imports
  lodestar_schedule: A3 holds by route. But set_today / swap_compare (shared onepager_actions) now carry DD words; they fire only
  for a doc with status_date or `status_unrecorded` — POLARIS² can hold neither (no schedule door, no restore door).

## 1. CAMPAIGN (written BEFORE reading DD-B's notes; QC-3 — what could make "DD is right" false)
C1 diff = only DD's files; compare with DESIGN §5 + R-180 list.
C2 witness module: T (3.13) green; pristine f197e16 + the new tests red (count, by name); the archive (built in a COPY) driven
   under 3.10 and 3.13 by MY OWN HTTP probe (not the builder's tests).
C3 my mutants (each in a copy, one change, the witness module + the pins run on it). Suspected SURVIVORS from reading:
   V4  `_get`: Compare EXPORT routes fall to the Timeline's date (keep the page route)      -> is any Compare export's DRAWN date pinned?
   V8  `_record`: the Title names the status date under a TYPED date (L1 for the Title)
   V11 `_cleared_words`: third branch (W4's second form) dropped
   V12 `_swapped_words`: W7c dropped / the "did not move" guard dropped
   V13 W6 `c < p` -> `c <= p`
   V16 `_scrubber`/main_region: W3's button label always "Computer's date"
   V19 `_preview` decides a Compare preview from the Timeline's document
   V2  `status_unrecorded` loses the digest conjunct (a let-go schedule with NO status date would say "restored file")
   V10 W8 said under a typed record
   V3  page_doc's two extra spellings; V1 basis `== today` -> `is not None` (expected equivalent / unreachable)
   plus the builder's M-set re-run only where a pin's teeth depend on it (M4/M5/M6/M7/M12w on P1/P2/T4r per carrier).
C4 NUMBERS: re-run $B/dd/instr/census_dd.py (clock pinned) on T and on pristine; INDEPENDENT oracle: each file's StatusDate by
   ElementTree (MSPDI direct; .mpp through MpxjToMspdi run by me, then ElementTree) vs the DRAWN date read from the product's
   exported PPTX legend + /api/state through the real upload door.
C5 R-178: typed wins (both pages, /api/today, Swap, restore carriers, reload, clear) by my own probe; the alert under a typed
   date; default words vs DESIGN §3 / R-180 verbatim.
C6 LAW 1 by DIFFERENTIAL: change ONLY the PRIOR's <StatusDate> (and remove it) -> every Compare export byte-identical after
   inflation; under a TYPED date change the CURRENT's/Timeline's <StatusDate> -> exports identical (L1 incl. the Title). Plus
   literal search in several spellings; server stdout/stderr captured and searched.
C7 moved pins P1-P4: read (old line kept), run on T, run on pristine, teeth under M4/M5/M7/M12w.
C8 gate: ruff / format / mypy / bandit / node --check / grep-listed tests one at a time / pyz + py310 in a copy.
C9 sentences DD makes false that the diff missed (grep src, lodestar/README.md, docs CONTRACT) — TEXT.

## 2. C2 — the witness module (16:47Z-16:52Z)
- BUILD snapshot = T's diff applied to `git archive f197e16` (diff -rq vs T: only __pycache__); sha256 of `git diff f197e16` d8697b3c…,
  of the new test module 139f6646… ($S/runs/T-diff.sha). IMPORT printed = the copy's src in every run.
- BUILD, 3.13: `40 passed in 115.39s` ($S/runs/wit_BUILD_313.log).
- PRISW (pristine f197e16 src + the build's tests): `37 failed, 3 passed in 103.92s` ($S/runs/wit_PRISW_313.log).
  The 3 that pass on pristine: G1 (Excel CURRENT), G2 (Excel list), `test_polaris_reaches_none_of_the_data_date_seam` (guards).

## 3. C5 / C6 — my own probe ($S/probe/v1probe.py; logs $S/runs/probe_BUILD_ABWE.out, probe_BUILD_LR.out), on BUILD
- `SUMMARY A,B,W,E {'pass': 60, 'fail': 0}` and `SUMMARY L,R {'pass': 48, 'fail': 0}`; stderr of both runs EMPTY (no log line).
- A (typed wins): /api/today door, later than the clock, typed == status date (chosen True, "set with the Data date control"),
  new load keeps it (W5), clear -> the new file's status date, undo / redo of the clear, Compare, Swap, undo of Swap, preview.
  A4a: the Compare PPTX legend = [3/10/25] = the CURRENT's status date (the DRAWN date) — holds on BUILD.
- R (restores): pptx / pdf / xlsx / Title-only, BOTH pages (Title-only Compare too): default = the drawn status date; CURRENT has
  it, PRIOR None; typed wins; a TYPED export restores typed ("Data date 2025-01-15 and marking CUI applied to both pages.").
- B (alert): unmapped reversed pair, mapped, typed (words without the clause), typed == CURRENT's date, equal dates (none),
  PRIOR or CURRENT without a status date (none), after Swap (none), Timeline never; the alert's words in no export.
- W (default words): W1 W2 W3 (scrubber) W4 (both forms + Compare) W7 W7c (file without a date; Excel list) W9 (5 forms) W10 —
  each equal to DESIGN §3 / R-180 character for character.
- L (LAW 1, DIFFERENTIAL): control (same session twice) identical; PRIOR's <StatusDate> changed / removed -> Compare pptx, pdf,
  xlsx identical after inflating every member / stream; TYPED + the drawn slot's <StatusDate> changed / removed -> identical
  (Timeline and Compare); POSITIVE CONTROL (nothing typed, CURRENT's changed) -> differ in exactly customXml/item1.xml +
  slide1.xml (pptx), 2 streams + xref (pdf), sheet8.xml (xlsx). So: no export byte depends on the PRIOR's status date, and none
  on any status date under a typed date.
- E8 (TEXT, shown): a restored list with no recorded date landing while Compare holds one says "...each page draws its
  schedule's status date (this page: the computer's date), or the computer's date."

## 4. C3 — MY mutants (each in its own copy $S/copies/mut_<name>; $S/probe/mutants.py; summary $S/runs/CHAIN1.txt)
(filled as the chain reports; "witness" = tests/lodestar/test_lodestar_status_date.py, 40 tests)
- V4  (`_get`: the Compare EXPORT routes take the Timeline's date)                  witness `40 passed` -> SURVIVES
- V8  (`_record`: the Title names the drawn doc's status date under a TYPED date)   witness `40 passed` -> SURVIVES
- V19 (`_preview`: a Compare preview decided from the Timeline's document)          witness `40 passed` -> SURVIVES
- V24 (`_payload_from_deck`: the Title's status read into EVERY listed slot)        witness `40 passed` -> SURVIVES
- V36 (`status_date` field compare=False)                                             witness `40 passed` (pins queued)
- V11 (`_cleared_words`: W4's second form dropped)                                    witness `40 passed` -> SURVIVES
- BUILD behaves right at each of these (my probe: A4a legend [3/10/25]; L3-L5 differential; A9 Compare preview; R4 [title]
  PRIOR None; "W4 second form" exact) — these are TEETH gaps, not PRODUCT defects.

## 5. Other probes on BUILD (17:00Z-17:10Z)
- The archive rebuilt in a COPY ($S/copies/PYZ: `wrote lodestar/LODESTAR.pyz (1,966,534 bytes, 59 members)`; T's own pyz
  untouched, sha cd95d89d… == f197e16's) run AS A PROGRAM under `python3.10 -I` and `python3 -I` (3.13), driven over HTTP by
  $S/probe/pyz_drive.py through DD's paths (Timeline default / typed / clear / preview; reversed pair alert, typed alert, clear,
  Swap; exports; restore of pptx / pdf / xlsx on both pages + Swap -> W7u + W1u; a record whose status date is "20250207"
  refused by name): 42 facts, `EXIT 0 | DIGEST 10dad68b82f2f9de16c35e8fd96ef291` on BOTH; stderr empty on both.
- p2: no export and no page of a status-default session carries a sentence naming "the computer's date" (0 hits x 6 exports).
- p3 A10 (EXECUTED, was "by reading only"): PRISTINE f197e16 restores DD's nothing-typed exports on all six carriers
  (kind=slide, error False, drawn at the clock) — format 4 needs no bump.
- p4: a schedule WITHOUT a status date that the session log let go (MAX_HELD) and Undo brings back (schedule None, digest
  kept) says "(the computer's date)" and today's clear words — NOT "the restored file…": `status_unrecorded`'s digest
  conjunct is reachable and load-bearing (mutant V2 judges whether a test pins it).
- Gate statics on T (no caches): `ruff check .` All checks passed!; `ruff format --check .` 2504 files already formatted;
  node --check every static/*.js OK; mypy 2.3.1 strict on BUILD/src: Success, 195 source files; bandit EXIT 0.

## 6. C4 — the NUMBERS line, re-run by me (17:04Z)
- The committed instrument $B/dd/instr/census_dd.py (read whole), clock PINNED 2026-12-12, PYTHONPATH = BUILD/src, files-root T:
  `TOTAL DD-V1-BUILD {'files': 72, 'read': 72, 'status': 67, 'seam_eq_status': 67, 'differ': 0, 'shaded_clock': 10375,
  'named_clock': 274, 'shaded_default': 10375, 'named_default': 274, 'K_moves': [('00_REFERENCE_INTAKE/mpp/Hard_File.mpp', 2, 1),
  ('tests/fixtures/golden/fuse_hardfile/Hard_File.mspdi.xml.gz', 2, 1)], 'refused': [], 'stamps': {'17:00': 64, 'none': 5,
  '07:00': 2, '08:00': 1}} | 462s` — 72 lines SAME, 0 DIFFER ($S/runs/census_BUILD.out). The builder's line reproduced.
- Instrument note: it draws decks with `onepager_deck` in process; it does NOT export. DESIGN §4's clause "Done-part shapes
  equal under the three exports" is not what this instrument prints (it prints placed items with `done_x`) — the ADR must
  quote the instrument's own line (10,375), not §4's 8,688 / "three exports".
- more survivors: V12 (W7c dropped) `40 passed`; V16 (W3 scrubber label) `40 passed`; V13 (W6 `c <= p`) `40 passed`;
  V2 (`status_unrecorded` without the digest conjunct) `40 passed`.
- NON-EQUIVALENCE shown by my probe on the mutant copies ($S/runs/NONEQUIV.txt):
  V4: `FAIL A4a compare pptx legend = CURRENT's status date (the DRAWN date) | got=['9/1/26'] | want=['3/10/25']`
  V8: `FAIL A2c legend/record/title under typed | got=(['1/15/25'], '2025-01-15', {}, True)` (the Title names a status date)
  V2: p4 on the mutant: takeaway "(the computer's date: the restored file does not record this schedule's status date)" and
      W4u for a schedule that was never restored (let go by the log, Undo) — BUILD says "(the computer's date)".
- The builder's RETURN says the gate was "All green except one" (caption browser). Its own SUMMARY
  ($B/scratch/DD-B/runs/gate_plain/SUMMARY.txt :74) reads `tests/reports/test_pdf_export.py | 2 failed, 40 passed` — two
  pdfdetach tests (this image's /usr/local/bin/pdfdetach is a wrapper: "Only pdfdetach -list works"). Not in DD-B.md either.
  I re-run it on BUILD and on PRISTINE (chain 3).

## 7. C3 continued (17:10Z-17:20Z) — survivors, each shown NON-EQUIVALENT on its mutant copy by my probe ($S/runs/NONEQUIV.txt)
| mutant | the ONE change | witness module | my probe on the mutant (BUILD passes the same line) |
|---|---|---|---|
| V4 | `_get`: Compare EXPORT routes take the Timeline's date | 40 passed | A4a legend got ['9/1/26'] want ['3/10/25'] (the record still says status 2025-03-10) |
| V8 | `_record`: the Title names the status date under a TYPED date | 40 passed | A2c / A4c: `"status" in title` True, want False |
| V19 | `_preview`: a Compare preview decided from the Timeline's doc | 40 passed | A9 got '2026-09-01' want '2025-03-10' |
| V24 | `_payload_from_deck`: the Title's status read into EVERY slot | 40 passed | R4[title]: PRIOR status 2025-03-10, want None; R6[title] |
| V11 | `_cleared_words`: W4's second form dropped | 40 passed | "W4 second form" got today's bytes |
| V12 | `_swapped_words`: W7c dropped | 40 passed | W7c (file without a date) and W7c (Excel list): got "Prior and current swapped." |
| V16 | `_scrubber`: W3's label always "Computer's date" | 40 passed | W3b got (False, True) want (True, False) |
| V13 | W6 `c < p` -> `c <= p` | 40 passed | B6 EQUAL status dates: alert shown, want none |
| V2 | `status_unrecorded` without the digest conjunct | 40 passed | p4: a let-go schedule says "the restored file does not record…" |
| V10 | W8 said under a TYPED record (`status_said` ignores today) | 40 passed | (not probed: needs a typed restore into a session holding a status-bearing doc — R7 shape) |
| V36 | the field `compare=False` | 40 passed; P2 + P3 + restore_api `115 passed` | behaviour equal by construction; it blinds every `==` round trip (DESIGN §10 Q2's reason) — nothing pins that the field compares |
- CAUGHT (red by name): V34 typed ignored on Compare `6 failed, 4 passed` (-k typed_date_wins or compare_starts); M6 `4 failed`
  (T4r + F6 x3: each carrier's LAW-1 check has teeth); MF1 `1 failed`; MT2 `6 failed, 3 passed` of the 9 typed-wins tests.
- Pins' teeth: M4 -> P1 `3 failed`; M7 -> P1 `1 failed` ([pptx]); M12w -> P1 `1 failed` ([xlsx]); M5 -> P2 `2 failed, 92 passed`
  (exactly the two re-pinned tests).
- 17:12Z: the agent proxy refused www.google.com:443 x16 during one of MY polls while my lane ran NO browser (ps: 12
  chrome-headless processes of another lane's print_guard_browser runs). R-180 F9 / DDB-N2 again; not DD's code.

## 8. C4 — the INDEPENDENT ORACLE for the drawn data date ($S/probe/oracle_dd.py; $S/runs/oracle_BUILD.out), 17:05Z-17:19Z
- ORACLE: each of the 72 tracked MS Project files' `<StatusDate>` by ElementTree (43 MSPDI read directly; 29 .mpp through the
  vendored converter run by MY probe as its own `java … MpxjToMspdi` process, then ElementTree) — never the reader.
- PRODUCT: the file through `lodestar.intake.take`, mapped to all tasks in memory, served by a real LodestarServer (clock
  PINNED 2026-12-12); the drawn date read from /api/state, from the legend text run "Data date (m/d/yy)" on EVERY slide of the
  exported PPTX, and from its record + Title; then the same file in BOTH Compare slots.
- PRINTED: `TOTAL DD-V1-ORACLE-BUILD {'files': 72, 'oracle_status': 67, 'oracle_none': 5, 'read_refused': 0, 'state_ok': 72,
  'state_bad': [], 'legend_ok': 72, 'legend_absent': [], 'legend_bad': [], 'record_ok': 72, 'record_bad': [],
  'cmp_state_ok': 72, 'cmp_state_bad': [], 'cmp_legend_ok': 72, 'cmp_legend_absent': [], 'cmp_legend_bad': [],
  'stamps': {'17:00': 64, 'none': 5, '07:00': 2, '08:00': 1}, 'pre1985': []} | 843s`
- So: on 67 of 67 the Timeline AND the Compare slide draw the file's own status date (the legend on every slide; the record
  `{"list": date}` + the Title on the Timeline), on the 5 without one the pinned clock; no file's line falls outside its plot.
- Census instrument teeth (mine): `--only fuse_hardfile/Hard_File.mspdi` on a copy whose seam returns the clock ->
  `'seam_eq_status': 0 … 'K_moves': []`; on BUILD -> `'seam_eq_status': 1 … K_moves [(…Hard_File.mspdi.xml.gz, 2, 1)]`.
- Pins: BUILD `151 passed` (P1 30 + P2 94 + P3 6 + P4 21); pristine src + the build's tests `19 failed, 132 passed` (P1 x3, P2 x3,
  P3, and 12 of the interop file through `_slide_of` — the field does not exist there).
- test_lodestar_py310.py on the PYZ copy: `11 passed`. test_lodestar_pyz.py: `2 failed, 34 passed` — both failures are MY
  copy's (no .githooks/pre-commit in my `git archive` subset: FileNotFoundError); re-run after adding the hook file.
- Pristine f197e16 with the status date TYPED (the instrument's own fallback), 17:19Z-17:28Z ($S/runs/census_PRIS.out):
  `TOTAL DD-V1-PRISTINE-typed {'files': 72, 'read': 72, 'status': 67, 'seam_eq_status': 67, 'differ': 0, 'shaded_clock': 10375,
  'named_clock': 274, 'shaded_default': 10375, 'named_default': 274, 'K_moves': [('00_REFERENCE_INTAKE/mpp/Hard_File.mpp', 2, 1),
  ('tests/fixtures/golden/fuse_hardfile/Hard_File.mspdi.xml.gz', 2, 1)], …} | 540s`; the 72 per-file lines (doc.status_date
  column cut) are IDENTICAL to BUILD's (`diff` empty). The K move is the typed-date geometry (R-180 Q8).
- V4 on the WIDE set (server, restore_api, restored_shading, schedule_actions, deck_fallback_schedule, deck_exports,
  session_payload_schedule, deck_studio): `478 passed in 331.84s` -> V4 survives there too.
- V10 non-equivalence ($S/runs/p5_V10.out): a TYPED export restored while Compare holds a status date — BUILD: "Data date
  2025-01-15 and marking CUI applied to both pages."; mutant: "No data date was set in the export: each page draws its
  schedule's status date (this page: the computer's date)…" (false: the date IS set, 2025-01-15).
- V8 on the WIDE set `478 passed`; V24 on fallback_schedule + restore_api + restored_shading + session_payload_schedule
  `194 passed`; V19 on server + studio_api `224 passed` — the three survive there too. grep: no test names W7c, W4's second
  form, "File's status date", an equal-dates pair, or a typed deck's Title.
- p6: the W6 notice object = {'key': 'roles', 'status': 'warn', 'title': 'Status dates', …}; the page's boot JSON carries
  dataDateStatus.
- p7 (headless Chromium, a one-off at my gate; $S/runs/p7_browser.out) — the two JS sentences the builder left UNVERIFIED:
  palette on a status Timeline / Compare with a status CURRENT: "Use the file's status date"; on an Excel list / a schedule
  without one: "Use the computer's date"; the datadate demo's line: "The data date is the file's status date until you set
  one." / "…the computer's date until you set one." — as DESIGN W3 / W10. No committed test reads either (TEETH, with W3's button).
- test_lodestar_pyz.py on the PYZ copy WITH .githooks/pre-commit: `36 passed in 32.55s` ($S/runs/pyz_PYZ_2.log).
- tests/reports/test_pdf_export.py: BUILD `2 failed, 40 passed`; PRISTINE `2 failed, 40 passed` — the SAME two
  (test_pdfdetach_lists_the_attachment_and_saves_the_same_bytes, test_the_reader_agrees_with_pdfdetach_on_the_hand_built_variants):
  this image's /usr/local/bin/pdfdetach is a wrapper ("Only pdfdetach -list FILE.pdf works in this image"). Pre-existing,
  environment; not DD. The builder's RETURN omits it.
- V12b (`_swapped_words`: the "did not move" guard dropped) -k "swap or swapped": `8 passed` -> survives (no equal-dates Swap).
  V4b (the Compare PAGE route at the Timeline's date) `1 failed, 2 passed` -> caught.
- 17:35Z: load average 14.7 (three lanes). Dropped from my queue: V3 and V2b (expected unreachable / equivalent; NOT RUN).
- V1 (basis `== today` -> `is not None`): witness `40 passed` — EQUIVALENT through every real door (`_dates` and `_preview`
  both hand `data_date`'s own result back as `today`, so with nothing typed today IS the status date); dismissed.
- POLARIS² guards UNEDITED on BUILD (9 files): `185 passed in 147.42s` (= 7 + 61 + 10 + 18 + 36 + 4 + 19 + 18 + 12).
- Record files on BUILD (session_payload, _done_part, _uid, deck_fallback_schedule, record_2_2, schedule_tables,
  pptx_roundtrip): `259 passed in 44.74s`.
- mypy 2.5.0 (CI's; the lead's venv scratchpad/mypy25) strict on BUILD/src: `Success: no issues found in 195 source files`.
- p8: a status-bearing schedule the log let go, back by Undo: schedule None, digest kept, status_date 2025-02-07; the page
  draws 2025-02-07 "(the file's status date)"; its export: legend ['2/7/25'], record {'list': '2025-02-07'}, Title the same.
