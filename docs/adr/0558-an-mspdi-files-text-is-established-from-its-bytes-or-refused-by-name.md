# ADR-0558 — An MSPDI file's text is established from its bytes or refused by name: UTF-16 without a byte-order mark came back garbled ('Café' → 'Caf뿯½'), and so did every Latin-1 and windows-1252 file (A0923-IMP-004)

**Status:** Accepted · **Date:** 2026-12-04 · **Extends:** ADR-0008 (the XXE guard), ADR-0550 (the import
path hardened) — and **reverses one of ADR-0550's pins** (below) · **Closes:** audit finding A0923-IMP-004
(repair unit U11 of `docs/STATE/AUDIT-2026-09-23-REPAIR-PLAN.md`) · **Ships:** v1.0.341 (landed on 2026-12-28, last amendment; first built as v1.0.310;
renumbered 1.0.312 when this branch merged `main` @ `5b907599`, which is v1.0.311, and 1.0.313 when it merged `main` @
`34fdf5a4`, which is v1.0.312 — see the amendments at the end — the wheel and the nine installers rebuilt from each
merged tree; LODESTAR is not touched — neither `importers/` nor `web/app.py` is an archive member) ·
**Numbering:** ADR-0556 / v1.0.308 belong to open pull request #746 and ADR-0557 / v1.0.309 to open pull
request #745; both were opened while this work ran · **Source of the finding:** a read-only mapping agent's
report on LODESTAR's pull request #738 (2026-12-04) — testimony, reproduced below before anything changed —
and the operator's brief of 2026-12-04

## Context — what was measured on `main` @ `bb33bd23` before the first edit

The report said: "UTF-16 XML without a byte-order mark is not refused — reader and product read it,
garbling non-ASCII silently ('Café' → 'Caf뿯½')". It was reproduced in this container (Python 3.13.18 with
expat 2.9.0) by a probe that builds one MSPDI document with a task named 'Café' in sixteen byte forms and
reads each through the product's three routes: a file opened (`parse_mspdi`), a file uploaded
(`web/app.py::_parse_upload`), and the text API (`parse_mspdi_text`) handed what the routes made of the
bytes. The three routes agreed on every row:

| The file's bytes | What `main` showed |
| --- | --- |
| UTF-16 LE or BE, no mark — declared UTF-16, a declaration naming no encoding, or no declaration | **READ GARBLED:** 'Caf뿯½' (LE), 'Cafï뾽' (BE); a mixed name 'Ω 中 😀 Ã©' as '뿯ν 中 붿붿 뿯½뿯½' |
| UTF-16 LE or BE with a mark | refused, but as "malformed MSPDI XML: not well-formed (invalid token)" — not by name |
| UTF-32 LE or BE, with or without a mark | refused as malformed — not by name |
| Latin-1 bytes declared ISO-8859-1; windows-1252 bytes, declared or not | **READ GARBLED:** 'Caf�' — audit finding A0923-IMP-004 |
| UTF-8 bytes declared ISO-8859-1 | read 'Café' — by its declaration the file says 'CafÃ©' |

**The mechanism, predicted before the run and matched by it.** Every route decoded the bytes as
`data.decode("utf-8-sig", errors="replace")`. In UTF-16 the byte E9 of 'é' is not UTF-8, so it became
U+FFFD (UTF-8 bytes EF BF BD), and every ASCII character kept a NUL beside it. `pyexpat`, handed a `str`,
re-encodes it as UTF-8 and declares it UTF-8 — but expat's first-token scan (`initScan`) still switches to
UTF-16 when a `00` stands among the first two bytes, and then reads EF BF as U+BFEF '뿯' and BD 00 as U+00BD
'½'. A plain replacement character in a Latin-1 file needs no re-sniff to be wrong.

**Why ADR-0550 pinned the no-mark UTF-16 read.** Its test document was ASCII, so the re-sniff happened to
read it exactly; a non-ASCII name was never tried. The pin was true of its fixture and false of the class.

### The census — every path that decodes a schedule's bytes

