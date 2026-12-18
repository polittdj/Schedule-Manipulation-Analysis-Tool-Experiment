# SRC-FIX notes (lead A186's ruling R-195; session 20) — started 2026-12-18 07:26Z

T = $B/wt/R34 (0b4dac7 + R34-final patch, uncommitted). Pristine copy of T taken BEFORE any edit: $B/mut/SRC-FIX/T0
(git ls-files -co of T, 588 MB). Runs: $B/runs/SRC-FIX/. TMPDIR=$B/tmp/SRC-FIX.

Sources read whole: R34-V2-RETURN.md, WP2-A-RETURN.md, WP2-A-E10F1-repro.py, EF-SCOPE.md's A-R row (+ header), LEAD-RULINGS-A186
(R-188 .. R-194), the seven stage-E verifier RETURNs + their json finding records (E-07-F3, E-08-T3, E-09-F1, E-12-F4, E-13-X1,
E-14-F6, E-21-T1), LS-B.md (lane S fixed E-07-F1 and says it rewrote E-07-F3's module docstring sentence).

## Plan + QC-3 (assumptions to attack before editing)
QC-3 reproductions on T0 (= T before any edit), runs/SRC-FIX/p01_repro_T0.txt, p02_texts_T0.txt, p03_dp1_T0.txt:
- A (P1): mapping door MinutesPerDay 28 digits 5999…9 -> 303, heading "Duration (d = 99999999999999999999999999.98 h)";
  6e27 -> 500 (mapping) and 500 'LODESTAR hit an unexpected error.' (upload replacing a slot showing Duration); 4,300 digits
  likewise. REPRODUCED. Plan: duration_day catches ArithmeticError -> "" (ruled remedy (a)).
- C (X1): "12/9999" row skipped AND note "… names a month, not a day — drawn across the whole month" kept. REPRODUCED.
  Plan: notes.append(row_note) moves BELOW the bound (the risk reader's order); a drawable row's notes keep their order.
- D (X2): PRIOR 480 / CURRENT 600, Duration only CURRENT chooses -> "Prior Duration (d = 10 h)". REPRODUCED.
  Plan: for a key the PRIOR does not choose, the current's label WITHOUT the day LODESTAR added. PREMISE THAT FELL: a custom
  field's label also carries the CURRENT file's alias ("Phase (Text2)"); naming the field without the other file's alias
  needs the field's own name (FieldDef.raw), which only a HELD schedule carries (a record keeps labels only) -> a design
  choice: STOP for that half (lead_ruling_needed), the day strip built (it is the sentence, and every option needs it).
- F (E-10-F1): shade_shows(0.58, 25 d, cut 14) False; 0.58*25 = 14.499999999999998. REPRODUCED. Choice: Decimal(repr(part))
  — Fraction(part) is the BINARY value 0.579999…, still a tie LOW; a part is what repr writes (the record refuses any other).
- G E-13-X1: timeline Notes "… left off the slide and this workbook" while Notes ("left off (outside the window): …") and
  "List (restore)" name the row; pptx customXml and pdf carry it. Compare WITH full (the only program caller) names its tables
  and is TRUE. REPRODUCED (timeline).  E-12-F4: windowed 5-slide list "every row of the list is drawn once" beside "1 item(s)
  wholly outside it left off". REPRODUCED.  E-09-F1: _parse_datetime("…00.0000009") -> 00:00:00 (7th digit dropped). REPRODUCED.
- E-08-T3: the comment "a full path already: only normalised" — PATH <base>/link/../bin: first candidate <base>/bin/java
  (lexical), which does not exist; _examine -> "…<base>/bin/java can be changed by another user of this computer, so it was
  not run". REPRODUCED. The COMMENT is fixed (text). The DISPLAYED sentence is false because of WHICH file is judged — a
  behaviour change (realpath of what PATH answered, or a not-a-file sentence) -> STOP half, lead.
- E-07-F3: server.py's src sentence was REWRITTEN by lane S (no "an old browser, a program" in src; grep) -> MOOT in src;
  the TEST half (tests/lodestar/test_lodestar_server.py:1103) still says it: not mine (src only).
- E-14-F6: restore_payload / restore_export docstrings: lane S moved every refusal before the first write (read the code:
  "from here on nothing raises"); R34-V2 measured 0 refused-but-touched in 1,008 restores -> TRUE now: MOOT (no edit).
- E-21-T1 src half (the rail words "1 · The list", "Clear list", "1 · The two lists", "which list is PRIOR", nav "Compare two
  lists"): L-d (REST-OF-C-PLAN:234) ruled they STAY; correcting them = choosing UI words (static vs per-document) -> STOP.

## 07:37Z — R34-V2-RETURN.md CHANGED UNDER ME (written 07:36:41Z, after my first read); re-read WHOLE
- X2 WITHDRAWN as TEXT -> NOTE N6: G34 (pre-lane contract) pins "Prior <CURRENT's label>" over an empty PRIOR column
  (test_lodestar_schedule_card.py::test_what_the_tables_do_with_an_extra_the_other_slot_lacks_is_said_on_each_card). What R3
  added is only the DAY. => My D build (strip the day only, keep the label) = exactly R3's addition removed, G34 kept. The
  brief's "or the CURRENT file's label" half CONFLICTS with G34: not built; for the lead (re-rule X2, as V2 asks).
- T5 = m32 alone (m20 is RED in schedule_card). "4,700+" -> 2,734 sessions/restores.

## Built (07:35Z-07:52Z) — each: red-first line, green line, mutant lines in runs/SRC-FIX/
- A: duration_day catches ArithmeticError -> "". Witness compare_headings ::…too_long…[mapping|upload doors x 3 values]. RED on T
  (A_red_T.txt: 4 failed, 2 passed — 500 at both doors, 6e27 and 4,300 digits; 28 digits passes). GREEN (A_green_T.txt 19 passed).
  Mutants mA1 (catch ValueError), mA2 (a day named anyway) RED by name (mutants.txt). Archive 3.10.20 / 3.13.18: p06_archive.txt.
- C: row_note appended BELOW the bound. Witness drawn_dates ::…keeps_no_note…[month-token|range-read-as] RED on T (C_red_T.txt), GREEN.
  mC1 (T's placement back) RED.
- D: extras_headers: a key the PRIOR does not choose -> the CURRENT's label without _DAY_SUFFIX (local twin of
  web.lodestar_schedule._DAY_SUFFIX). Witness compare_headings ::…does_not_choose…[10h|7.5h] RED on T (D_red_T.txt), GREEN.
  mD1 (no strip) RED x2, mD2 (whole hours only) RED [7.5h]. schedule_card's G34 pin (m20's test) still green.
- F: shade_shows: (Decimal(repr(part)) * days).to_integral_value(ROUND_HALF_UP). Witness progress_layout ::…exact_tie…[4] RED on T
  (F_red_T.txt [tie-14.5]); GREEN. mF1 float back, mF2 Decimal(part) (= Fraction's binary value), mF3 HALF_EVEN: RED [tie-14.5].
  PROOF p04_arith.txt: 2,003,000 (days,k) pairs, 2,670,668,000 decisions compared, differ = 0; real shade_shows digest over
  5,334,250 decisions (days 1..250, every k, every cut 0..days+1) EQUAL on T0 and T (c2749a29…); ties: 5,200 exact x.5 two-decimal
  ties over 1..2,000 days, NEW == hand half-up on all, OLD a day low on 100.
- G: E-12-F4 slides_note(windowed) via _Engine.windowed (window is not None); E-13-X1 _window_notes(off=…) — the Timeline passes
  "off this workbook's One-Pager items table — each is named below". Witnesses deck_exports ::…rows_it_keeps…, ::…which_table… RED on T
  (G_red_T.txt), GREEN. mG1..mG4 RED. Re-pins BY NAME (old kept as comments): deck_exports x2, deck_studio SENTENCE["ssi-window"].
- G comments/docstrings: mpp_bridge (E-08-T3 comment), lodestar_schedule._shading + OnePagerItem (E-09-F1), subtitle_for re-wrap.
  AST proof p05_ast.txt: mpp_bridge, lodestar_schedule NONE differ; schedule_read duration_day only; compare: import re,
  _DAY_SUFFIX, _compare, extras_headers; onepager: decimal import, _Engine, _Pager, _read_sheet, _timeline, _window_notes,
  onepager_tableset, shade_shows, slides_note (= the behaviour items; OnePagerItem, subtitle_for docstring-only). Word diff p05_docwords.txt.
- B: addDays / days via setUTCFullYear. node: exhaustive addDays(+1) over 3,651,000 days == ms arithmetic. Browser witness
  tests/lodestar/test_lodestar_scrub_years_browser.py: 11 passed on T (B_green_T.txt); mB0 (both scripts as on T = RED-FIRST) RED
  [year-0050, year-0002, years-0099-0100, days 0099->0100]; controls 0150/2026 green; mB1, mB2 RED by name.
- E: T1 (m01), T2 (m10a/b/c), T3 (m12a), T4 (m26, m30a/b/c), T5 (m32), T6 (m10d, m13): every one RED by name (mutants.txt);
  witnesses green on T (E_green_T.txt 85 passed).
- Statics: ruff check All passed; format 2596 formatted; mypy 2.3.1 / 2.5.0 Success 195 files; bandit rc 0; node --check rc 0.

## 09:10Z — DONE. Gate 6,322 passed / 4 known reds (red on T0 too) / 4 skipped over 120 files; archive copy 59 passed;
FREEZE-on-0b4dac7.patch == T (3,826 files, 0 differences). RETURN: notes/SRC-FIX-RETURN.md. Three items for the lead
(D's label half vs G34; E-08-T3's displayed sentence; E-21-T1's rail words).
