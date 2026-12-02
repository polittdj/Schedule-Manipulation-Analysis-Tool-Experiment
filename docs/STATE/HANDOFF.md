# Handoff — 2026-12-02 (the schedule import path, hardened: a parser-level DTD guard behind the keyword test, the converter only where the operator put it, the JVM in a private folder, undecodable output an `ImporterError`; and the license metadata a PEP 639 SPDX expression — ADR-0550 + ADR-0551 · **v1.0.302**)

> **A security-hardening session, outside the AUDIT-2026-09-23 campaign.** Branch `claude/happy-dirac-ni70ma` from
> `main` @ `78685917` (#737). The campaign's open disclosures (A0923-CPM-048 / 049 / 050 / 051, A0923-CPM-040's
> demo instance, A0923-IMP-005 and A0923-DOC-003 strict-xfail) are carried UNCHANGED in the archived 2026-10-01
> handoff and `docs/STATE/AUDIT-2026-09-23.md`; this session touched none.

STATUS (current) — **a draft pull request from `claude/happy-dirac-ni70ma`** (find it by that branch name); the
OPERATOR merges. Highest ADR on disk **0551** — #739 (ADR-0547–0549) merged to `main` as `7b05064a` while this was in CI, and this branch re-merged `origin/main` @ `7b05064a` (the state documents merged by their conventions; no `src` overlap). Version **1.0.302** (the wheel and the nine installers rebuilt
once, after the last `src` edit); LODESTAR **2.2.1** — not rebuilt, no member changed (`--check`: current,
1,227,632 bytes). Whether any of this is on `main` is read off `main`'s TREE, never off this sentence.
QC-1 / QC-2 / QC-3 bind every session.

**Owed by the last handoff, now recorded (read through the API 2026-12-02):** #737 squash-merged 2026-12-01
18:58:02Z as `78685917`; its tree `164fd2da` is identical to its head `73e85d77`; `main`'s own run for it, CI
#2064 (46720873372), concluded **success**; #2062 (46691343237, for `aaea250e`) and installer-smoke #860:
**success**.

## What this pull request does (the operator's brief of 2026-12-02: four findings of #738's attack agents)

All four reproduced red on a pristine worktree of `main` before any edit (ADR-0550 has the tables):

| # | defect on `main` | measured | fix |
| --- | --- | --- | --- |
| 1 | the DTD/entity check was a substring search on text decoded as UTF-8 | a UTF-16 file without a mark: `project_title == "EXPANDED BY THE ENTITY"`, via `parse_mspdi_text`, `parse_mspdi` and the web upload | expat's own document-type callback, BEHIND the kept keyword test (stops expat at byte 33; tree identical to `ET.fromstring` on all 35 tracked XML; faster) |
| 2 | `_mpxj_home` took `tools/mpxj` from ANY enclosing folder | a planted marker `MpxjToMspdi.class` RAN with the schedule's path | only `SF_MPXJ_HOME`, a checkout's `tools/mpxj`, `<root>/tools/mpxj` beside the installer's venv; an undocumented one refused by name; POSIX: refused if another user can change it |
| 3 | MPXJ's working copy went to the system temp folder | strace: `/tmp/mpxj<n>.dat`, a byte copy, LEFT on a refusal (one-shot and batch) and on a timeout kill | `-Djava.io.tmpdir` + `cwd` = a private dir, removed; `_JAVA_OPTIONS` naming the tmpdir (it outranks the command line — measured) turns `.mpp` off |
| 4 | undecodable JVM output | `UnicodeDecodeError` out of `parse_mpp`; the batch reader thread died | decoding with replacement (the batch pipe binary); a timeout says "did not finish", not "failed to start" |

