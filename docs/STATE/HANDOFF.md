# Handoff — 2026-12-02 (f) (the Path Analysis page shows driving slack to two decimals, as SSI does: `int()` showed 0.63 d as 0 and −0.5 d as 0 and kept a 0.36 d task inside "Driving Slack ≤ 0 d"; the range now compares exact working minutes; the 11-row tie residual against SSI's own trace log recorded (nine rows pinned by test), not reverse-fitted · ADR-0554 · v1.0.306)

> **A Law-2 investigation, outside the AUDIT-2026-09-23 campaign.** The operator's ask: re-prove another session's
> testimony that the /path page truncates driving slack, establish what SSI / Acumen show for the same input, and fix it
> red-first (or explain it if it matches by design). Branch `claude/inspiring-hawking-kdvfi1`, from `main` @ `b5c6aae5`, merged with `main` @ `7c8a5c77` (#742).
> The campaign's open disclosures are carried UNCHANGED in the archived 2026-10-01 handoff and
> `docs/STATE/AUDIT-2026-09-23.md`.

STATUS (current) — draft pull request #743 from `claude/inspiring-hawking-kdvfi1`; the
OPERATOR merges. Highest ADR on disk **ADR-0554**. Version **1.0.306**; LODESTAR **2.2.2**, untouched. Whether any of
this is on `main` is read off `main`'s TREE, never off this sentence. QC-1 / QC-2 / QC-3 bind every session.

**Recorded here (read through the API, 2026-12-03 ~02:55Z):** #741 squash-merged by the operator 2026-12-02 18:34:59Z
as `b5c6aae5` (tree `5f3543a6`); `main`'s CI #2082 and installer-smoke #869 for it: success. #742 (ADR-0553, the
product's converter and Java judged and run as one path, v1.0.305) squash-merged by the operator 2026-12-03 01:30:23Z
as `7c8a5c77`, its tree `b20d9a40` identical to its head `80df4541`'s; installer-smoke #871 for it: success; `main`'s
CI #2085 for it: success. Still open: #738 (LODESTAR 2.4, a WIP draft; head `48031500` contains `main` @
`7c8a5c77` and adds no ADR or version of its own). Branch `claude/jdk-installation-judgment` (no pull request) still
carries #742's ADR-0553 file at v1.0.305. This work was written as 0553 / 1.0.305; #742 took both while it was in
flight, so it is **ADR-0554 / v1.0.306**.

## What landed

* `web/driving.py` — `/api/driving`, the payload of the /path grid, its bar tooltips, the Analysis page's trace grid and
  the Path Analysis Excel / Word exports, serves the engine's two-decimal driving slack (`_shown_days`: a float, and
  `-0.00` → `0.0`), never `int()`. "Driving Slack ≤ x d" compares exact working minutes with `x × the project day`.