| # | Where | What it did | Here |
| --- | --- | --- | --- |
| 1 | `importers/mspdi.py::parse_mspdi` | `utf-8-sig`, `errors="replace"` | **fixed** |
| 2 | `web/app.py::_parse_upload` (`.xml`, `.mspdi`) | the same decode, a second copy | **fixed** |
| 3 | `importers/mpp_mpxj.py::parse_mpp` — the converter's output | `read_text(encoding="utf-8-sig", errors="replace")` | **fixed** |
| 4 | `parse_mspdi_text(str)`, the public text API | expat re-sniffs a `str` whose UTF-8 holds a `00` among its first two bytes | **closed** (the NUL rule) |
| 5 | `importers/xer.py::decode_xer_bytes` | UTF-16 without a mark fell to cp1252 with NULs | same class, not MSPDI — pull request #745 (ADR-0557) carries it |
| 6 | `reports/xlsx_read.py`, `reports/pptx_read.py` | bytes straight to expat | measured correct with and without a mark — unchanged |
| 7 | the JSON Save format | the upload decodes strictly (a `UnicodeDecodeError` escapes); the file path decodes with `errors="replace"` (`importers/json_schedule.py:113`) | recorded, not changed (Deliberately NOT done) |
| 8 | LODESTAR | carries neither `importers/` nor `web/app.py` (`build_lodestar.py --check`: current); its own reader is #738's | unchanged |

## Decision

**One decoder, `decode_mspdi_bytes(data) -> str`, is every route's way from bytes to text** (file, upload,
converter), exported beside `decode_xer_bytes`. It reads exactly the two encodings XML 1.0 §4.3.3
requires every processor to read — UTF-8 and UTF-16 — where the bytes establish them, and refuses every
other case by name:

- **A byte-order mark decides.** `EF BB BF` UTF-8; `FE FF` / `FF FE` UTF-16 big- / little-endian (the mark
  is not part of the text); `00 00 FE FF` / `FF FE 00 00` UTF-32 — refused. A declaration that names
  another encoding than the mark's contradicts it — refused.
- **No mark, and a `00` among the first two bytes:** UTF-16 in that byte order — or UTF-32 / UCS-4,
  refused, when both bytes are `00` or three of the first four are. **Read only when the XML declaration,
  read in that byte order, names UTF-16 (or UTF-16LE / UTF-16BE agreeing with the order).** Otherwise
  refused by name: an entity with neither a mark nor an encoding declaration is UTF-8 (XML 1.0 §4.3.3), so
  UTF-16 bytes that say neither establish nothing.
- **Otherwise the UTF-8 family:** strict UTF-8 when the declaration names UTF-8, names no encoding, or is
  absent; US-ASCII and ISO-8859-1 only when every byte is below `0x80` — where all three readings agree;
  any other declared name refused ("only UTF-8 and UTF-16 are read").
- **The declaration is read by XML 1.0's grammar** (productions [23] XMLDecl, [24] VersionInfo, [80]
  EncodingDecl, [81] EncName, [32] SDDecl, [25] Eq, [3] S). Text that begins as one — `<?xml` and then a
  space or `?` — but is not one is refused by name; nothing is guessed past it.
- **Decoding is strict.** A byte the encoding cannot decode is refused with its offset; nothing is
  replaced.
- **`parse_mspdi_text` refuses a text that holds U+0000 by name.** No XML document can hold one (expat
  rejects it, and `&#0;`); it is the trace of UTF-16 or UTF-32 read as UTF-8, and the one way a `str` can
  make expat re-read its text as UTF-16 — so the text the keyword search sees is the text expat parses.
- **Every refusal is one line of at most 160 characters** — the first line, cut at 160, is what the
  upload's notice shows (`web/app.py`, the upload loop) — naming the situation and ending with the remedy:
  "Save it as XML again from Microsoft Project, which writes UTF-8." A declared encoding name is repeated
  to 20 characters at most.

**Which the operator's choice was, and why.** The brief asked to prefer refusing by name where the
encoding cannot be established with certainty, unless the XML declaration and the byte pattern together
make it unambiguous, and to say which. **This ADR refuses by name, and reads UTF-16 without a mark only in
the one case the declaration and the byte pattern establish together** — the `00` pattern fixes the byte
order and a declaration, decoded in that order, names UTF-16. Even that is a tolerance: XML 1.0 says
UTF-16 entities MUST begin with a mark. It is taken because the two signals agree and no other reading
exists. Rejected:

- **(A) Read every no-mark UTF-16 file by its `00` pattern, as expat's autodetection would.** It reads
  the same names correctly, but a UTF-16 file with neither a mark nor a declaration is UTF-8 by the
  standard. That is a guess, and the operator chose the safe direction.
