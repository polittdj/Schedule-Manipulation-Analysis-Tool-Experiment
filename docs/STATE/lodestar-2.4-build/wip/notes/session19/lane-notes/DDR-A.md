# DDR-A notes (plan attacker, DD + lane R R3/R4), session 19, lead A185
Started 2026-12-17 13:16:57Z. Brief: $B/lanes/DDR-ATTACK.md (read whole).
Read: DESIGN-DD-v3.md whole (501 lines).
Read whole: DESIGN-DD-v3 (501 l), ATTACK-DD2, DESIGN-R-v2 (377 l), LEAD-RULINGS-A184 (R-163..174), A185 (R-175..179), S19-lead.
Worktrees (detached f197e16, from /home/user/b738): $S=$B/scratch/DDR-A/{a0,a1,a2}. Patches in $S/patches.
Snapshots (read-only copies) at 13:17Z: R12-snapshot-1317.diff (wt/R12 git diff), PB-snapshot-1317.diff.

## Item 1 APPLY ORDER (13:20-13:30Z)
- a1: `git apply --check DD-v3.patch` on f197e16 -> "a1 CLEAN" (no output).
- a2 = f197e16 + wip/P-B.patch: DD-v3 --check -> ONE FAILED hunk: lodestar_studio.js @@ -797 (palette; P-B changes :798
  "Print every slide as PDF" -> "(Edge or Chrome)", DD changes :800 "Use the computer's date"). All else offsets (2 lines).
  `git apply -3 DD-v3.patch` on a2 (after git add -A): rc=0, NO conflict markers, both lines kept (797-801 printed). => resolution: -3.
- R split: probe/split_r.py -> patches/R12 (18 hunks), R3 (13), R4 (19). Mixed hunk server.py @@94 (can_draw R4 + json_too_deep R2)
  split: R12's keeps only json_too_deep (R12 builder snapshot does the same: only json_too_deep at server :99), R4 gets a
  3-line import hunk. SANITY: R12 then R3+R4 on f197e16 applied == whole R-proto-v2 applied: "SPLIT == WHOLE (byte-identical result)".
