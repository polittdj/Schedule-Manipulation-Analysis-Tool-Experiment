# ADR-0546 — What LibreOffice does to a deck is said BY VERSION: "LibreOffice's export … drops the alt text" was the measurement of 24.2 said as if it were LibreOffice, and 26.2 keeps it — one sentence in the studio and the README, held to the two versions the interop pin measured; LODESTAR 2.2.1

**Status:** Accepted · **Date:** 2026-12-01 · **Extends:** ADR-0545 (LODESTAR 2.2) and ADR-0544 (the slide's
record and its carriers) · **Closes:** ADR-0545's open item 18 · **Ships:** v1.0.301 · LODESTAR **2.2.1**
(`lodestar/LODESTAR.pyz`, 54 members, 1,227,632 bytes) · **Operator ruling (2026-12-01):** the archive's bytes
changed, so LODESTAR's own version moves

## Context — the sentence, and what was measured before it was touched

ADR-0545 logged, as open item 18, a sentence it did not edit because it lives in `src`: the studio's Restore
help said "LibreOffice's export keeps the record and drops the alt text" and `lodestar/README.md` said it "was
measured keeping the record and dropping the alt text". That was the measurement of LibreOffice 24.2, the one
version measured when it was written. On 2026-12-01 CI's runner image had moved to Ubuntu 26.04 and LibreOffice
26.2, which keeps both. The behaviour pin (`tests/reports/test_pptx_libreoffice_interop.py`) was re-derived by
version in ADR-0545; the sentence a user reads was not.

Nothing here was taken from the handoff. Every row was re-read from the job's own log or re-measured:

| LibreOffice | where and when | the record (custom XML part) | the alt text on the shapes |
| --- | --- | --- | --- |
| 24.2.7 (`4:24.2.7-0ubuntu0.24.04.6`, image `ubuntu24/20260927.320`) | CI run 36895548857 (#2047), 2026-10-01 | not asserted by that version of the test | **dropped** — `set()` where 5 item records were written |
| 24.2.7.2 (the build container) | this session, on a Timeline and a Compare deck made by the product's own export | **kept**, byte for byte | **dropped** — 0 of 5 and 0 of 9 item records, the Title's too; no `descr` attribute is left in the slide part |
| 26.2.7.3 (`4:26.2.7.3-0ubuntu0.26.04.1`, image `ubuntu26/20261122.9`) | CI run 46635517998 (#2057), 2026-12-01, head `f2a5cd5d` | **kept** (the assertion on its bytes passed) | **kept** — `{'payload': True, 'settings': True, 'items': 5}` against the old pin `deck.items == []` |
| 26.2.7.3 | CI run 46641128114 (#2058), the green head `74ecd144` of #735 | **kept**, byte for byte | **kept** — 5 of 5, each equal to the record as written (`5 passed`, nothing skipped) |
| 26.2.7.3 | CI run 46656776177 (#2059), `main` @ `88fd0cf8` | **kept**, byte for byte | **kept** — the same module, `5 passed` |

**Restore is unaffected on either version, measured and not only read.** On 24.2.7.2 a restore of the re-saved
deck equals a restore of the deck as written and equals the session that was exported — 12 of 12 session
fields, both pages, the logic links included. The order (`web/onepager_actions.restore_export`: the record
first, the shapes only when there is none) was tested by tampering: one task renamed inside the item shapes' alt
text with the record intact changes nothing; the same tamper with the record stripped is what comes back, under
the sentence "Rebuilt from the deck's shapes". A 26.2 re-save hands that function the same record bytes (CI
asserts them equal), so it restores the same slide — a deduction from two measured facts, not a run (UNVERIFIED,
below).

**Where the sentence stood.** Two user-facing homes and no more: the studio's `_restore_section` (rendered on
all four studio renders — Timeline and Compare, empty and loaded) and `lodestar/README.md`. No translation
entry, no script copy, nothing in `docs/USER-GUIDE.md`; Polaris² has no Restore help.

## Decision

1. **One sentence, and every clause of it names a version:** "LibreOffice's export, measured in versions 24.2
   and 26.2, kept the record in both; 24.2 dropped the alt text and 26.2 kept it". "Keeps the record" got its
   versions too: an unversioned "LibreOffice keeps the record" is the defect this ADR closes, said of the other
   carrier.
2. **One home.** The studio renders `web/lodestar_studio.LIBREOFFICE_MEASURED` (beside `POWERPOINT_VERIFIED`,
   with the runs and dates in its comment); the README carries the same words, and a test holds it to them. In
   2.2.0 the two had already drifted apart in wording.
3. **The copy is tied to the measurement.** `tests/lodestar/test_lodestar_surface_uid.py` builds the expected
   sentence from the interop module's own two pins (`_ALT_TEXT_DROPPED_UP_TO`, `_ALT_TEXT_KEPT_FROM`), read at
   call time, and checks each version the program names against that module's rule
   (`_resave_keeps_alt_text`). A later session that measures another LibreOffice and moves a bound turns the
   sentence red by the place it stands — the link item 18 lacked: the pin was re-derived and nothing told the
   sentence.
4. **A census, not a phrase list.** The same module finds everything the studio and the README say of
   LibreOffice and requires each run to BE the measured sentence: five places, once each, nothing else.
5. **LODESTAR 2.2.1** (operator ruling, asked before packaging). The task named only the package version; the
   record says every release that changed the archive moved LODESTAR's own number (1.0.1 and 1.0.2 were patch
   releases), and two different files must not both answer "LODESTAR 2.2.0". `web/lodestar_shell.VERSION`,
   the README's last line and the three pins that named 2.2.0 moved together, red first.
6. **Three developer docstrings beside the sentence were false and are corrected** — words only; the code of
   both modules is AST-identical with docstrings stripped, and both keep their line counts.
   `reports/pptx.py` said the alt text "is a property every editor keeps" and that LibreOffice was "UNVERIFIED
   here, no Impress in this container"; its `_cnv` called `descr` "the attribute every editor keeps";
   `reports/pptx_read.py` said LibreOffice's behaviour "is UNVERIFIED in this container". The measurement
   refutes the first and third, and the container has had Impress since ADR-0545's session. They now state the
   measurement and name the test that makes it.

## QC-3 — the plan's assumptions, attacked before the first edit

| # | Assumption (from the task, the handoff or the plan) | Attack | Verdict |
| --- | --- | --- | --- |
| A1 | 24.2 drops the alt text and keeps the record | run it: the container's 24.2.7.2 on the product's own exports; read run 36895548857's log | **held**, and widened: the Title's alt text goes too |
| A2 | 26.2 keeps both, 5 of 5 equal as written | read the logs of runs 46635517998, 46641128114 and `main`'s 46656776177 | **held** — three runs |
| A3 | restore reads the record first, so it is unaffected | tamper the alt text with the record intact, then with it stripped; compare three restores field by field | **held**, measured on 24.2; a deduction for 26.2 |
| A4 | the test module has "three assertions on these sentences" | read them | **FELL as stated** — two assertions and one MUTANT (the 2.1 fine print, quoted faithfully: checked against `64643f37`). The mutant keeps 2.1's words and gained an assertion: the census names its four pages |
| A5 | the sentence stands in two places | `git grep` over tracked text, the catalog, the scripts, the user guide; the corpus per render | **held** for user-facing copy; **FELL** for "one sentence": three docstrings said the pre-measurement guess as fact (decision 6) |
| A6 | only the package version moves | the archive's history: every commit that changed it after the first pair moved `VERSION` | **FELL** — put to the operator, who ruled 2.2.1 |
| A7 | the new twins fail "on a missing name" on the old tree | ran them there | **FELL for two of three** — the README twin and the moved-measurement twin fail by value; the module's docstring says what was observed, not what was predicted |
| A8 | a constant typed twice (program and test) proves the versions are right | consistent mutant: program, README and the test's template all swapped (26.2 dropped, 24.2 kept) | **refuted as sufficient** — only the check against the interop rule goes red (`_resave_keeps_alt_text((26, 2))` is True); that check is why it is there |
| A9 | no line-keyed pin reads the three `src` files | the ledgers and every test that names them | **held** — `round_site_ledger.tsv` keys `reports/pptx.py` on the expression |

## Verification

* **Red first, on the wording `main` shipped** (`88fd0cf8`), the whole module, no filter: **6 failed, 20
  passed**. By value: the in-place assertion on the studio's sentence; the census (five places named); the 2.1
  mutant's new assertion (five places named for four); the README twin (0 for 1); the moved-measurement twin.
  On a missing name: the studio twin. With the studio alone reworded the in-place failure moves to the README's
  assertion and the census names the README alone; with the README alone reworded, 5 failed and 21 passed (the
  2.1 mutant passes: it replaces the studio's section whole). Reworded in both: **26 passed**.
* **The version pins:** 2 failed, 29 passed against `VERSION` 2.2.0 (two modules); 31 passed at 2.2.1.
* **Mutants, each red by name and restored from a scratch copy verified byte-identical:** the 2.2.0 sentence
  back in the studio (four pages named), in the README (named), a moved bound (five places named), and the
  consistent swap of A8.
* **Rendered, not read:** the SHIPPED archive started as the operator starts it, both studio pages opened in
  Chromium at 1440 and 1024 px. The Restore fine print says the sentence, wraps to 11 lines inside its section
  with no horizontal overflow, raises no page error, and the launch page says LODESTAR 2.2.1. One screenshot was
  looked at.
* **The archive:** exactly four members differ from 2.2.0's — `web/lodestar_studio.py`, `web/lodestar_shell.py`,
  `reports/pptx.py`, `reports/pptx_read.py`; 54 members before and after; `build_lodestar.py --check` current.
* **The gate:** statics on the final tree (the work commit `b5f393ec` plus these documents): `ruff check .` 0;
  `ruff format --check .` 0 (1,450 files); `mypy src/` 0 (190 files); `bandit -q -r src` exit 0; `node --check`
  69 / 69, each file. Tests in seven chunks, one process at a time, nothing deselected — a SUM: **2,989 tests =
  2,874 passed · 4 failed · 5 skipped · 106 xfailed**: the top-level modules 162 passed; `tests/installer` 75
  passed (after the rebuild); `tests/lodestar` 434 passed; `tests/guards` 412 passed, 2 skipped; `tests/audit`
  22 passed, 106 xfailed; `tests/reports` 1,321 passed, 2 failed; the 20 `tests/web` modules that read the
  edited files or the One-Pager pages 448 passed, 2 failed, 3 skipped. The four reds are the container's, each
  re-run on a pristine worktree of `main` @ `88fd0cf8` in the same container and failing identically: the two
  `pdfdetach` tests (a shim that quotes names) and `test_onepager_caption_browser` [3] / [40] (container fonts;
  CI's `browser` job runs that module, and it passed on `main` in run #2059). The same directories on that
  pristine worktree before any edit: `tests/lodestar` 430 passed, `tests/installer` 75, `tests/guards` 412 and
  2 skipped, `tests/audit` 22 and 106 xfailed, `tests/reports` 1,321 and 2 failed — the only movement is the
  four new tests. NOT measured before the push: the rest of the suite, the parity marker, the coverage gates,
  pip-audit, Python 3.11, the `floor` job, the installer smoke and the LibreOffice step on 26.2 — this pull
  request's own CI run is the verdict on those.

## Deliberately NOT done

* **ADR-0544, the archived handoffs, the session log and ADR-0545 are not rewritten.** They say "LibreOffice
  24.2" where they describe the measurement, and that is still true; item 18 stays in ADR-0545 as it was logged,
  and this ADR closes it.
* **The interop module is unchanged.** It does not pin the TITLE shape's alt text: 24.2 drops it (measured
  here), 26.2's first log shows `'settings': True`, and neither is asserted. The fallback needs the item
  records, which are pinned; the Title's settings are optional to it (`deck.settings or {}`).
* **No end-to-end restore was added to CI's LibreOffice step.** It would make A3's 26.2 half a run instead of a
  deduction; it is a change to a module this work did not need to touch, and is recorded as open.
* **The generator literal "LODESTAR 2.2.0" in four `tests/reports` modules stays.** It is a label those tests
  pass in, not the program's version, and changing it would move pinned digests for no claim.
* **The mutant's 2.1 fine print still contains "drops the alt text".** It is a quotation of what 2.1 said.

## UNVERIFIED

* **A person's File ▸ Save As in LibreOffice.** Everything measured is LibreOffice headless
  (`--convert-to pptx`), in a build session and on CI. It is the same export filter; nobody watched the dialog.
* **Any LibreOffice version but 24.2 and 26.2.** The pin refuses the versions between them, and the sentence
  says "measured in versions 24.2 and 26.2", not "from" or "up to".
* **A restore of a deck re-saved by 26.2**, as a run (A3).
* Carried from ADR-0545 unchanged: real PowerPoint on a 2.2 deck, Acrobat, Windows and macOS, real Calibri.

## Consequences

* A user reading the Restore help is told what was measured and of which versions, and can tell a measurement
  from a promise. A user on a version nobody measured is told nothing false.
* The next change of CI's LibreOffice that moves the alt-text behaviour fails twice by name: the interop pin
  (the behaviour) and, once its bound is moved, the copy census (the sentence).
* Four `src` files changed (`web/lodestar_studio.py`, `web/lodestar_shell.py` — one character — and two
  docstring-only files); one test module gained four tests (22 → 26) and two re-derived pins, a second its
  version pin. The wheel and the nine installers were rebuilt LAST.