Plus **ADR-0551** (the operator's mid-session request): `project.license` is `"LicenseRef-Proprietary"` with
`license-files = ["LICENSE"]` (setuptools deprecated the table; builds stop after 2027-02-18); the build floor is
`setuptools>=77.0.1` — measured: 77.0.1 builds it, 76.1.0 refuses it. Same license, same LICENSE in the wheel.

## Verification (this session, measured)

- **Red first:** the new module `tests/importers/test_import_path_hardening.py` (91 tests) on `main`'s `src`:
  **47 failed, 44 passed**, each red for its docstring's reason; `tests/test_packaging_license.py`: 2 of 2 red.
- **Mutation:** 34 single edits, **32 killed by named tests**; `buffer_text` off is equivalent, the wait after a
  kill is Windows-only — both by design. Two first SURVIVED because CPython's refcounting ran
  `TemporaryDirectory`'s finalizer: the tests were proving the garbage collector; the fixture now keeps the
  objects alive and both are killed.
- **Compose with #738** (`8d37378b`, it moved during this work): 952 passed alone → 1,043 = 952 + 91 with this
  patch, exactly **2 red by design** — `test_red_control_the_products_substring_test_lets_utf16_through`, both
  parameters. The first draft (keyword test removed) turned 2 MORE red: #738's lead ruled (G14) that LODESTAR
  refuses exactly what POLARIS refuses, keyword test included — the keyword test stays.
- **The deployed install:** a smoke install of the rebuilt tier-1 installer passes the new
  `tools/installer/check_deployed_mpp.py` (exit 0: converter found beside the venv, `Hard_File.mpp` 142 tasks,
  nothing left in `/tmp`); `main`'s 1.0.301 installer FAILS it (exit 1: `/tmp/mpxj…dat` left). CI's
  installer-smoke now runs it on windows-latest and ubuntu-latest.
- **The gate:** statics on the final tree — `ruff check .` (0.16.10, run as `python -m ruff`; a stale 0.16.9 shadows it on PATH) exit 0, `ruff format --check .` 1,454 files, `mypy` strict 190 files, `bandit` exit 0, `node --check` 69 of 69. The whole suite on a frozen snapshot of the final code (taken before the state documents and the ADR renumbering): **7,309 passed · 6 failed · 485 skipped · 104 xfailed** (27:57). The 6: three `test_state_docs` (the snapshot predates these documents — green on the final tree), A0923-DOC-014 (the kickoff prompt's "Highest ADR … Version …" sentence — updated, green), and the two `pdfdetach` tests (this container's shim — identical on pristine `main`). On the final tree: the importer, installer, state-document, license and doc-audit tests green (555 passed; 6 passed and the campaign's 16 strict xfails). **Parity:** 271 passed, 33 skipped — every skip a browser module the marker collects, none in the parity paths (the SRA oracle converts through the real MPXJ and the changed `mpp_mpxj.py`) — exit 0 (5:56). CI's run on the final head is the verdict.

## For the operator, and for #738's session

- **#738 must retire or re-pin its red control** (`tests/reports/test_schedule_read.py`, both parameters) by name
  — it pins the defect this fixes — and take the next free ADR number (#739 took 0547–0549 and is merged; this one 0550–0551).
- **Queued, not done here** (suggested-task cards): the SAME UTF-16 bypass in `reports/pptx_read.py` and
  `reports/xlsx_read.py` — WITH a byte-order mark too, verified, and `xlsx_read` is reachable from POLARIS's
  risk-register upload; not fixed here because both are `LODESTAR.pyz` members and #738 rebuilds the archive.
- **Carried from ADR-0545, still yours to rule on:** F1–F6, the header price, R3, the D8 list; ADR-0546's
  "byte for byte" wording.

## Open · UNVERIFIED · deferred

- **Windows, measured by CI:** CI's installer-smoke on `f88d9771` MEASURED the Windows half on windows-latest: the deployed module under `venv\Lib\site-packages` found `D:\a\_temp\SFOneFile\tools\mpxj`, converted `Hard_File.mpp` (142 tasks, Java 21) and left no MPXJ copy in `%TEMP%` after a refusal (the private folder removed after the JVM exited); the Linux leg did the same on Python 3.14 / Java 25.
- **UNVERIFIED:** the wait after a kill (Windows file locks), the "any user may create `C:\tools`" premise;
  macOS; expat other than 2.6.1 / 2.9.0; heap dumps turned on by the environment.
- **Open:** a UTF-16 MSPDI WITH a byte-order mark is refused as malformed (before and after — a reading change,
  not hardening). The ADRs list the rest.
- **Carried unchanged:** ADR-0545's open items; ADR-0543's ruling; ADR-0544's deferred list; the campaign.

## Traps this session paid for, by name

- **The brief's "repo pins this" was another PR's branch.** `git show origin/main:<path>` before quoting a test.
- **A cleanup test proved the garbage collector.** Keep the object alive, or the finalizer passes for your code.
- **A fallback path is a search.** Restricting the walk left the not-found fallback existence-checked — plantable.
- **`errors="replace"` on a text pipe also rewrites the WRITER.** It would have mangled a path; go binary.
- **The other PR moved mid-session.** Recompose against its CURRENT head, and measure its baseline there too.
- **A hand-computed expectation was wrong** (column 17 vs 18). Take expected values from the pristine product.
- **A stale ruff shadows CI's on PATH** (0.16.9 before 0.16.10): `python -m ruff`.
- **The installer build refuses a shallow clone** (`mpxj_ref` at the graft): `git fetch --unshallow`.

## Next

1. Steward the pull request to green on its FINAL head — ELEVEN checks since #739 added `lodestar on Python 3.10`
   ×3 to `ci.yml` (and to `check`'s needs): `test` ×2, `floor`, `browser`, `cui-guard`, the three 3.10 jobs, `check`,
   and installer-smoke `linux` + `windows` (this pull request touches the installers). The OPERATOR
   merges. Then record its squash SHA, the tree comparison and `main`'s run for it in the next work commit.
2. The audit campaign is where the kickoff prompt's resume line says (default next lane: WP-MET).

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
