# Handoff — 2026-12-04 (c) (an MSPDI file's text is established from its bytes or refused by name: UTF-16 without a byte-order mark came back garbled, 'Café' → 'Caf뿯½', and so did every Latin-1 / windows-1252 file — ADR-0558, A0923-IMP-004 closed, v1.0.312)

> **A Law-2 fix that also closes one audit finding.** The operator's brief (2026-12-04): make the product's MSPDI
> importer never show a garbled name — a UTF-16 file without a byte-order mark is read correctly or refused by
> name — on the testimony of a read-only mapping agent working on #738. Reproduced on `main` @ `bb33bd23` before any
> edit; it closes **A0923-IMP-004** (repair unit **U11**) on the way. Branch `claude/kind-dirac-rfs1tm`, pull
> request **#748**, **ADR-0558**, **v1.0.312** — built as v1.0.310 on `bb33bd23`, renumbered when `main` @ `5b907599`
> was merged in (below).

## `main` @ `5b907599` merged in — #745 and #749 landed first

This pull request was built on `bb33bd23`; its head `36704bc2` is green (11 of 11 checks). Since then `main` has taken
**#745** (ADR-0557, v1.0.309, `676ee840`) and **#749** (ADR-0559, v1.0.311, `5b907599`): the XER decoder, then the XER
path after its adversarial pass — the same defect class in the other text importer. This pull request's own session
has ended; at the operator's request of 2026-12-04 that one coordinating session review and squash-merge the open pull
requests in order, that session's agent merged `main` @ `5b907599` into this branch (a merge commit, no rebase):

- **Code — no conflict.** The one source file both sides edit, `web/app.py::_parse_upload`, merged by itself: #749's
  re-route (a `.mpp`/`.mpt` whose bytes are XER is read as `.xer`, before the Java probe) stands beside `suffix = …`,
  ADR-0558's decoder on the MSPDI line, and the imports carry both (`decode_mspdi_bytes`, `loader.is_xer_content`).
  #745 and #749 changed `importers/xer.py`, `importers/loader.py` and the CUI hook; this pull request
  `importers/mspdi.py`, `importers/mpp_mpxj.py` and `importers/__init__.py`. Every test either side added is kept.
- **Numbers.** ADR-0558 kept (free on `main`). Version **1.0.312**: `main` is at 1.0.311, so 1.0.310 would move it
  backwards. The wheel and the nine installers were rebuilt from the merged tree (the MPXJ pin `163d1942…` fetched at
  depth 2 and named in `SF_MPXJ_REF`).
- **Documents.** #749's handoff section moved verbatim to the top of `HANDOFF-ARCHIVE.md` (heading demoted) and this
  section was rewritten for the merged tree. The session log carries #748's entries after #749's; the lessons and the
  kickoff carry #748's above #749's (the kickoff's sixteenth section marked MERGED, its closing line 0559 / 1.0.312).
  ADR-0558's "Ships" line and an amendment record the merge; the audit register and the repair plan say v1.0.312.

| Open at this merge (API, 2026-12-04 15:40Z) | ADR | version | what |
| --- | --- | --- | --- |
| #747 (`claude/modest-bell-r39bw3`) | — | — | documents only: corrects #744's record |
| #746 (`claude/friendly-franklin-gxzcls`, draft) | 0556 | 1.0.312 on its head `d81a1732` (it merged `5b907599` too) | the product's Java lookup looks only in folders named by an absolute path; it renumbers at its own merge if this one lands first |
| #738 (`claude/nice-fermi-vwsjau`, draft) | — | — | LODESTAR 2.5.0, work in progress |

#746 (its head `d81a1732`, read through the API) changes `importers/mpp_mpxj.py` at `main`'s lines 40, 112, 137,
147–160, 177–181, 564 and 726–727 (the file is unchanged on `main` since `bb33bd23`); the nearest to this pull
request's two lines (70, 1092) is 30 lines away.

## Merged since the last handoff (read through the API)

**#749** (ADR-0559, v1.0.311) — squash-merged by the operator 2026-12-04 12:47:31Z as `5b907599` (parent `676ee840`);
its squash tree `755f9226` is identical to its head `68715973`'s. `main`'s installer-smoke #883 for `5b907599`: success.
`main`'s CI #2118 (47337543717) for `5b907599`: success, every one of its nine jobs (completed 14:13:22Z).
#745's merge (`676ee840`, 09:43:36Z) is recorded in #749's section, now the archive's newest, and #744's (`bb33bd23`,
03:51:43Z) in #745's, the next. **#744's own section, third, was a forced WIP snapshot:** it still says "draft pull
request #744" and holds an unfilled `@@GATE@@` marker; #747 (documents only) corrects that record.

## What was measured on `main` @ `bb33bd23` (same on file, upload and text routes)

