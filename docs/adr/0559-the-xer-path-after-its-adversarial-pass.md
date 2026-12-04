# ADR-0559 — The XER path after its adversarial pass: a field's line separator, tab or line break, a column named twice, a doubled or contradicted byte-order mark, NUL padding after `%E`, an XER under a `.mpp`/`.mpt` name and a UTF-16/UTF-32 XER before the CUI guard are each read as the file states them or refused by name; and what ADR-0557 claimed that fell

**Status:** Accepted · **Date:** 2026-12-04 · **Amends:** ADR-0557 (its four decoder rules extended; eleven of its
claims corrected in a block at its head) · **Relates:** ADR-0558 (pull request #748 — MS Project XML's text from its
bytes, the twin the brief misnamed "ADR-0556"), ADR-0347 / ADR-0399 / ADR-0455 (the CUI guard), ADR-0293 (the
`.mpp` capability probe), ADR-0185 (the Activity-ID identity an MPXJ reading loses) · **Ships:** v1.0.311

## Context — "done" was attacked after it merged

ADR-0557's pull request (#745) went green on `bb6483e0` and was squash-merged as `676ee840` (tree `a7ec981c`, identical
to the head's). Its criterion — the operator's — is *no XER byte sequence the product accepts can produce a name that
differs from the file's text*, and under Law 2 a wrong figure is as bad. The session first found one more defect itself
(the line splitter, below), then sent four independent reviewers at the criterion — parser fidelity, decoder adversary,
tests and claims, entry points / cache / Law 1 — each required to show an executed reproduction. They returned **23
findings**; the lead re-proved every one acted on with its own probe before any code changed. Measured on `bb6483e0`
(the same tree as `676ee840`), both doors, every one **accepted**:

