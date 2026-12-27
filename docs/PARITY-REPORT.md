# Parity report — computed vs golden (Acumen Fuse v8.11.0 + SSI)

The acceptance gate (§6.B) requires the tool's numbers to match **Deltek Acumen Fuse v8.11.0** and the
**SSI** MS Project add-on for the same inputs, matched by **UniqueID only**. This report is the
computed-vs-golden summary for the committed, non-CUI commercial-construction sample
(`Project2` / `Project5`, UID 2–145). It is enforced continuously by `tests/parity/` (`pytest -m parity`,
a dedicated CI step) over the golden fixtures in `tests/fixtures/golden/`.

**Status: every figure the engine reproduces against the committed recorded golden (`case.json`) is exact
at the precision Fuse prints, the families a gate accepts inside a stated band are listed by name under
**Tolerance-accepted families** below and are never called exact here (R-18, 2026-09-24),
and the former §A/§B/§C residuals (High Float, Baseline-Start-Compliance) are now CLOSED. As of 2026-07-07
(ADR-0151) the §E change subset — including the formerly engine-pinned float/critical rows — is
Fuse-validated (ENGINE==FUSE) against the operator-delivered export suite; see §E.** Important scope
(narrower than it used to be): the delivered Fuse exports for the P2↔P5 pair are **repo-tracked** under
`00_REFERENCE_INTAKE/` and their transcriptions live in
`tests/fixtures/golden/project2_5/fuse_exports_2026-06.json`, so for every row that suite carries,
*engine == Fuse* IS re-checkable from the repo (`tests/parity/test_fuse_export_parity.py`), and since
2026-08-14 the transcription step itself is machine-guarded: `tests/parity/test_fuse_transcription_oracle.py`
re-reads the vendor workbooks (std-lib) and re-derives every derivable transcribed value, closing the
audit's PO-03 (a transcription error or a silent JSON edit now fails by name). Rows the
suite does not carry (DCMA-04/10/12/13, the composite scores) remain *engine == recorded golden*
transcription-basis only.

## Native `.mpp` structural parse (Project2.mpp — verified 2026-06-17, local only)

The metric tables below run on the committed **golden MSPDI** (`tests/fixtures/golden/`). Separately,
this session confirmed the **raw native `.mpp` → MSPDI → model** read against the operator's
re-deposited `Project2.mpp` (git-ignored CUI intake; **not committed**): MPXJ produced **145 rows** —
the UID-0 project summary + **144 activities** (UID 2–145; UID 1 absent) — with project name
**"Commercial Construction"**, matching the golden. `test_parse_real_mpp[Project2]`
(`tests/importers/test_mpp_mpxj.py`) and `test_dispatch_native_mpp` (`tests/importers/test_loader.py`)
pass with a JVM + the bundled `tools/mpxj/`. This validates the **structural** native-`.mpp` path
(ADR-0058); the tables below remain the authority for **numeric** Acumen/SSI parity. Full numeric
parity on a *raw* `.mpp` (as opposed to the distilled golden MSPDI) still awaits the Acumen Fuse
v8.11.0 / SSI golden exports plus `Project5.mpp` (R-02 / R-03); `Project5.mpp` was not provided this
session, so its case skips.

## Native `.mpp` battery — 14 files vs committed MSPDI / pinned values (verified 2026-06-17, local only)

The operator re-deposited all 14 reference `.mpp`s (non-CUI, attested; git-ignored, **not committed**).
Each was checked against its committed MSPDI twin at the model level — since the committed fixtures
already produce every pinned DCMA/float/driving/manipulation number (the `tests/test_projects/`
battery), model-equivalence transitively carries those numbers to the `.mpp`.

| File | Tasks | Links | Computed finish | vs committed MSPDI twin | Verdict |
|---|---|---|---|---|---|
| `Project2.mpp` | 145 | 176 | 2027-09-14 (2027-08-30 before ADR-0474 honoured its leveling delays) | full model match, zero field diffs | ✅ faithful |
| `TP1_Library_Progressed` | 28 | 30 | 2026-09-16 | topology+links+finish match; `percent_complete`/few durations differ | ✅ (see progress note) |
| `TP3_Outage_DCMA_Seeded` | 25 | 25 | 2026-06-25 | topology+links+finish match; `percent_complete`/few durations differ | ✅ (see progress note) |
| `TP4_DataCenter_v1…v5` | 16 | 20 | v1–3 2026-06-05 · v4–5 2026-06-26 | topology+links+finish match; `percent_complete` differs | ✅ (see progress note) |
| `TP2_Bridge_4x10_Calendar` | 20 | 21 | **2026-09-24** | UIDs+links match; **finish ≠ 2026-11-04** | ⚠️ calendar round-trip loss (below) |
| `Project2_Duration_Bomb_` | 100 | 135 | **2027-02-24** | (no MSPDI twin) matches ADR-0043 stored finish | ✅ ADR-0043 confirmed |
| `Large_Test_File` | 2126 (1723 acts) | 2702 | 2028-09-28 | (no MSPDI twin) 1723 acts = ADR-0045 | ✅ parse + SSI relative tiers |
| `Project3.mpp` / `Project4.mpp` | series | — | — | intermediate Commercial-Construction versions; no golden twin | observational |

**Manipulation (native `.mpp`):** TP4 **v3→v4** fires `MANIP_ACTUAL_ERASED` + `MANIP_BASELINE_CHANGE`
citing UID 19; **v2→v3** fires neither — exactly the pinned spec. `Project5_TAMPERED` vs the clean
Project5 golden → `MANIP_DELETED_LOGIC` (UIDs 135/138), finish 2027-12-07 → 2028-01-25.

**Progress note (TP1/TP3/TP4, benign):** the only diffs vs the MSPDI twin are `percent_complete` (and
a few durations) on in-progress/summary tasks. MS Project recomputes progress and summary roll-ups when
it imports the synthetic XML and saves the `.mpp`; both importers faithfully read their own file. The
committed XML is canonical (the tool and MS Project read identical bytes from it).

**Large File — SSI driving tiers (ADR-0045):** the documented chain's **relative** spacing reproduces
SSI's **0 / 9 / 12 / 13** to the day. The **absolute** values are not reproducible from repo artifacts
because **ADR-0045 did not record SSI's target/focus UID** — tracing to the global-finish milestone
(UID 6077) leaves the chain at ~514 working days of float (6509's path to project end is not
controlling), so SSI evidently targeted an earlier milestone. *Action: record SSI's focus UID next
time the file is in hand.*

