# ADR-0557 — The XER decoder establishes the file's encoding from its bytes or refuses the file by name: UTF-16 without a byte-order mark and every UTF-32 were refused as "XER has no PROJECT table" (a false statement about the file), a Windows-1252 byte that code page leaves undefined was shown as U+FFFD, a NUL byte rode into a task name, and a UTF-8 byte-order mark ate a leading table

**Status:** Accepted · **Date:** 2026-12-04 · **Amends:** ADR-0026 (its "UTF-16 XER decodes via BOM sniff",
and the `cp1252` fallback with `errors="replace"`) · **Relates:** ADR-0556 (the same defect class in the MS
Project XML importer, branch `claude/kind-dirac-rfs1tm` — not on `main` and on no pushed branch when this was
written, so it could not be read; see *Deliberately NOT done*) · **Ships:** v1.0.309

> **Amended 2026-12-04 by ADR-0559 — read this block before the text below.** After this ADR merged (pull request
> #745, squash `676ee840`), four independent reviewers attacked its criterion with executable evidence, and the lead
> re-proved every finding acted on. These statements below did not survive; the text is kept as written, so the record
> shows what was claimed:
>
> 1. *"Where they do [establish the encoding] (a mark, a header NUL pattern, valid UTF-8) that is the file's text, full
>    stop."* — **False for valid UTF-8.** A genuine Windows-1252 export whose only high bytes pair into a valid UTF-8
>    sequence reads as UTF-8: `Install Ø½" water line` (`d8 bd`) shows `Install ؽ" water line`, `PAINT JOSÉ’S OFFICE`
>    (`c9 92`) shows `PAINT JOSɒS OFFICE`. Without a mark, BOTH 8-bit readings are assumptions; the residual runs in
>    both directions, and the operator's ruling covers both.
> 2. *"No accepted XER can … lose a table to a UTF-8 mark"* — **false for a doubled mark** (two marks, or a mark and
>    U+FEFF): the second glued itself to the first `%T` line and the table vanished (5 links → 0). Fixed by ADR-0559.
> 3. *"Every refusal names the file's own byte offset (the mark included)"* — **false for the U+0000 refusal**, which
>    gave a character index ("at character 880" for a NUL at byte 883). Fixed by ADR-0559.
> 4. *"ADR-0556 (the same defect class in the MS Project XML importer, branch `claude/kind-dirac-rfs1tm`)"* and "v1.0.308
>    left to it" — **the brief's premise, and wrong**: ADR-0556 is pull request #746's Java lookup (v1.0.308); the MS
>    Project XML twin is pull request #748, **ADR-0558** (v1.0.310), on that branch, pushed after this ADR was written.
>    The upload route's MS Project XML branch (`errors="replace"`) is ADR-0558's scope.
> 5. *"Four test modules build XER text inline"* — **eight**; the census read only each file's first 4 KB.
> 6. *"Every case through both doors"* — **80 of the 84**; the property, the 123-character test and the header test call
>    neither door, and the page test only the upload door.
> 7. *"Every failure was the predicted one"* — the header-uniqueness test failed with `AttributeError` (its constants did
>    not exist yet), a fourth kind.
> 8. *"Amends: ADR-0026 (… and the `cp1252` fallback with `errors="replace"`)"* — ADR-0026 records the BOM sniff only;
>    the fallback was the decoder's, never an ADR's.
> 9. The property test's oracle ("re-encodes under some candidate") **accepted a decoder that swapped the byte order**,
>    and its non-vacuity guard passed on a decoder that accepted only `b""` and bare marks. ADR-0559 makes it check the
>    route the bytes name, judged without the decoder.
> 10. *"A UTF-16 or UTF-32 XER now loads whether or not it carries a byte-order mark"* (and the handoff's "every UTF-32
>     now load[s]") — only one that begins `ERMHDR` or `%T`, as rule 2 says.
> 11. One re-run was reported as "557 passed" in three documents and "641 passed" in the pull request: two selections of
>     the same run (641 = 557 + this ADR's 84), and neither held "every LODESTAR test" (36 of 462).
>
> Beyond these corrections, ADR-0559 closes what the reviewers found ACCEPTED and wrong past the decoder: a field's line
> separator or tab, a stray line inside the tables, a column named twice, NUL padding after `%E` (which this ADR began to
> refuse — a regression), a mark contradicted by its header, an XER under a `.mpp`/`.mpt` name (read by MPXJ's own
> decoder), and a UTF-16/UTF-32 XER the CUI guard could not see.

## Context — the brief, re-proved

The operator's brief (testimony until re-measured): `decode_xer_bytes` in `importers/xer.py` tries a
BOM-tagged UTF-16 decode, then strict UTF-8, then `cp1252` with `errors="replace"`, so a UTF-16 XER **without**
a byte-order mark never reaches the UTF-16 branch; `decode_xer_bytes("%T\tTASK\n%R\tCafé Ω\n".encode(
"utf-16-le"))` returns text with a NUL after every character and the non-ASCII letters as cp1252 mojibake;
"under Law 2 a wrong name in a testimony context is a wrong figure".

**What re-measuring it showed.** The decoder output is exactly as the brief says. The premise that it
reaches the analyst as **a wrong name** did not survive: end to end, through `parse_xer` (the file path) and
`_parse_upload` (the upload route's `.xer` branch) alike, the parser finds no `%T` tag in NUL-laced text and the
product **refuses** the file — but with the reason "XER has no PROJECT table", which is false (the table is
there; the decoder is wrong). Wrong names **were** real, from three other inputs the brief did not list.
Measured on `main` @ `bb33bd23`, a real P6-shaped export (the tracked fixture from its `ERMHDR` line, one task
renamed), the same result through both doors in every row:

| Input bytes | `main` @ `bb33bd23` (both doors) | This ADR (both doors) |
| --- | --- | --- |
| UTF-16-LE, no mark | refused: "XER has no PROJECT table" | `Café Ω` |
| UTF-16-BE, no mark | refused: "XER has no PROJECT table" | `Café Ω` |
| UTF-16-LE, no mark, ASCII only | refused: "XER has no PROJECT table" | `Cafe` |
| UTF-16 with a mark (LE, BE) | `Café Ω` | `Café Ω` |
| UTF-16 with a mark, odd length | raw `UnicodeDecodeError` (not an `ImporterError`) | refused: "not valid UTF-16-LE at byte offset 3716 (truncated data)" |
| UTF-32-LE / BE, no mark | refused: "XER has no PROJECT table" | `Café Ω` |
| UTF-32-LE with a mark (`FF FE 00 00`) | refused: "XER has no PROJECT table" — the mark was taken for UTF-16-LE's, its first two bytes | `Café Ω` |
| UTF-32-BE with a mark | refused: "XER has no PROJECT table" | `Café Ω` |
| UTF-8, UTF-8 with a mark (`ERMHDR` first) | `Café Ω` | `Café Ω` |
| Windows-1252 (`Café Ü€`) | `Café Ü€` | `Café Ü€` |
| Windows-1252 + byte `0x81` | **accepted, `Caf�` (U+FFFD)** | refused: "neither UTF-8 nor Windows-1252: byte 0x81 at offset 881 is not a Windows-1252 character" |
| cp1251 Cyrillic `Привет` | **accepted, `Ïðèâåò`** | **accepted, `Ïðèâåò`** — the residual, see *Deliberately NOT done* |
| UTF-8 with one stray cp1252 byte | **accepted, `CafÃ© Î©`** (every UTF-8 name in the file) | **accepted, `CafÃ© Î©`** — the same residual |

Two further accepted-and-wrong cases, found while attacking the plan and pinned by tests:

* a NUL byte inside an otherwise 8-bit file was accepted, the NUL shown inside the task name;
* a UTF-8 byte-order mark in front of a document whose first line is a `%T` line glued `U+FEFF` to that line,
  the tag no longer read `%T`, and that table vanished from an **accepted** file (measured with `PROJWBS`
  first: every task's WBS `CC.DESIGN` → `None`). A real P6 export begins `ERMHDR`, whose line is ignored, so
  only a header-less document is exposed.

**The population, measured before choosing a rule.** Every tracked file (2,405), every member of every
tracked ZIP, the 18 gzip payloads (the seven Acumen `.afw` and eleven golden `.mspdi.xml.gz`) and the heads
of the five archives nested in ZIPs were sniffed for `ERMHDR` and `%T\t` in UTF-8, UTF-16-LE/BE and
UTF-32-LE/BE, whatever the file's name: there is exactly **one** XER in the tracked tree —
`tests/fixtures/xer/commercial_construction.xer`, 2,010 bytes, pure ASCII, no NUL, no mark, 37 CRLF lines,
its first two lines `#` comments and `ERMHDR` on line 3. `00_REFERENCE_INTAKE/` holds **no XER in any
encoding or container**. Four test modules build XER text inline; they and every other test ran green under the new rule
(the full gate, below). So the rule was chosen against one synthetic file and the codecs'
own definitions — no real P6 export was available to measure (*UNVERIFIED*, below).

## Decision

An XER carries no encoding declaration, so the bytes must establish the encoding, or the file is refused
with an `ImporterError` that names the cause (`decode_xer_bytes`, still the one chokepoint both doors use):

1. **A byte-order mark establishes it** — `_XER_BOMS`, UTF-32 checked **before** UTF-16 because UTF-32-LE's
   mark begins with UTF-16-LE's, and the UTF-8 mark included so it is stripped rather than glued to the first
   line. The text after the mark must decode **strictly**.
2. **With no mark, a NUL byte means the file is not 8-bit text.** Only the header's NUL pattern establishes
   the encoding: the bytes must begin `ERMHDR` or `%T` (`_XER_HEADERS`) encoded in one of UTF-16-LE/BE or
   UTF-32-LE/BE (`_WIDE_CODECS`); each header pattern names exactly one of the four (a test pins it). Anything
   else — a wide file starting with a `#` comment or a blank line, a NUL inside an 8-bit file — is refused:
   "XER encoding cannot be established: a NUL byte at offset N, no byte-order mark, and no 'ERMHDR' or '%T'
   header in UTF-16 or UTF-32 - refused rather than guessed".
3. **With neither, strict UTF-8, then strict Windows-1252** — the deliberate legacy fallback for Windows-ANSI P6
   exports, kept at the operator's instruction. The five bytes Windows-1252 leaves undefined (`0x81 0x8D 0x8F
   0x90 0x9D`, measured over all 256) are refused by name, never shown as U+FFFD.
4. **Whatever the route, decoded text that holds U+0000 is refused** (a UTF-16 file with a mark whose content
   carries a NUL code unit, say).

Every refusal names the file's own byte offset (the mark included), because the operator is told where to
look. The upload page shows a refusal's first line, cut at 160 characters, so each message leads with its
cause.

**What "the name is the file's text" now means, precisely.** For every byte sequence the product accepts,
the decoded text re-encodes, under the encoding the bytes established (and the mark, if any), to exactly
those bytes, and holds no U+0000 — proven over a seeded corpus (below). Where the bytes establish the
encoding (a mark, a header NUL pattern, valid UTF-8) that is the file's text, full stop. Where they do not —
the Windows-1252 fallback — it is the file's text **read as Windows-1252**, and that the file *was* written in
Windows-1252 is an assumption the bytes cannot prove.

## QC-3 — the plan's assumptions, attacked before the first edit

| # | Assumption | How it was attacked | Outcome |
| --- | --- | --- | --- |
| A1 | A BOM-less UTF-16 XER reaches the analyst as a wrong name (the brief) | the end-to-end probe, both doors | **Fell.** It is refused, with a false reason. The fix stands on the false refusal and on the three accepted-wrong inputs found instead |
| A2 | The decoder is the only place XER bytes become text | `grep` for every caller of `decode_xer_bytes` / `parse_xer` / `.xer` in `src/` and `tools/` | Survived: `web/app.py:8049` (upload) and `importers/loader.py:40` → `parse_xer`. LODESTAR carries no XER code (its archive lists no `xer` or `importers` member; `build_lodestar.py --check` current) |
| A3 | Each header pattern names exactly one wide layout | executable: every header × layout | Survived — pinned by `test_exactly_one_wide_layout_matches_each_header` |
| A4 | Python's strict codecs reject what must be rejected | probes: lone high/low surrogates (LE, BE), odd length, UTF-32 > 0x10FFFF and surrogates, UTF-8 `ED A0 80`, overlong `C0 AF`, `F5` | Survived, all ten rejected |
| A5 | Windows-1252 leaves exactly five bytes undefined | decode all 256 | Survived: `81 8D 8F 90 9D` (cp1251 reads them as Ѓ Ќ Џ ђ ќ) |
| A6 | Nothing depends on the raw `UnicodeDecodeError` | `grep` of `src/` and `tests/` | Survived: the upload route catches `ValueError` (its parent) and `ImporterError`; no XER test expects the raw error |
| A7 | The parse cache cannot serve a parse made by the old decoder | read `engine/cache.py` (key = content hash × `engine_version()`, a hash of `importers/` + `model/` + `engine/` source), then measured | Survived: `engine_version()` `eb38015534c80f37` (pristine) → `bd043341dbbd1cd9` |
| A8 | Real XER documents begin `ERMHDR` (exports) or `%T` (header-less documents, as the tests write them) | the census: the one tracked XER begins with two `#` lines | **Replaced, not trusted:** a BOM-less wide file that begins otherwise is **refused by name**, never mis-decoded, and the `#`-first fixture keeps decoding because it is 8-bit. UNVERIFIED against a real P6 export |
| A9 | No genuine 8-bit export holds a NUL byte | the census (0 NULs in the one file) | UNVERIFIED; if false, the file is refused by name — on `main` it was accepted with the NUL inside a name, which was never its text either |
| A10 | Refusing "mixed" files (valid UTF-8 sequences beside non-UTF-8 bytes) would catch the stray-byte residual without refusing genuine Windows-1252 | executable: French typography in Windows-1252 | **Fell:** `« CAFÉ »` with its no-break spaces (`ab a0 43 41 46 c9 a0 bb`) holds the valid UTF-8 pair `c9 a0`; `ÉTÉ»` holds `c9 bb`. Not adopted — see *Deliberately NOT done* |

## Verification

* **Red first.** `tests/importers/test_xer_encoding.py` was written before the decoder changed and run on the
  untouched tree: **65 failed, 17 passed** of its first 82 cases. The 17 are the guards on behaviour the fix
  must keep (UTF-16 with a mark, an `ERMHDR`-first UTF-8 mark, genuine UTF-8 and Windows-1252, the tracked
  fixture, all 123 characters Windows-1252 defines); every failure was the predicted one — the false "no
  PROJECT table" refusal, the raw `UnicodeDecodeError`, or "DID NOT RAISE" on an accepted wrong name. The
  offset test, added once a gap was seen (nothing pinned the offset a refusal reports), failed 2 of 2 on the
  untouched decoder. On the fix: **84 passed**.
* **Both doors, every case.** Each accepted case is compared with `parse_xer_text` run on the Python string the
  test encoded — an oracle independent of the decoder — as whole `Schedule` dumps (every name, WBS, resource,
  link), not a single name. One test posts a real upload and reads the refusal on the rendered page.
* **The property.** Over a seeded corpus of 5,605 byte strings (1,657 accepted, 3,948 refused) around every route (raw bytes under every
  prefix, and real text encoded in every candidate with and without a mark), every string the decoder accepts
  holds no U+0000 and re-encodes under some candidate encoding to the exact bytes; valid UTF-8 always reads as
  UTF-8; any other outcome is an `ImporterError`. The test also asserts it was not vacuous: every route was
  accepted at least once and more than 100 strings were refused.
* **Mutation, by name** (a sandbox copy of `src/`; baseline 84 passed): fifteen mutants, **all killed** —
  the UTF-32 marks dropped, UTF-16-LE's mark checked first, the UTF-8 mark dropped, Windows-1252 substituting,
  every codec substituting, the NUL-in-text check removed, `%T` unrecognised, the big-endian layouts dropped,
  an unestablished NUL falling back to 8-bit (`main`'s behaviour), an over-strict `ERMHDR`-only rule, the
  Windows-1252 fallback removed, the offset ignoring the mark, UTF-8 decoded leniently, and **each door
  bypassing the decoder** (38 failures each). Every one of the fourteen test functions went red by name under
  at least one mutant. The harness's first run reported every mutant "survived" — its sandbox baseline was a
  collection error (an overridden `HOME` hid the installed packages); it now refuses to run unless the baseline
  is "N passed".
* **The full gate:** ruff, ruff format, mypy --strict (190 source files), bandit and `node --check` exit 0. pytest on the code-final tree, measured before the documents were written: 7,884 passed, 531 skipped, 104 xfailed, 4 failed — two are the documents' own guards (`test_handoff_top_section_pins_the_current_pyproject_version` and DOC-014), red until this commit wrote the documents, and on the final tree they and every audit, guard, state-document, LODESTAR and installer test pass (557 passed, 4 skipped, 104 xfailed); two are `tests/reports/test_pdf_export.py`'s `pdfdetach` pair, red identically on `main` @ `bb33bd23` in this container, whose `pdfdetach` is a list-only wrapper. Parity (`pytest -m parity`): 280 passed, 34 skipped.

## Deliberately NOT done

* **The Windows-1252 assumption is kept, and it is an assumption.** A file in another 8-bit code page
  (cp1251 `Привет` → `Ïðèâåò`) and a UTF-8 file with one stray byte (`Café Ω` → `CafÃ© Î©`, every UTF-8 name
  in the file) are valid Windows-1252 bytes, so the fallback the operator asked to keep reads them as
  Windows-1252 — exactly as on `main`. No byte rule can tell them from a genuine Windows-ANSI export; the one
  that tries (A10) refuses genuine French text. **Two options need an operator ruling**, neither taken here:
  refuse "mixed" files anyway (accepting the measured false refusals), or tell the analyst on the page that a
  file was read as Windows-1252 by assumption (a UI change under the design system).
* **No shared helper with ADR-0556.** Its text was not readable (not on `main`, on no pushed branch at
  ~06:50Z on 2026-12-04), so this rule is XER's alone, in `importers/xer.py`, and owes nothing to it. If
  ADR-0556 lands a shared encoding helper, reconciling the two is a follow-up, not a precondition. The upload
  route's MS Project XML branch (`data.decode("utf-8-sig", errors="replace")`, `web/app.py:8047`) is that
  ADR's scope and is untouched.
* **No logging of the decode route.** A log line would not reach the analyst; the open question is the page,
  above.

## UNVERIFIED

* That P6 begins every XER export with `ERMHDR`, never writes a NUL into an 8-bit export, and which code page a
  given P6 installation writes — no real P6 export is in the repository and no verified source was consulted.
  Each failure mode of these assumptions is a refusal by name, never a wrong name.
* That ADR-0556's rule for MS Project XML agrees with this one.

## Consequences

* A UTF-16 or UTF-32 XER now loads whether or not it carries a byte-order mark, provided it begins `ERMHDR`
  or `%T`; one that cannot be established is refused with the reason, not with a false one.
* No accepted XER can show U+FFFD for a byte the file did not hold, a NUL inside a name, or lose a table to a
  UTF-8 mark; the parse cache re-parses every file under the new decoder (`engine_version()` moved).
* The Windows-1252 residual is written down here and in the handoff, with the two options that would close it.
