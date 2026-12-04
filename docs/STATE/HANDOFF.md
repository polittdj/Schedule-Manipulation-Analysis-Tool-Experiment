# Handoff — 2026-12-04 (an MSPDI file's text is established from its bytes or refused by name: UTF-16 without a byte-order mark came back garbled, 'Café' → 'Caf뿯½', and so did every Latin-1 / windows-1252 file — ADR-0558, A0923-IMP-004 closed, v1.0.310)

> **A Law-2 fix that also closes one audit finding.** The operator's brief (2026-12-04): make the product's MSPDI
> importer never show a garbled name — a UTF-16 file without a byte-order mark is read correctly or refused by
> name — on the testimony of a read-only mapping agent working on #738. Reproduced on `main` @ `bb33bd23` before any
> edit; it closes **A0923-IMP-004** (repair unit **U11**) on the way. Branch `claude/kind-dirac-rfs1tm`, one draft
> pull request, **ADR-0558**, **v1.0.310**.

## Numbering — three open pull requests claimed numbers while this ran

| PR | ADR | version | what |
| --- | --- | --- | --- |
| #746 (`claude/friendly-franklin-gxzcls`) | 0556 | 1.0.308 | the product's Java lookup looks only in folders named by an absolute path |
| #745 (`claude/intelligent-mayer-4pee22`) | 0557 | 1.0.309 | the XER decoder establishes the encoding or refuses by name (the same defect class in XER) |
| this one | **0558** | **1.0.310** | MSPDI text encoding |
| #738 (`claude/nice-fermi-vwsjau`, WIP) | — (tree at 0555) | 1.0.307 | LODESTAR 2.5.0 |
| #747 (`claude/modest-bell-r39bw3`) | — (tree at 0555) | 1.0.307 | documents only: corrects #744's record |

All four rotate this file: whichever merges second resolves the HANDOFF / archive / SESSION-LOG conflicts and
rebuilds the installers. No source file overlaps with #745; #746's `importers/mpp_mpxj.py` hunks (`main`'s lines
37–184, 561–567, 723–730) are far from this PR's two lines (70, 1092).

## Merged since the last handoff (read through the API)

**#744** (ADR-0555, LODESTAR 2.4.0, v1.0.307) — squash-merged by the operator 2026-12-04 03:51:43Z as `bb33bd23`;
its squash tree `86161b14` is identical to its head `2067c991`'s; 11/11 checks green on the head; `main`'s CI #2096
and installer-smoke #876 for `bb33bd23` green. **Its handoff section (now the archive's newest) was a forced WIP
snapshot:** it still says "draft pull request #744" and holds an unfilled `@@GATE@@` marker. Archived verbatim.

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

- Red first, re-run by the lead: the three changed test files on pristine `bb33bd23` **419 failed, 170 passed, 8
  xfailed**; on this branch **589 passed, 8 xfailed** (3.13.18; 3.11.18 / expat 2.6.1 the same). The product-route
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

## Deliberately not fixed — carried forward

1. **JSON divergence** (U11 asked to decide or record): the Save-format file path decodes with `errors="replace"`
   (`importers/json_schedule.py:113`); the upload decodes strictly but lets `UnicodeDecodeError` escape unnamed.
   Its own pull request, red first.
2. **XER** — #745 (ADR-0557) carries the same class.
3. **Declared single-byte encodings** (windows-1252, …) are refused by name, not decoded — ADR-0558 option (C),
   reopenable by a future ADR if an operator file needs it. UNVERIFIED: whether any operator export declares one.
4. **#738's G14** (LODESTAR refuses exactly what the importer refuses) must mirror ADR-0558's contract.
5. The views sidecar's strict read in `parse_mpp` lets a `UnicodeDecodeError` escape (our own converter writes it).

## Traps this session paid for

- **The ADR/version numbers moved under the work**: 0556/1.0.308 were free at 06:30Z and taken by #746 (and
  0557/1.0.309 by #745) before the close-out — re-list open PRs immediately before committing the state docs.
- **A forced WIP snapshot merges as-is**: #744's handoff kept `@@GATE@@`. Grep the placeholders before pushing.
- **`str` into `pyexpat` is not "decoded"**: expat re-sniffs a `str` whose UTF-8 has a `00` in its first two bytes.
- The Write tool turns `\uXXXX` escapes into literal characters (one became an invisible U+FEFF in a test) —
  write escapes through a script.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