- R3 on a1 (f197e16+DD): FAILED lodestar_studio.py @@691 page_model (DD W6 block inserted at the same place as R3's _headed_notices line).
- R4 on a1: FAILED server.py @@897 _preview (DD rewrote `if got is not None: today = got[0]; copy.onepager_today = today` -> `copy.onepager_today = got[0]`).
  All other R3/R4 hunks: offsets only (set_today +53, restore_payload -33, schedule rows -37 ...).
- READ: W6 notice (DD page_model) fires ONLY when `st.onepager_today is None` -> a typed date hides the reversed-roles alert (item 4 candidate).
- reader: _parse_datetime drops year < 1985 (StatusDate 0001-01-01 -> None); NO upper bound (9999 reads).
- Chain with LIVE snapshots: f197e16 + P-B.patch + R12-snapshot-1317 (applies, 1 offset) + DD-v3: ONLY the JS :797 hunk fails
  (P's line); `apply -3` rc=0 no conflict. R12 (session_payload :75/:151/:440/:478; server _json_body :823) vs DD
  (build_payload, schedule_from_record, _schedule_settings, _schedule_from_sheets, restore_payload; server _dates/_studio/_preview/_get):
  DISJOINT functions, no failed hunk. Then R3/R4 on that chain: the SAME two failures (lodestar_studio.py:691, server.py:897).
  PB fix-round snapshot (15 files, + ci.yml) vs DD: same single JS failure.
- b1 = f197e16 + DD-v3 + R34 (--reject) + the two hand resolutions (R3 line after DD's W6 block; `if got is not None and can_draw(got[0]):
  copy.onepager_today = got[0]`) + DDR-A's Q10b prototype (schedule_from_record: `if not can_draw(status_date): raise PayloadError(f"{where}
  carries a status date — {OUTSIDE_DRAWN}")`). ruff "All checks passed!". diff: patches/b1-DD+R34+Q10b.diff (20 files).

## Item 2 (13:22-13:45Z) probe/doors.py + doors2.py + apitoday.py; logs runs/*.log
Synthetic schedule (schedule_page.schedule, tasks moved to 9998-12-22..26) + StatusDate X; restore carriers edited (marker 9998-12-30).
FINDING: 9999-06-30 / 9999-12-31 / 0001-01-01 do NOT crash (more than 183 days from the data: no widening) — the crash class needs a
date WITHIN ~183 days of data ending 9998-12: 9999-03-01 used (R-v2 W23 used it too).
DD-only (a1): TOTAL doors.py {'entry500': 1, 'route500': 35, 'lines': 60}; doors2 {'route500': 40, 'lines': 14}; /api/today -> 500 x2 (+5/11 each).
  500s through: Timeline upload StatusDate 9999-03-01 (5/11), Compare CURRENT upload, PRIOR then Swap, type+clear back to the status
  date (both pages), restore record status_date 9999-03-01 through pptx / pptx(Title only) / pdf / xlsx x Timeline/Compare (8 x 5/11),
  control typed 9999-03-01 (T-class, R's A-2), preview proposal 9999-03-01 (entry 500, T-class).
DD+R34+Q10b (b1): TOTAL {'entry500': 0, 'route500': 0, 'lines': 60}; doors2 {'route500': 0}; /api/today 200 refused.
  each refusal by name, echoed=False on every line: intake "Far.xml was not loaded: it holds a date no slide can draw — a slide draws
  dates from 0002-01-01 to 9998-12-31 only."; record "Nothing restored from r.pptx: the record's list schedule carries a status date —
  a slide draws …"; control "Data date not applied — a slide draws …"; record today "…the record's data date is outside the dates…".
MUTANT m_noQ10b (b1 minus my 2 Q10b lines = R-proto-v2 as written + DD): doors2 TOTAL2 {'route500': 40} — the 8 restore carriers
  still 500 (5/11 each). => Q10b's R4 item is NECESSARY; R-proto-v2 does not carry it (DESIGN-R-v2 §12 says "owed after DD").
Doors neither design bounds: NONE found. grep: onepager_today assigned only at server.py:905 (preview, R4), onepager_actions :432/:444
  (set_today, R4), session_payload :1310 (restore, R4); status_date set only at lodestar_schedule.document (via intake.read, R4) and
  schedule_from_record (Q10b; reached by record, Title via _payload_from_deck, Excel settings). 0001-01-01 StatusDate = None (reader <1985).

## Item 3 + 4 (13:25-13:35Z) probe/typed.py; runs/typed_{DD,B}.log
- a1 (DD-only): SUMMARY 34 pass / 2 fail. Every typed-wins check PASSES: Timeline state/takeaway "(set with the Data date control)"/legend
  1/15/25/record today + no status key/reload/applies on Compare/later-than-clock/new schedule load keeps it//api/today; clear -> the
  file's status date; Compare typed wins, survives Swap, reload; clear after Swap -> new CURRENT's; after restore (typed deck, default
  deck, Title-only deck) typing wins, survives Swap; clear -> status (Title) or clock + W4u. NOTE: a typed session then restoring a
  NOT-typed export -> 2025-02-07 chosen False (the export's setting replaces the typed one; T semantics; W8 says so).
- FAIL 1 (PRODUCT, item 4): "A typed date: alert still shows" got=False — DD's W6 block is guarded `st.onepager_today is None`.
- FAIL 2 (ruling): "A restored reversed pair: alert" got=False — L1 records no PRIOR status date, so the alert cannot fire after a restore.
- Alert PASS: reversed load order; after Swap (gone); Swap back (back); unmapped pair loaded CURRENT first; /api/state notices.
- b1 (DD+R34+Q10b): the same 34/2. t0 pristine f197e16 (control, red first): "SUMMARY 22 pass / 14 fail" (every status-default and alert
  check red; the typed-wins checks pass on T too, the clock being T's default).
- Mutants of DD's seam (copies m_MT1/m_MT2), DD's own witness module:
  MT1 status date before typed (both pages): "3 failed, 22 passed" (T4, W9 launch tile, T7p preview).
  MT2 typed ignored on the Timeline only: "2 failed, 23 passed" (W9 launch tile, T7p preview) — NO DD witness asserts the Timeline's
  state/takeaway/slide under a typed date over a status date; my typed.py on MT2: 10 FAIL (state, takeaway, legend, reload, new load,
  /api/today, Title-only restore). => TEETH: R-178 answer 2 needs a direct witness.
- Environment NOTE: "[agent-proxy] 20 connections www.google.com:443 rejected" during the MT2 run: chromium-headless-shell processes of
  the OTHER lanes' browser batteries were running (ps 13:31Z); none of my commands launch a browser. Attribution UNVERIFIED.
- Q10b order (probe/untouched.py, a Compare record with current status_date 9999-03-01 restored into a held Timeline session):
  b1 "REFUSED: the record's current schedule carries a status date — a slide draws dates from 0002-01-01 to 9998-12-31 only" /
  "untouched: True"; m_noQ10b "RESTORED (no refusal)" / "untouched: False". E-14-F1's judge-first order holds for the new check.
- LAW 1 of W6 (probe/law1_w6.py, a1, reversed pair): "W6 on page: True"; pptx/pdf(streams inflated)/xlsx: PRIOR's 2025-03-10 present=False,
  3/10/25 present=False; CURRENT's 2025-02-07 present=True. => W6 is page-only; the PRIOR's date leaves in no export (L1 holds) — which
  is also WHY the alert cannot exist after a restore (FAIL 2 is L1's cost, not a defect of the alert).
## Item 6 census (started 13:32:36Z, background, runs/census_DD.log): probe/census.py on a1 (f197e16+DD), clock 2026-12-12,
  intake.take (real door, bridge db634566 for .mpp), all tasks mapped in memory; K / shaded (done_x) / named (unshaded_named) at
  clock vs seam default. ~25 s per file (Java + big decks).
- CENSUS RESULT (a1 = f197e16 + DD-v3, 13:32:36Z -> 482 s): `TOTAL DD-proto {'files': 71, 'read': 71, 'status': 66, 'differ': 0,
  'shaded_clock': 10375, 'named_clock': 274, 'shaded_default': 10375, 'named_default': 274, 'K_moves': [('00_REFERENCE_INTAKE/mpp/Hard_File.mpp',
  2, 1), ('tests/fixtures/golden/fuse_hardfile/Hard_File.mspdi.xml.gz', 2, 1)], 'seam_eq_status': 66, 'refused': []}`.
  My MSPDI filter read only 4 KB heads: it missed tests/fixtures/mspdi/NEGFLOAT_SubDay_Probe.xml (first <Project at byte 4616).
  Run alone (census_one.py): status 2026-03-02 08:00:00, K/sh/nm (1,0,0) both, SAME. => 72 files, 67 status (64 @17:00, 2 @07:00, 1 @08:00,
  5 none), seam default == status on 67, differ 0, named 274 = DD's, K moves on exactly DD's 2 files.
  SHADED: 10,375 under MY instrument (placed items with done_x, every page) vs DD's 8,688 (DD-F2's page_model count) — a different
  instrument; the claim (clock == default) holds under both. DD's census_v3.py is NOT on disk (session-18 scratch lost; not in
  session18/ notes): the design's "the verifier re-runs it on the built tree" has no script to re-run. => the NUMBERS line needs a
  committed census (the instrument + its definition of "shaded").
- Q8 control on t0 (pristine f197e16, status date TYPED; census_hard.py): Hard_File.mpp and golden Hard_File "clock K/sh/nm (2, 0, 0) |
  default (1, 0, 0)"; LTF.mpp (36, 816, 23) both. => K 2 -> 1 IS the typed-date geometry (same on T when the date is typed). SURVIVED.
- TEXT (DD-b, R-97): two sentences DD makes false and DD-v3 does not list: onepager_actions.set_today docstring ('"clear" returns the
  slides to the computer's date', a1 :426) and onepager_common's OnePagerSession protocol comment (':: ``None`` is the computer's date',
  a1 :152-153).
- K moves are CLOCK-dependent (census_hard_late.py, a1, clock 2027-06-30): Hard_File.mpp and golden Hard_File "clock K/sh/nm (1, 0, 0) |
  default (1, 0, 0)" -> `'K_moves': []`. => the NUMBERS line must pin its clock (DD-F2 used 2026-12-12); at date.today() the list drifts.
- ARCHIVE (13:44Z): b1 (DD+R34+Q10b) built in my worktree: "wrote lodestar/LODESTAR.pyz (1,974,161 bytes, 59 members)"; driven as a
  PROGRAM by probe/pyz_drive.py under `python3.10 -I` (3.10.20) and python3.13.18: T default ('2025-02-07','2025-02-07',False), typed
  2025-01-15, cleared 2025-02-07, C default 2025-03-10, after swap 2025-02-07, W6 alert True, exports 200, restore pptx/xlsx -> 2025-02-07,
  restored then swap ('2026-12-17', True: W1u words), record status_date "20250207" -> "…the record's current schedule carries a status
  date that is not a date." (R-94 _iso on 3.10), upload StatusDate 9999-03-01 refused (date stays 2025-02-07), preview 9999-03-01 200,
  routes 200. DIGEST md5 3.10 == 3.13: 2c4f8199184e69dd7fb48cf9bbd41521 (both).
  (first run's "W6 alert False" was MY driver's missing html.unescape — fixed, re-run.)
- 13:45:47Z pins battery on b1 (probe/pins.sh, one pytest at a time, -x): runs/pins_b1.txt.
- PINS on b1 (13:45:47Z-13:51:26Z, runs/pins_b1.txt): status_date 25 passed; lane_s_dates 43 passed (R4's re-pin + DD's W8 getattr);
  deck_exports 30 passed (DD's P1 + R3); session_payload_schedule 94; schedule_model 6; restore_api 15; schedule.py "1 failed, 22 passed"
  = test_a_duration_extra_is_shown_by_display_g35s_named_exception (R3's KNOWN pin, DESIGN-R-v2 §8 "no (R3)": not in R-proto-v2;
  -x stopped there); restored_shading 57; deck_studio 13; intake 38; lane_s_restore 13; lane_s_marking_doors 100.
- 13:53Z mypy 2.5.0 (the lead's venv scratchpad/mypy25, --cache-dir in my scratch) on b1 src/: "Success: no issues found in 195 source
  files". ruff format --check src tests: "897 files already formatted"; ruff check .: "All checks passed!". node --check studio JS on b1
  and on a2 (P-B + DD via -3): OK. Interop (LibreOffice, DD's P4) on b1: "21 passed in 10.75s".
- Saved for the builder: patches/R34-on-DD-resolved+Q10b.patch (33 hunks, 11 files; the two hand resolutions + my Q10b lines):
  `git apply --check` clean on f197e16+DD-v3 AND on f197e16 + P-B + R12-snapshot-1317 + DD-v3(-3).

## Close 13:56:42Z
- ATTACK-DDR.md and DDR-A-RETURN.md written. Worktrees a0 a1 a2 a3 b1 t0 v1 removed (git worktree remove --force; prune);
  /home/user/b738 status clean; wt/PB, wt/R12, wt/T0 untouched. Kept: patches/, probe/, runs/, m_MT1, m_MT2, m_noQ10b (copies).
