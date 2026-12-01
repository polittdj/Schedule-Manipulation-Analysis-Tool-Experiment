# Handoff — 2026-12-01 (c) (the LibreOffice interop gate RESTORES what it re-saves and pins the Title's alt text by version — both of ADR-0546's open items measured, on LibreOffice 24.2 and on 26.2; tests only, no new ADR — pull request #737 · highest ADR-0546 · **v1.0.301**)

> **A tests-only session, outside the AUDIT-2026-09-23 campaign.** Branch `claude/vigilant-brown-nasja9` from
> `main` @ `88fd0cf8` (#735), re-merged with `main` @ `aaea250e` (#736) before this handoff was written. The
> campaign's open disclosures (A0923-CPM-048 / 049 / 050 / 051, A0923-CPM-040's demo instance, A0923-IMP-005 and
> A0923-DOC-003 strict-xfail) are carried UNCHANGED in the archived 2026-10-01 handoff and
> `docs/STATE/AUDIT-2026-09-23.md`; this session touched none.

STATUS (current) — **Draft pull request #737** (`claude/vigilant-brown-nasja9`) is open; the OPERATOR merges.
It changes ONE file of code, `tests/reports/test_pptx_libreoffice_interop.py` (5 tests → 19), and these
documents. No `src/` change: no version bump, no archive re-pack, no installer rebuild, **no new ADR** (nothing
measured contradicts a decision of ADR-0546). Highest ADR on disk **0546**. Version **1.0.301**; LODESTAR
**2.2.1**. Whether any of this is on `main` is read off `main`'s TREE, never off this sentence.
QC-1 / QC-2 / QC-3 bind every session.

**ADR-0546 is ON `main`:** #736 squash-merged as `aaea250e` (2026-12-01 16:27:11Z), while #737's first commit
was in CI; the squash tree is identical to #736's head `b0607c53`. `main`'s own CI run for it is **#2062**
(46691343237) — IN PROGRESS when this was written, so read its conclusion before anything else; installer-smoke
**#860** is green. The section this one replaces (now the top of the archive) says #736 "is NOT merged" and
lists as open the two things #737 closes.

## What #737 did (operator task 2026-12-01: two things ADR-0546 recorded as open)

- **The Title's alt text is pinned by version, beside the item pin, by the same rule.** 24.2 drops it with
  the items' (no `descr` attribute left in the slide part); 26.2 keeps it, **equal to the settings as
  written** — CI's first 26.2 run had only logged that it was present. A version between the two measured
  ones is still a failure, now in five tests where it was one.
- **"A re-saved deck restores the same slide" is a RUN, on both versions.** The program's own Timeline and
  Compare exports are re-saved by LibreOffice and dropped on the program's own restore: the session that
  comes back equals the one that was exported in every attribute of the slide (12, read off LODESTAR's
  state), says what the deck as written says, and says nothing of rebuilding.
- **What a lost record costs, by version:** a deck 24.2 re-saved cannot be restored at all without its
  record part; one 26.2 re-saved is rebuilt from its shapes, and the restore says so.

## Measured (the build session, pristine tree first)

