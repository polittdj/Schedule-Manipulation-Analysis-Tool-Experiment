# Plan — finish LODESTAR 2.5.0, put it on the operator's computer with a new compass icon; the POLARIS CP-audit plan waits for "GO"

## Context
The operator ruled the order (2026-12-17, ~20:30Z): FIRST finish the new LODESTAR (2.5.0, PR #738), deliver it to their
computer with a NEW, UNIQUE Desktop icon that is NOT a star, and let them test it. #738 merges into main only AFTER their
test passes. ONLY after they type "GO" — and in a NEW session — does the POLARIS critical-path audit plan (verified today,
recorded below and committed to the repo) begin. Their icon choice: "a nautical compass".

## Part A — finish LODESTAR 2.5.0 (this session and the next if needed; ADR-0564 routing; nothing POLARIS)
1. **Record today's work first (notes only, [skip ci]):** commit to #738 `session19/CP-AUDIT/` — the reconciled verdict table
   (below), each verifier's notes (their plan-file copies /root/.claude/plans/…-agent-*.md), the audit .md, its test as
   `test_polaris_cp_audit.py.txt`, its patch as `sandbox-fixes.patch.txt`, REPORT-SPEC (the docx's structure) — NOT the .docx
   (the CUI guard blocks it). Plus R-186 (the operator's order and answers) in LEAD-RULINGS-A185.md.
2. **Rule and finish the three lanes plan mode cut short** (one fix loop each, ADR-0564; Sonnet for tests/text, Opus for src):
   - Lane P: P-V2 (Fable, 0 PRODUCT). TEETH-CI — add both lane P browser modules to ci.yml's `print-marking` job and raise
     MIN_PASSED in ci.yml AND tests/guards/test_print_marking_ci_wiring.py (lane P's LAW 1 witnesses must gate `check`);
     TEETH-2 (a witness that the guard block is print-only); TEXT-1/2/B; resume P-V2's unrun mutant reruns (jobs2.txt).
   - DD: DD-V1 (Fable, 0 PRODUCT, NUMBERS held). Its 8 TEETH (V4 first: no test pins the date a Compare EXPORT draws); then
     DD's second verifier (Fable).
   - R1+R2: R12-RV2 (0 PRODUCT/TEETH) X1 refusal words; finish its gate battery; R12-V2 (Fable second verifier).
3. **Carry onto #738** in the measured order P → R1+R2 → DD (`git apply -3` on the palette hunk) → build + verify R3+R4
   (session19/dd-instr/R34-on-DD-resolved+Q10b.patch; the rejected page_model hunk goes after the W6 block, DDB-X2). Each carry-in
   rebuilds LODESTAR.pyz + wheel + nine installers (SF_MPXJ_REF=163d1942…) and gets CI 12/12 on its head.
4. **The new icon — a nautical compass, not a star** (its own small lane: builder Opus, verifier Opus — it is not LAW 1/NUMBERS):
   - Redraw `lodestar_rgba` in `src/schedule_forensics/desktop_icon.py`: LODESTAR's gold (#F0C24B) on its dark rounded square
     (#0B1220); a compass INSTRUMENT — round bezel ring with 4 cardinal + 4 minor tick marks, a two-tone needle (north half red,
     south half pale), a centre pivot, an "N" at the top — and NO multi-point rose (a rose reads as a star). Same 16x supersampled
     rasteriser, same five sizes (256/128/64/32/16; the 16-px frame must stay legible).
   - Regenerate the committed `web/static/lodestar.ico` (LODESTAR's favicon too); a NEW icon file name in the user data folder
     (e.g. `lodestar-compass.ico`) so Windows' icon cache cannot show the old star; `shortcut.py` / module docstrings, the
     README and ADR-0541's text say "compass"; the pixel-pin test (tests/desktop/test_desktop_icon.py) re-pinned to the new render;
     a NEW witness that the icon is not the star (the old render's pixels must differ); test_lodestar_shortcut.py,
     test_lodestar_pyz.py, test_installers.py green after rebuild.
   - SHOW the operator a 256-px PNG preview (and the 32-px frame) BEFORE it ships; their yes/no.
   - QC-3 premise to test first: on the operator's machine the shortcut is written ONCE (marker); prove that the new build's
     first run (or `py -3 LODESTAR.pyz --shortcut`) REPLACES the existing Desktop "LODESTAR" shortcut with the compass icon.
5. **Close-out:** stage E's TEETH/TEXT backlog (R-152, R-162 N1/N2, R-110 H2/P1 as ruled), stage F (ADRs for P, R, DD, RS, CONV,
   the icon; README limits; LESSONS-LEARNED; VERSION 2.5.0), CI 12/12, independent review.
6. **Deliver for the operator's test** (R-165 owed): a hand-over zip (LODESTAR.pyz + mpxj/) with SHA256, published so their
   PowerShell can fetch it (the repo is public: a raw.githubusercontent URL on #738's branch, as the TEST-CONV build was);
   PowerShell steps one command per block (Invoke-WebRequest → Get-FileHash → Expand-Archive → `py -3 LODESTAR.pyz --shortcut`),
   telling them it REPLACES the Desktop shortcut that starts TEST-CONV; what to test (their Large Test File; print; Compare; the
   data date from the status date). Their console output read back; fixes looped.
7. **Merge only after they say the test passes:** #738 merges main, CI 12/12 on the head, the lead squash-merges (ADR-0564).

## Deferred — POLARIS CP audit: begins ONLY after "GO", in a NEW session (verified today; full detail committed in step A1)
Verification: wf_4f6b3b5c-fbc, 5 verifiers (4 Fable, 1 Opus) + a Fable critic; read-only on main 16368b22, the audit's patch
applied in memory (a real patched-tree run is owed before any PR). Operator answers kept: report = new POLARIS page + Word +
Excel downloads; figures renumbered in reading order; SSI exports optional (removable later); F1 numbers change only once proven.

| # | Verdict | What is true |
|---|---|---|
| F1 sub-day slack on the driving path | CONFIRMED, NOT NEW | SSI Path 01 = exact-zero (V2 63 vs 60). Repo's open decision A0923-CPM-023/U41. Audit's `<= 0` wrong on NEGATIVE slack (SSI: Path 02); 7 tests break, not 2; parity 280 unchanged; band edges must be decided together. |
| F2 target finish | CONFIRMED | +930 cd real vs +204 printed; the audit's patch is engine-only (page/API/xlsx still +204). |
| F3 no comparative report | CONFIRMED, overstated | parts exist on other bases; ALL acceptance numbers reproduce vs SSI (783 incl. endpoint, 76/60, 38/45, 13/11, 16/0, 21.1 %, 91.7 %). |
| F4 unequal weekday hours | CONFIRMED | UID 1549 to the minute; "0 such calendars" false (a parity golden has it); interim note fires 17x/file. |
| F5 printed instants | CONFIRMED, KNOWN | ADR-0505 / CPM-027 / U45; audit's display_dates breaks 69-133 golden dates — do not apply. |
| F6 XER LOE | mechanism CONFIRMED, P6 rule UNVERIFIED | no XER with LOE to prove it. |
| §4 known defects | all OPEN, 4 details wrong | 6565 is 36 wd; "89 downstream" = 39; started-subset method unproven. |
| §5 off-path float | REFUTED | POLARIS == SSI 783/783 (V1), 781/783 (V2). |
| The Duet docx | WRONG in 2 places | UID 5539 RF 1.00 (truly 9.0); Figure 5 V1 bins; "+-16". |

Planned order after GO: B0 SSI all-deps goldens → B1 F1 as one ADR closing U41 (exact zero; negative slack = operator ruling;
band edges) → B2 F2 to every surface → B3 U45/U46 + "completed prints actuals" → B4 F4 staged (scoped note; per-weekday task/crew
calendars) → B5 F6 note (+ derivation with a real P6 file) → B6 U23/U47/U29/U31/U69-70 → C the report (engine/cp_comparative.py;
docx/xlsx writers extended additively; native vector figures; pinned to SSI goldens, never to the Duet docx).
Questions for then: negative-slack membership; which copies of the two .mpp files are authoritative; docx/xlsx marking under an
Unclassified session; a P6 XER with LOE.

## Verification (Part A)
- Each lane: ADR-0564 loop (fix → re-verify → Fable second verifier for LAW 1 / NUMBERS); CI 12/12 on every carried head; the
  lead reads every context.
- Icon: red-first witness that the old star render no longer matches; pixel pin on the new render at all five sizes; the
  operator's approval of the PNG preview; a fresh-HOME Linux run of the shortcut writer (test_lodestar_shortcut.py) + the
  shortcut-replacement premise proven; the operator's Windows Desktop shows the compass after their install.
- Delivery: the zip's SHA256 printed in their console equals ours; `py -3 LODESTAR.pyz` prints the 2.5.0 version line; their test
  passes (their words) before the merge.