* `web/help.py` (→ `docs/METRIC-DICTIONARY.md`, regenerated) and a /path explainer ("How the Slack (d) column is
  rounded"): two decimals, the exact-minute range, whole-day tiers (ADR-0032; membership is U41's) and the −6.125 tie.
* Tests: `tests/parity/test_ssi_path_page_slack.py` (SSI's export to 2 dp on the grid and in Excel; SSI's own ≤ 0 d run;
  SSI's own trace log read out of five intake `.mpp`, the nine-row tie residual pinned), `tests/web/
  test_path_slack_display.py` (never −0; the exact-minute range; help + explainer) and `tests/web/
  test_path_slack_display_browser.py` (the rendered Slack (d) cells against hand arithmetic). A tolerance-ledger row and
  a PARITY-REPORT family ("SSI /path slack to two decimals"); `test_ssi_hardfile_24h_uid155.py`'s `_TOL_DAYS` comment
  corrected — 0.01 d is 4.8 working minutes on BOTH snapshots (project day 480), not "~9".

## Measured

* `main` @ `b5c6aae5`, four fixtures, every target sampled: 1,648 served values, **511** ≠ the engine's two decimals, 146
  negatives truncated toward zero, 32 negative sub-day values served as 0. The testimony's 270 / 761 / 96 was not
  reproduced (its population is unrecorded); its "the SSI goldens hold whole days only (204 values)" is REFUTED — 1,265
  values, 795 fractional, 6 negative.
* SSI: the export carries full precision, the trace log two decimals, and its own ≤ 0 d run compares the exact value
  (Leveled uid152: 60 rows; `int()` kept 61, UID 7405 at 0.36 d). Acumen computes none, but its Forensic Analysis
  Reports echo SSI's field as a "Driving Slack" column: 2,502 cells, every one SSI's logged value, General format.
* SSI's own trace log, every MS Project file in the intake (29 loose `.mpp`, 25 inside `AlltheProjects.zip`) and three
  MSPDI `.xml`: eleven single-focus runs, **3,181 rows** — `int()` matched 956, the engine's two decimals **3,163**; 11
  exact half-hundredths differ by 0.01 d (9 negative, 2 positive binary-below); 7 rows differ in the minutes
  themselves. An IEEE-double half-up rule fits all 3,174 rows whose minutes agree: inferred, NOT adopted (a
  reverse-fit, and it would split /path from LODESTAR 2.4) — the OPERATOR's call (ADR-0554 decision 4).

## Verified

* Red first on `main`'s `src`: 11 failed by their claims (the −0 test passes there: `int()` never yields −0); the
  browser test rendered `{1: '7', 2: '7', 3: '0', 4: '0', 5: '0', 9: '0'}`. Green after.
* Mutants in a shadow `src/` — M1–M7 and a JavaScript `Math.trunc` — each caught by its named test(s); M0 green.
  **Trap paid:** a shadow copy is no repository checkout, so the converter must be named (`SF_MPXJ_HOME`) or every `.mpp`
  test fails its precondition and the M0 baseline is red; it was, and that is how the broken first pass was caught.
* **Close-out re-read (QC-2) — what fell, corrected before the commit:** the census had never opened
  `AlltheProjects.zip` (25 `.mpp`; one a distinct 122-row SSI run, now counted); "Acumen's exports carry no driving
  slack" was false (2,502 cells); the lessons entry still said "3,054 of 3,054" (now 3,174); and #742 took 0553 /
  1.0.305 while this was in flight (now 0554 / 1.0.306). The figures above are the corrected ones; the decision did not
  move.
* **Gate, on the merged tree (this container):** ruff, ruff format (its count: 1,468), mypy strict (190), bandit and
  `node --check` (69) clean. Container restarts killed three whole-suite runs, so the suite ran in sequential shards:
  8,286 collected — **8,160 passed, 106 xfailed, 15 skipped, 5 failed** (the pre-merge commit, gated the same way:
  8,140 of 8,266, the same 5 failures, the same 15 skips). Each failure fails identically on `main`'s untouched `src`
  @ `b5c6aae5` in this container (`main`'s CI #2082 is green on that tree): `test_pdf_export.py`'s two
  pdfdetach tests (this image's `pdfdetach` refuses `-saveall` and quotes names), `test_onepager_caption_browser.py`
  `[3]` / `[40]` (the caption box 0.52 px over the last band) and `test_r10_performance_contract.py`'s `[jarvis]`
  panelkit click (two tiles lit). The 15 skips are the files' own and match `main` (10 need Python 3.10; 2 loopback
  strings; 3 `INCIDENTAL_SVG` / empty). CI's parity step, verbatim: 280 passed, 0 skipped. This pull request's own CI
  was not measured when this was written.

## Deliberately NOT done, UNVERIFIED, next

* NOT done (ADR-0554): the tie rule; the 7 engine-value residuals; the /driving-path tiers panel (its 1-dp drill), the
  trend panel and `driving_path.py`'s own `int()` (CPM-026); tier membership and the "0 days" labels (U41); LODESTAR's
  README — #738 owns LODESTAR 2.4; its sentence is in ADR-0554's Consequences.
* UNVERIFIED: SSI's rounding rule (inferred, 3,174 of 3,174); the ±2-minute "≤ 0 d" boundary (no corpus row); the
  testimony's population; CI.
* Next: the operator merges or not and rules on decision 4; #738 carries the README sentence; then the campaign's queue
  as the archived 2026-10-01 handoff and `docs/STATE/AUDIT-2026-09-23.md` hold it.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