| LibreOffice | the record | item alt text | the Title's alt text | restore of the re-saved deck |
| --- | --- | --- | --- | --- |
| 24.2.7.2 (container) | byte for byte | dropped, 0 of 6 and 0 of 9 | dropped | the exported session, 12 of 12 |
| 26.2.7.3 (Ubuntu 26.04's package in a scratch chroot) | byte for byte | kept, 6 of 6 and 9 of 9, each equal | kept, EQUAL as written | the exported session, 12 of 12 |

26.2.7.3 was not left to CI: the package the `browser` job installs (`4:26.2.7.3-0ubuntu0.26.04.1`) runs here
from a `debootstrap` chroot of Ubuntu 26.04, calibrated on the pristine module (`5 passed`, as `main`'s run
46656776177). The module: **19 passed** on both versions under Python 3.13, 3.11 and at the floor (pytest
8.0.0); **9 passed, 10 skipped** with no LibreOffice (what `test` and `floor` see).
**The gate:** statics green on the final tree. The whole suite ran on the pre-merge work commit `fffe8079`
(16 chunks, one process at a time, a SUM): **7,807 = 7,213 passed · 2 failed · 488 skipped · 104 xfailed** —
the two reds are this container's `pdfdetach` shim, identical on pristine `main` here, and with no Python
Playwright in this container the browser tests are among the skips. On the MERGED tree: the module on every
instrument, the red-first matrix (identical, line for line) and the three chunks either pull request touches
(904, 302 and 1,329 passed; the same two `pdfdetach` reds); the rest of the suite on the merged tree is `main`'s run #2062 and this pull request's
final run. **CI run 46690315525 on `fffe8079`: the `browser` job GREEN on the runner's own LibreOffice
26.2.7.3 — this module `19 passed in 5.05s`, nothing skipped — and the other five jobs green with it.** The
final head's run is the verdict.

**Red first, whole module:** 13 defective-LibreOffice worlds, the new module red in all 13 and the old one
passing 5; 14 one-line breaks of the module, 13 caught with no LibreOffice and the fourteenth only by a
re-save; the product broken five ways, caught on every instrument. The table is the session log's.

## QC-3 — what the plan assumed, and what fell

FELL: ADR-0546 is on `main` (it was on #736, open, when the work was done) · only CI can measure 26.2 (the
chroot) · the record PART is copied byte for byte (both versions rewrite it; the RECORD is identical) · `==`
compares two restored sessions (`Link.__eq__` ignores labels and identities) · this module's helper names are
free to change (ADR-0546's copy census imports the module and reads three of them) · every new assertion can
fail (two could not, until a twin broke the program in memory; a third was redundant and went) · a helper's
docstring said it cleaned LibreOffice's package too (it left a dangling relationship; fixed).
HELD: the Title goes the way the items do at both bounds · the 12 attributes · the module stays out of the
browser census and skips nothing where LibreOffice is present · the two pull requests compose (the copy
census and this module together on the merged tree).

## For the operator

- **Carried from ADR-0545, still yours to rule on** (no merge has ruled on any of them): the six readings
  **F1–F6**, the header price, **R3** (open by decision) and the ADR's **D8** list. Change none without a ruling.
- **New here, one wording, yours to tighten or leave:** ADR-0546's table says "kept, byte for byte" under "the
  record (custom XML part)". The record is; the part is not — LibreOffice rewrites it on both versions (every
  quotation mark an entity; the Timeline's part went from 1,907 bytes to 3,110). No decision and no
  user-facing sentence depends on it ("kept the record in both" stands), so no ADR was written for it.

## Open · UNVERIFIED · deferred (the full lists are ADR-0545's and ADR-0546's)

- **CLOSED by #737** (ADR-0546 and the archived handoff above still list them): the Title's alt text unpinned;
  no end-to-end restore in CI's LibreOffice step; a restore of a deck 26.2 re-saved as a run.
- **UNVERIFIED:** a person's File ▸ Save As in LibreOffice (everything measured is headless
  `--convert-to pptx`) · any LibreOffice but 24.2 and 26.2 · the chroot is the runner's PACKAGE, not the
  runner (CI's `browser` job is the verdict on its own install) · carried: real PowerPoint on a 2.2 deck,
  Acrobat, Windows / macOS, real Calibri, the cause of the container restarts.
- **Open:** ADR-0545's open items 1–17 stand as written (item 18 was closed by ADR-0546).
- **Carried unchanged:** ADR-0543's ruling (no label nudge); ADR-0544's deferred list; the campaign.

## Traps this session paid for, by name

- **A mutation that hit nothing read as `17 passed`.** Count the hits; fail on zero.
- **"Byte for byte" of WHAT.** The record, not the part that carries it.
- **Two assertions survived their own deletion.** Delete each new line and see who notices.
- **`Link.__eq__` is blind to labels and identities.** Open a link to its fields before comparing.
- **A test module can be another pull request's interface.** Grep the in-flight DIFFS; run a compose check.
- **A harness that says "skipped" is not passing.** Twice mine skipped for a PATH of my own making.
- **`main` moved under a commit I was about to make.** `git fetch` before EVERY commit of the state
  documents, not only before branching: #736 landed five minutes after #737 opened.

## Next

1. Steward #737 to green on its FINAL head and read its `browser` job (the LibreOffice step runs after the
   25-minute browser census; a red census stops the job before it). The OPERATOR merges.
2. Read `main`'s run #2062 for `aaea250e`; after #737 merges, record its squash SHA, the tree comparison
   and `main`'s run for it.
3. The audit campaign is where the kickoff prompt's resume line says (default next lane: WP-MET); this
   session changed nothing of it.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
