# RS-V1 — lane RS VERIFIER (R-160), session 17, lead A183. Model: Opus 5.5 (Fable spent until 2026-12-17 05:00Z). Edits nothing.
T = $B/wt/RS (read-only). Started 13:46Z (date -u). Read: _COMMON-S17, _COMMON-S16, STAGE-RULES, A181, A182, A183 whole, lanes/RS.md, RS-B notes + RETURN.
## Status
- in progress: reading the lane's diff.
## Setup (13:50Z-14:05Z) — scratch only, T untouched (git status: the lane's 2 files only; --check still "stale")
- My archive from T: build_lodestar.build() -> scratch/RS-V1/arch/rs.pyz sha256 f929c320… (= RS-B's: reproducible).
  preC.pyz = f258dcdc's tracked (da5aeb8b…); base.pyz = daee665's tracked (31b29c4d…, C' pre-CONV); head.pyz = 16e742d's (d232942e…).
  July class fetched by gh at 42d92dc9: sha256 1a2c05dc… (= R-135); put in a copy of T's tools/mpxj (scratch/RS-V1/july/mpxj).
- Driver probe/vlib.py: each archive run as ITS OWN PROCESS `python3.10.20 -I LODESTAR.pyz --no-browser --no-shortcut --port P`
  in its own folder with mpxj/ beside it; real HTTP only; nothing imports the code under test. SENTENCE typed from R-160.
## Phase A — records by OLD builds through the .mpp DOOR (real Java 21, the twin 00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp,
##   Text29/Flag18) — probe/make_records.py (closes RS-B's UNVERIFIED "pre-C' records not made through the old bridge")
- preC (f258dcdc + vendored converter): timeline 9 / compare 9 "Done part" shapes incl. MBGoTUik(6997) LhqIvy(5541) GKx3Xn(5540) XaHBDo(5543).
- july (daee665 + REAL July class): 9 / 9, the same nine — shaded silently (no sentence, no notice).
- rs (lane archive + ours, console names db634566): 5 / 5 (the four unshaded). Live .mpp page: sentence (visible, lsState) = (0,0)
  on Timeline AND Compare -> the .mpp door (read, not restored) never says it. [the .mpp door: VERIFIED here]
## Phase B — every door on the built rs.pyz (probe/doors.py, doors.log): 3 records x 2 pages x {pptx,pdf,xlsx} x 2 restore routes
##   x {no-script 303, scripted json} = 72 restores: 72 OK, 0 bad. Each: landed page (visible, lsState) = (1,1); the OTHER page (0,0);
##   scripted answer notices 1 + main region 1, page right; the re-exported deck's Done shapes == the record's (9/9/5: shading kept).
## Phase B2 — the sentence's life (probe/life.py, life.log), rs.pyz own process, 3.10 -I
- RED on the head archive (16e742d's tracked pyz): preC / july x timeline / compare decks restored -> sentence (0,0), done 9 each.
- Timeline: preC deck restored (1,1) done 9 -> reload (1,1) -> the .mpp read into the same slot (0,0) done 5 -> undo (1,1) 9 ->
  redo (0,0) 5 -> clear (0,0).
- Compare: july compare deck (both slots) (1,1) 9 -> CURRENT read from the .mpp (0,0) 5 [restored PRIOR beside: nothing said —
  RS-B's reading, agreed: PRIOR's done part is not drawn] -> Swap (1,1) 9 -> Swap back (0,0) 5 -> PRIOR read too + Swap (0,0).
- A restored doc pushed past the bound by 5 loads, undone back to (5 undos): (1,1) done 9 — still restored, still said.
## Phase C — held-schedule release, MAX_HELD + 1 (probe/held.py, held.log): the .mpp read + mapped, 4 more schedules, undo x4
  back to the .mpp document: page names only Large_Test_File.mpp, shaded 5, sentence (0,0); a re-map is REFUSED with
  "…LODESTAR keeps at most 4 schedules in memory at a time, and this one was let go" (proof it was let go) — still (0,0).
  Timeline AND Compare's CURRENT. HOLDS.
## Phase D — page-only, my own scan with teeth (probe/pageonly.py, pageonly.log): preC timeline / july compare / rs timeline,
  restored by the PDF door, sentence (1,1) on the page; each export pptx/pdf/xlsx (every member; PDF streams inflated; the
  record inside): 0 pieces of the sentence. TEETH: the scanner finds the page's own copy; a copy planted in slide1.xml /
  sheet1.xml / a PDF content stream: found (3/3 kinds, 3 cases); a drawn word found in each export. lsConfig clean; lsState:
  only `notices` (+ the rendered main region) carry it — layout / pages / every other key clean; /api/state layout+pages clean;
  the server console: clean. PRINTED (Chromium page.pdf, print media, Letter landscape): 1 sheet each, slide text present,
  the notice NOT on paper.
  READING (NOTE): the sentence IS inside the page's `lsState` JSON block (its `notices`, the studio's render state) — like every
  page-only notice (`_unshaded_notices`, CONV's card); CONV's D4/T11 "the page's JSON block" = the slide's layout blob, which
  is clean. If R-160 meant lsState too, every page notice breaks it: the lead's reading.
## Phase E — RENDERED and LOOKED (probe/shots.py, shots2.py; shots/*.png): rs.pyz holding a restored pre-C' Timeline deck and a
  restored July-class Compare deck; dark / bright / contrast / console: the notice present once, visible, legible in each (title
  "SHADING FROM A RESTORED FILE", warn tone, the words whole); in context below the slide beside "matching" / "Data date"; the
  four bars (MBGoTUik, LhqIvy, GKx3Xn, XaHBDo) drawn shaded as the record wrote them.
  NOTE (usability, not a finding of the rule): at 1440x1100 the notice's top is y≈1059-1079, BELOW the first screen — the
  reader must scroll past the slide to see it (R-159: the operator's screenshots missed the C' notice the same way).
## Phase F — my own mutants of web/lodestar_studio.py in a COPY (scratch/RS-V1/mut/m: src+tests copied; control 48 passed),
##   against the lane's test file (probe/mutants.py; mut1.log, mut2.log). Original restored after each (cmp checked).
  V1 Compare reads the PRIOR slot ............ RED (compare_slot, reload[compare])
  V2 any -> all done parts ................... RED (every_door, july, reload, compare_slot, rule, never_leaves)
  V3 one word of the sentence changed ........ RED (every_door, july, …)  — the words are pinned to R-160's
  V4 said twice .............................. RED (every_door, …)
  V5 percent taken for a done part ........... RED (lost-record deck, registry states, rule)
  V8 hidden on Compare when PRIOR restored too RED (every_door, july, reload, never_leaves)
  V9 no-doc guard dropped .................... RED (rule)
  V10 sentence also into the page's prov line  RED (every_door, …)
  V6 said on EVERY page when the Timeline's OR Compare's CURRENT doc is restored ... SURVIVES (48 passed)  -> TEETH-1
  V7 hidden once a date window is chosen ..... SURVIVES (48 passed)  -> TEETH-2
  V11 hidden once a data date is typed ....... SURVIVES (48 passed)  -> TEETH-2
- TEETH-1 shown (probe/v6_repro.py, in the copy): Timeline holds the silent plan READ from its file (schedule held, 9 done parts
  by LODESTAR's own reading); Compare holds a RESTORED record. base: Timeline (0,0), Compare (1,1). V6: Timeline (1,1) — the
  sentence "comes from the file you restored" over bars LODESTAR read itself: FALSE. The real archive is right (doors.log: the
  OTHER page (0,0) on 72 of 72). No lane test reads the page that does NOT hold the restored document.
- TEETH-2 behaviour (probe/controls.py, controls.log, rs.pyz 3.10 -I): after a restore, a typed data date, a window, a window
  that draws 0 Done shapes, a title change: the sentence stays (1,1) every time — right; but nothing pins it.
## Lane files read whole: the src diff (+40, lodestar_studio.py: RESTORED_SHADING, restored_shading, _restored_notices, one
  call in page_model) and the new test file (451 lines). Docstrings checked against the code: true (not_held's three states;
  only CURRENT's done part drawn on Compare — grep: onepager_compare reads current_done_part only; the restore sets done_part at
  session_payload :549 only; a live doc's digest = sha256 of the upload, never ""). No standalone JSON-record door exists
  (sniff_export: pptx / xlsx / pdf); "the JSON record" = the record inside each carrier — all three covered.
- Re-run on T (PYTHONDONTWRITEBYTECODE=1): restored_shading 48 passed; stopped_tasks 22 passed; ruff check clean; format clean.
## NOTES
- N1 lsState JSON block carries the sentence in its notices key (see Phase D). N2 the notice sits below the first screen.
- N3 a window that draws no shaded bar (0 Done shapes) still shows "The shading on these bars…" — R-160's rule is "the record
  carries a done part"; the words are the operator's at close-out.
- N4 RS-B's Compare reading AGREED and measured on the archive: a restored PRIOR beside a CURRENT read from its file says
  nothing (its done part is drawn nowhere); Swap -> said; Swap back -> not.
- N5 a record from a CORRECT build (rs: 5 done parts) also says it — by design (no build identity in a record).
## UNVERIFIED: Windows / real PowerPoint (page-only change); the operator's own file (not in this container).
## DONE 14:02Z. Status FINDINGS: TEETH-1 (V6), TEETH-2 (V7, V11); 0 PRODUCT; 0 TEXT.