| The file's bytes | `main` showed |
| --- | --- |
| UTF-16 LE/BE, no mark (declared UTF-16, declaring no encoding, or undeclared) | **GARBLED** 'Caf뿯½' (LE) / 'Cafï뾽' (BE) |
| UTF-16 with a mark; every UTF-32 form | refused as "malformed … invalid token" — not by name |
| Latin-1 declared ISO-8859-1; windows-1252 declared or not | **GARBLED** 'Caf�' (A0923-IMP-004) |
| UTF-8 bytes declared ISO-8859-1 | read 'Café' (its declaration says 'CafÃ©') |

Mechanism (predicted, then matched): `decode("utf-8-sig", errors="replace")` → U+FFFD and NULs; `pyexpat` re-encodes
the `str` as UTF-8, and expat's first-token scan still switches to UTF-16 on a `00` in the first two bytes. ADR-0550's
pin "a plain UTF-16 no-mark document is read" held only because its fixture was ASCII — **reversed by ADR-0558**.

**Re-measured at the merge** (the merging agent's container; the merged tree's three changed test files run against
`main` @ `5b907599`'s `src/`): **427 failed, 162 passed, 8 xfailed** — the identical failing set to `bb33bd23`'s in the
same container (#745 and #749 change no MSPDI decoding); on the merged tree **589 passed, 8 xfailed**. The record
below (419 / 170 / 8 on `bb33bd23`) was measured in #748's own container.

## What landed

- `importers/mspdi.py::decode_mspdi_bytes` — the one decoder of every route (file, upload, the converter's output),
  exported from `importers`. UTF-8 and UTF-16 only: a mark decides; no mark + a `00` in the first two bytes = UTF-16,
  read only when the declaration (read in that order) names UTF-16; UTF-32/UCS-4 refused; US-ASCII / ISO-8859-1 only
  as ASCII; any other declared name, a declaration contradicting the mark or failing XML 1.0's grammar, and an
  undecodable byte (with its offset) refused by name. Every refusal: one line ≤ 160 characters ending "Save it as
  XML again from Microsoft Project, which writes UTF-8."
- `parse_mspdi_text` refuses any text holding U+0000 by name (the one way a `str` makes expat re-sniff it).
- `web/app.py::_parse_upload` and `importers/mpp_mpxj.py::parse_mpp` (now `read_bytes()`) use the decoder.
- Tests: new `tests/importers/test_mspdi_text_encoding.py` (406 cases, fixtures in code, an AST census of the
  feeders with its own failing self-test); ADR-0550's `test_import_path_hardening.py` amended, never deleted;
  A0923-IMP-004's reproducer loses its `xfail(strict)` marker and stays as the pin. Audit register row + block and
  the repair plan's U11 record the close.

## How it was verified

Before the merge, by #748's own session on its own tree:

- Red first, re-run by the lead: the three changed test files on pristine `bb33bd23` **419 failed, 170 passed, 8
  xfailed**; on its branch **589 passed, 8 xfailed** (3.13.18; 3.11.18 / expat 2.6.1 the same). The product-route
  reds are the defect: 12 garbled names, 18 "malformed" refusals.
- Mutation: 32 implementer mutants, each red by name (control 0 red); 3 of the lead's own in a separate worktree
  (accept undeclared no-mark UTF-16: 36 red; case-sensitive names: 11; weakened UTF-32 rule: 10).
- QC-3: 46 tracked XML documents (43 MSPDI) decode exactly as before; all 29 reference `.mpp` converted (MPXJ
  16.2.0, OpenJDK 21): strict UTF-8, declared UTF-8, `model_dump()` identical old vs new. The parse cache key
  moves (`engine_version()` `eb38015534c80f37` → `1630d3d7e72179d5`), so no pre-fix parse is served.
- Full gate: ruff check, ruff format --check, mypy (190 files), bandit (exit 0) and `node --check` file by file (69/69) all clean;
  `pytest -q` **2 failed, 8,246 passed, 531 skipped, 103 xfailed** (37:46; parity runs inside it — `addopts` deselects
  nothing). The 2 are `tests/reports/test_pdf_export.py`'s `pdfdetach` pair — this container's `pdfdetach -saveall`
  exits 1 — and fail identically on pristine `main` (2 failed, 7,799 passed there). CI's own runs settle the rest.

After the merge, on this tree:

- **Red on `main` @ `5b907599`**: the paragraph "Re-measured at the merge" above.
- **The parse cache**: `engine_version()` moves from `main`'s `2f1a5e9b820daf93` to `e6a619d0c261e892`, so no parse
  made by `main`'s importers is served.
- **Rebuilt**: the wheel `schedule_forensics-1.0.312-py3-none-any.whl` (2,185,637 bytes) and the nine installers, each
  embedding it and pinning MPXJ `163d1942…`; against `main`'s nine, only the version strings and the payload differ.
- **The gate**: `ruff check .` 0 (ruff 0.16.10 and 0.16.9: all checks passed) · `ruff format --check .` 0 (1,478 files) ·
  `python -m mypy src/` 0 (190 source files) · `bandit -q -r src` 0 · `node --check` one file at a time: 69 files,
  0 failed · `python -m pytest -q -p no:cacheprovider`, one process on Python 3.13.18 with Playwright installed (so
  the browser tests ran, which CI's `test` jobs skip), on this tree with these documents drafted: **5 failed, 9,389
  passed, 6 skipped, 107 xfailed** (1:20:42). The 5 fail the same against `main` @ `5b907599`'s source in the same
  container: `tests/reports/test_pdf_export.py`'s two `pdfdetach` tests (`/usr/local/bin/pdfdetach` there is a shell
  stand-in), `tests/web/test_onepager_caption_browser.py`'s `[3]` and `[40]` (the caption box starts 0.52 px above
  the last band's bottom edge) and `tests/web/test_r10_performance_contract.py`'s `[jarvis]` (`assert 2 == 1`); those
  test files and `web/static/` are byte-identical to `main`'s. `python -m pytest -m parity`: 280 passed (7:59). The
  CUI guard as CI runs it — the hook over `5b907599`..this tree, 25 paths — exit 0; its self-test refused a staged
  `.mpp`. After these lines were written: the state-document, standing-rule, audit and guard tests 192 passed, 28
  xfailed; a scratch check of these documents' shape (not committed) 30 of 30, each of its eight mutants red by
  name.

## Deliberately not fixed — carried forward

1. **JSON divergence** (U11 asked to decide or record): the Save-format file path decodes with `errors="replace"`
   (`importers/json_schedule.py:113`); the upload decodes strictly but lets `UnicodeDecodeError` escape unnamed.
   Its own pull request, red first.
2. **XER** — the same class, fixed on `main` by #745 (ADR-0557) and #749 (ADR-0559) before this one; the comparison of
   the two rules that the kickoff's fifteenth section asks for is still to be made.
3. **Declared single-byte encodings** (windows-1252, …) are refused by name, not decoded — ADR-0558 option (C),
   reopenable by a future ADR if an operator file needs it. UNVERIFIED: whether any operator export declares one.
4. **#738's G14** (LODESTAR refuses exactly what the importer refuses) must mirror ADR-0558's contract.
5. The views sidecar's strict read in `parse_mpp` lets a `UnicodeDecodeError` escape (our own converter writes it).
6. **An 8-bit MSPDI document under a `.mpp` or `.mpt` name is still read garbled — measured at the merge.** Such bytes
   go to MPXJ's own reader; only the converter's UTF-8 output reaches `decode_mspdi_bytes`, and MPXJ has already put
   U+FFFD in it. 'Café façade' in windows-1252 (declared or not) or in ISO-8859-1 (declared) loads as 'Caf� fa�ade'
   through the file door and the upload door, where the same bytes named `.xml` are refused by name. Pre-existing:
   `main` @ `5b907599` reads all three garbled under both names, so this pull request mends `.xml` / `.mspdi` and leaves
   the native names as they were. ADR-0558's "No byte sequence the product accepts can produce a name that differs from
   the file's text" holds only under the MSPDI names (its amendment says so). It is the shape #749 closed for XER, and
   ADR-0559 lists the parse cache's key for it as found, not fixed. Its own pull request, red first.
7. **#749's open rulings for the operator** (its section, now the archive's newest, holds them in full): a tab inside a
   field of a row whose last values are empty, a file with no `%E` and short rows, both 8-bit readings, whitespace and
   blank-name fallbacks; and its five found-not-fixed figure defects, each its own pull request.

## Traps this session paid for

- **The ADR/version numbers moved under the work**: 0556/1.0.308 were free at 06:30Z and taken by #746 (and
  0557/1.0.309 by #745) before the close-out — re-list open PRs immediately before committing the state docs.
- **A forced WIP snapshot merges as-is**: #744's handoff kept `@@GATE@@`. Grep the placeholders before pushing.
- **`str` into `pyexpat` is not "decoded"**: expat re-sniffs a `str` whose UTF-8 has a `00` in its first two bytes.
- The Write tool turns `\uXXXX` escapes into literal characters (one became an invisible U+FEFF in a test) —
  write escapes through a script.
- **At the merge (the coordinating session's agent):** mid-merge, `git ls-files` lists each unmerged path once per
  stage, so the CUI census test `test_the_full_detector_stack_finds_nothing_in_the_repos_own_tree` read 1,698 tracked
  files for 1,671 staged (14 conflicted paths, two extra stages each) — an artifact of the half-done merge,
  green once every conflict was staged. Run a census on a fully staged tree. Two open pull requests held the same
  version at once (#746 and this one, 1.0.312): the merge order decides, and the second renumbers. `python -m build`
  was not installed in that container (`pip install build`).

## Next

The coordinator's queue (2026-12-04 13:45Z): #747 (documents only), this pull request, #746, and #738 last. If #747 lands
first, this branch merges `main` once more (documents only) before it lands; #746 renumbers past 1.0.312 at its own
merge. The operator's rulings in item 7 above stand. Then the campaign's queue, as the archived 2026-10-01 handoff and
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