- **(C) Decode a declared single-byte encoding as declared** (windows-1252, ISO-8859-x, Shift_JIS, …).
  This was the repair plan's first sketch for U11; its "alternative, also proven, refuses any non-UTF-8
  declaration by name" is what was taken. (C) widens what is read, and the Python codec set it trusts,
  for no file in the corpus: Microsoft Project writes UTF-8, and the refusal names the remedy. A future
  ADR can reopen it if an operator's file needs it.

**The reversal.** ADR-0550's `test_a_plain_document_is_read_in_every_encoding_it_was_read_in` pinned
UTF-16 without a mark, declaring no encoding, as READ. That case is now refused by name. The test is
renamed `…_in_every_encoding_the_importer_reads`, and its set grows from four encodings to six: UTF-16
with a mark is now read; UTF-16 without one is read only when declared. A sibling test pins the refusal
on every route. ADR-0550's DTD-guard tests keep their claim in every encoding the importer reads. Two
of them (`test_every_form_of_document_type_is_refused`, the bomb test) handed the text API the
UTF-16-as-UTF-8 text, which the NUL rule now refuses before the guard. They now hand that text to the
parser itself (`mspdi._parse_document`), so ADR-0550's callback keeps a test with the very text it was
built for. Two docstrings that had become false were rewritten: with the callback removed, the
declaration test still passes 18 of 18, and the bomb is refused by the keyword search on two of its
three ways.

**A0923-IMP-004 is closed.** Its reproducer
(`tests/audit/test_audit_20260923_imp.py::test_a0923_imp_004_a_windows_1252_mspdi_keeps_its_names_or_is_refused`)
loses its `xfail(strict=True)` marker, as the module's convention requires of the fixing pull request,
and stays as the pin. It passes because both entry points refuse the file by name. Negative control: on
`bb33bd23` it fails with an `AssertionError` (both entry points load 'Caf� fa�ade …'). The
audit register's row and the repair plan's U11 record the close.

## QC-3 — the plan's assumptions, attacked before the first edit

| # | Assumption | How it was attacked | Result |
| --- | --- | --- | --- |
| A1 | The mechanism is the replacement decode plus expat's re-sniff | predicted the exact garbled strings before running the probe | **survived** — matched |
| A2 | Every tracked XML document is strict UTF-8 with a UTF-8 or absent declaration | decoded all 46 tracked `*.xml` / `*.xml.gz` (43 MSPDI; the four 23 MB golden conversions among them) under the rules; then every tracked blob, gzip payload and zip member, sniffed for the MSPDI namespace in UTF-8, 16 and 32 | **survived** — declared UTF-8 ×43, `utf-8` ×3 (Acumen field maps, with a UTF-8 mark); 0 refused; decoded text identical to the old decode for all 46; no MSPDI hides under another name or in an archive |
| A3 | The converter's output is strict UTF-8 declared UTF-8 | converted all 29 tracked reference `.mpp` with the vendored MPXJ 16.2.0 on OpenJDK 21 | **survived** — no mark, `encoding="UTF-8"`, strict UTF-8, zero CR bytes; `model_dump()` of the old and new parse identical for all 29 (7 to 2,126 tasks) |
| A4 | Exactly three product functions feed `parse_mspdi_text` | grep over `src/` and `tools/` | **survived** — now pinned by an AST census |
| A5 | A correctly decoded MSPDI never holds U+0000 | expat on a NUL in content, an attribute, a comment, after the root, and `&#0;` | **survived** — all refused by expat |
| A6 | LODESTAR carries neither file | `build_lodestar.py --check` | **survived** — current, 1,275,244 bytes |
| A7 | The tests the change flips can be named in advance | predicted 20 flips, then ran the full suite on a prototype | **fell in part** — all 20 appeared, plus one not predicted: the installer lockstep test (any `src/` edit moves it; cleared by the rebuild) |

