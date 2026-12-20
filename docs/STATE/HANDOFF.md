# Handoff — 2026-12-20 (LODESTAR 2.7.0, build 2 of 3, on PR #764: what pushed each slipped task, one Timeline from several schedules, added fields in Excel only, two date debts · ADR-0578; follow-up ADR-0579 · v1.0.323)

> **Next-session card (lead A189's choice):** build 3 of 3 (requests 8 manual tasks/milestones, 11 swimlane colours,
> 12 title-bar menus, plus the finish-variance column) is a **UI stage** under `docs/DESIGN-SYSTEM.md` → model
> **Opus 5.5**, effort **high**, **START IN PLAN MODE**, Ultracode **on** for the build stage. Fable was at 100 % of its
> week on 2026-12-20 (operator), so its verifier waits for the reset or runs on Opus as a recorded deviation. Read
> `get_session` and ask the operator for Fable's % first. **Close any older lead session before you start** (build 2 ran
> two leads at once; see below).

> Written by lead A189 on `claude/lodestar-2-7-build2-1797735945` (PR #764). CI's result and the merge are read off the
> pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0579**. Version **1.0.323** (pyproject; the wheel and the nine installers
rebuilt from this tree). LODESTAR **2.7.0** (`python lodestar/LODESTAR.pyz --version`). `main` was `abc21c37` (#763)
when this was written. QC-1 / QC-2 / QC-3 bind every session.

## What build 2 did (ADR-0578 is the record)

1. **Item 2 — "Pushed by (Unique ID)" and "Why" on Compare** (`reports/schedule_push.py`).
   - The rule: driving now AND moved. Relationship slack is measured with the replica arithmetic plus the successor's
     leveling delay; driving means under one project-calendar working day; ties are all listed.
   - Otherwise a named reason, never a guess.
   - Shown as UIDs only, in the DATA drawer, the Excel export and the change log; not on the slide or PDF.
2. **Item 9 — a Timeline from up to 6 schedules** (LODESTAR only).
   - Parts plus a merged view; identity = (file, stable ordinal); a per-row Schedule column; the source line names every
     file; the latest status date.
   - Record format 5 is written only for 2+ files, and 2.6.0 refuses it by name. One file is byte-identical to 2.6.
   - `MAX_HELD` 8.
3. **Item 10 — added fields go to Excel and the DATA drawer only**, never on bar labels.
4. **Debt A:** an unshaded in-progress bar is named (no Stop date, or a Stop not after its Start).
5. **Debt B:** the two-digit pivot is 1969–2068 in every spelling; labels print four digits outside 2000–2068. This
   rides into POLARIS²'s shared `parse_date`.

## How it was checked

- QC-3 premises on the pristine tree: P13 and P-K fell, and the plan was revised.
- Two stage-1 builders, then the item-9 builder.
- One **Opus** verifier (Fable at 100 %: a recorded deviation) found 4 PRODUCT defects in item 2 (leveling delay, 24 h
  window, constraints, inactive tasks). Three fix and re-verify rounds followed under lead rulings, with the operator's
  approval.
- An independent oracle agrees per task on 12 pairs (0 diffs); 62 of 68 mutants are red by name.
- The operator's **PASS on test 1 and test 2** (2026-12-20).

## After the merge (`027bfdc4`): ADR-0579, a tests-only follow-up PR

The operator's new SSI all-predecessors export for UID 152 is pinned as `tests/fixtures/golden/ssi_uid152_allpreds`, with
`tests/reports/test_schedule_push_ssi152.py`.
- Item 2's link slack reproduces SSI on 780 of 782 links.
- **F1 is confirmed by an outside tool** on 5271 → 5272.
- The June export's 9 mismatches come from a mispaired fixture (a re-leveled 30-task chain), SSI flooring sub-minute
  times, and SSI's "ignore leveling delay" option. None of them is an item-2 defect.

## Open at this writing — read each off the PR, not here

- CI on the close-out head; the squash-merge of #764 by the lead.
- **The operator's MS Project Task Path check** (UIDs 178, 179, 157, 94, 95, 147, 184, 189 of Hard_File_updated): not
  received. Item 2's "moved" half stays UNVERIFIED externally (ADR-0579 checked the link slack and F1 against SSI).
- **CI hang watch:** `test shard (3.13, 1/6)` hung for over 4 h on run 50594650471 (`2c8b219`). Diagnose if it recurs.

## NOT done — and where each is recorded

- **The engine's one-block (24 h) calendar ruler** misreads 00:00 to the project start's time. Item 2 refuses such
  cases. The engine-wide fix with SSI pins re-derived is backlog (ADR-0578 §8).
- **Round-3 residue on constructed inputs** (N10, N11, N9 over-refusal): ADR-0578 §8.
- **Build 3:** `NEXT-BUILD-REQUEST.md` items 8, 11 and 12, and the finish-variance column.
- **A188's parallel branches:** `claude/lodestar-2-7-b3-item9-a188-final`, `claude/lodestar-2-7-b3-item9-wip` and
  `claude/lodestar-2-7-b2-verify-fixes` are merged or superseded. Delete them after the merge, as housekeeping.
- Everything in the archive's top two sections (2.6.0's known issues, 2.5.0's NOT-done list) still stands.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
