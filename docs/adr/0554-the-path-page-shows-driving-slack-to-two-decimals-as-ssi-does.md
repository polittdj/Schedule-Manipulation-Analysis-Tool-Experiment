# ADR-0554 — The Path Analysis page shows driving slack to two decimals, as SSI does: `int()` showed 0.63 d as 0 and −0.5 d as 0, and kept a 0.36 d task inside "Driving Slack ≤ 0 d"; the range now compares exact working minutes, a zero is never −0, and the 11-row half-hundredth residual against SSI's own trace log is recorded (nine rows pinned by test), not reverse-fitted — v1.0.306

> **AMENDED 2026-12-20 by ADR-0579.** A likely cause of the minute-level residual below (Leveled 4616 / 4620, 151.66 vs
> 151.65) was measured on item 2's replica arithmetic, not on the engine. The leveled file stores sub-minute times, the
> ruler rounds each instant to the nearest minute, and SSI floors the fractional minutes. On the version-matched
> 2026-07-14 export, flooring gives 782/782, while rounding leaves exactly {4618, 4620, 5267, 5268} one minute off. The
> engine's own value is UNVERIFIED against this cause.

**Status:** Accepted · **Date:** 2026-12-02 · **Amends:** ADR-0032 D1's premise that SSI's display axis is whole
days (the tiers it set are unchanged) · **Relates:** ADR-0251 (the option-flag equality pin), ADR-0306 (SSI's
rounding of negative sub-day slack, open until now), audit CPM-023 / U41 (tier membership) and CPM-026
(`driving_path.py`'s own `int()`) · **Mirrors:** pull request #738 (LODESTAR 2.4), whose second implementation
already shows the engine's two-decimal value · **Ships:** v1.0.306

## Context — the testimony, re-proved

A previous session reported (testimony, re-verified here before anything was changed): the engine holds driving
slack in days to two decimals (`model/units.py::minutes_to_days`, `ROUND_HALF_UP`), but `web/driving.py` served
`int(results[uid].driving_slack_days)` (line 291) and filtered the Dependency Range with
`int(r.driving_slack_days) <= max(0, range_days)` (line 223). Every consumer of that payload inherits it: the /path
grid (`path.js` `String(v)`), its bar tooltips, the Analysis page's trace grid (`app.js`), and the Path Analysis
Excel and Word exports (`reports/tables.py::driving_table`, `_cell` passes the value through).

**Reproduced on `main` @ `b5c6aae5`**, the engine against `/api/driving` on four committed fixtures, every target
sampled: **1,648 values served, 511 differ from the engine's two-decimal value**, all on
`fuse_hardfile/Hard_File_updated3_24hr` (e.g. 53.13 → 53, 21.50 → 21); **146 negative fractional values
truncated toward zero** (not floored); **32 negative sub-day values served as 0**. In a real browser (this ADR's
browser test, run on `main`'s source) a −0.27 d and a −0.5 d activity render "0", exactly like the target.

What did not survive re-proof: the testimony's "270 of 761 values differ, 96 sub-day negatives shown as 0" — its
population is not recorded and was not reproduced (my own population gives the figures above; UNVERIFIED which
it used). "The committed SSI goldens hold whole days only (204 values, none fractional)" is **refuted**: the SSI
goldens hold **1,265** driving-slack values, **795 fractional and 6 negative**; 204 is the count of three
directories alone (`ssi_uid145`, `ssi_uid152`, `ssi_uid67`).

## What the reference tools show

* **SSI's Directional Path export** writes the full value — `-8.63541666666667 day`
  (`ssi_hardfile_24h_uid155/case.json` transcribes it to 4 dp).
* **SSI's trace log**, which SSI writes into the schedule itself — a Number field aliased "Driving Slack" beside the
  Text field "Trace Log Field" ("Path 01", "Path 02", …; Number1/Text1 in the Hard_File family, Number19/Text10 in
  the Large Test File family) — holds **two decimals** (0.63, 7.88, −6.12). MS Project omits a Number field left at
  its default 0, so a blank logged slack is a Path 01 row.
* **SSI's own "Driving Slack ≤ 0 d" run** (`ssi_uid152_leveled/case.json`) holds Path 01 = 60 UIDs; its
  all-dependencies export puts UID 7405 at 0.360416666666667 d — outside "≤ 0 d". SSI compares the exact value.
* **Acumen Fuse** computes no driving slack of its own, but its Forensic Analysis Reports echo the schedule's custom
  field — SSI's log — as a "Driving Slack" column beside every changed activity: the two committed reports
  (`acumen_v8.11.0/Hard_File_updated vs update 2…`, `…updated2 vs update3…`) carry 2,502 such cells, every one equal
  to SSI's log in the report's primary snapshot, stored as a number in the General format (0.63, 1.88, 12.88; 1,308
  with two decimals, the rest whole). Acumen shows SSI's two decimals: it corroborates the display and is not an
  independent oracle.

Never truncated, never floored. **The census** — SSI's own trace log read out of every MS Project file in the
committed intake: the 29 loose `.mpp` (the manifest's whole `ole2-project` population) and the 25 inside
`AlltheProjects.zip` (10 byte-identical to a loose copy), each read through MPXJ with every Text field searched for
a "Path NN" label; every other tracked blob — 4,013 with the ZIP members and gzip payloads — searched as text. Of
the 29 loose files, ten carry no label. Of the 19 with a log, seven have several sinks and so no single focus (the
six Project5 files and `mpp/SRA Large Test File2.mpp`); `Hard_File_updated2.mpp`'s log is byte-identical to
`Hard_File_updated.mpp`'s, so SSI was not re-run after that edit and it is left out; `ssi/SRA Large Test File2.mpp`
carries the same 116-row log as the top-level copy (different bytes) and is counted once. Of the 15 zipped files
with bytes of their own, nine carry no label and five the same log as their loose namesake; the zipped
`Large Test File Leveled.mpp` carries a different SSI run (122 rows, focus 152) and is counted. Three MSPDI `.xml`
carry a log (Project5's FX04 / FX05 / FX06), each with several sinks. Eleven runs remain, read with the engine at
its default options:

| measure | rows |
| --- | --- |
| logged rows | 3,181 |
| `main`'s served `int()` equals SSI's log | **956** (30 %) |
| the engine's two-decimal value equals SSI's log | **3,163** (99.4 %) |
| the exact minutes / day lie within half a hundredth of the log | 3,174 |
| exact half-hundredths (ties) among those | 348 — 337 agree, **11 differ by 0.01 d** |
| engine-value residuals (not a display question) | 7 — Leveled 4616 / 4620 (151.66 vs 151.65), Large Test File2 6123 (one day, ADR-0158's junction class), and UIDs 1248 / 5538 in both `Large_Test_File.mpp` and the zipped leveled run — SSI's near-path mode on multi-route rows (audit F-SSI, `docs/STATE/AUDIT-2026-09-23.md`); SSI's own all-dependencies run on the leveled file reads the engine's 22.025 / 171.0 d (`ssi_uid152_leveled`) |

The 11 ties: nine negatives in `Hard_File_updated_with_logic_reestablished.mpp` (−2,940 / 480 = −6.125 → engine
−6.13, SSI −6.12; −3,420 / 480 = −7.125 → −7.13 vs −7.12) and two positives in `Large Test File2.mpp`
(130,332 / 480 = 271.525 → engine 271.53, SSI 271.52). One rule reproduces all 3,174 rows whose minutes agree:
round the IEEE double `minutes / per_day` half up, `floor(x·100 + 0.5) / 100` — −6.125 is exact in binary and goes
toward +∞; 271.525 is stored as 271.52499999999997… and goes down; 0.625 and 7.875 are exact and go up.

## Decision

1. **The page serves the engine's two-decimal value** (`_shown_days`): `float(days)`, and a value that rounds to
   zero is `0.0`, never `-0.0` (−1 and −2 working minutes quantize to `Decimal('-0.00')`, which JSON writes as
   `-0.0`). Every consumer above inherits the change; none re-truncates (each was read).
2. **"Driving Slack ≤ x d" compares exact working minutes**: `driving_slack_minutes <= max(0, range_days) * per_day`,
   `per_day` being the same project-calendar day the engine divides by (`driving_slack.py:292`). Not the rounded
   day: a +1-minute task shows 0.00 but is not ≤ 0.
3. **The tiers are unchanged** (ADR-0032's whole-day floor; audit U41 owns membership and the "0 days" labels):
   the help text and the /path explainer say a 0.36 d row is tiered DRIVING although SSI's Path 01 holds only the
   activities at exactly 0.
4. **The engine's tie rule is unchanged, and the residual is pinned with its delta.** The IEEE-double rule above is
   *inferred from SSI's output*, not read from SSI; adopting it would be the reverse-fit the parity rule forbids,
   and would split the /path grid from every other two-decimal display of the same engine value (LODESTAR 2.4's
   `format_days`, the tier drill). `test_path_grid_shows_ssis_own_trace_log_value` holds the nine Hard_File-family
   tie rows as the ONLY difference, so a change of rule in either direction goes red (mutant M7). Whether to round as
   SSI appears to is an operator decision, recorded here with its evidence.
5. **Explained, not silent**: `web/help.py` (→ `docs/METRIC-DICTIONARY.md`, regenerated) and a /path explainer
   ("How the Slack (d) column is rounded") state the two decimals, the exact-minute range, the whole-day tiers and the
   −6.125 → −6.13 / SSI −6.12 tie.

## QC-3 — the plan's assumptions, attacked before the first edit

| # | Assumption | Attack | Verdict |
| --- | --- | --- | --- |
| A1 | the page truncates, and the reference tools do not | the reproduction, the census and Acumen's two reports above | **held** — and the testimony's counts and its "whole days only" golden claim **fell** |
| A2 | SSI's ≤ 0 d compares the exact value | every committed SSI ≤ 0 d run: today's `int()`, exact minutes and SSI | **held** — LTF uid152 76 / 76 / 76; Leveled uid152 61 / **60** / 60 (`int()` kept 7405); Project5 uid67 20 / 20 / 20 |
| A3 | the audit preconditions read the served value and survive floats | CPM-018's TP2 capping rows, CPM-019's hand shape | **held** — `{16, 21, 22, 23, 24}` all `3.0` on a 600-minute day; the strict xfails stay xfailed |
| A4 | ADR-0251's option-flag equality pin still holds | Project5 target 67 flagged against un-flagged two-decimal rows | **held** |
| A5 | the filter's day is the engine's day | `driving.py` reads `sch.calendar.working_minutes_per_day`; the engine `schedule.calendar…` | **held** — the same object |
| A6 | a float can be served as is | −1 / −2 working minutes | **FELL** — `-0.0` reaches JSON; decision 1's normalisation |
| A7 | the census population is exhaustive | every tracked intake `.mpp`, every Text field searched for a "Path NN" label; then every MS Project byte in the intake, containers included | **FELL twice** — the first sweep converted 19 of 29 files (the other 10 were then read and carry no label in any field; a positive control, `Hard_File.mpp`, gives 90); the close-out's re-read opened `AlltheProjects.zip` — 25 more `.mpp`, one a distinct SSI run (122 rows), now counted. The population is stated above |
| A8 | the browser shows what the payload carries | the grid rendered on `main`'s source, on the fix, and under a `Math.trunc` mutant | **held** — `fmt` passes a number through `String()`; `SFGantt.fmtMDY` matches ISO dates only, so no decimal is read as a date |
| A9 | Acumen shows no driving slack | both Acumen Forensic Analysis Reports, every sheet, read as cells | **FELL** — a "Driving Slack" column on every change sheet, 2,502 cells, every one SSI's logged value; the decision stands, since the figure Acumen shows is SSI's |

## Verification

* **Red first** on `main`'s `src`: `tests/parity/test_ssi_path_page_slack.py` and
  `tests/web/test_path_slack_display.py` — **11 failed, 1 passed** (the −0 test passes on `int()`, which never
  yields −0): e.g. "'Driving Slack <= 0 d' kept 61 rows where SSI's own run kept 60: extra [7405]";
  `Hard_File.mpp` → `{412: (7, 7.88), …}`. The browser test: `{1: '7', 2: '7', 3: '0', 4: '0', 5: '0', 9: '0'}`
  against the hand arithmetic's `{1: '7.88', 2: '7.88', 3: '0.64', 4: '-0.27', 5: '-0.5', 9: '0'}`.
* **Green after:** 12 passed; the browser test passed.
* **Mutants**, each in a shadow copy of `src/` (the working tree never edited; `SF_MPXJ_HOME` names the real
  converter — the first pass forgot it and its baseline was red, which is how it was caught):

  | mutant | red, by name |
  | --- | --- |
  | M0 none | — (12 passed) |
  | M1 the display truncates again | the two-decimal tests (2) and the trace-log tests (5) |
  | M2 the range truncates again | both ≤ 0 d SSI runs and the exact-minute web test |
  | M3 no −0 normalisation | the −0 test |
  | M4 the range compares the rounded day | the exact-minute web test |
  | M5 the help text reverted · M6 the explainer removed | the documentation test |
  | M7 `minutes_to_days` half-even | the five trace-log tests (e.g. `Hard_File.mpp` UID 14: 0.62 vs SSI 0.63) |
  | browser: `fmt` truncates in JavaScript | the browser test |

## Deliberately NOT done

* **The tie rule** (decision 4) and **the seven engine-value residuals** (minute-level, the one-day junction class,
  and SSI's near-path rows 1248 / 5538, audit F-SSI) — neither is a display question.
* **The /driving-path tiers panel** (one decimal in its drill), the trend panel and `driving_path.py`'s own `int()`
  (audit CPM-026) — other pages, other rows.
* **Tier membership and the "0 days" labels** — U41.
* **LODESTAR's README** — pull request #738 owns LODESTAR 2.4 and its driving slack; nothing was pushed to it. The
  sentence it should carry is under Consequences.

## UNVERIFIED

* **SSI's rounding rule.** The IEEE-double half-up rule reproduces 3,174 of 3,174 rows; SSI's code was not read.
* **The ±2-minute boundary.** No committed row has 0 < |slack| < 0.005 d, so SSI's treatment of a +1-minute task
  under "≤ 0 d" is inferred from the 7405 case (exact comparison), not observed.
* **The testimony's population** (270 / 761 / 96).
* **CI** — this pull request's run is the verdict (Python 3.11 / 3.13, parity with Java, the browser job).

## Consequences

* The /path grid, its tooltips, the Analysis trace grid and both exports show 0.63, 7.88 and −8.64 where they showed
  0, 7 and −8; a −0.5 d activity no longer looks like the target.
* "Driving Slack ≤ 0 d" keeps SSI's own Path 01 membership (60, not 61, on the leveled run).
* **For #738's LODESTAR 2.4 README:** "Driving slack is shown in working days to two decimals, rounded half away from
  zero, and never as −0.00 — the same figure as POLARIS²'s Path Analysis grid (ADR-0554). Against SSI's own trace
  log (3,181 rows in eleven committed reference runs) it agrees on 3,163; at 11 exact half-hundredths SSI rounds the
  other way (−6.125 d: −6.12 in SSI, −6.13 here), and 7 rows differ in the minutes themselves."