**⚠️ TP2 calendar round-trip caveat (NOT a tool defect).** The `.mpp` finishes 2026-09-24 instead of
2026-11-04 because the 4×10 Crew **project calendar lost its 4 holiday exceptions** on the MS Project
save. Localized with the bundled MPXJ converter (`MpxjToMspdi`): the `.mpp` carries three calendars —
**"4x10 Crew" (CalendarUID=1, the project default) has 0 exceptions**, while a stock US-federal holiday
set sits on the non-default **"Standard" (UID 2)**. The 4×10 working time (600 min, Mon–Thu) survived;
the holidays did not. The tool reads the **project** calendar correctly, so it reports the (now empty)
holiday set faithfully — the loss is upstream in MS Project's XML→`.mpp` write. The committed XML (read
identically by the tool → 4 holidays → 2026-11-04) is authoritative. No code change: "correcting" this
would require inventing holidays absent from the file or adopting a different calendar's stock set. This
is precisely the failure `docs/TEST-PROJECTS.md` anticipates ("if it shifts, the calendar didn't survive
the trip").

## SSI — driving slack (Project5, **live gate = focus UID 67 + focus UID 145**)

SSI driving-slack parity runs on the **authoritative** `Project5_TAMPERED.mpp` through **two** committed
SSI Directional Path Tool exports, both asserted in the parity gate and both **exact by UniqueID**:

- **focus UID 67** ("Pour roof slab"), Dependency Range = *Driving Slack ≤ 0 d* — pins the exact 20-task
  Path-01 membership, every member at 0 days
  (`tests/fixtures/golden/ssi_uid67/case.json`, `test_ssi_driving_slack_uid67_exact`).
- **focus UID 145** ("Issue final request for payment"), *Get all dependencies* — 108 UniqueIDs plus the
  tier counts (`tests/fixtures/golden/ssi_uid145/case.json`, `test_ssi_driving_slack_uid145_exact`).

The **prior focus UID 143** golden was validated against the *prior* Project5 (37 stored-critical) and
went stale when ADR-0112 established the authoritative file (4 stored-critical). The replacement export
arrived 2026-07-08 (ADR-0154/0155); that golden and its `xfail` test were **removed from the tree**.
**No SSI driving-slack `xfail` remains** — this section and the golden's own caveat went on describing
one long after it was closed, understating measured SSI fidelity (ADR-0385).

| Check | Golden (SSI) | Computed | Status |
|---|---|---|---|
| Path-01 membership (focus 67, Driving Slack ≤ 0 d) | 20 UIDs | 20 UIDs | ✅ exact, UID-for-UID |
| Driving Slack (days) per UniqueID (focus 145) | 108 UIDs | 108 UIDs | ✅ exact, all 108 |
| Driving / Secondary / Tertiary / Beyond tiers | 2 / 3 / 8 / 95 | 2 / 3 / 8 / 95 | ✅ exact |
| Focus on driving path (144→145), slack 0 | yes | yes | ✅ |

## Acumen Fuse §A — Schedule-Quality summary (Project2 / Project5)

| Metric | Golden | Computed | Status |
|---|---|---|---|
| Missing Logic | 6 / 7 | 6 / 7 | ✅ (all-activity scope; Fuse publishes the incomplete scope = DCMA01 4 / 5, ENGINE==FUSE) |
| Logic Density | 2.79 / 2.81 | 2.79 / 2.81 | ✅ ENGINE==FUSE (Metric History "Logic Density™", all-activity variant) |
| Critical (incomplete) | 41 / 4 | 41 / 4 | ✅ ENGINE==FUSE (Metric History + DCMA "Zero Days Float" / "Critical Path") |
| Hard Constraints | 0 / 1 | 0 / 1 | ✅ ENGINE==FUSE (was misprinted 0 / 0 here; case.json always pinned P5 = 1) |
| Negative Float | 0 / 0 | 0 / 0 | ✅ ENGINE==FUSE |
| Insufficient Detail | 1 / 0 | 1 / 0 | ✅ ENGINE==FUSE ("Insufficient Detail™") |
| Number of Lags / Leads | 2,0 / 2,0 | 2,0 / 2,0 | ✅ (all-links scope; Fuse's incomplete-scoped pred-lags 2 / 1 = DCMA03, ENGINE==FUSE) |
| Merge Hotspot | 10 / 10 | 10 / 10 | ✅ ENGINE==FUSE ("Merge Hotspot (Predecessors >2)") |

## Acumen Fuse §B — DCMA-14 ribbon (Project2 / Project5)

| # | Check | Golden | Computed | Status |
|---|---|---|---|---|
| 1 | Logic | 4 / 5 | 4 / 5 | ✅ ENGINE==FUSE (was misprinted 4 / 4 here; case.json always pinned P5 = 5) |
| 2 | Leads | 0 / 0 | 0 / 0 | ✅ ENGINE==FUSE |
| 3 | Lags | 2 / 1 | 2 / 1 | ✅ ENGINE==FUSE ("Total # Predecessor Lags") |
| 4 | FS / SS-FF / SF | 99% / … | 99% / … | ✅ engine==golden (not in the 2026-06 suite) |
| 5 | Hard Constraint | 0 / 1 | 0 / 1 | ✅ ENGINE==FUSE (was misprinted 0 / 0 here; case.json always pinned P5 = 1) |
| 6 | **High Float** | 44 / 44 | 44 / 44 | ✅ ENGINE==FUSE ("High Float 44d"; former −1 residual closed, ADR-0109/0112) |
| 7 | Negative Float | 0 / 0 | 0 / 0 | ✅ ENGINE==FUSE |
| 8 | High Duration | 1 / 0 | 1 / 0 | ✅ ENGINE==FUSE ("High **Baseline** Duration (44d)" — the row the engine implements; Fuse's "High Planned Duration (44d)" is a different row that coincides here and reads 124 vs 87 on the Large Test File, ADR-0473). Under parity the tile is Fuse's Baseline Duration FIELD (whole days, half-even, on the activity's own calendar day, the elapsed flag ignored) over the baselined-incomplete population — Large Test File 87 / 927 → the ribbon's 0.09, File2 86 / 904 → 0.10 (ADR-0518, R-76) |
| 9 | Invalid Dates | 0 / 0 | 0 / 0 | ✅ ENGINE==FUSE ("Wrong Status" + "Invalid Forecast Dates") |
| 10 | Resources | 0 / 0 | 0 / 0 | ✅ engine==golden (not in the 2026-06 suite) |
| 11 | Missed Activities | 18 / 37 | 18 / 37 | ✅ ENGINE==FUSE (Finished Late 11/18 + due-but-unfinished 7/19) |
| 12 | Critical Path Test | pass | pass | ✅ engine==golden (interactive test; not in the 2026-06 suite) |
| 13 | CPLI | 1.0 / 1.0 | 1.0 / 1.0 | ✅ engine==golden (not in the 2026-06 suite) |
| 14 | BEI | 0.74 / 0.59 | 0.74 / 0.59 | ✅ ENGINE==FUSE ("BEI - Value Tasks", numerators 20/27 and totals 27/46 also exact) |

> **ADR-0585 (2026-12-27).** The table above is the pure-logic mode. In Acumen parity mode, the app's default,
> checks 2, 3, 4 (SS/FF and SF), 13 and 14 now reproduce every whole-schedule Fuse tile of the 30 schedules the
> operator ran (`tests/parity/test_dcma_link_cpli_bei_fuse_oracle.py` holds the saves that are committed as
> fixtures). Before it, Lags read 5 for Fuse's 8 and SS/FF 3 % for 6 % on the Large Test File, CPLI -1.66 for 0.11
> on Hard_File_updated3, and BEI 0.83 for 0.85 on the 24-hour Hard_File. No held export contains a lead, so
> "2. Leads" follows the library's formula and its twin "3. Lags", and is UNVERIFIED against a non-zero tile.

## Acumen Fuse §C — baseline compliance / Half-Step-Delay (Project2 / Project5)

| Metric | Golden | Computed | Status |
|---|---|---|---|
| Forecast to be Finished | 27 / 46 | 27 / 46 | ✅ |
| Completed On Time / Late / Not | 9,11,7 / 9,18,19 | 9,11,7 / 9,18,19 | ✅ |
| **Baseline Finish Compliance** | 33% / 20% | 33% / 20% | ✅ |
| Forecast to be Started | 29 / 48 | 29 / 48 | ✅ |
| Started On Time / Late / Not | 11,12,6 / 11,18,19 | 11,12,6 / 11,18,19 | ✅ |
| **Baseline Start Compliance** | 41% / 25% | 41% / 25% | ✅ now exact (ADR-0083 residual resolved) |

> Every §C row above is ENGINE==FUSE: the identical block appears verbatim in TWO delivered exports
> (the Metric History "Baseline Compliance" rows and the DCMA Report "Advanced-Baseline-Compliance"
> sheet) and is gate-asserted from the transcription file (ADR-0151).

## Acumen Fuse §E — Schedule-Network change + HSD (Project5 vs Project2)

These run on the **authoritative** `Project5_TAMPERED.mpp` (ADR-0112), so the figures below differ from
the prior committed Project5 (e.g. Net Finish Impact is now **−148**, not the old −99). **The F-01
gap is closed (ADR-0151):** the operator delivered the complete Fuse export suite for exactly this pair
(`00_REFERENCE_INTAKE/`, repo-tracked — Metric History / DCMA / Detailed / Quick Add reports plus two
independently-created Forensic Analysis Report comparisons, verified row-identical), and the formerly
engine-pinned float/critical subset is now asserted against **transcribed Fuse values**
(`fuse_exports_2026-06.json`, gate: `tests/parity/test_fuse_export_parity.py`).

| Metric | Engine | Fuse (delivered exports) | Status |
|---|---|---|---|
| SN02 Activities Added | 0 | 0 (Forensic "Activities — 0 (0%)") | ✅ ENGINE==FUSE |
| SN05 Finish Date Slips | 9 | 9 = CEI-Incomplete Tasks, **UID-exact** | ✅ ENGINE==FUSE |
| SN06 Start Date Slips | 9 | consistent w/ CEI Starts 0.40 (6 of 15 due started); no per-activity list published | ✅ count-consistent |
| SN07 Remaining Duration Increases | 9 | 9 = Forensic Original-Duration increases, **UID-exact** (D14: total-duration basis validated) | ✅ ENGINE==FUSE |
| SN18 Completed | 27 | 27 ("Actually Finished") | ✅ ENGINE==FUSE |
| SN19 In-Progress | 2 | 2 ("Actually Started - Tasks") | ✅ ENGINE==FUSE |
| **HSD10 Net Finish Impact (days)** | **−148** (CPM-finish basis) | **−134** (stored-finish basis, .aft formula) | ⚠ documented basis delta, reconciled to the day (−148 = −134 − 15 + 1, ADR-0108 gap) |
| SN03 New Critical | 1 (UID 131) | 1, UID 131 in three independent places | ✅ ENGINE==FUSE, **UID-exact** |
| SN04 No Longer Critical | 34 | 34 (Metric History + DCMA offender list + Forensic derivation) | ✅ ENGINE==FUSE count; membership 33/34 — engine UID 99 ↔ Fuse UID 96 (stored-vs-CPM critical basis, asserted exactly) |
| SN09 Float Erosion | 1 (UID 131) | 1, UID 131 (derived from the Forensic Total-Float sheet, engine scope) | ✅ ENGINE==FUSE, **UID-exact** |

> Honesty notes, asserted by the gate rather than smoothed over — both CLOSED by ADR-0474 (the CPM
> honours the goldens' resource-leveling delays): (1) the SN04 sets are UID-exact on both bases —
> in Project2, MS Project's stored Critical flag marks UID 96 and not UID 99, and the recomputed CPM
> now agrees (UID 96 carries a 21-day leveling delay; until ADR-0474 pure-logic CPM read UID 96 at
> 5d of float and UID 99 at 0, the one-member swap pinned as `engine−fuse=={99}` /
> `fuse−engine=={96}`). (2) HSD10: Fuse subtracts stored project finishes (2027-09-14 → 2028-01-26 =
> 134d; verbatim .aft formula `ROUND(ProjectPreviousFinish − ProjectFinish, 0)`); the engine
> subtracts its own CPM finishes for independence (ADR-0010), and those ARE the stored finishes
> since ADR-0474 — the bridge is `-134 = -134 - 0 + 0`. Until ADR-0474 the CPM landed 15d before
> P2's stored finish and 1d before P5's (`-148 = -134 - 15 + 1`). The stored finishes imported from
> the goldens equal Fuse's serials (data-level parity is also asserted).

Cost-based EVM (SPI / CPI / TCPI) is reported **NOT_APPLICABLE** — the sample schedules carry no cost
data, and the tool never fabricates a value (Law 2).

## Multi-project Metric History + EVM ribbon oracle (2026-09-07, ADR-0473)

Three operator-delivered Fuse workbooks that no test had read — `AlltheProjects - Metric History
Report.xlsx` (twelve projects on one report), the Large Test File / File2 Metric History, and the
Hard_File update-vs-update Metric History and ribbon exports — are now read from the vendor `.xlsx`
by `tests/parity/test_fuse_metric_history_oracle.py` (std-lib, no transcription step). What they
settled, each red-first on the pre-ADR-0473 tree:

| Family | Fuse (workbook) | Engine before | Engine now | Status |
|---|---|---|---|---|
| §C baseline compliance — every count + BFC/BSC, 12 oracles (EVM1/2, TP4 v1/v3/v4/v5, P2, P5, Large Test File / File2, Hard_File_updated2/3) | e.g. EVM1 Completed On Time 5 · Large Test File2 159 · Hard_File_updated2 13 | 0 · 117 · 7 (scored on `actual_finish` / `actual_start`) | exact on all 12 (the Bible's `Finish` / `Start` — actual once finished, else the forecast) | ✅ ENGINE==FUSE |
| Ribbon Negative Float, Large Test File2 | 122 | 123 (a −139-minute stored slack read as negative) | 122 (stored slack classified in whole days) | ✅ ENGINE==FUSE (the exact −0.5 d tie stays R-03) |
| An absent `TotalSlack` on a `Critical` activity (R-49, ADR-0490, 2026-09-14), Large Test File2 / Hard_File | Zero Days Float 66 / 2 (already exact — the fallback also read 0) | 62 zero-slack activities scored on the RECOMPUTED float (an absent element read as unknown); Hard_File UIDs 241 / 249 at 480 / 360 min where MS Project stored 0 | the file's own zero, inferred when the file carries the element elsewhere and the task is flagged Critical (the vendored MPXJ writer drops zero durations — measured on the intake `.mpp` through MPXJ: `0.0d` in memory for all 62, NULL for none); Hard_File's float ratio 3.99 → 3.98 | ✅ the stored basis covers the zero-slack subset; 109 inferred zeros across four goldens, every one equal to the engine's own float |
| Every absent `TotalSlack`, completed activities included (R-62, ADR-0507, 2026-09-18), the 15 goldens | the Data Explorer's `Total Slack (d)` for a finished activity — MS Project shows `0d` | `—` (an absent element read as unknown) for every finished activity; float erosion by WBS scored finished work on the ENGINE's recomputed float | the file's own zero, inferred whenever the file carries the element (the writer drops every zero-valued duration — bytecode; MPXJ's total is computed from the stored start / finish slack, and every finished activity in the 29 intake files stores the pair (0, 0)); float erosion scores incomplete activities only | ✅ Hard_File_updated3's 42 finished activities read `0`; 7,095 of 7,095 absent elements are zeros across the 29 `.mpp` files; no parity pin moved |
| The honoured leveling gaps to the minute (R-65, ADR-0508, 2026-09-18), Large Test File / File2 / Leveled | MS Project's recorded booking window — the split witnesses UID 5342 / 5316 / 5273 occupy 2,758 / 9,333 / 4,688 working minutes | 2,757 / 9,329 / 4,687 (each gap's two ends truncated to the minute; 1 to 62 minutes short on 24 bookings, never long) | the gaps in working seconds, the cumulative gap rounded to the nearest minute at every boundary; the recorded span the nearest minute of its seconds | ✅ 102 of 102 corpus bookings occupy their window exactly; 66 / 101 / 96 activities toward the stored finish, 4 away (the 5306 chain, a day late upstream); stored slack exact 867 → 874, 730 → 736 |
| BAC / BCWP / ACWP, Hard_File_updated ribbon | 133,400 / 16,800 / 20,800 | 13,340,000 / 1,680,000 / 2,080,000 (MSPDI hundredths read as units) | exact | ✅ ENGINE==FUSE |
| BCWS (time-phased PV), Hard_File_updated2 / updated3 / updated | 64,240 / 110,440 / 16,000 | 64,240 / 107,240 / 12,400 (step at baseline finish); then 64,240 / 110,440 / 16,150 (linear over the baseline span, ADR-0473) | 64,240 / 110,440 / 16,000 — the file's own time-phased baseline cost through the status date (the booking's baseline-cost series; a straddling block prorated on the booking's calendar; the budget no series carries linear), R-46 CLOSED 2026-09-15 (ADR-0492) | ✅ ENGINE==FUSE on all three (UID 187's 16-hour crew plans 3,600 of 6,000 where the project-calendar proration read 3,750; updated3's 110,440 now pinned from the updated2-vs-updated3 ribbon, a workbook no test had read) |
| CPI, Hard_File_updated / updated2 | 0.81 / 0.78 | 0.81 / 0.78 | 0.81 / 0.78 | ✅ ENGINE==FUSE (blank actual = 0 is Fuse's own evaluation; the started, budgeted activities with no actual cost are now DISCLOSED beside CPI/TCPI) |
| SPI (cost), Hard_File_updated / updated2 | 1.05 / 0.77 | 1.35 / 0.77 | 1.05 / 0.77 (was 1.04 / 0.77 until ADR-0492) | ✅ ENGINE==FUSE / ✅ exact at the 2 dp the ribbon prints (R-18: the ±0.01 band the gate carried beside this row is gone) |
| TCPI, Hard_File_updated / updated2 | 1.04 / 1.21 | 1.04 / 1.20 | 1.04 / 1.21 | ✅ exact at 2 dp / ✅ exact at 2 dp since ADR-0511 (the 342 was the Logistics Apprentice's hours priced at the status-date rate, not "to-time-now"; R-18 retired the ±0.01 band) |
| EV (BCWP) / AC (ACWP), Hard_File_updated / updated2 / updated3 ribbons (R-45, ADR-0511, 2026-09-18) | 16,800 / 49,700 / 53,715 · 20,800 / 64,105 / 66,245 | 16,800 / 49,700 / **59,340** (BAC × % complete) · 20,800 / 63,763.08 / 67,703.08 (the tasks' actual-cost scalars) | the booking's time-phased record: each booking earns its baseline cost in the performed share of its booked work (UID 290: 22 of 40 h → 6,875 of 12,500) and spends that record at the status-date rates (16 h × 200 + 6 h × 300 = 5,000; the apprentice's 17.077 h at 30) — 16,800 / 49,700 / 53,715 exact · 20,800.00 / 64,104.61 / 66,244.61 | ✅ ENGINE==FUSE (EV exact; AC to the unit the ribbon prints; CPI 0.81 / 0.78 / 0.81 exact) |
| BAC, Hard_File_updated3 ribbon (R-45, ADR-0511) | 121,800 (ribbon) · 133,400 (the Forensic report's whole-file Budget Cost) | 133,400 | 133,400 — the ribbon's figure is the workbook's time line (five monthly ribbons, 2026-07 to 2026-11): the 15 activities starting in December carry the 11,600 it omits, and the engine's BAC over the activities inside the time line reads 121,800 | ✅ ENGINE==FUSE on the whole file; the ribbon reconciled to the unit |

**Same name, different metric — the trap this oracle paid for.** The reference library carries
several metrics under one display name with different inclusion sets per workbook section:
`Insufficient Detail™` (the ribbon tile counts every status — 2/2/2 on the Hard_File ribbons; the
Metric History row leaves completed activities and milestones out — 22 vs the tile's 43 on the
Large Test File), `Merge Hotspot` (the tile counts every status; the History row "Merge Hotspot
(Predecessors >2)" counts not-yet-started activities only — 125 vs 156), and the lag counts (the
DCMA tile "3. Lags" is planned + in-progress; the History row "Total # Predecessor Lags" is
planned-only — 2 vs 5). The engine implements the ribbon tiles and stays exact on them; a Fuse
figure is an oracle only for the tile its own workbook section carries. Documented residuals
this oracle measured and did not fix: Hard_File's CPM finish runs 42 days later than MS Project's
stored finish because its resources sit on 16-hour and 24-hour calendars the base CPM does not
model (the file's own Fuse Project Finish is the stored 2026-11-05); Hard_File_updated3's BAC /
BCWP (Fuse 121,800 / 53,715 vs 133,400 / 59,340 — closed 2026-09-18 by ADR-0511: the ribbon's
time line and the booking's time-phased record; the oracles were the field map and the Forensic report);
SPI(t)–Acumen 8.24 vs 8.22 on the Large Test File; the DCMA tile "8. High Duration" carries
IncludeComplete=**false** on both its primary (`Baseline Duration > 44`) and population
(`Baseline Duration > 0`) filters — an earlier reading here said true; ADR-0518 re-read the `.aft` and
measured the tile's denominator as the baselined-incomplete population (0.09 / 0.10 on the Large Test
File pair); the older `golden/ssi_uid152` Large Test File fixture is the
underscore-named sibling `.mpp` (31 negative-float activities), not the Fuse-scored file (41).

## Resource calendars and leveling delay — MS Project's stored dates as the CPM oracle (2026-09-07, ADR-0474)

Every MSPDI carries MS Project's own computed dates per activity (`Start` / `Finish`, the early and
late pair, `TotalSlack`, `Critical`), so the base CPM has a per-activity oracle in every file. R-44's
42-day Hard_File gap had two causes, both now honoured: an ASSIGNMENT runs on the resource's calendar
(Hard_File's crews work 16-hour and 24-hour days), and a resource-LEVELING delay is elapsed time added
after the task's calendar admits it. The rules were derived from the stored dates and are pinned by
`tests/parity/test_hard_file_stored_dates_oracle.py` (floors) and
`tests/engine/test_resource_calendar_cpm.py` (each rule alone).

| File | Stored finish | CPM finish (before → after) | Finish within a day (of 110 / 126) | Critical agreed | Stored slack exact |
|---|---|---|---|---|---|
| Hard_File | 2026-11-05 | +42.0 d → −1.0 d → **exact** (ADR-0491) | **110** (ADR-0505; was 103, was 92) | **110** (ADR-0505; was 108, was 54) | **108 / 110** (ADR-0510; was 101 by ADR-0505, 39 / 110 on the same instrument) |
| Hard_File_updated | 2026-11-05 | +31.2 d → −1.0 d → **exact** (ADR-0491) | **110** (ADR-0505; was 108, was 100) | 110 (was 59) | 101 / 103 |
| Hard_File_updated2 | 2026-11-06 | +34.8 d → −1.0 d → **exact** (ADR-0491) | **110** (ADR-0505; was 109, was 93) | **109** (ADR-0512; was 107, was 80) | 38 / 76 (ADR-0510; was 36) |
| Hard_File_updated3 | 2026-12-12 | +18.7 d → −6.0 d (R-55) → −13 d → **exact** (ADR-0487) | **110** (ADR-0505; was 106, was 42) | **109** (ADR-0512; was 103, was 65) | **49 / 68** (ADR-0512; was 48 by ADR-0510, was 46) |
| Hard_File_updated3_24hr | 2026-11-19 01:00 | −2.0 d → **exact** (ADR-0505) | 109 | **110** (ADR-0512; was 70) | **15 / 19** (ADR-0510; was 7, was 4) |
| Project2 | 2027-09-14 | −15 d → exact | 126 (was 66) | **126** (ADR-0512; was 124, was 120) | **65 / 65** (was 7) |
| Project5 | 2028-01-26 | −1 d → exact | 126 (was 75) | 126 (was 124) | **95 / 95** (was 8) |
| Large Test File / File2 | 2028-09-29 / 2029-04-20 | unmoved | 1 666 / 1 687 (ADR-0491; were 1 558 / 1 563) | 1 721 / 1 717 (were 1 682 / 1 686) | 865 / 668 (were 842 / 655) |

**R-71 (ADR-0531, 2026-09-24) — the record's own late dates.** A finished activity's late start and
finish are now its actuals with zero total and zero free float (8,644 of 8,644 across the 44-file
corpus, exact; the engine read 0 before), and a started activity's late start is its actual start
(1,159 of 1,159) with its total slack the finish slack alone (MS Project stores StartSlack 0 and
TotalSlack = FinishSlack on every started activity). The "Critical agreed" column above is therefore
counted on **incomplete work only** from this date (MS Project stores Critical on no finished activity,
while the pure flag reads its zero as critical): 110 / 103 / 76 / 68 / 19 on the five Hard_File
snapshots, 106 / 99 on Project2 / Project5, 1 024 / 998 on the Large Test Files — each the previous
figure less its file's finished count — and the record itself is pinned exactly on every finished
activity of the nine goldens. No unstarted late date and no started slack moved (1,012 started slacks
exact before and after). The 22 clamped late finishes (LF written at EF with the unfloored
FinishSlack kept) are NOT modelled: UID 187 on the logic-reestablished snapshot stores LF 3.5 days
below EF with the same negative slack, so no rule reproduces 23 of 23.

The one-day residual on the three early Hard_File snapshots WAS the leveling splits the MSPDI did
not carry (R-60, closed by ADR-0491): the converter now writes the timephased data, a WORK
booking's zero-work blocks bound its pieces, and the engine carries every gap no other booking of
the task works through in working minutes of the leg's calendar, forward and on the backward pass
— every Hard_File snapshot's project finish is exact, UID 14 spans its stored 10-26 20:00 →
10-29 11:00, updated3's UID 403 lands on 11-05 09:12 with the stored LateStart and slack, and the
Large Test Files' within-a-day counts rose by 97 / 98 with no activity moving away from its stored
finish (UID 5306's chain on the leveled SSI golden aside, by the 8 minutes MS Project's own
arithmetic carries). The goldens were regenerated from their own saves, proven by section diff
(the provenance manifest `PROVENANCE.json` beside the goldens, guarded). updated3's material / cost bookings are read from
their recorded windows since ADR-0487 (R-56 closed). Slack is measured on the TASK's calendar — UID
178's stored 240 minutes are project-calendar minutes between Monday 17:00 and Tuesday 13:00; its
16-hour crew calendar would read 720. The §E consequences: Net Finish Impact reads Fuse's own −134
(the CPM finishes are the stored finishes), and the SN04 96↔99 membership swap is closed.

**ADR-0505 (R-64, R-66 — 2026-09-17): a zero-duration task carries its driving predecessor's wall
instant.** The last per-activity disagreements on the four Standard-calendar Hard_File snapshots were
one class: a project-calendar MILESTONE after a crew-calendar activity. The project axis is integer
working minutes of the project calendar, on which Monday 17:00 and Tuesday 08:00 are one minute; a
milestone stored at Tuesday 08:00 (UID 181, where its 16-hour crew finished) kept only the minute, and
its crew successor (189) was started from the minute's end-of-day rendering — fifteen hours early,
then a working day early once the shortfall crossed 08-14 17:00, all the way down 384 → … → 404 (the
row had blamed an "external link" on milestone 387; no such link exists in any of the 44 corpus
files, and −65535 is MS Project's unassigned-work placeholder on the milestone's own assignment).
The milestone now carries the instant (its integer minute unchanged; every single-calendar file
byte-identical), and a crew successor starts from it: **every one of Hard_File's 110 activities
finishes on its stored instant**, its stored slack is exact on 101 of 110 and its Critical flag on
110 of 110; the 24-hour snapshot's project finish is exact; Project2 / Project5 and the Large Test
Files did not move. Pinned by the same oracle (raised floors, a stored-slack floor per row, the
24-hour snapshot's own row) and by `tests/engine/test_milestone_carried_instant.py`.

**ADR-0510 (R-67 — 2026-09-18): the backward mirror — a zero-duration task carries its LATE instant
from the need that binds it.** MS Project keeps a milestone's late start / late finish as one wall
instant wherever the tightest successor need falls: Hard_File UID 147's stored LateStart is
SATURDAY 08-01 13:00 (UID 178's late start less its 72 elapsed hours of leveling delay), and
Hard_File_updated3_24hr UID 155's is its DEADLINE, 11-05 17:00, with no successor at all. The axis
kept only the minute; a crew PREDECESSOR reading the minute's start-role rendering (Monday 08:00)
took its late finish two crew hours after the stored Friday 23:00 (UID 157), UID 94 inherited 150
minutes of slack on its own calendar (6,510 for the stored 6,360), and on the 24-hour snapshot the
24-hour crew below the deadline read 11-06 08:00, fifteen crew hours late, down to milestone 156
(−4,320 for −4,740). The milestone now carries the earliest binding instant (a wall-path
successor's late start less its elapsed delay, a carried milestone's instant, or — on a file with
wall-path tasks — a binding deadline / date constraint or the backward target), a wall-path
predecessor retreats from it, and a milestone whose early instant is carried measures its slack
between its two instants (UID 404: 9,480, the stored figure, where the contiguous projection read
9,420). **Late-finish instants exact: Hard_File 78 → 94 of 110, updated 83 → 87, updated2 27 → 37,
updated3 30 → 45, the 24-hour snapshot 3 → 15**; stored slack exact as the table reads; Project2 /
Project5 and the Large Test Files' finishes unmoved (their late finishes 108 / 99 and 919 / 824
exact, 18 / 25 of the Large Test Files' milestone late starts newly exact). Across the 44 corpus
files 268 late finishes moved toward the stored instant and 17 away — every one on a chain MS
Project derives past a completed or started successor the engine still runs through (R-70) or a
completed milestone's record. Two forms are named and registered, not chased: the engine writes a
block-exact late start at the END of the block where MS Project writes the next block's START (UID
178: 12:00 for 13:00, the same working minute; 742 late starts across the corpus — R-69), and the
backward pass through a completed successor (R-70). Pinned by the oracle's late-finish floors per
row, the raised slack floors, a dated chain pin on both snapshots, and
`tests/engine/test_milestone_carried_late_instant.py`.

**ADR-0512 (R-70 — 2026-09-18): the backward pass stops at finished work.** MS Project derives a
predecessor's late dates from the project finish, the caps and its LIVE successors: a completed
successor's stored late dates are its actuals (8,644 of 8,644 across the 44-file corpus) and it
binds nothing — Hard_File_updated3 UID 188's stored LateFinish is the project finish, 12-12 17:00,
while its only successor, the completed 291, is stored at its own record, 09-08; the engine had
read 09-08 and −12,305 minutes of float for 188 and the five activities above it. A started
successor presents its REMAINING portion — its late finish less its remaining, never earlier than
where the remaining work resumes (the logic-reestablished 188 is stored at 187's Resume, 08-17
17:00; the floored form reproduces 217 of the 222 predecessors of started work from the file
alone, the five misses one activity's own clamped date). Re-measured on every golden, incomplete
work: 93 late finishes toward the stored instant and 0 away; 36 stored slacks newly exact; Critical
agreement 21,877 → 22,061 of 22,105 (the 24-hour snapshot 70 → **110 of 110**, updated3 103 → 109,
updated2 107 → 109, Project2 124 → **126** — the pure-logic count is MS Project's own 41); every
incomplete activity of Project2 / Project5 has its late-finish instant exact (106 / 106, 99 / 99).
The stored-dates oracle's late-finish census counts incomplete work only (a finished activity's
late dates are a record, ADR-0507's decision applied); pinned there and by
`tests/engine/test_backward_pass_past_finished_work.py`.

**ADR-0513 (R-72 — 2026-09-20): out-of-sequence progress resumes its REMAINING work.** A started
activity whose logic start lies past its recorded actual start — its predecessors finish after it
began; 192 of the corpus's 1,159 started activities — was re-spanned for its FULL duration from
that logic start: the logic-reestablished Hard_File's UID 187 (60 %, 48 crew hours left) ran 120 h
from 188's 08-17 17:00 finish to 08-27 08:00 where MS Project resumes the 48 h there and finishes
08-20 17:00, and the need 188 read from it (R-70) sat four days late (the chain 94 … 188 read +4
days for a stored 0). MS Project's rule, read from the corpus: `Finish = Resume + RemainingDuration`
on the task's execution calendar holds on **1,113 of the 1,159** started activities from the file
alone (every started activity carries a Resume; every file was scheduled with split-in-progress
on); the 46 misses are the dropped-zero 99 % class, `updated`'s 187 and four split bookings. Such
an activity now starts at its RECORD and its remaining portion starts at the later of the stored
Resume and the link bounds evaluated for the remaining (an FF / SF need retreats the remaining, not
the task — Large_Test_File UID 1489's ten FF links from finished work had put its whole-task start
26 days before its Resume and its finish 26 days early; a constraint on the start binds nothing
once work has begun — UID 4581's SNET lies after its actual start and MS Project resumes its work
at the status date); the backward pass retreats it by the remaining; a start-type (SS / SF)
successor need binds NO started predecessor, whose start is a record (UID 5535's late finish
2027-07-02 → the stored 11-05); a predecessor's free float anchors at the remaining portion's
start. Re-measured on the 44 files, pristine → this tree: started finishes within a day 1,094 →
1,107 (exact 343 → 346), starts exact 963 → **1,144**; incomplete work's late finishes exact
11,512 → 11,543, stored slacks exact 11,034 → 11,177, free slacks 2,354 → 2,372, Critical agreed
22,061 → 22,069 of 22,105; 173 unstarted successors and 13 started finishes toward their stored
dates and ONE figure away in 22,105 (UID 408's free float, larger than its total float — R-74);
the witness file's Critical 102 → **110 of 110** and its project finish 11-15 08:15 → the stored
**11-12 12:00** exact; Large_Test_File's stored slacks exact 876 → **882** of 1,024 (late finishes
921 → 922), File2 740 → 741. The general `Resume + remaining` model for EVERY started activity was
measured and registered, not taken (R-73): over this tree it gains 93 more exact late finishes, 79
more exact slacks and 26 more Critical agreements and puts the 24Hour_Calendar file's finish, 64
days late, on the stored instant — but it reads an after-lunch Resume an hour late on the
contiguous project axis (ADR-0322's two-ruler rule), so EVM1's finish date crosses midnight.
Pinned by the oracle's Large Test File rows and its R-72 witness pin, and by
`tests/engine/test_out_of_sequence_progress_remaining.py`.

**ADR-0514 (R-03 — 2026-09-20): Acumen Fuse's Total Float field is the stored slack rounded HALF-TO-EVEN to whole days.** The audit row read dcma14's two parity classifications (`round(eff / mpd) < 0` and `> 44`) as a banker's-rounding defect at an exact half day. The reference's own exports refuted it: Fuse prints a Total Float beside every activity of its detail grids, and all 3,637 distinct activities of the Large Test File pair (1,513 / 2,124 per snapshot) are the stored slack under half-to-even — the first snapshot's 196 exact half-day floats split 118 odd-part rounded UP (513.5 → 514) and 78 even-part rounded DOWN (514.5 → 514); half away from zero misses the 78, truncation the 118. The complete "6. High Float" / "7. Negative Float" detail sets are UID-exact against the engine's parity mode on both snapshots (814 / 35 and 660 / 112; UID 5283's −0.29 d displayed 0 and absent), so the filters read that field. No flip: the rule is named `acumen_whole_day_float` and pinned by `tests/parity/test_fuse_total_float_field_oracle.py`; the tie itself is inferred, never observed in the corpus — the probe fixture (extended to the 44-day side) is the operator's optional confirmation.

**ADR-0515 (R-04 — 2026-09-20): Acumen Fuse's own rounding is half-to-even wherever its code rounds; the sweep of the tool's `round()` sites toward `round_half_up` is refuted by measurement.** The three Forensic Analysis Reports with a committed golden on both sides (the Large Test File pair, the two Hard_File pairs) print every whole-day field — Original Duration, Remaining Duration, Total Float — half-to-even on every comparable row (LTF 752 / 773 / 1,297; half-day ties of both parities, 20 / 11 / 262 on the first snapshot; half-away-from-zero misses exactly the even-part halves), the day change as the difference of the ROUNDED fields (the rounded exact difference reproduces only 1,216 of 1,297), the 2-dp ratio as ToEven on the scaled value (1/8 → 0.12, 9/8 → 1.12, 17/40 → 0.42, 1/40 → 0.02; half-up refuted on all 11 discriminating ties) and the Start / Finish change as the calendar-day difference truncated toward zero (2,741 / 2,741). The metric values in the Summary / History reports are stored RAW under Excel's General format, so no Fuse-displayed metric value at a tie exists to measure MF-08's half-up against. Pinned by `tests/parity/test_fuse_forensic_rounding_oracle.py` (red by name under three mutants of the rule); the three Hard_File rows the rule does not reproduce are a DIVISOR (the activity's own calendar day — R-75), and the one LTF duration row is the model's minute grid (UID 5267, `PT107H59M36S`), both named in the oracle. No engine figure moved; the 374 `round()` sites are classified by exposure in `tests/guards/round_site_ledger.tsv`.

**ADR-0516 (R-75 — 2026-09-20): Acumen Fuse's Total Float field divides the stored slack by the ACTIVITY's own day — a task calendar's, raw elapsed days for an elapsed duration, else the project's; never the crew's calendar and never the engine's execution calendar.** ADR-0515 had named three Hard_File rows its rule did not reproduce (UIDs 14 / 146 / 94: −3 / −1 / 2 for −4,320 / −1,440 / 2,190 minutes) and left the mechanism open. Every Hard_File workbook with detail grids prints a Total Float beside every activity — 771 rows over five snapshots once each workbook is matched to the save it was made from (the 7/15 analyst report is the rev-5 `updated3`, 141 / 141 against 129 / 141 on rev 2) — and the activity's own day reproduces every one; the project day misses exactly ten, the crew's calendar misses UID 14 (a 16-hour crew reads −4), the no-calendar activities whose crew works 24 hours (24-hour file UID 13: −10, the crew's 1440 would read −3) and 389, and the engine's execution calendar (ADR-0474 / ADR-0503) misses 94 (the task ∩ crew intersection reads 3) and 14. The elapsed activity's field is RAW: the 24-hour file displays UID 146 at −13.333333333333334 where UID 14, on a 24 Hours calendar with the same −19,200 minutes, reads −13 (its tie behaviour is UNVERIFIED — no elapsed activity sits near a threshold). UID 302 sits on an own-day tie, 34.5 shown 34. The 7/15 ribbon's "6. High Float" 0 / 0 and "7. Negative Float" 40 / 11 reproduce UID-exact from `compute_dcma14(acumen_parity=True)` on both saves — the engine had read High Float **2** on the 24-hour file (302 / 385: 104 / 93 project-days are 34 / 31 days of their 24 Hours calendar). Pinned by `tests/parity/test_fuse_hardfile_float_divisor_oracle.py` (red by value on the pristine engine; five mutants of the helper red by name). The 44-file census moves 34 whole-day floats and one shipped set (that DCMA-06, 2 → 0); the Large Test File pair's 138 off-pattern task calendars are 480-minute days, its sets unmoved (814 / 35, 660 / 112). ADR-0515's Forensic reader was corrected in the same unit — Fuse writes a cell reference only where it skipped a column, and the document-order reader had slid 70 Hard_File float rows out of its population (810 / 855 / 1,514 rows now, every one half-even). Fuse's DURATION fields divide by the task's own day too (14: 1, not 3; an elapsed original duration on the project day, its remaining on 1440) — registered as R-76, not consumed by the engine yet.

**ADR-0517 (R-73 — 2026-09-20): every started activity's remaining work is scheduled from its stored Resume, read in working minutes of the calendar's own segments.** ADR-0513 had generalized nothing beyond the out-of-sequence class because the contiguous projection ruler read an after-lunch Resume up to the lunch gap later (EVM1 UID 18's 15:00 carried that golden's finish across midnight). The plan's own first candidate — the remaining walked on the calendar's true segments and the FINISH projected contiguously — fell to the stored slack: the census read 1,111 started finishes "exact" against the same contiguous projection of the stored finish while the stored slacks exact fell 11,177 → 9,930, because the axis IS working minutes and only the projection of a mid-day instant is wrong. The Resume is now read segment-aware (`_stored_instant_offset`, a floor under `max()` against the link bounds — no restart can precede a linked predecessor's finish) and the remaining added on the axis, for every started, incomplete activity with a stored remaining or an SRA override; an absent remaining is MPXJ's dropped zero (`ActualDuration == Duration` on all ten in the corpus, in two shapes no single reading fits) and keeps `actual_start + duration`. Re-measured on the 44 files, pristine → this tree: started finishes exact 1,050 → **1,114** (64 toward, none away), within a day 1,107 → 1,126; late-finish instants exact 11,543 → **11,645**, stored slacks 11,177 → **11,383**, free slacks 2,367 → 2,428, Critical agreed 22,069 → **22,095** of 22,105, no boolean measure lost a member; the 24Hour_Calendar file's project finish 2027-08-23 → the stored 2027-08-04 exact; Large_Test_File UID 4616 (99 %, 13 h left) −34,080 working minutes → 0 with its float 161,760 → the stored 127,680, 7378 +480 → 0, 5505 −14,400 → −1 (the model's minute grid), 1489 +60 → 0 (98,880 exact); EVM1's 18 and 17 unmoved (08-21 17:00; 360 / 0). `date_driven` 525 → 490: ten after-lunch Resumes that tie their finish-to-finish bound had been read past the tie by the gap. Pinned by `tests/engine/test_started_work_resumes_remaining.py` and the stored-dates oracle (the Large Test File rows re-pinned upward: finish-within-a-day 1,682 → 1,686, slacks 882 → 897 and 741 → 746; UID 1489 exact; an R-73 witness on 4616 / 7378 / 5505 and EVM1). The rest of the stored-date family and the rendering still project contiguously — 212 unstarted finishes one lunch gap off, 25 pinned completed finishes, 4 after-lunch actual starts — registered as R-77.

## Tolerance-accepted families — named, banded, and never called exact (R-18 / NUM-01, 2026-09-24)

"Parity" in this report means one of two things, and the word "exact" is reserved for the first: an
engine figure EQUAL to the reference's at the precision the reference prints, or agreement INSIDE a
band the test states. Every gate in the CI parity population (`tests/parity/`,
`tests/engine/test_ssi_leveled_uid152.py`, `tests/importers/test_msp_views.py`) that accepts a band
is classified in `tests/guards/parity_tolerance_ledger.tsv`; the guard
`tests/guards/test_parity_tolerance_ledger.py` ties that ledger to the tree (a new, moved or
reworded banded assertion is unclassified until named there) and this table to the ledger (each
family below must say "within documented tolerance", and no line naming it may say "exact"). The
families, their bands, and why each is a band rather than an equality:

| Family | Gate | Band — within documented tolerance | Why it is a band |
|---|---|---|---|
| **ribbon ACWP to the cent** — Hard_File_updated3 | `test_fuse_metric_history_oracle.py` (ADR-0511) | ±0.01 on 66,244.61 (the cent); the ribbon's own figure to the unit it prints | the bookings' record is priced in cents and the ribbon prints whole units — within documented tolerance |
| **SEM ten-metric battery** — Project2 / Project5 (BRI, BPI, BEI, TC-BEI, FRI, Delta …) | `test_sem_parity.py` | ±0.005 | Fuse prints the SEM at 2 dp; the engine's value is accepted inside that display band — within documented tolerance |
| **SSI 24h focus UID 155** — Hard_File_updated3_24hr | `test_ssi_hardfile_24h_uid155.py` | ±0.01 d per UID | SSI writes driving slack at 2 dp of a day — within documented tolerance |
| **SSI /path slack to two decimals** — Hard_File_updated3 / Hard_File_updated4_24h, focus UID 155 | `test_ssi_path_page_slack.py` (ADR-0554) | ±0.005 d per UID, plus the case file's 4-dp transcription (≤ 0.00005 d), on `/api/driving` and the Path Analysis Excel export | the page shows two decimals of SSI's full-precision export; SSI's own trace log is matched value for value beside it, its nine-row tie residual pinned — within documented tolerance |
| **SSI leveled focus UID 152 (783 tasks)** — the leveled Large Test File | `test_ssi_leveled_uid152.py` | membership UID-for-UID; ≥ 775 of 783 slacks within 0.02 d; the worst ≤ 1.01 d | SSI's one-day calendar-handoff rounding at path junctions (ADR-0158) — within documented tolerance |
| **SRA Monte-Carlo focus UID 152 (ADR-0309 oracle)** — SSI's own run | `test_sra_ssi_oracle_uid152.py` | deterministic finish ±60 s; deterministic percentile ±0.02; σ ±5 %; mean ±6 d; P10 / P50 / P80 / P90 ±10 / 5 / 5 / 5 d; the oracle's own figures re-derived from its workbook at ±0.01 / ±0.0001 / 1e-6 | a seeded simulation against another simulation: a distribution, never a figure — within documented tolerance |
| **SRA v2 focus UID 152 (ADR-0339 oracle)** — SSI's run with risks and correlation | `test_sra_ssi_oracle_uid152_v2.py` | one-at-a-time sensitivity ±0.06 d; mean ±10 d; σ ratio ±5 %; P50 / P80 / P90 ±9 cal d; risk hit rates ±0.02; fired-alone delta ±8 d | the same — within documented tolerance |
| **stored finish within a day** — the stored-dates oracle's per-activity column | `test_hard_file_stored_dates_oracle.py` | 86,400 s per activity, counted as a FLOOR beside the instant floors | the column is a within-a-day count by name; the instant-level columns beside it are pinned separately — within documented tolerance |
| **UID 188 chain float within a minute** — Hard_File_updated3 UIDs 188 / 189 / 181 / 178 / 179 / 180 | `test_hard_file_stored_dates_oracle.py` (R-70) | ±1 working minute | the model's minute grid against MS Project's seconds — within documented tolerance |
| **R-57 leveling-delay finish** — Hard_File_updated2 UID 188 | `test_r57_assignment_leveling_delay_oracle.py` | 0 < stored − engine ≤ 120 s | the engine floors to whole minutes and the booking's work is 348.x of them (R-65's class) — within documented tolerance |
| **R-65 booking-window class** — the gap-granularity census | `test_r65_gap_granularity_oracle.py` | a booking is in class when its window is within 60 s of duration + gaps | a population filter, not a figure — within documented tolerance |

Everything the ledger classes `exact` is an equality written in a tolerance shape — a zero band
(`days` is 0 on every stored-dates row, `bcws_tol` 0.0), a float epsilon (1e-6 / 1e-9 on a serial or
a divisor), or a bare `pytest.approx` (rel 1e-6) — and needs no row here.

## Status-scoped Fuse metrics — the "8. High Duration" tile and "Estimated Duration" (2026-09-25, ADR-0532 / ADR-0533)

Two register rows about WHICH activities a Fuse metric scores were settled by the library and the
operator's workbooks, both read at test time:

| Metric | The library (both committed `.aft` snapshots) | The oracle | Engine | Result |
|---|---|---|---|---|
| **"8. High Duration"** (R-48) | both entries `IncludeComplete=false` in both filters; Remarks "planned or in-progress" — the row's `IncludeComplete=true` premise is refuted | the Analyst ribbon on the Large Test File pair: 87 / 927 and 86 / 904, on files carrying 77 / 78 COMPLETED activities with a Baseline Duration field over 44 days — a tile admitting completed work would print 164 / 1,569 and 164 / 1,568 | scores planned-or-in-progress work only in both modes; no completed activity is an offender on ten progressed goldens | 87 / 86 reproduced; the inclusive reading refuted by the count on both files — `test_r48_high_duration_complete_oracle.py` |
| **"Estimated Duration"** (R-51) | three entries: `IncludePlanned` / `IncludeInProgress` true, `IncludeComplete` false, `IncludeNormal` true, expression `IsEstimated = True`; the two DCMA-report entries `IncludeMilestone=false` | the AlltheProjects ribbon's count AND ratio on nineteen committed labels (Hard_File 68 / 0.80, Hard_File_updated 65 / 0.82, the rev-5 updated3 41 / 0.79, the 24-hour save 9 / 0.64, 0 on the rest) and the Detailed Metric Reports' X marks by UID (65 / 47 / 47 / 41) | the structural health check "Estimated (placeholder) durations" — the flag over planned-or-in-progress normal activities, its population that same scope (it had read the flag over every status: 63 where Fuse prints 47 / 41) | every count, ratio and UID set reproduced — `test_r51_estimated_duration_oracle.py`; the STAT scorecard's raw flag census over every status is a different, labelled figure |

## Residuals — what was closed, and what remains

The historical §A/§B/§C residuals are **closed**: High Float is now 44/44 exact (stored Total Slack,
ADR-0109/0112) and Baseline-Start-Compliance is 41%/25% exact (ADR-0083). The former headline gap —
the §E float/critical subset asserting only engine self-consistency (audit F-01) — is **closed too**
(ADR-0151): the delivered Fuse export suite validates those rows ENGINE==FUSE, UID-exact for
`new_critical` and `float_erosion` and count-exact for `no_longer_critical`.

What remains, each **documented and gate-asserted rather than open-ended** (the superseded engine-pinned
marker language survives only inside `case.json._deltas` as history):

* **SN04 membership swap (96↔99).** Acumen Fuse reads **MS Project's progress-aware Critical flag**,
  this engine recomputes **pure-logic CPM float** (ADR-0010). On Project2 the bases disagree on exactly
  one activity pair, so the 34-member sets differ by one UID. Asserted exactly.
* **HSD10 basis (−148 vs −134).** CPM-recomputed vs stored project finishes (the ADR-0108 data-date
  gap); reconciled to the day and both numbers asserted.
* **Rows the 2026-06 suite doesn't carry.** DCMA-04/10/12/13 (04 and 13 since read from other exports, ADR-0585) and the composite scores keep their prior
  recorded-transcription basis (`engine == golden`).

The Acumen composite **scores** (SQ 88; DCMA 57 / 49) are **deferred, not fabricated**: their
Bad/Neutral/Good weighting is not published in the exports or the Acumen 8.11 guide. Every per-check
count and pass/fail is reproduced exactly; the composite integer is left explicit-deferred
(`case.json._scores_deferred`).

## Battery re-verification — TP1 vs SSI on the operator's machine (2026-06-12)

The synthetic battery (`docs/TEST-PROJECTS.md`) re-verified the SSI parity end-to-end on a
file deliberately built with real-world time-of-day raggedness (the PR #80 "4-vs-66" class):

| Check | SSI (operator's run) | Computed | Status |
|---|---|---|---|
| Tasks traced to UID 43 ("Get all dependencies") | 18 | 18 | ✅ |
| Live driving path (incomplete, 0 days) | 10 — UIDs 14, 31, 32, 33, 34, 36, 38, 41, 42, 43 | same 10 | ✅ UID-for-UID |
| Non-zero slacks | 7 / 15 / 20 / 24.88 / 70.13 | 7 / 15 / 20 / 24.875 / 70.125 | ✅ exact to display rounding |
| Completed ragged tasks (11/12/13) | 0.63 / 0.63 / 0.38 days | 210 / 210 / 120 min | ✅ same whole-day class (see residual) |

**Residual (documented, by design):** sub-day slack fractions differ — SSI measures on the
real two-block lunch calendar (e.g. 0.63 = 300/480 min), the engine on its single-block
model (ADR-0010: 0.44 = 210/480). The ADR-0032 whole-day floor absorbs the difference:
classification agreed on all 18 tasks. SSI's "Driving Slack ≤ 0d" filter uses the exact
sub-day value, so completed ragged tasks fall out of that view; "Get all dependencies"
is the comparable run.

Acumen Fuse on TP3 (same sitting): 7 ribbon rows matched exactly (Missing Logic 8,
Logic Density 2.38, Critical 5, Hard Constraints 2, Negative Float 3, Lags 3, Merge
Hotspot 2). Two rows remain definitional, pending reconciliation: **Leads** (Fuse counts
tasks-with-leads = 1; both planted leads target UID 29 — the engine counts lead links = 2)
and **Insufficient Detail** (Fuse counts long tasks ≈ ≥15 d = 8; the engine uses the DCMA
44-working-day rule = 2).

## How to reproduce

```bash
pip install -e '.[dev]'
pytest -m parity            # the consolidated Acumen + SSI acceptance gate
```