| # | Input | What the product did | Here |
| --- | --- | --- | --- |
| K1 | VT, FF, FS/GS/RS, NEL, U+2028 or U+2029 inside a field (UTF-8, UTF-16, and the C0 ones in Windows-1252) | `str.splitlines()` cut the row: the task read `Schematic`, its 80 h duration **0** | fixed |
| P0 | a tab inside a field; a column named twice in `%F`; a lone CR/LF inside a field | the row shifted or was cut — name `Schematic`, finish before start; every name read the duration column | fixed (one residual pinned, below) |
| D0 | two byte-order marks, or a mark and U+FEFF, or two marked exports joined | the second mark glued itself to the first `%T`: with `TASKPRED` first, 5 links → 0 | refused by name |
| D2 | a UTF-16/32 mark followed by a header in another layout | refused with the false "XER has no PROJECT table" | refused by name |
| D3 | NUL padding after the final `%E` | `main` @ `bb33bd23` read it exactly; ADR-0557 **began refusing** it ("encoding cannot be established" — false) | read as before |
| D4 | a decoded U+0000 | "at character 880" for a NUL at byte 883 | byte offset |
| E0 | an XER named `.mpp` / `.mpt` | MPXJ's universal reader took it: Windows-1252 assumed, U+FFFD substituted, **8 tasks for 5** (the WBS rows became summary tasks), no logic links, MPXJ's UniqueIDs instead of the Activity-ID identity — and the parse cache, keyed by the bytes alone, then served that reading to the same bytes named `.xer` | read by the XER importer |
| E2 | a UTF-16/UTF-32 XER staged as `notes.txt` or with no extension | the CUI pre-commit guard (and CI's `cui-guard`) let it commit | blocked |

## Decision

5. **A record ends at CR LF, LF or CR, and nowhere else** (`_XER_LINE_END`) — the universal newlines; the eight other
   characters `str.splitlines()` ends a line at are field text.
6. **A row is read only under the columns it has.** In `_parse_tables`: a `%R` with any non-empty value beyond its
   table's `%F` names is refused, naming the table and the row; a `%F` naming a column twice is refused; after the first
   named `%T` and before `%E`, a line that is no record (its first token not `%T`/`%F`/`%R`/`%E`) is refused — the
   remainder of a field a line break cut. Lines before the first table (`ERMHDR`, `#` comments, orphan rows) are still
   ignored, blank lines still skipped, short rows still padded with `""` (pinned; an operator ruling, below).
7. **A U+FEFF where no mark can stand** — at the start of the decoded text or right after a CR or LF — is refused
   by name (a doubled or concatenated mark).
8. **A mark its header contradicts is refused by name** ("…'s byte-order mark says UTF-16-LE but its header is
   UTF-16-BE").
9. **A trailing run of NUL padding after the final `%E` record is outside the document** and is not read: 8-bit, when
   every NUL byte is in that run; wide, when the trailing U+0000 run follows a final `%E`. Any other NUL keeps its
   refusal.
10. **Every refusal names the file's byte offset**, the mark included — the U+0000 and U+FEFF refusals now as
    `start + len(text[:i].encode(codec))`.
11. **XER content under a native name is read by the XER importer.** `importers/loader.py::is_xer_content`: not an OLE2
    compound file, and — after any RUN of byte-order marks, each read in the decoder's order — beginning `ERMHDR` or
    `%T` in ASCII or a wide layout. `load_schedule` sends such a `.mpp`/`.mpt` path to `parse_xer`; the upload route
    re-routes such bytes to its `.xer` branch before the Java probe (so no Java is needed). A run, not one mark:
    MPXJ read an XER behind two, mixed and fifty marks (measured; StackOverflowError at 2,000).
12. **The CUI guard sees a wide XER.** The hook's python sniffer strips any one of the five marks and recognises
    `ERMHDR` (after whitespace in the same layout) in UTF-16-LE/BE and UTF-32-LE/BE, with the 8-bit case's reason string.
    `ERMHDR` stays the only XER signature; no new name is sniffed.

## QC-3 — what the plan assumed, and what fell

| Assumption | Outcome |
| --- | --- |
| "The decoder is the whole path" (ADR-0557's scope) | **Fell** — the splitter, the row builder, the `.mpp` door and the guard each broke the criterion past it |
| "Refuse non-empty values beyond the columns" catches every tab inside a field | **Fell** — a tab in a row whose last values are empty pushes only an empty value past the columns; the Permitting row would read `Permit`, remaining 960 → 2,400 min, MSO → ASAP, 40 % → 100 %. Kept as specified, pinned as a strict xfail; needs a ruling |
| "After one byte-order mark" decides XER content | **Fell** — MPXJ reads behind any run of marks |
| "A fixed head decides it" | **Fell** — a run has no length bound; the loader reads 24 bytes, or the whole file only when it begins with a mark |
| "MPXJ only gets the names wrong" | **Fell** — it produced another schedule (8 tasks for 5, no links, other UniqueIDs) |
| The upload re-route as the agent placed it | **Replaced** — moved beside `suffix = …` so it shares no line with ADR-0558's edits to the same function |
| The guard needs a new route for wide bytes | Survived the attack — `.txt`, `.json` and extension-less names already reach the python sniffer (an instrumented hook printed its argv) |

## Verification

* **Red first**, each module measured by the lead on `main`'s untouched source (`676ee840`): `test_xer_encoding.py`
  **180 failed / 131 passed / 2 xfailed** (the 131 are the guards on what must not change, among them the lead's 19
  identity and surrogate cases); `test_xer_under_an_mpp_name.py` **93 failed / 9 passed**; the guard module with the
  base hook **57 failed / 122 passed**. On the fix: **311 passed / 2 xfailed**, **102 passed**, **179 passed**.
* **Mutation, by name** (sandbox copies; every harness first required a clean "N passed" baseline): the decoder and
  parser rules, 37 of 37 killed; the native-name door, 23 of 23; the guard, 26 of 26; the line splitter, 5 of 5; the
  lead's re-placed upload re-route, killed by four door tests (44 more red). The reviewers' surviving mutants of
  ADR-0557's tests — a decoder that accepts surrogates (UTF-8 and UTF-32 routes), drops C0 controls, turns separators
  into spaces, normalises to NFC, or swaps the byte order — are now killed, the property test alone killing the swap,
  a decoder that accepts only `b""` and bare marks, and one that refuses every BOM-less wide and Windows-1252 file.
  Reversing the order the wide layouts are tried is an equivalent mutant (each header matches exactly one).
* **The property test now checks the route the bytes name**, worked out from the rules' text without the decoder, and
  counts routes only for non-empty bodies; its corpus draws on all 256 byte values.
* **Full gate:** ruff, ruff format, mypy --strict (190 source files), bandit and `node --check` exit 0; 8,901 tests collected. pytest on the code-final tree, measured before the documents were written: 8,294 passed, 531 skipped, 106 xfailed, 4 failed — the two state-document guards (`test_handoff_top_section_pins_the_current_pyproject_version` and DOC-014), red until this commit wrote the documents, and `tests/reports/test_pdf_export.py`'s `pdfdetach` pair, red identically on `main` in this container (a list-only `pdfdetach` wrapper) and skipped by CI. After the documents, `tests/test_state_docs.py`, `tests/test_standing_rules.py`, `tests/audit` and `tests/guards`: 527 passed, 4 skipped, 104 xfailed, 0 failed. Parity (`pytest -m parity`): 280 passed, 34 skipped.

## Deliberately NOT done — for the operator's ruling, or a later pull request

* **The tab-in-a-field residual** (QC-3 above): refuse a row with ANY value beyond its columns (a trailing tab would
  then refuse — whether P6 writes one is UNVERIFIED), or one wider than the other rows of its table.
* **Truncation and short rows** (P1): a file with no `%E` loads, and a row cut short reads its missing duration as 0 —
  two existing tests pin this as intended; requiring `%E` is the operator's call.
* **Both 8-bit readings are assumptions** (ADR-0557's amendment, item 1): a cp1251 or stray-byte UTF-8 file reads as
  Windows-1252, and a Windows-1252 file whose high bytes pair into UTF-8 reads as UTF-8. Refuse "mixed" files, or tell
  the analyst on the page — a ruling.
* **Leading/trailing whitespace** (`_g` strips every field, names included), **blank-name fallbacks** (a blank task
  name shows the Activity ID; a blank project short name the internal `proj_id`) — rulings.
* **Pre-existing figure defects found by the parser reviewer**, each with a reproduction in its report: calendar spans
  written `f|..|s|..` or in 12-hour form are ignored (a 6-day calendar with a holiday reads as Mon–Fri, the finish moves
  4 days); a multi-project XER keeps the project with the most tasks, ignoring `export_flag`; % complete reads
  `act_end_date`'s raw text while the dates go through `parse_datetime`; `outline_level` counts dots in the WBS path.
  Each wants its own pull request and ADR.
* **The parse cache's key ignores the importer** for formats other than XER (an MSPDI file named `.mpp` is the same
  shape); for XER bytes, decision 11 makes the importer the same whatever the name.
* Gaps the decoder work named and left: a UTF-16-LE mark before a UTF-32-BE header is byte-identical to a UTF-32-LE
  mark (still refused, not with decision 8's words); a wide mark before an 8-bit header is still "no PROJECT table";
  two exports joined WITHOUT marks read as the first (the parser stops at `%E`); a line break whose remainder begins
  with a tag cannot be told from a record.

## UNVERIFIED

Whether P6 ever writes a trailing tab, a short row, NUL padding, a raw tab or line break inside a field, or a doubled
mark — no real P6 export is in the repository. Every failure mode of these assumptions is a refusal by name, except the
pinned tab residual and the short-row padding, both named above.

## Consequences

* An accepted XER can no longer shift or cut a row, lose a table to a stray mark, or arrive through MPXJ's decoder under
  a native name; NUL padding after `%E` loads again; a wide XER cannot be committed under a renamed file.
* `engine_version()` moves (importers changed), so every cached parse is re-done.
* The operator's open rulings are listed once, here and in the handoff.
