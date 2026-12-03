# Handoff — 2026-12-03 (LODESTAR 2.4.0 — a bar's dates stand at the bar: the start date at its left end, the finish date at its right end, inside the bar where there is no room beside it, the name on its own; a text inside a bar takes the ink that contrasts best with it; the dates work split out of #738 at the operator's ruling 10 · ADR-0555 · v1.0.307)

> **A feature pull request beside the AUDIT-2026-09-23 campaign.** The operator's ask of 2026-12-01, item 1 — a task's
> start date left of its bar "or at the very worst inside the bar", in a colour that contrasts with the bar — was built
> on #738 in stages (D1, D1b, D1c), in other containers. On 2026-12-03 the operator ruled "Split dates out": this
> session cut `claude/zealous-hamilton-4ldkzt` from `main` @ `2fe49955` (#743), brought the 37 dates files over, proved
> the split, re-measured the stages' figures on this branch and closed the unit out as LODESTAR 2.4.0.
> The campaign's open disclosures are carried UNCHANGED in the archived 2026-10-01 handoff and
> `docs/STATE/AUDIT-2026-09-23.md`.

STATUS (current) — draft pull request #744 from `claude/zealous-hamilton-4ldkzt`; the
OPERATOR merges. Highest ADR on disk **ADR-0555**. Version **1.0.307**; LODESTAR **2.4.0** (no 2.3 was ever released).
Whether any of this is on `main` is read off `main`'s TREE, never off this sentence. QC-1 / QC-2 / QC-3 bind every session.

**Recorded here (read through the API this session, 2026-12-03):** #743 (ADR-0554, the Path Analysis page's two
decimals, v1.0.306) squash-merged by the operator 2026-12-03 14:35:37Z as `2fe49955` (parent `7c8a5c77`), its tree
`ad2620e1` identical to its green head `1f40535c`'s (CI #2087, installer-smoke #872: success); `main`'s CI #2088 and
installer-smoke #873 for `2fe49955`: success. The operator's rulings 6–11 of 2026-12-03 are written on #738, in
`docs/STATE/lodestar-2.4-build/CONTRACT.md`: ruling 9, "Shelve it" — the 2.3 unit on
`claude/lodestar-app-updates-q4xos3` is shelved and **no LODESTAR 2.3 was ever released**; ruling 10, "Split dates
out" — the dates ship as this pull request, LODESTAR 2.4.0, and #738 continues as the native-`.mpp` unit, LODESTAR
**2.5.0**. Asked which model to use (ADR-0240), the operator answered: the strongest available one, for the lead and
every agent. Still open: #738 (`claude/nice-fermi-vwsjau`, a WIP draft; head `08b99176` carries its own session-4
hand-off, has not merged `main` @ `2fe49955` and adds no ADR or version of its own).

## What landed

* **The layout** (`reports/onepager.py`, `reports/onepager_compare.py`). A bar's start date, finish date and name are
  three texts (`place_runs`). Each date stands BESIDE the bar at its own end (`DATE_GAP`, 5 pt off), else INSIDE the
  bar at that end (`DATE_PAD`, 2 pt in; a solid bar only), and the name is then placed alone, by 2.2's order. Where a
  date has no place the item keeps 2.2's ONE label, `Name (start – finish)` — beside the bar (right, then left) or on
  a line of its own, **never inside the bar** (the operator's ruling 5). A milestone keeps `Name (m/d/yy)`. On Compare
  the dates are the CURRENT shape's; a REMOVED row shows its prior dates. The data-date line breaks at a date as at a
  label, and a logic link counts a date as a name.
* **The five painters** — the two POLARIS² pages, the LODESTAR studio, PowerPoint, PDF (`web/onepager*.py`, three
  scripts and four style sheets under `web/static/`, `reports/pptx.py`, `reports/pdf.py`). The new texts are
  `Start date: <name>` / `Finish date: <name>` in PowerPoint, `% Start date: …` / `% Finish date: …` in the PDF,
  `lss-start-date` / `lss-finish-date` in the studio and `op-start-date` / `op-finish-date` on the pages.
* **The ink.** A text inside a bar takes whichever of three inks — the view's label ink, white, a darkest ink —
  contrasts best with the bar's fill (`reports/pptx.py::contrast_ink`; tokens `--lane-N-ink`, `--viz-N-contrast`,
  `--ink-darkest`). `tests/web/test_onepager_bar_ink.py` recomputes every pair and names any under 4.5:1.
