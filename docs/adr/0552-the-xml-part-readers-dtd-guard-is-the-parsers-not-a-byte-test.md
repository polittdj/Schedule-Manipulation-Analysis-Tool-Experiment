# ADR-0552 — The workbook and deck readers' DTD guard is the PARSER's, not a byte test: a UTF-16 part declared and expanded an entity past `b"<!DOCTYPE" in data`; expat's own document-type callback refuses it in every encoding, an encoding expat cannot use is a named refusal instead of a raw exception, and the tree is still ElementTree's — LODESTAR 2.2.2, v1.0.303

**Status:** Accepted · **Date:** 2026-12-02 · **Extends:** ADR-0211 (the `.xlsx` reader), ADR-0544 (the deck
reader) and ADR-0546 (LODESTAR's version moves with the archive's bytes) · **Mirrors:** the parser-level guard
of `reports/schedule_read.py::_parse_document` in pull request #738 (LODESTAR 2.4, open) and pull request
#741's `importers/mspdi.py::_parse_document` (ADR-0550 there, which keeps the keyword test beside the hook) · **Ships:** v1.0.303 ·
LODESTAR **2.2.2** (`lodestar/LODESTAR.pyz`, 54 members, 1,232,094 bytes)

## Context — the guard, and what it let through

`reports/xlsx_read.py::_parse_xml` (every part of an uploaded workbook: the SRA risk-register and task-risk
imports, the One-Pager's lists and risk register, the Excel restore) and `reports/pptx_read.py::_parse_xml`
(the record part and every slide of a dropped deck: LODESTAR's and the One-Pager's restore) refused a part
with `if b"<!DOCTYPE" in data or b"<!ENTITY" in data`, then called `ET.fromstring(data)`. The test is on BYTES;
expat parses CHARACTERS, and it decodes UTF-16 by itself — from a byte-order mark, or from the first two bytes
(`<` beside a NUL) when there is none. In UTF-16 every letter of the keyword sits beside a NUL byte, so the byte
test never matches.

**Red first, `main` @ `78685917`** (Python 3.13.18, expat 2.9.0; the same on Python 3.10.20 / expat 2.8.1, the
floor LODESTAR promises). The part `<!DOCTYPE r [<!ENTITY e "EXPANDED BY THE ENTITY">]><r>&e;</r>`:

| form of the part | `xlsx_read._parse_xml` | `pptx_read._parse_xml` |
| --- | --- | --- |
| UTF-8, UTF-8 with a BOM | refused by name | refused by name |
| UTF-16 LE / BE without a BOM, with an XML declaration | **read — the root's text is the entity's** | **read — the same** |
| UTF-16 with a BOM | **read** | **read** |
| UTF-16 LE / BE without a BOM and without a declaration | **read** | **read** |

The MSPDI importer is not open to the BOM'd form because it decodes to text first; these readers hand raw
bytes to expat, so the BOM'd form is a bypass too.

**What that let through, measured, not assumed** (`xlsx_read._parse_xml` on the same tree, UTF-16 parts):

| the part declares | what happened |
| --- | --- |
| an internal entity, referenced | **expanded into the tree** — the text the reader returns is not the text the part spells |
| an external general entity (`SYSTEM "file://…"`), referenced | refused as malformed — `undefined entity`: ElementTree's expat resolves no external entity |
| an external DTD subset, or a parameter entity | parsed, nothing fetched (`text='ok'`) |
| a billion laughs, or a 4 KB × 4,096 quadratic blow-up | refused as malformed — expat's own amplification limit (expat ≥ 2.4.1) |

So on this stack the guard's contract — "a part with a DTD or entity declaration is rejected" — was false for
every UTF-16 part, and the harm it let through is entity substitution (a part that says one thing and reads as
another). No file was read and nothing was fetched; the expansion bombs were stopped by expat's own limit, not
by the guard, which on an expat older than 2.4.1 is no limit at all (UNVERIFIED on the operator's machines,
below). The guard also had a false positive: a CDATA section or a comment that only SPELLED the keyword was
refused.

**A second defect in the same function, found attacking the plan.** A part that declares an encoding expat
cannot use made `ET.fromstring` raise `LookupError` or `ValueError`, which `except ET.ParseError` does not
catch. On `main` @ `78685917`, a ~200-byte part:

| declared encoding | `read_xlsx` / `read_xlsx_numbered` | `read_pptx` |
| --- | --- | --- |
| `no-such-codec` | **escaped** `LookupError: unknown encoding` | **escaped** the same |
| `shift_jis` (multi-byte) | **escaped** `ValueError: multi-byte encodings are not supported` | **escaped** the same |
| `base64` (not a text codec) | **escaped** `LookupError: 'base64' is not a text encoding` | **escaped** the same |

Both SRA import routes (`web/app.py`) catch `XlsxError` alone, so such a workbook was a server error, and
`read_pptx` documents that it "never raises on the bytes a drop can hand it".

## Decision

1. **The refusal is expat's own `StartDoctypeDeclHandler`.** A DTD — and every entity declaration — can only
   live inside a document type, and expat calls that handler at the type's START: after it has decoded the
   part, whatever the encoding, and before it reads one declaration. The handler (`_refuse_doctype`) raises the
   reader's own error with the message it always had, and a raising handler stops expat at that byte
   (measured: QC-3 A2). `expat.ParserCreate(None, "}")` with `buffer_text = True` drives ElementTree's C
   `TreeBuilder` directly (`StartElementHandler` / `EndElementHandler` / `CharacterDataHandler` are its own
   methods); one pass then spells every tag and attribute name expat reported as `uri}local` as `{uri}local`
   — ElementTree's own rule — so the tree is the one `ET.fromstring` built (QC-3 A5).
2. **No byte test is kept in front of it.** It is what missed UTF-16 and what refused a comment; the handler
   covers every case the byte test caught, in every encoding.
3. **An encoding expat cannot use is a named refusal** — `ExpatError`, `LookupError` and `ValueError` all
   become the reader's "malformed … XML part: …". The document type's own refusal is re-raised FIRST:
   `XlsxError` and `PptxReadError` are `ValueError`s, and without that clause the refusal would be relabelled
   "malformed" (mutant M3 below).
4. **Twins, not a shared module.** Each reader keeps its own `_parse_xml` — the seam its tests patch, its error
   type and its messages — and the two bodies are the same mechanism, line for line. A shared module would be a
   55th LODESTAR member: `tools/lodestar/build_lodestar.py` and `tests/lodestar/test_lodestar_pyz.py` would
   change, and pull requests #738 and #739 both edit the latter. As it is, the only overlap with #738 is the
   archive's bytes. Folding the FOUR parser-level guards (these two, `schedule_read`'s and MSPDI's) into one
   module is a follow-up once they have all landed (below).
5. **LODESTAR 2.2.2, v1.0.303** (#741, opened meanwhile, is v1.0.302). The archive's bytes changed, and ADR-0546's ruling is that two different files
   must not answer the same version: `web/lodestar_shell.VERSION`, the README's last line and the two pins that
   name it moved together. The wheel and the nine installers were rebuilt last (QC-3 A15).

## QC-3 — the plan's assumptions, attacked before the first edit

| # | Assumption | Attack | Verdict |
| --- | --- | --- | --- |
| A1 | the bypass is real, both readers, every UTF-16 form | the probe above on `main` @ `78685917`, Python 3.10 and 3.13 | **held** — 10 of 10 UTF-16 cases read, the entity expanded; and widened: UTF-16 with no declaration is a bypass too |
| A2 | a raising doctype handler stops expat at once | a 40 MB tail after the document type, timed; `CurrentByteIndex` after the raise | **held** on 3.10.20 / expat 2.8.1, 3.11.18 / 2.6.1, 3.12.3 / 2.6.1, 3.13.18 / 2.9.0: 0.6–1.3 ms against 350–400 ms for a bare parse of the tail, index 12 (the `[`). My own prior — "pyexpat only clears the handlers and keeps parsing" — **FELL** |
| A3 | every entity declaration needs a document type | `<!ENTITY e "v"><a>&e;</a>`, no DOCTYPE | **held** — not well-formed (`syntax error`), refused as malformed |
| A4 | the handler fires before the internal subset's first declaration | an `EntityDeclHandler`, element and text spies beside it, every encoding, three Pythons; a control without the handler | **held** — zero callbacks after it in every encoding; the control saw 10 entity declarations, so the spies can see |
| A5 | the new parser builds `ET.fromstring`'s tree | 34 edge cases (comments and PIs inside text, CDATA, character references, namespaced attributes in order, a namespace URI holding `}`, cp1252, ISO-8859-1, KOI8-R, every UTF-16 form, 13 malformed parts, 6 unusable encodings) on four Pythons; every distinct real part; the readers' outputs end to end | **held** — 34 / 34 identical results, exception type and message included, on each Python; 0 of 2,009 real parts differ; 0 of 183 reader results differ |
| A6 | the malformed-part messages stay as they were | `str(ExpatError)` against `str(ET.ParseError)` on the 13 malformed parts | **held** — identical text |
| A7 | `_parse_xml` fails only with `ParseError` | the unusable encodings above | **FELL** — `LookupError` / `ValueError` escape; decision 3 |
| A8 | no real Office part carries a document type | every distinct part of the intake | **held** — 0 of 2,103 (`.xlsx`, `.pptx`, `.docx`) contain `<!DOCTYPE` |
| A9 | the C `TreeBuilder` wired directly is fast enough | the 15.2 MB, 754,838-element sheet, best of three | **held** — 1.21× / 1.23× `ET.fromstring`; Python start/end callbacks were 3.8× and were not used |
| A10 | ruff's SIM118 fix for `for key in el.keys()` is safe | read it | **FELL** — `for key in el` iterates an Element's CHILDREN; the loop reads `el.items()` instead |
| A11 | a spy on `ET.TreeBuilder` sees the old reader's builder | ran it on the old tree | **FELL** — `ET.fromstring` builds inside C; on the old code the refusal's NAME is what goes red (said in the spy's docstring) |
| A12 | `match=` catches a refusal relabelled "malformed" | mutant M3 | **FELL for the workbook** until the pattern was anchored (`re.search` found the words inside the relabelled message) |
| A13 | the deck reader's own tests catch a name-spelling regression | mutant M2 (pptx) | **FELL** — `pptx_read` reads no namespaced attribute; only the corpus test goes red, which is why it exists |
| A14 | no new LODESTAR member is needed | the archive rebuilt | **held** — 54 members before and after; `build_lodestar.py` and `test_lodestar_pyz.py` untouched |
| A15 | the installers build in this clone | ran it | **FELL** — the clone is shallow and the MPXJ ref resolved to its graft boundary (DoD 117); `SF_MPXJ_REF=163d1942…` was taken from the GitHub commits API filtered to `tools/mpxj` and its tree hash equals `HEAD`'s (`ce261eff`) |
| A16 | "ADR-0547 made this fix in `importers/mspdi.py`" (the task) | every ref on the remote; the open pull requests | **FELL** — no ref carried an ADR-0547 or that code when the work began (the MSPDI session had not pushed); #739 then opened holding ADR-0547–0549, and the MSPDI session's own #741 opened holding 0550–0551 (and v1.0.302) while this was being verified. This ADR is 0552 and the version 1.0.303; the mechanism was built from the task's description, and #741's `_parse_document`, read once it was on a ref, uses the same hook and the same C builder |
| A17 | pull request #738 has not merged | the API, before branching and before the commit | **held** — open, draft, WIP |

## Verification

* **Red first** — the new tests on `main`'s `src`, whole modules, no filter:
  `tests/reports/test_xlsx_read_numbered.py` **29 failed, 31 passed**: 12 UTF-16 DTD parts read (`DID NOT
  RAISE`), 6 UTF-16 billion laughs refused under the wrong name (expat's amplification limit), 4 CDATA /
  comment parts refused, 6 raw `LookupError` / `ValueError`, and the mutation twin (no hook to disable). The
  UTF-8 cases and all 16 "the same part is read in every encoding" twins passed.
  `tests/reports/test_pptx_roundtrip.py` **24 failed, 49 passed**: 12, 6, 2, 3 and 1 of the same kinds.
  The corpus module passed (on the old code `_parse_xml` IS the oracle); its teeth are the mutants below.
* **Green after:** the three modules 141 passed.
* **Mutants** — each one line of the fix, the four modules run whole, the sources restored from a scratch copy
  and verified by hash (two runs, the same counts):

  | mutant | red |
  | --- | --- |
  | M1 the doctype hook's line deleted — xlsx / pptx | 27 / 25: every DTD refusal in every form, every billion laughs, and the three older DTD tests |
  | M2 attribute names not respelled — xlsx / pptx | 18 (the readers' own tests and the corpus) / **7, the corpus test alone** |
  | M2b tag names not respelled — xlsx / pptx | 35 / 23 |
  | M3 the refusal's re-raise clause deleted — xlsx / pptx | 24 / 25 (relabelled "malformed") |
  | M4 `LookupError` / `ValueError` not caught — xlsx / pptx | 6 / 3 |
  | M5 `buffer_text` off | 0 — not a correctness line; the tree is the same |

  The "read in every encoding" twins stayed green under M1, M3 and M4.
* **The corpus:** the suite compares the 1,228 distinct parts of up to 32 KiB from all 92 packages
  (91 workbooks, 1 deck), and every deck part and every `workbook.xml` / `sharedStrings.xml` rewritten in six
  UTF-16 forms. Outside the suite, every distinct part at every size: **2,009 parts, 562.5 MB, 33,827,524
  elements, 0 differences** for either reader; and the readers end to end on every real package, old tree
  against new: **183 results, 1,929,284 rows, 0 differences**.
* **The archive itself**, on Python 3.10.20 and 3.11.18: the probe's 14 DTD cases refused, 9 of 9 unusable
  encodings named.
* **The gate:** statics on the work commit `bc6b8230`: `ruff check .` 0 under ruff 0.16.1 and 0.16.9 · `ruff format --check .` 0 (1,452 files) · `mypy src/` 0 (190 files) · `bandit -q -r src` exit 0 · `node --check` each file, none failed. The whole suite on that tree, one process, nothing deselected: **7,916 tests = 7,320 passed · 7 failed · 485 skipped · 104 xfailed** (30 min 23 s; the parity-marked tests ran inside it). The seven, each traced to its cause: the two `pdfdetach` tests of `tests/reports/test_pdf_export.py` (this container's shim, red on pristine `main` in the previous session too); the two state-document pins (`test_handoff_top_section_pins_the_current_pyproject_version`, `test_a0923_doc_014_…`), which this commit's documents satisfy; and the three `test_the_converter_pin_is_a_real_touch_not_a_shallow_graft_artifact` — this session's own `git fetch --depth=1` of the MPXJ commit made it a shallow boundary of THIS clone; with one more parent fetched, `tests/installer` gave 75 passed (CI's depth-1 checkout has no such boundary, and `main`'s run #2064 was green on the same pin). On the final tree: statics re-run after the renumbering to ADR-0552, the last rebuild of the archive, the wheel and the installers, and these documents: `ruff check .` 0 (ruff 0.16.1 and 0.16.9) · `ruff format --check .` 0 (1,453 files) · `mypy src/` 0 (190 files) · `bandit -q -r src` exit 0 · `node --check` 69 / 69 · 7,883 tests collected · `build_lodestar.py --check` current. The areas the renumbering touched (the top-level modules, `tests/installer`, `tests/lodestar`, `tests/reports`, `tests/audit`, `tests/guards` and three `tests/web` modules) were re-running on this tree when it was committed; their result is not in this sentence, and this pull request's CI run on this head is the verdict.

## Deliberately NOT done

* **`importers/mspdi.py` is untouched.** It is #741's file (ADR-0550 there); its guard decodes to text first,
  so its open forms differ (no BOM'd bypass).
* **These readers drop the keyword test that #741 keeps.** #741 keeps it beside the hook for parity with #738's
  reader ("hardening may refuse more, never less"); this ADR's task requires a CDATA section or a comment that
  only SPELLS the keyword to be read, and no declaration gets past the hook. The two rules now differ by design;
  the consolidation below has to choose one.
* **No shared module** (decision 4); the consolidation is recorded below.
* **No byte test in front of the hook** (decision 2). `schedule_read` (#738) keeps one beside its hook because
  it replicates the product's MSPDI behaviour; these readers replicate nothing.
* **No `SetParamEntityParsing`, `ExternalEntityRefHandler` or `EntityDeclHandler`.** Every one of them acts
  inside a document type, which no longer gets past its first byte.
* **The corpus test is a sample** (32 KiB a part, the suite's budget); the full comparison is this ADR's
  figure, and the test's module docstring says so.
* **No user-facing sentence changed but the version** — the README and the studio say nothing of the guard.

## UNVERIFIED

* **An expat older than 2.4.1, or a CPython build older than those measured.** The hook stopping the parse is
  measured on expat 2.6.1–2.9.0 under CPython 3.10–3.13; the operator's machines run whatever Python they have.
* **A real Office file written in UTF-16** — the intake has none; the UTF-16 evidence is real content
  re-encoded.
* **CI** — this pull request's run is the verdict on Python 3.11 with coverage, the `floor` job, pip-audit, the
  installer smoke and the `browser` job.

## Consequences

* A workbook or deck part with a document type is refused in every encoding expat reads, before one
  declaration is read; the readers no longer depend on expat's own amplification limit for that.
* A part declaring an unusable encoding is a sentence ("malformed … XML part: unknown encoding: …"), not a
  server error or an exception out of a reader that promises never to raise.
* A part that only SPELLS the keywords in a comment or a CDATA section is read.
* Every real part reads exactly as before; the workbook reader costs about 1.2× ElementTree on the largest one.
* **Follow-up (open):** one hardened part parser for the product — these twins, `reports/schedule_read.py`'s
  `_parse_document` (#738) and `importers/mspdi.py`'s (#741) — once all three have landed.
* **Merge coordination:** #738 rebuilds the same archive — whichever merges second merges `main`, runs
  `python tools/lodestar/build_lodestar.py` and takes the higher LODESTAR version (2.4 over 2.2.2). #739 (ADR-0547–0549) merged as
  `7b05064a` while this was in review, and this branch merged it. #741 holds ADR-0550–0551 and is v1.0.302 — hence 0552
  and 1.0.303 here; it also rebuilds the wheel and the nine installers, so whichever merges second re-merges
  `main` and rebuilds them (`tests/test_state_docs.py::test_adr_numbers_are_unique` guards the numbers).
