# Handoff — 2026-12-04 (d) (an MSPDI file's text is established from its bytes or refused by name: UTF-16 without a byte-order mark came back garbled, 'Café' → 'Caf뿯½', and so did every Latin-1 / windows-1252 file — ADR-0558, A0923-IMP-004 closed, v1.0.313)

> **A Law-2 fix that also closes one audit finding.** The operator's brief (2026-12-04): make the product's MSPDI
> importer never show a garbled name — a UTF-16 file without a byte-order mark is read correctly or refused by
> name — on the testimony of a read-only mapping agent working on #738. Reproduced on `main` @ `bb33bd23` before any
> edit; it closes **A0923-IMP-004** (repair unit **U11**) on the way. Branch `claude/kind-dirac-rfs1tm`, pull
> request **#748**, **ADR-0558**, **v1.0.313** — built as v1.0.310 on `bb33bd23`, renumbered 1.0.312 when `main` @
> `5b907599` was merged in and 1.0.313 when `main` @ `34fdf5a4` was (both below).

STATUS (current) — branch `claude/kind-dirac-rfs1tm`, pull request #748; the merge coordinator (session A172)
squash-merges it, at the operator's standing request of 2026-12-04, once its checks pass on a head up to date with
`main`. Highest ADR on disk **ADR-0559** (`main`'s, #749); this branch's own is **ADR-0558**. Version **1.0.313**;
LODESTAR untouched (no archive member changes; `build_lodestar.py --check`: current). Whether any of this is on
`main` is read off `main`'s TREE, never off this sentence. QC-1 / QC-2 / QC-3 bind every session.

## `main` @ `34fdf5a4` merged in — #747 and #746 landed first

This branch's first merge with `main` (`5b907599`, below) was committed locally as `7a9f62ee` and not pushed. Before
it could land, `main` took **#747** (documents only: the corrected record of #744, `a4ac3e56`) and **#746** (ADR-0556,
the product's Java lookup, v1.0.312, `34fdf5a4`). The coordinating session's agent merged `main` @ `34fdf5a4` into
this branch a second time (a merge commit, no rebase):

- **Code — the one shared file merged by itself.** `importers/mpp_mpxj.py` carries both rules: #746's lookup
  (`_absolute_here`, `_java_on_path`, `_passed_over`, `_no_java_reason`) and this pull request's import of
  `decode_mspdi_bytes` and its line in `parse_mpp`. The merged file is exactly both patches — its diff against each
  parent is the other parent's change, line for line. Every other file is the side that changed it.
- **Both rules hold, and each can still fail.** `tests/importers/` (all 22 files, both sides' new and changed ones)
  with `tests/audit/test_audit_20260923_imp.py`: **1,423 passed, 10 xfailed**; #746's
  `tests/web/test_launch_audio_chromium.py`: 6 passed; `tools/installer/check_deployed_mpp.py` on the merged source:
  `Hard_File.mpp` converted (142 tasks, Java 21), its truncated copy refused, nothing left in `/tmp`. In a scratch
  copy, `_absolute_here` made to call every place absolute: 31 red, by name
  (`test_a_java_under_a_root_that_is_not_absolute_is_never_found[…]`); `parse_mpp`'s line put back to
  `read_text(…, errors="replace")`: 61 red, by name (`test_every_route_to_the_text_api_decodes_with_the_one_decoder`,
  the converter route of `test_a_task_name_is_read_exactly_on_every_route`).
- **Numbers.** ADR-0558 kept (free on `main` and on every open head). Version **1.0.313**: `main` is at 1.0.312
  (#746), and the coordinator assigned 1.0.313 to this pull request (1.0.314 to #751, 1.0.315 to #753). The wheel and
  the nine installers were rebuilt from the merged tree (the MPXJ pin `163d1942…` fetched at depth 2 and named in
  `SF_MPXJ_REF`).
- **Documents.** #746's handoff section moved verbatim to the top of `HANDOFF-ARCHIVE.md` (heading demoted); #749's,
  which both branches had rotated in byte for byte, is now the second. This section was rewritten again. The session
  log carries #748's entries after #746's — the "(c)" entry corrected in place, and a "(d)" entry for this merge; the
  lessons carry #748's entry above #746's; the kickoff carries #748's section renumbered the **eighteenth** (both
  branches had named theirs the seventeenth; #746's landed first and is marked MERGED), its closing line 0559 /
  1.0.313, and every line that said "the OPERATOR merges" now states the coordinator rule (the operator's decision of
  2026-12-04). ADR-0558's "Ships" line and amendments, the audit register and the repair plan say v1.0.313.
- **Corrected at this merge** (the first merge's independent verifier found them; each re-measured here): the
  red-on-`main` figure (419 / 170 / 8, not 427 / 162 / 8 — "Re-measured at the merges", below), item 6's native-name
  sentence (it depends on the document) and the census count in the traps (1,670 files plus the canary).

| Open at this merge (API, 2026-12-04 17:45Z) | ADR | version | what |
| --- | --- | --- | --- |
| #751 (`claude/upbeat-darwin-7d69b9`, draft) | 0560 on its head (assigned 0562) | 1.0.313 on its head `a8f3b890` (assigned 1.0.314) | the upload page names the settings the Java lookup passed over; needs #746 |
| #752 (`claude/serene-lamport-pkqsnp`, draft) | 0560 | 1.0.311 (no bump) | the documented `node --check` gate fails on any broken file |
| #753 (`claude/admiring-mccarthy-xbh7pz`, draft) | 0561 | 1.0.314 on its head `0b684845` (assigned 1.0.315) | every program the tool runs is taken only from a folder named by an absolute path |
| #750 (`claude/magical-gauss-z6xlzq`, draft, base `main`) | — | 1.0.312 | ADR-0556 on Windows: the planted-java census and a path-filtered `windows-latest` job |
| #738 (`claude/nice-fermi-vwsjau`, draft) | — | 1.0.309 | LODESTAR 2.5.0, work in progress |

## Merged since the last handoff (read through the API)

**#746** (ADR-0556, v1.0.312) — squash-merged by the merge coordinator 2026-12-04 17:38:05Z as `34fdf5a4` (parent
`a4ac3e56`); its squash tree `3ecd3b9c` is identical to its head `748d5cbd`'s. `main`'s CI #2136 (47389113724) for
`34fdf5a4`: in progress when read (18:07Z) — `cui-guard` and the three `lodestar on Python 3.10` jobs
success; `test` (3.11, 3.13), `floor` and `browser` still running. `main`'s installer-smoke #891 (47389112603) for `34fdf5a4`: **failure** — its `linux` job's
tier-1 smoke (install → serve → static → stop → uninstall): the deployed server (v1.0.312, Python 3.14.4) answered
HTTP 500 to `/` and to `/static/app.js` for 30 seconds, after the one-file leg had converted `Hard_File.mpp`; its
`windows` job passed. The same tree passed installer-smoke #889 on the pull request (15:46Z), and #883 for `5b907599`
(also Python 3.14.4) served 200. Not diagnosed here: the step does not print the server's log.
**#747** (documents only: the corrected record of #744) — squash-merged by the merge coordinator 2026-12-04 15:43:32Z
as `a4ac3e56` (parent `5b907599`); its squash tree `730340b6` is identical to its head `fd5d0882`'s. `main`'s CI #2131
(47367985243): success (completed 17:19:20Z). #744's own section, now the archive's fourth, says MERGED, and no
unfilled `@@GATE@@`, `@@LOG-GATE@@` or `@@ADR-GATE@@` line is left in the archive, the session log or ADR-0555.
#749's merge (`5b907599`) and #745's (`676ee840`) are recorded in #746's section, now the archive's newest.

## The first merge — `main` @ `5b907599` (#745, #749), committed as `7a9f62ee`

This pull request was built on `bb33bd23`; its head `36704bc2` was green (11 of 11 checks). `main` then took **#745**
(ADR-0557, v1.0.309, `676ee840`) and **#749** (ADR-0559, v1.0.311, `5b907599`): the XER decoder, then the XER path
after its adversarial pass — the same defect class in the other text importer. This pull request's own session had
ended; at the operator's request of 2026-12-04 that one coordinating session review and squash-merge the open pull
requests in order, that session's agent merged `main` @ `5b907599` into this branch (a merge commit, no rebase):

- **Code — no conflict.** The one source file both sides edit, `web/app.py::_parse_upload`, merged by itself: #749's
  re-route (a `.mpp`/`.mpt` whose bytes are XER is read as `.xer`, before the Java probe) stands beside `suffix = …`,
  ADR-0558's decoder on the MSPDI line, and the imports carry both (`decode_mspdi_bytes`, `loader.is_xer_content`).
  #745 and #749 changed `importers/xer.py`, `importers/loader.py` and the CUI hook; this pull request
  `importers/mspdi.py`, `importers/mpp_mpxj.py` and `importers/__init__.py`. Every test either side added is kept.
- **Numbers.** ADR-0558 kept (free on `main`). Version 1.0.312 then (`main` was at 1.0.311, so 1.0.310 would have
  moved it backwards); 1.0.313 since the second merge. The wheel and the nine installers were rebuilt from that merged
  tree (the MPXJ pin `163d1942…` fetched at depth 2 and named in `SF_MPXJ_REF`).
- **Documents.** #749's handoff section moved verbatim to the top of `HANDOFF-ARCHIVE.md` (heading demoted) and this
  section was rewritten for the merged tree. The session log carried #748's entries after #749's; the lessons and the
  kickoff carried #748's above #749's (the kickoff's sixteenth section marked MERGED, its closing line 0559 /
  1.0.312). ADR-0558's "Ships" line and an amendment recorded the merge; the audit register and the repair plan said
  v1.0.312.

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

**Re-measured at the merges** (#748's three changed test files run against a complete copy of each `main`, the import
path asserted): `main` @ `5b907599` and `main` @ `34fdf5a4` each give **419 failed, 170 passed, 8 xfailed** — the same
failing set as `bb33bd23`'s, #748's own record below (#745, #749, #747 and #746 change no MSPDI decoding); on the
merged tree **589 passed, 8 xfailed**. The first merge wrote 427 / 162 / 8 here: its copy of `main` held `src/`
without `tools/mpxj`, so nine converter tests of `test_import_path_hardening.py` failed for want of the converter,
and the source census `test_every_route_to_the_text_api_decodes_with_the_one_decoder`, run from the merged worktree,
read the merged source by path and passed. Its verifier found it; a `src/`-only copy reproduces 427 / 162 / 8 exactly.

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

Before the merges, by #748's own session on its own tree:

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

After the first merge, on its tree (`7a9f62ee`):

- **Red on `main` @ `5b907599`**: the paragraph "Re-measured at the merges" above (corrected at the second merge).
- **The parse cache**: `engine_version()` moves from `main`'s `2f1a5e9b820daf93` to `e6a619d0c261e892`, so no parse
  made by `main`'s importers is served.
- **Rebuilt**: the wheel `schedule_forensics-1.0.312-py3-none-any.whl` (2,185,637 bytes) and the nine installers, each
  embedding it and pinning MPXJ `163d1942…`; against `main`'s nine, only the version strings and the payload differ.
- **The gate**: `ruff check .` 0 (ruff 0.16.10 and 0.16.9: all checks passed) · `ruff format --check .` 0 (1,478 files) ·
  `python -m mypy src/` 0 (190 source files) · `bandit -q -r src` 0 · `node --check` one file at a time: 69 files,
  0 failed · `python -m pytest -q -p no:cacheprovider`, one process on Python 3.13.18 with Playwright installed (so
  the browser tests ran, which CI's `test` jobs skip), on that tree with its documents drafted: **5 failed, 9,389
  passed, 6 skipped, 107 xfailed** (1:20:42). The 5 fail the same against `main` @ `5b907599`'s source in the same
  container: `tests/reports/test_pdf_export.py`'s two `pdfdetach` tests (`/usr/local/bin/pdfdetach` there is a shell
  stand-in), `tests/web/test_onepager_caption_browser.py`'s `[3]` and `[40]` (the caption box starts 0.52 px above
  the last band's bottom edge) and `tests/web/test_r10_performance_contract.py`'s `[jarvis]` (`assert 2 == 1`); those
  test files and `web/static/` are byte-identical to `main`'s. `python -m pytest -m parity`: 280 passed (7:59). The
  CUI guard as CI runs it — the hook over `5b907599`..that tree, 25 paths — exit 0; its self-test refused a staged
  `.mpp`. After those lines were written: the state-document, standing-rule, audit and guard tests 192 passed, 28
  xfailed; a scratch check of those documents' shape (not committed) 30 of 30, each of its eight mutants red by
  name.

After the second merge, on this tree:

- **Red on `main` @ `34fdf5a4`**: the paragraph "Re-measured at the merges" above.
- **The parse cache**: `engine_version()` moves from `main`'s `6dbe90141187d847` to `ac98fc6f0119ff30`, so no parse
  made by `main`'s importers is served.
- **Rebuilt**: the wheel `schedule_forensics-1.0.313-py3-none-any.whl` (2,187,550 bytes) and the nine installers,
  each embedding it and pinning MPXJ `163d1942…`; against `main`'s nine, only the version strings and the payload
  differ.
- **The gate** (the files this merge touches; CI runs the whole suite): `ruff check .` 0 (ruff 0.16.9 and 0.16.10: all checks passed) · `ruff format --check .` 0 (1,480 files) ·
  `python -m mypy src/` 0 (190 source files) · `bandit -q -r src` 0 · one `python -m pytest -q -p no:cacheprovider`
  process (Python 3.13.18), with these documents drafted, over `tests/importers/`,
  `tests/audit/test_audit_20260923_imp.py`, `tests/test_state_docs.py`, `tests/test_standing_rules.py`,
  `tests/installer/` and `tests/guards/test_precommit_blocklist.py`: **1,689 passed, 10 xfailed**, none skipped
  (the MPXJ pin's tree-equality leg ran) · `build_lodestar.py --check`: current (1,275,244 bytes).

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
6. **An 8-bit MSPDI document under a `.mpp` or `.mpt` name can still be read garbled — measured at both merges.** Such
   bytes go to MPXJ's own reader; only the converter's UTF-8 output reaches `decode_mspdi_bytes`, and MPXJ has already
   put U+FFFD in it. A minimal document whose task is 'Café façade', in windows-1252 (declared or not) or ISO-8859-1
   (declared), loads as 'Caf� fa�ade' through the file door and the upload door, and so does a fuller one (a tracked
   MSPDI fixture so renamed) when undeclared; declaring windows-1252 or ISO-8859-1, that fuller document is refused by
   MPXJ ("could not recognize the file") — which way a declared file goes depends on the document. The same bytes
   named `.xml` are refused by name. Pre-existing: `main` @ `34fdf5a4` reads the three minimal documents garbled under
   every name, so this pull request mends `.xml` / `.mspdi` and leaves the native names as they were. ADR-0558's "No
   byte sequence the product accepts can produce a name that differs from the file's text" holds only under the MSPDI
   names (its amendment says so). It is the shape #749 closed for XER, and ADR-0559 lists the parse cache's key for it
   as found, not fixed. Its own pull request, red first.
7. **#749's open rulings for the operator** (its section, now the archive's second, holds them in full): a tab inside a
   field of a row whose last values are empty, a file with no `%E` and short rows, both 8-bit readings, whitespace and
   blank-name fallbacks; and its five found-not-fixed figure defects, each its own pull request.

## Traps this session paid for

- **The ADR/version numbers moved under the work**: 0556/1.0.308 were free at 06:30Z and taken by #746 (and
  0557/1.0.309 by #745) before the close-out — re-list open PRs immediately before committing the state docs.
- **A forced WIP snapshot merges as-is**: #744's handoff kept `@@GATE@@`. Grep the placeholders before pushing.
- **`str` into `pyexpat` is not "decoded"**: expat re-sniffs a `str` whose UTF-8 has a `00` in its first two bytes.
- The Write tool turns `\uXXXX` escapes into literal characters (one became an invisible U+FEFF in a test) —
  write escapes through a script.
- **At the first merge (the coordinating session's agent):** mid-merge, `git ls-files` lists each unmerged path once
  per stage, so the CUI census test `test_the_full_detector_stack_finds_nothing_in_the_repos_own_tree` counted 1,698
  paths for 1,670 tracked files (14 conflicted paths, two extra stages each) against the 1,671 it staged — the 1,670
  files and its canary — an artifact of the half-done merge, green once every conflict was staged. Run a census on a
  fully staged tree. Two open pull requests held the same version at once (#746 and this one, 1.0.312): the merge
  order decides, and the second renumbers — this one did, at the second merge. `python -m build` was not installed in
  that container (`pip install build`).
- **At the second merge:** a measurement against a copy of `main` is only as good as the copy — a `src/`-only copy
  failed nine converter tests for want of `tools/mpxj`, a source census run beside it read the merged tree, and the
  wrong figure reached three documents before the independent verifier re-ran it in complete trees. Copy the whole
  tree (`git archive`) and assert the import path. A sentence about what MPXJ does with a file was measured on one
  minimal document; a fuller one went the other way — measure such a sentence on more than one document. And both
  branches named their kickoff section the seventeenth: an ordinal is a number like any other, and the later to land
  renumbers it.

## Next

The merge coordinator merges this pull request once its checks pass on a head up to date with `main`. Its queue, as
the coordinator recorded it on 2026-12-04 (17:03Z): #746 (merged), this one, #751 (needs #746; at its own merge it takes
1.0.314 and ADR-0562), then #752 and #753 as each says it is ready, #750 (it waits on the operator's Windows run), and
#738 last. The coordinator also recorded the operator's ruling of that afternoon: POLARIS winds down until LODESTAR
2.5.0 ships — the open pull requests finish, nothing new starts — so item 6's pull request and the other
carried-forward items wait. `main`'s installer-smoke red on `34fdf5a4` (above) is the coordinator's to settle before
this pull request's own installer-smoke run is read. The operator's rulings in item 7 above stand. Then the
campaign's queue, as the archived 2026-10-01 handoff and `docs/STATE/AUDIT-2026-09-23.md` hold it.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
