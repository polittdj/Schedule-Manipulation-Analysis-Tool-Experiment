# Handoff — 2026-12-01 (b) (what LibreOffice does to a deck is said BY VERSION — "drops the alt text" was 24.2's measurement and 26.2 keeps it; one sentence in the studio and the README, held to the interop pin; LODESTAR 2.2.1 — ADR-0546 · **v1.0.301**)

> **A small fix session, outside the AUDIT-2026-09-23 campaign.** Branch `claude/brave-babbage-9b376k` from
> `main` @ `88fd0cf8` (#735, ADR-0545, v1.0.300; 834 commits). The campaign's open disclosures
> (A0923-CPM-048 / 049 / 050 / 051, A0923-CPM-040's demo instance, A0923-IMP-005 and A0923-DOC-003 strict-xfail)
> are carried UNCHANGED in the archived 2026-10-01 handoff and `docs/STATE/AUDIT-2026-09-23.md`; this session
> touched none (`tests/audit` is byte-identical to `main`'s).

STATUS (current) — **ADR-0546 is BUILT, gated and PACKAGED ON THE BRANCH. It is NOT merged.** A draft pull
request of `claude/brave-babbage-9b376k` (its number is in the session log's follow-up line); the OPERATOR
merges. Highest ADR on disk **0546**. Version **1.0.301**; LODESTAR **2.2.1** (`lodestar/LODESTAR.pyz`, 54
members, 1,227,632 bytes — four members differ from 2.2.0's). The wheel and the nine installers were rebuilt
LAST, after the final `src` edit. Whether the work is on `main` is read off `main`'s TREE
(`git ls-tree --name-only origin/main docs/adr/ | tail -1`), never off this sentence.
QC-1 / QC-2 / QC-3 bind every session.

**ADR-0545 is ON `main`:** #735 squash-merged as `88fd0cf8` (2026-12-01 13:28:53Z); the squash tree `3089d725`
is identical to the green head `74ecd144`. `main`'s own CI run **#2059** (46656776177) is green in all six jobs
— its `browser` job on Ubuntu 26.04 / LibreOffice 26.2.7.3: 769 passed, 2 xfailed, and the LibreOffice module
5 passed — and installer-smoke **#858** is green (`linux`, `windows`).

## What ADR-0546 did (ADR-0545's open item 18, closed)

- **The sentence.** The studio's Restore help and `lodestar/README.md` said LibreOffice's export "keeps the
  record and drops the alt text" — true of 24.2, the one version measured when it was written; 26.2 keeps both.
  Both now say: "LibreOffice's export, measured in versions 24.2 and 26.2, kept the record in both; 24.2
  dropped the alt text and 26.2 kept it". One constant (`web/lodestar_studio.LIBREOFFICE_MEASURED`); the README
  is held to it.
- **The copy is tied to the measurement.** `tests/lodestar/test_lodestar_surface_uid.py` builds the sentence
  from the two pins of `tests/reports/test_pptx_libreoffice_interop.py` and checks each named version against
  that module's own rule; a census requires everything the studio and the README say of LibreOffice to BE that
  sentence (five places, once each). Move a bound after a new measurement and the copy is red by place.
- **LODESTAR 2.2.1** — the operator's ruling, asked before packaging: the archive's bytes changed, so its own
  version did (`web/lodestar_shell.VERSION`, the README's last line, three pins).
- **Three developer docstrings beside it were false** ("alt text is a property every editor keeps";
  "UNVERIFIED … no Impress in this container", twice) and now state the measurement. Words only: the code of
  `reports/pptx.py` and `reports/pptx_read.py` is AST-identical with docstrings stripped.

## Measured

- **The premises, re-read, none taken from the handoff:** run 36895548857 (24.2.7: `set()` for 5 records); runs
  46635517998, 46641128114 and `main`'s 46656776177 (26.2.7.3: 5 of 5, the record byte-equal); the build
  container's 24.2.7.2 on the product's own Timeline and Compare exports — record kept byte for byte, EVERY
  alt text gone (the Title's too), restore equal to the exported session in 12 of 12 fields. Restore reads the
  record first: alt text tampered with the record intact changes nothing; with it stripped, the tamper is what
  comes back.
- **Red first** on `main`'s wording, the whole module: 6 failed, 20 passed; reworded, 26 passed. The version
  pins: 2 failed, 29 passed at 2.2.0; 31 passed at 2.2.1. Four mutants red by name.
- **Rendered:** the SHIPPED archive, both studio pages in Chromium at 1440 and 1024 px — the sentence, 11 lines,
  no overflow, no page error; the launch page says LODESTAR 2.2.1.
- **The gate:** statics 0 / 0 / 0 / exit 0 / 69 of 69 (`ruff check .`, `ruff format --check .` over 1,450 files,
  `mypy src/` over 190, `bandit`, `node --check` per file). Tests in seven chunks, one process at a time — a SUM:
  **2,989 = 2,874 passed · 4 failed · 5 skipped · 106 xfailed** (top-level 162 · `tests/installer` 75 ·
  `tests/lodestar` 434 · `tests/guards` 412 + 2 skipped · `tests/audit` 22 + 106 xfailed · `tests/reports` 1,321 +
  2 failed · 20 `tests/web` modules 448 + 2 failed + 3 skipped). The four reds fail identically on a pristine
  worktree of `main` in this container: 2 `pdfdetach` (a shim) and `test_onepager_caption_browser` [3] / [40]
  (container fonts; green in CI's `browser` job on `main`, run #2059). NOT measured before the push: the rest of
  the suite, the parity marker, the coverage gates, pip-audit, Python 3.11, the `floor` job, the installer
  smoke, the LibreOffice step on 26.2.

## For the operator

- **Carried from ADR-0545, still yours to rule on** (merging #735 ruled on none of them): the six readings
  **F1–F6**, the header price, **R3** (open by decision) and the ADR's **D8** list. Change none without a ruling.
- **New here:** nothing to rule on. Two things to know: the diff is wider than "one sentence" by decision 6's
  three docstrings and by the 2.2.1 you ruled; and the sentence says "measured in versions 24.2 and 26.2", so a
  LibreOffice nobody measured is promised nothing.

## Open · UNVERIFIED · deferred (the full lists are ADR-0545's and ADR-0546's)

- **UNVERIFIED:** a person's File ▸ Save As in LibreOffice (everything measured is headless
  `--convert-to pptx`) · any LibreOffice but 24.2 and 26.2 · a restore of a deck re-saved by 26.2 as a RUN (it
  is a deduction: the same record bytes into a function that reads the record first) · carried: real PowerPoint
  on a 2.2 deck, Acrobat, Windows / macOS, real Calibri, the CI-only legs, the cause of the container restarts.
- **Open:** the interop module does not pin the TITLE shape's alt text (24.2 drops it — measured here; 26.2's
  log shows it kept; neither asserted) and CI's LibreOffice step runs no end-to-end restore · ADR-0545's open
  items 1–17 stand as written (item 18 is CLOSED by ADR-0546).
- **Carried unchanged:** ADR-0543's ruling (no label nudge); ADR-0544's deferred list; the campaign.

## Traps this session paid for, by name

- **A count in a prompt is testimony.** The task said "three assertions on these sentences"; the module had two
  and a MUTANT quoting 2.1's fine print. Re-deriving the mutant's words would have falsified its docstring.
- **Write the red you SAW.** The plan predicted the three new twins would fail "on a missing name" on the old
  tree; two failed by value. The docstring was corrected to the observation before it was committed.
- **A constant typed in the program and again in its test agrees with itself.** Program, README and test all
  swapped (26.2 dropped, 24.2 kept) passed everything but the check against the instrument's own rule.
- **A version label is a claim about bytes.** The task named one version; the archive's history said two. Asked.
- **A fifth restart** (14:48Z, the worker, during the operator's question): the tree, the scratchpad and the
  installs survived; only processes die. A finished background run's logs were still there.

## Next

1. This branch's draft pull request: steward it to green (`installer/**` changed: the full check set, and READ
   its `browser` job — the LibreOffice step runs on 26.2). The OPERATOR merges.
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
