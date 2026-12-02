# Handoff — 2026-12-02 (b) (the workbook and deck readers' DTD guard is the PARSER's: a UTF-16 part declared and expanded an entity past a byte test; an unusable encoding is a named refusal, not a raw exception — ADR-0552 · LODESTAR 2.2.2 · **v1.0.303**)

> **A security fix session, outside the AUDIT-2026-09-23 campaign.** Branch `claude/laughing-galileo-l1qboq`
> from `main` @ `78685917` (#737), with `main` @ `7b05064a` (#739) merged in. The campaign's open disclosures (A0923-CPM-048 / 049 / 050 / 051,
> A0923-CPM-040's demo instance, A0923-IMP-005 and A0923-DOC-003 strict-xfail) are carried UNCHANGED in the
> archived 2026-10-01 handoff and `docs/STATE/AUDIT-2026-09-23.md`; this session touched none.

STATUS (current) — **draft pull request #740** from `claude/laughing-galileo-l1qboq` is open (find it
by that branch name); the OPERATOR merges. Highest ADR on disk **0552**. Version **1.0.303**; LODESTAR **2.2.2**.
Whether any of this is on `main` is read off `main`'s TREE, never off this sentence. QC-1 / QC-2 / QC-3 bind
every session.

**Recorded here (read through the API, 2026-12-02 06:1xZ):** #739 squash-merged as `7b05064a` at
05:58:46Z; the squash tree `642cd5b1` is its head `0354635d`'s tree. `main`'s run for it, **#2074**
(46821082542), was IN PROGRESS when this was written — read its conclusion first. (#737's merge and runs
#2062 / #2064 are recorded in #739's handoff, now the top of the archive.) This branch merged `main` @
`7b05064a`: the four state documents were the only conflict, and they are #739's with this section on top.

## What this pull request does (operator task 2026-12-02)

- **The defect.** `reports/xlsx_read.py::_parse_xml` and `reports/pptx_read.py::_parse_xml` refused a part
  with `b"<!DOCTYPE" in data or b"<!ENTITY" in data`. In UTF-16 every letter of the keyword sits beside a NUL
  byte; expat decodes UTF-16 by itself. Red first on `main` @ `78685917` (Python 3.13 and 3.10): all 10 UTF-16
  cases (BOM; LE / BE without one; and without a declaration at all) READ the DTD part and returned the
  entity's text. The readers take uploaded workbooks (both SRA imports, the One-Pager) and dropped decks
  (LODESTAR's and the One-Pager's restore).
- **What it let through, measured:** internal entities expanded (the tree says what the part does not spell).
  NOT external entities (`undefined entity`), not an external DTD or a parameter entity (nothing fetched); the
  expansion bombs were stopped by expat's own amplification limit, not by the guard.
- **A second defect, same function, found attacking the plan:** a part declaring an encoding expat cannot use
  (`no-such-codec`, `shift_jis`, `base64`) escaped all three readers as a raw `LookupError` / `ValueError` —
  a server error on both SRA routes (they catch `XlsxError` alone) and an exception out of `read_pptx`, which
  promises never to raise.
- **The fix (twins, one in each reader):** expat's own `StartDoctypeDeclHandler` raises the reader's own
  refusal (same message as before) at the START of any document type, in every encoding, before one
  declaration is read; expat drives the C `TreeBuilder` directly; one pass spells `uri}local` as
  `{uri}local` (ElementTree's rule); `ExpatError` / `LookupError` / `ValueError` become "malformed … XML
  part: …", with the doctype refusal re-raised first. No byte pre-test: it was the hole, and it refused a
  CDATA section or comment that only spelled the word.
- **Shipped:** v1.0.303, LODESTAR 2.2.2 (ADR-0546's ruling: new archive bytes, a new number), the archive
  rebuilt (54 members, 1,232,094 bytes), the wheel and the nine installers rebuilt last.

## Measured (the build session; the full tables are ADR-0552's)

| check | result |
| --- | --- |
| red first, `main`'s `src`, whole modules | xlsx module **29 failed, 31 passed**; pptx module **24 failed, 49 passed** — each red for its intended reason |
| green after | the three modules **141 passed** |
| mutants (each fix line broken, sources restored by hash) | hook deleted 27 / 25 red · names not respelled 18 / **7 (the corpus test alone, for the deck)** · tags 35 / 23 · relabel 24 / 25 · encodings 6 / 3 · `buffer_text` 0 (not a correctness line) |
| new parser vs `ET.fromstring`, every real part, every size | **2,009 distinct parts, 562.5 MB, 33,827,524 elements — 0 differences** (the suite runs the 1,228 of ≤ 32 KiB) |
| the readers end to end, old tree vs new | **183 results, 1,929,284 rows — 0 differences** |
| edge cases (comments, CDATA, char refs, attribute order, cp1252 / KOI8-R / UTF-16, 13 malformed, 6 unusable encodings) | **34 / 34 identical** on Python 3.10.20, 3.11.18, 3.12.3, 3.13.18 |
| a raising hook stops expat at once | 0.6–1.3 ms vs ~400 ms for a 40 MB tail; byte index 12 — on all four |
| cost on the 15.2 MB sheet | **1.21× / 1.23×** `ET.fromstring` |
| the shipped archive on Python 3.10.20 and 3.11.18 | 14 / 14 DTD cases refused, 9 / 9 unusable encodings named |
| the gate | statics on the work commit `bc6b8230`: `ruff check .` 0 under ruff 0.16.1 and 0.16.9 · `ruff format --check .` 0 (1,452 files) · `mypy src/` 0 (190 files) · `bandit -q -r src` exit 0 · `node --check` each file, none failed. The whole suite on that tree, one process, nothing deselected: **7,916 tests = 7,320 passed · 7 failed · 485 skipped · 104 xfailed** (30 min 23 s; the parity-marked tests ran inside it). The seven, each traced to its cause: the two `pdfdetach` tests of `tests/reports/test_pdf_export.py` (this container's shim, red on pristine `main` in the previous session too); the two state-document pins (`test_handoff_top_section_pins_the_current_pyproject_version`, `test_a0923_doc_014_…`), which this commit's documents satisfy; and the three `test_the_converter_pin_is_a_real_touch_not_a_shallow_graft_artifact` — this session's own `git fetch --depth=1` of the MPXJ commit made it a shallow boundary of THIS clone; with one more parent fetched, `tests/installer` gave 75 passed (CI's depth-1 checkout has no such boundary, and `main`'s run #2064 was green on the same pin). On the final tree: statics re-run after the renumbering to ADR-0552, the last rebuild of the archive, the wheel and the installers, and these documents: `ruff check .` 0 (ruff 0.16.1 and 0.16.9) · `ruff format --check .` 0 (1,453 files) · `mypy src/` 0 (190 files) · `bandit -q -r src` exit 0 · `node --check` 69 / 69 · 7,883 tests collected · `build_lodestar.py --check` current. The areas the renumbering touched (the top-level modules, `tests/installer`, `tests/lodestar`, `tests/reports`, `tests/audit`, `tests/guards` and three `tests/web` modules) were re-running on this tree when it was committed; their result is not in this sentence, and this pull request's CI run on this head is the verdict. |

## QC-3 — what the plan assumed, and what fell

FELL: "ADR-0547 made this fix in `importers/mspdi.py`" (no ref carried it; #739 then took 0547–0549 and the MSPDI
session's own #741 0550–0551, so this is 0552) · "a raising pyexpat handler only clears the handlers and parsing goes on" (my own prior; it stops at
once, measured on four Pythons) · "`_parse_xml` fails only with `ParseError`" (the encoding escape) · "ruff's
SIM118 fix is safe" (`for key in el` iterates an Element's CHILDREN) · "a `TreeBuilder` spy sees the old
reader" (it built inside C) · "`match=` catches a refusal relabelled malformed" (not until anchored) · "the deck
reader's tests catch a name-spelling regression" (only the corpus test does) · "the installers build in this
clone" (shallow-clone graft boundary; `SF_MPXJ_REF=163d1942…`, verified by the commits API and by tree hash).
HELD: the hook fires before the first declaration (spies, every encoding) · every entity needs a document type
· no real Office part has one (0 of 2,103) · the malformed messages are unchanged · no new LODESTAR member ·
#738 not merged.

## For the operator

- **Applied without asking, yours to overrule:** LODESTAR's own number moved to **2.2.2** by ADR-0546's ruling
  (the archive's bytes changed). If you would rather the next number be #738's 2.4, say so before this merges.
- **Twins, not one module (ADR-0552 decision 4):** the two readers carry the same 30 lines each so that no
  LODESTAR member is added while #738 and #739 edit `tests/lodestar/test_lodestar_pyz.py`. Folding the FOUR
  parser guards (these two, #738's `schedule_read`, #741's MSPDI importer) into one module is the follow-up.
- **Carried from ADR-0545/0546, still yours:** F1–F6, the header price, R3, the D8 list, and ADR-0546's "kept,
  byte for byte" wording.

## Three sessions in flight touch what this one did

- **#738** (LODESTAR 2.4, draft WIP) rebuilds the same archive and will move the same `VERSION` line:
  whichever merges second merges `main`, runs `python tools/lodestar/build_lodestar.py`, keeps the higher
  version.
- **#739** (the Law-1 census, ADR-0547–0549) is MERGED (`7b05064a`) and merged into this branch; its new
  `tests/lodestar/test_lodestar_py310.py` runs the shipped archive on a real Python 3.10 in CI.
- **#741** (the MSPDI hardening — the fix the task called "ADR-0547" — ADR-0550 + 0551, v1.0.302, draft) uses
  the same hook and C builder in `importers/mspdi.py` but KEEPS the keyword test beside it (parity with #738's
  reader); these readers drop it because the task requires an inert CDATA / comment spelling to be read. It
  also rebuilds the wheel and the nine installers: this pull request is 1.0.303 so no two open pull requests
  claim one version, and whichever merges second re-merges `main` and rebuilds.

## Open · UNVERIFIED · deferred

- **UNVERIFIED:** an expat older than 2.4.1 or a CPython build older than those measured (the operator's own
  machines) · a real Office file written in UTF-16 (the intake has none; the evidence is real content
  re-encoded) · CI (this pull request's run).
- **Open:** the one-module consolidation above. ADR-0545's open items 1–17 stand as written.
- **Carried unchanged:** ADR-0543's ruling, ADR-0544's deferred list, the campaign.

## Traps this session paid for, by name

- **A guard on BYTES does not guard a parser that reads CHARACTERS.** Put the refusal where the parser decides.
- **The ADR number moved three times before it was pushed** (0547 → 0550 → 0552). Three sessions claimed 0547; list the open pull
  requests' ADR files immediately before numbering, not at session start.
- **A linter's autofix can be a bug:** SIM118 reads `el.keys()` as a dict's; an Element iterates its children.
- **`pytest.raises(match=)` is `re.search`:** a relabelled message that QUOTES the old one still matches. Anchor it.
- **A spy on a Python class cannot see what C builds.** Say which code the spy can see.
- **The shallow clone's graft boundary again** (DoD 117): the installer build refuses it; take the true ref
  from the commits API and let the build verify the tree.

## Next

1. Steward the pull request to green on its FINAL head (the operator merges); read every job's own line.
2. After it merges: record the squash SHA, the tree comparison and `main`'s run in the next work commit.
3. The one-module consolidation, once #738 and the MSPDI work are on `main`.
4. The audit campaign is where the kickoff prompt's resume line says (default next lane: WP-MET).

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