Fell during the work and was replaced: the plan's no-mark UTF-32 pattern (the second, third and fourth
bytes `00`) would have read UCS-4 in octet order 3412 as UTF-16 — widened to "both of the first two bytes `00`, or
three of the first four"; a first draft repeated a declared name whole (a 1,000-character name made a
1,152-character refusal whose remedy the notice cut off) — capped at 20 characters and pinned; a `?>`
alignment loop was shown equivalent (200,000 fuzzed UTF-16 inputs, 0 differences; its red control, a reader
that honours an unaligned `?>`, 9,267 mismatches) and removed; and this ADR's number and version moved from
0556 / 1.0.308 to 0558 / 1.0.310 because #746 and #745 took the earlier ones while the work ran.

## Verification

- **Red first, re-run by the lead.** The three changed test files on a pristine worktree of `bb33bd23`:
  **419 failed, 170 passed, 8 xfailed**; on this branch: **589 passed, 8 xfailed** (3.13.18; the
  implementer's 3.11.18 / expat 2.6.1 run gave the same counts). The product-route reds are the defect, not
  a missing name: 12 garbled names (the four no-mark UTF-16 forms × file, upload, converter) and 18
  "malformed" refusals (the six marked forms × the same three routes). Of the new module's 406 cases, the
  39 green on `main` are the UTF-8 / ASCII no-regression pins (33), the routes-agree test (5, green by
  construction: all three routes shared one wrong decode; its teeth are the mutants that send one route
  back) and the census's self-test (1).
- **The new module** (`tests/importers/test_mspdi_text_encoding.py`, 406 cases, every fixture built in
  code): 21 reads and 46 refusals, each checked on the decoder and on four routes (file, upload, the
  converter with the conversion faked, the decoder with the text API). The oracle of every read is the `str`
  the fixture's bytes were encoded from. Each refusal is checked for its exact one-line message. Three
  end-to-end uploads show the longest refusals (160, 159, 155 characters) reaching the notice whole. The
  NUL rule has its own cases. The 46 tracked XML documents decode exactly as before. An AST census pins
  the feeders, and its self-test shows it failing on nine shapes.
- **Mutation.** The implementer ran 32 one-edit mutants on frozen tests. Every one went red by name; the
  unmutated control had 0 red. They cover BOM detection, the no-mark declaration rule, UTF-32, strict
  decoding, the ASCII rule, the NUL rule, the grammar, each route sent back to the old decode, the export,
  the callback and the notice's cut. The lead ran three more in a separate worktree:
  - accept no-mark UTF-16 that declares no encoding: 36 red;
  - compare encoding names case-sensitively: 11 red, the tracked-corpus test among them, because three
    tracked files declare `utf-8`;
  - weaken the three-of-four zero rule: 10 red (UTF-32 LE and UCS-4 3412).
- **The probe, re-run on the fix.** In all sixteen forms the file and upload routes read the name exactly
  or refuse it by name, for 'Café' and for the mixed name. The one file/upload row still labelled GARBLED
  is the probe's own windows-1252 fixture for the mixed name: it was encoded with `errors="replace"`, its
  bytes ('? ? ? Ã©' in cp1252) are valid UTF-8 and it has no declaration, so by XML 1.0 its text is
  '? ? ? é' — which is what is read. The probe's third column still shows GARBLED where it hands the text
  API a text it decoded itself with replacement: no product route does that any more (the census pins
  it), and a replacement character is a legal character the text API cannot tell from the file's own.
- **The parse cache cannot serve a pre-fix parse.** Parsed schedules are keyed by content hash and
  `engine_version()`, which hashes `importers/`: `eb38015534c80f37` on `main`, `1630d3d7e72179d5` here.
- **The CUI pre-commit hook** passes this change (it ran on this commit). Its control, in a scratch worktree: an
  MSPDI document staged under a `.txt` name (content-sniffed; `.xml` is ignored by `.gitignore`) exits 1, prose exits 0. No
  schedule file is committed; every fixture is built in `tmp_path` or in memory.

## Consequences

- **No byte sequence the product accepts can produce a name that differs from the file's text.** A file
  accepted is decoded strictly, in an encoding its mark, bytes and declaration establish. The text then
  holds no NUL. The UTF-8 that `pyexpat` makes of it holds no `00`, `FE` or `FF` byte, so expat reads it
  as UTF-8, and that UTF-8 is the text. Text expat cannot parse is still refused as malformed.
- **Now refused by name, read before** (none occurs in the 46 tracked XML documents or the 29 converted
  reference `.mpp`):
  - a declared encoding other than UTF-8, UTF-16, US-ASCII or ISO-8859-1, even on ASCII bytes
    (`windows-1252`, `UTF8`, …);
  - UTF-8 declaring UTF-16 or UTF-32;
  - UTF-8 declaring ISO-8859-1 or US-ASCII but holding non-ASCII bytes;
  - a UTF-8 mark with a declaration naming another encoding;
  - UTF-16 without a mark that does not declare UTF-16;
  - `<?xml?>`;
  - a text holding U+0000.
- **Now read, refused before:** UTF-16 with a mark (six forms).
- **#738's ruling G14** — LODESTAR's reader refuses exactly what this importer refuses — must now mirror
  this contract (the decoder and the NUL rule); that is #738's to carry.
- **Merge order.** #746 (ADR-0556) and #745 (ADR-0557) are open. No source file overlaps with #745. #746
  changes `importers/mpp_mpxj.py` in hunks (`main`'s lines 37–184, 561–567, 723–730) far from this pull request's two
  lines (the import at 70, the read at 1092). Whichever lands first, the others merge `main` and rebuild
  the installers.

## Deliberately NOT done

- **Decoding a declared single-byte encoding** (option C above) — refused by name instead.
- **The XER decoder** — the same class in another importer; pull request #745 (ADR-0557) carries it.
- **The JSON divergence** U11 asked to decide or record — recorded here, not changed. The upload decodes
  the tool's own Save format strictly, but lets the `UnicodeDecodeError` escape instead of naming it. The
  file path (`importers/json_schedule.py:113`) decodes with `errors="replace"`. The tool writes that
  format itself, as UTF-8. It is a separate change with its own red-first test, carried forward in `docs/STATE/HANDOFF.md`.
- **The views sidecar's strict read** in `parse_mpp` — our own converter writes it as UTF-8; a
  `UnicodeDecodeError` there would escape. Noted, not changed.
- **The xlsx / pptx readers** — they hand expat the bytes directly and were measured correct.

## UNVERIFIED

- **Real operator exports in other encodings.** The corpus holds none. Whether an operator's MSPDI ever
  declares a name such as `UTF8` or `windows-1252` is unknown; such a file is now refused by name with
  the remedy, where it was read before (correctly only when its bytes were ASCII or valid UTF-8). Settled
  by the first such file an operator loads.
- **Windows.** The decoder is pure Python with no platform branch, but it was not executed on Windows.
  CI's `windows` installer smoke run is the nearest check.
- **CI's own runners.** Measured locally on 3.13.18 (expat 2.9.0) and 3.11.18 (expat 2.6.1); CI's
  `test (3.11)` / `test (3.13)` settle it.

## Amendment — merged onto `main` @ `5b907599` (2026-12-04)

Pull requests #745 (ADR-0557, v1.0.309, `676ee840`) and #749 (ADR-0559, v1.0.311, `5b907599`) — the XER decoder and the
XER path after its adversarial pass — merged before this one. This work's own session had ended; the operator had
asked one session to coordinate the merges, and that session's agent merged `main` @ `5b907599` into this branch.
What that changes above:

- **Numbering** and **Merge order** describe the pull requests as they stood while this work ran: #745 and #749 have
  merged; #746 (ADR-0556) was still open at this merge (it merged before this one — the second amendment). This pull
  request was renumbered **v1.0.312** here, and v1.0.313 at the second merge.
- The one source file this pull request shares with #749, `web/app.py::_parse_upload`, merged without a conflict:
  #749's re-route of XER bytes under a `.mpp`/`.mpt` name stands beside `suffix = …`, this decoder on the MSPDI line.
- **"The XER decoder … pull request #745 carries it"** (Deliberately NOT done): fixed on `main` by ADR-0557 and
  ADR-0559.
- **The parse cache** on the merged tree: `engine_version()` is `2f1a5e9b820daf93` on `main` @ `5b907599` and
  `e6a619d0c261e892` here.
- **Red first, re-measured at the merge** (corrected at the second merge; first written here as 427 / 162 / 8, from a
  copy of `main`'s `src/` without `tools/mpxj`): the three changed test files run against a complete copy of `main` @
  `5b907599` fail 419, pass 170 and xfail 8 — the same failing set as `bb33bd23`'s, the Verification's record; on the
  merged tree 589 passed, 8 xfailed.
- **A claim that falls under a native name (measured at the merge, pre-existing).** Consequences says "No byte sequence
  the product accepts can produce a name that differs from the file's text." That holds under the MSPDI names (`.xml`,
  `.mspdi`) and not under `.mpp` / `.mpt`: those bytes go to MPXJ's own reader, and only the converter's UTF-8 output
  reaches `decode_mspdi_bytes`. 'Café façade' in an 8-bit encoding, named `.mpp` or `.mpt`, can load as 'Caf� fa�ade'
  through the file door and the upload door: a minimal document did in windows-1252 (declared or not) and in
  ISO-8859-1 (declared), and a fuller one when undeclared; declaring windows-1252 or ISO-8859-1, the fuller one is
  refused by MPXJ ("could not recognize the file") — which way a declared file goes depends on the document (corrected
  at the second merge). The same bytes named `.xml` are refused by name. `main` @ `5b907599` reads the three minimal
  documents garbled under both names. UTF-8, and UTF-16 little-endian with
  a mark, read the same under `.mpp`; UTF-16 little-endian without a mark (declared UTF-16) is refused there by MPXJ
  ("could not recognize"). Not fixed here: it is the shape #749 closed for XER, and it wants its own pull request, red first.

## Amendment — merged onto `main` @ `34fdf5a4` (2026-12-04)

Pull requests #747 (documents only, `a4ac3e56`) and #746 (ADR-0556, the product's Java lookup, v1.0.312, `34fdf5a4`)
merged before this one; the coordinating session's agent merged `main` @ `34fdf5a4` into this branch a second time.
What that changes above:

- **This pull request ships as v1.0.313** (`main` is at 1.0.312; the coordinator assigned 1.0.313). ADR-0558 is kept.
- **`importers/mpp_mpxj.py`**, the one source file this pull request shares with #746, merged without a conflict and
  carries both rules: #746's lookup (a Java is looked for only in folders named by an absolute path) and this
  decoder on the converter's output in `parse_mpp`. Each still fails its own tests when broken (in a scratch copy:
  #746's gate off, 31 red; this line reverted, 61 red).
- **The parse cache** on this merged tree: `engine_version()` is `6dbe90141187d847` on `main` @ `34fdf5a4` and
  `ac98fc6f0119ff30` here.
- **Red first, against `main` @ `34fdf5a4`:** the three changed test files fail 419, pass 170 and xfail 8 — the same
  failing set; on the merged tree 589 passed, 8 xfailed.
- **Two corrections to the amendment above**, both found by the first merge's independent verifier and re-measured
  here: its red-on-`main` figure (427 / 162 / 8 → 419 / 170 / 8) and its native-name paragraph (whether a declared
  8-bit file under `.mpp` / `.mpt` loads garbled or is refused depends on the document). Both are corrected in place.

## Amendment — landed three weeks later (2026-12-28)

Held back while LODESTAR was built, then landed as **v1.0.341** on the `main` that holds the stress fixes S1 to S11. Before
that the claim was run again on `main` @ `6e46af4c`: 367 of this pull request's 406 encoding tests were red there, so the
garbled names were still shown. The code merged without a conflict. In the same change, the docstring of
`importers/mpp_mpxj.py::_java_on_path` names the Windows run of ADR-0556 (#750) instead of saying that there was none.

**What the landing missed first, and what it settled: LODESTAR.** The first push was red on CI: `tests/reports/test_schedule_read.py`
(6 cases), written with LODESTAR 2.5 after this ADR, stood in for this importer with the decoding it had before. The local
runs had left `tests/reports` out. Re-derived there, each pin by name: a declared encoding and a stray byte are refused by
both programs now (LODESTAR did so first, rulings R-89 / R-177); UTF-16 with a mark is read here and refused by LODESTAR.

The invariant is held whole by `test_no_encoding_makes_either_program_show_a_name_that_is_not_the_files`: 3 names x 8
declarations x 7 ways to write them, 168 files. Before this ADR POLARIS showed a wrong name in 48 of them; now neither
program does in any. **Owed to a LODESTAR release** (G14, "LODESTAR reads exactly the files POLARIS reads"; its archive does
not change here): LODESTAR still reads UTF-16 without a mark that does not declare UTF-16 where the text is ASCII throughout
(6 of the 168, each read right), and refuses UTF-16 with a mark, which this importer reads. The comments in
`reports/schedule_read.py` that say that the product replaces a byte are of the time before.