* **One switch.** `reports.onepager.DATE_RUNS = False` is 2.2's slide — layout, painters and colours.
* **The oracle** (`tests/reports/page_space_oracle.py`) judges the date runs: twelve new fault kinds (38 fault kinds
  and 11 advisory kinds in all). 23 test files moved with the work; three are new (`test_onepager_date_runs.py`,
  `test_onepager_date_run_rules.py`, `test_onepager_bar_ink.py`).
* **The number.** LODESTAR 2.4.0 (`web/lodestar_shell.py`, `lodestar/README.md`, two pins moved red first);
  `lodestar/LODESTAR.pyz` rebuilt (1,275,244 bytes, 54 members — `main`'s member list); v1.0.307, the wheel and the nine
  installers rebuilt last. The record format is untouched: `reports/session_payload.py` is `main`'s file, format 2.
* **Documents.** `lodestar/README.md`, `docs/USER-GUIDE.md` §12c and `docs/DESIGN-SYSTEM.md` §7c still described
  2.2's one label; each now says what 2.4 draws@@DOCS-COMPAT@@. ADR-0555.

## Measured

@@MEASURED@@

## Verified

* **The split is exactly the dates work.** On #738, `git diff 639840f 3262dfc` is 37 files plus the archive (14 under
  `src/`, 23 under `tests/`); none of the 37 changed on #738 after `3262dfc` or on `main` since `78685917`; the patch
  hashes alike both ways (sha-256 `b8bef34e…1433b6`); no file of the 37 names anything of #738's stage A.
* **Red first.** The dates' non-browser test modules against `main`'s untouched `src`: 228 failed, 482 passed, 4
  errors. LODESTAR's two version pins failed on 2.2.2 before the number moved.
* **The stand-alone battery, on the frozen transfer commit `5038c56d`** (a detached worktree, while the checkout was
  being edited): `tests/reports` 1,677 passed, 2 failed; `tests/lodestar` 462 passed; `tests/web/test_onepager*.py`
  319 passed, 2 failed; `tests/guards` with the transaction-log and state-document guards 480 passed, 2 skipped —
  2,938 passed, 4 failed, 2 skipped. The four failures are this container's, red on `main`'s `src` here and green in
  `main`'s CI: `test_pdf_export.py`'s two pdfdetach tests (this image's `pdfdetach` refuses `-saveall` and quotes
  names) and `test_onepager_caption_browser.py` `[3]` / `[40]` (the caption box 0.52 px over the last band).
@@GATE@@

## Deliberately NOT done, UNVERIFIED, next

* NOT done (ADR-0555): the oracle's reading of the completion check (G21; timeline-056, identical on `main`);
  compare-058's line of its own (2.2's semantics); the attack's scratch checkers as gates; any new control; anything
  of the native-`.mpp` unit or of the shelved 2.3 unit. @@NOTDONE-SRC@@
* UNVERIFIED: real PowerPoint, real Acrobat, real Calibri (every render here is LibreOffice 24.2, Chromium, and
  Carlito / IBM Plex / Helvetica metrics); Windows and macOS browsers; Python 3.10 on Windows and macOS (CI's
  `lodestar-py310` job; Linux only here)@@UNVERIFIED-MORE@@.
* Next: the operator merges #744 or not. Then #738 merges `main`, is retitled as the native-`.mpp` unit (LODESTAR
  2.5.0), drops every "format 3" reservation (ruling 9) and takes the bridge's R10 fix — its own hand-off is
  `docs/STATE/lodestar-2.4-build/NEXT-SESSION.md` on that branch. ADR-0554's README sentence about driving slack on the
  slide goes with 2.5.0. Then the campaign's queue, as the archived 2026-10-01 handoff and
  `docs/STATE/AUDIT-2026-09-23.md` hold it.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
