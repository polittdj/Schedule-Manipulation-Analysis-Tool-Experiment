# Handoff — 2026-12-01 (LODESTAR 2.2 — lists matched by Unique ID whatever the row order; swimlane names never abbreviated; both dates on every activity, the variance in the CHANGE SUMMARY and a change log; a slide on which nothing leaves the page — ADR-0545 · **v1.0.300**)

> **A feature session, outside the AUDIT-2026-09-23 campaign.** Branch `claude/lodestar-app-updates-q4xos3`
> from `main` @ `f9b2a466` (#734, ADR-0544, v1.0.299; 833 commits). The campaign's open disclosures
> (A0923-CPM-048 / 049 / 050 / 051, A0923-CPM-040's demo instance, A0923-IMP-005 and A0923-DOC-003 strict-xfail)
> are carried UNCHANGED in the archived 2026-10-01 handoff and `docs/STATE/AUDIT-2026-09-23.md`; this session
> touched none (`tests/audit` is byte-identical to `main`'s).

STATUS (current) — **ADR-0545 is BUILT, reviewed, fixed, gated and PACKAGED ON THE BRANCH. It is NOT merged.**
Draft pull request **#735** (`claude/lodestar-app-updates-q4xos3`); the OPERATOR merges. CI round 1 on
`f2a5cd5d`: the browser census 769 passed (the caption-browser pair and `test_r10…[jarvis]` are GREEN on CI's
fonts); ONE red — the LibreOffice re-save pin, because the runner image moved to Ubuntu 26.04 / LibreOffice
26.2, which KEEPS the alt text 24.2 dropped. Pin re-derived by version; read the next head's `browser` job. Highest ADR on disk
**0545**. Version **1.0.300**; LODESTAR **2.2.0** (`lodestar/LODESTAR.pyz` **54 members**, rebuilt at
`d8b22de4`). **The wheel and the nine installers were rebuilt LAST, at `d29a3738`** (`tests/installer` 75
passed, 0 skipped, after `git fetch --unshallow`). Whether the work is on `main` is read off `main`'s TREE
(`git ls-tree --name-only origin/main docs/adr/ | tail -1`), never off this sentence.
QC-1 / QC-2 / QC-3 bind every session.

## What ADR-0545 did (operator request 2026-11-30, four asks — both programs, one layout, five painters)

- **Unique ID (ask 3).** The template is `Swimlane Name · Unique ID · Task · Start · Finish · Complete`. The
  column is DECLARED by the header row (Unique ID, UID, ID, Task ID, Activity ID) — unless column C is headed for
  dates, or most of column C reads as dates, or it names no task: then the sheet is a 2.1 list, read exactly as
  2.1 read it. Two lists that carry ids are matched by id whatever the row, name or swimlane; a rename or a
  swimlane move is ONE item drawn under its current name, logged; an id on two rows identifies neither; nothing
  follows the row order. The record is format 2 only for a Unique-ID list (else format 1, byte-identical to 2.1's).
- **Both dates, and where the variance went (ask 2).** `Name (start – finish)` on an activity, one date on a
  milestone, both slides. The red `+N cal d` run left the labels; each CHANGE SUMMARY box lists its swimlane's
  changes (renames first) and ends `+N more in the change log`; the Change log is a panel on the Polaris² page, a
  table in LODESTAR's DATA drawer and a sheet of the Excel export, and a date window never narrows it.
- **Swimlane names whole (ask 1).** Any number of lines, 12 → 4.5 pt, a name column 108 → 210 pt; widths from
  committed per-glyph advance tables (`reports/onepager_metrics.py`) plus the kerning pairs Chromium widens.
- **Nothing off the page, nothing on anything else (ask 4).** An oracle the layout's author did not write
  (`tests/reports/page_space_oracle.py`, 26 fault kinds) judges a seeded population of 324 + 324 slides: 0 faults
  (the pristine tree: 7,397 on the Timeline slides, 11,944 on the Compare slides), and the same on what each of
  the five painters DREW. Labels are never clipped (beside the CURRENT shape, inside a bar, or on rows of their
  own just under it — never by the PRIOR ghost); a list too large leaves its LAST rows off BY NAME; the
  data-date line is broken behind text; title, subtitle, legend and caption are fitted.

## Measured — the gate on the fixed tree (`d8b22de4`; the whole suite as 17 chunks, one process at a time)

`ruff check .` 0 · `ruff format --check .` 0 (1,449 files) · `mypy src/` 0 (190 files) · `bandit` exit 0 ·
`node --check` 69 / 69. **7,921 tests = 7,796 passed · 11 failed · 8 skipped · 106 xfailed** (a SUM of chunks;
`tests/web` 2,828 = 2,822 · 3 · 3). The parity marker's 271 all passed inside the chunks. The 11 reds: 4
installer wheel-lockstep (closed by the packaging step) · 2 version pins (closed by this section and the
kickoff prompt) · 2 `pdfdetach` (this container's `pdfdetach` is a shim; identical on `main`) ·
`test_r10_…[jarvis]` and `test_onepager_caption_browser` [3] / [40] (container fonts; identical on `main`'s
tree HERE; CI's `browser` job runs both modules and they PASSED there on this branch, run 46635517998). NOT measured: the coverage gates, pip-audit, Python 3.13, the `floor` job, the
installer smoke.

## For the operator — six readings to rule on, and two things to know

- **F1** the variance run is off the labels (`LABEL_VARIANCE`) · **F2** a milestone shows one date
  (`MILESTONE_BOTH_DATES`) · **F3** the Timeline slide takes the two-date label too · **F4** at capacity rows are
  left off by name rather than the slide refused · **F5** logic-link shafts, heads and tags stay exempt from "no
  overlap" pending confirmation of the 2026-10-01 ruling · **F6** the legend drops its swimlane colour chips when
  keeping them would leave rows off (`LEGEND_CHIPS_YIELD`). Only F1, F2 and F6 are one constant; do not change
  any without the operator.
- **The header price:** a Unique-ID list must head its task column with a word that does not say dates ("Task").
  Headed Planned / Plan / Forecast / Actual / Baseline / Target it is read as a 2.1 list; when that reads as
  nothing the page says which heading to change.
- **R3, open by decision:** under a date window, a row whose current date is beyond the window can carry its
  label under the PRIOR ghost (the only shape on the row).
- What will look different is ADR-0545's section **D8** — say it in the pull request.

## Open · UNVERIFIED · deferred (the full lists are ADR-0545's)

- **UNVERIFIED:** real PowerPoint (nothing built here was opened in it — the Calibri baseline, the new notes
  parts; the 2026-10-02 verification was of a 2.1 deck) · Acrobat · Windows / macOS · real Calibri / Segoe UI ·
  Excel-authored id cells · the CI-only legs · the cause of the container restarts.
- **Open:** the user docs (`lodestar/README.md`, USER-GUIDE §12c) are true and SILENT on most of the fix
  stages' rules (ADR-0545, open item 14; the header price IS in both) · a Unique-ID-headed 2.1 list under a start column with NO date heading is still
  read by column C's content (123 of 6,000 fuzz sheets differ from 2.1's items; counted in the ADR) · a stripped
  deck rebuilds the prior ids from the current ones (said) · a file name cut at 120 characters carries no mark
  on the slide · CI does not measure the exports (the render module skips without poppler / LibreOffice) ·
  the studio's and the README's "LibreOffice drops the alt text" is true of 24.2 and stale for 26.2 (ADR-0545,
  open item 18; restore is unaffected).
- **Carried unchanged:** ADR-0543's ruling (no label nudge); ADR-0544's deferred list; the campaign.

## Traps this session paid for, by name

- **Three container restarts** (00:30Z, 01:20Z, 01:42Z; cause UNKNOWN — the third came with no test running).
  Never run `tests/web` as one process (chunks of ≤ ~40 files, each teed to its own file); write the notes file
  FIRST; commit and push a checkpoint after every self-contained step; resume from `git log`, not from scratch.
- **"Landed" is read off `main`'s tree, not off a push.** A commit pushed to a branch 13 hours AFTER its pull
  request (#733) had been squash-merged could not reach `main` through it; it got there as a pull request of
  its own (#734), while that day's session-log entry says it rode on "the follow-up PR" (corrected, by
  appending, in this session's entry).
- **A figure belongs to a tree.** "10,256 faults before" was the tree after the data stage; the pristine tree's
  own table sums to 11,944. Name the tree beside the number.
- **An oracle with 0 faults passed slides a reader gets wrong** (a label beside the ghost; a caption on a legend
  symbol the check took for 6 pt tall where it is 8). Adjacency is a rule of its own; render and LOOK.
- **A fix can be the next regression** (the majority rule that fixed one misreading made another): after a
  reader fix, re-run the WHOLE comparison against the previous version, not the finding's probe.
- **Widening a vocabulary defangs the tests beside it** — find them with a census of what the tests READ.
- **A pin re-derived by pasting a hash proves nothing** — diff the fields against the previous tree.

## Next

1. The draft pull request for `claude/lodestar-app-updates-q4xos3`: steward it to green (`installer/**`
   changes: the full check set — and READ its `browser` job: the caption-browser pair and `test_r10_…[jarvis]`
   run there), and give the operator F1–F6, the header price, R3 and D8. The OPERATOR merges.
2. The audit campaign is where the kickoff prompt's resume line says (default next lane: WP-MET); this session
   changed nothing of it.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
