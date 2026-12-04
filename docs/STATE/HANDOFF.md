# Handoff — 2026-12-04 (the XER decoder establishes the file's encoding from its bytes or refuses the file by name: UTF-16 without a byte-order mark and every UTF-32 now load; a Windows-1252 byte that code page leaves undefined, a stray NUL, malformed wide text and an unestablished wide file are refused with the cause; a UTF-8 mark no longer eats a leading table · ADR-0557 · v1.0.309)

> **A Law-2 fix beside the AUDIT-2026-09-23 campaign**, at the operator's brief of 2026-12-04: the XER importer's
> `decode_xer_bytes` (`importers/xer.py`) tried a UTF-16 byte-order mark, then strict UTF-8, then `cp1252` with
> `errors="replace"`, so a BOM-less UTF-16 XER never reached the UTF-16 branch. Branch `claude/intelligent-mayer-4pee22`
> from `main` @ `bb33bd23`, draft pull request — the OPERATOR merges. **v1.0.309, not 1.0.308, on purpose:** the brief
> places ADR-0556 (the same defect class in the MS Project XML importer) on branch `claude/kind-dirac-rfs1tm`, which was
> on no pushed branch when this was written, and it will most likely take 1.0.308. Whichever merges second re-checks
> both numbers.

**Recorded first — pull request #744's merge (owed by this work commit, observed through the API).** #744 (LODESTAR
2.4.0, ADR-0555, v1.0.307) was squash-merged by the operator at 2026-12-04 03:51:43Z as `bb33bd23`; squash tree
`86161b14` is identical to its head `2067c991`'s. `main`'s own CI #2096 (47262301969) and installer-smoke #876
(47262302129) for `bb33bd23`: **success**. Its title said WIP and its description "do not merge", so `main` carries three
unfilled placeholders from an unfinished close-out: `@@GATE@@` in the handoff section this rotation moved to the top of
`HANDOFF-ARCHIVE.md` (verbatim, as the rotation requires), `@@LOG-GATE@@` in that session's `SESSION-LOG.md` entry and
`@@ADR-GATE@@` in `docs/adr/0555-…`. They hold figures only that session measured; **not filled here**. What #744 still
owes is listed on #738's branch (`claude/nice-fermi-vwsjau`), `docs/STATE/lodestar-2.4-build/NEXT-SESSION.md`.

> **Read with #747 (documents only; this paragraph was added when #747 merged `main` into its branch).** The
> paragraph above describes `main` as #745 found it. #745 itself merged at 2026-12-04 09:43:36Z as `676ee840`. Once
> #747 is merged, #744's three placeholders are filled and its corrected record stands in `HANDOFF-ARCHIVE.md`'s
> top section, `SESSION-LOG.md` and ADR-0555: the sentences above about "three unfilled placeholders", a section kept
> "verbatim" and figures "not filled here" then describe `main` before #747, not after it.

**The brief, re-proved — one premise fell.** The decoder output is exactly as the brief says (a NUL after every
character, cp1252 mojibake). But end to end — `parse_xer` and the upload route's `_parse_upload` alike — a BOM-less
UTF-16 file was **refused**, not shown with a wrong name: "XER has no PROJECT table", a false reason. Every UTF-32, with
or without a mark, was refused the same way (UTF-32-LE's mark `FF FE 00 00` was taken for UTF-16-LE's). Wrong names
**were** real, from inputs the brief did not list: a Windows-1252 byte that code page leaves undefined (`0x81`) shown as
U+FFFD; a NUL inside an 8-bit file shown inside the task name; a UTF-8 mark before a `%T`-first document gluing U+FEFF
to that line and dropping the table from an accepted file (every task's WBS `CC.DESIGN` → `None`).

**The population, measured before the rule.** Every tracked file (2,405), every tracked ZIP's members, the 18 gzip
payloads and the five nested archives' heads, sniffed for `ERMHDR` / `%T` in UTF-8, UTF-16-LE/BE and UTF-32-LE/BE: ONE
XER — `tests/fixtures/xer/commercial_construction.xer` (2,010 B, ASCII, no NUL, no mark, two `#` lines before `ERMHDR`).
`00_REFERENCE_INTAKE/` holds no XER in any encoding or container. No real P6 export exists to measure.

**What landed (ADR-0557).** `decode_xer_bytes`, still the one chokepoint both doors use: (1) a byte-order mark
establishes the encoding — UTF-32 before UTF-16, the UTF-8 mark stripped — and the rest decodes strictly; (2) with no
mark, a NUL byte means the file is not 8-bit text, and only the header — `ERMHDR` or `%T` in exactly one of
UTF-16-LE/BE, UTF-32-LE/BE — establishes it, otherwise "XER encoding cannot be established … refused rather than
guessed"; (3) with neither, strict UTF-8, then strict Windows-1252 (the legacy fallback the brief said to keep), its
five undefined bytes refused by name; (4) decoded text holding U+0000 is refused. Every refusal is an `ImporterError`
naming the file's own byte offset. Tests: `tests/importers/test_xer_encoding.py` (84 cases, every case through both
doors, one through a real upload and the rendered page, and a seeded property over 5,605 byte strings).

**Verified.** Red first on the untouched decoder: 65 failed, 17 passed (the 17 guard what must not change); the offset
test, added later, 2 of 2 red. On the fix: 84 passed. Before/after through both doors: the six wide cases flip from
the false refusal to the right name, `0x81` and the BOM'd odd-length file now refuse by name, the doors agree in every
row. Fifteen mutants in a sandbox copy (baseline 84 passed), **all killed**, including each door bypassing the decoder;
every test function went red by name under at least one. The parse cache's key moves (`engine_version()`
`eb38015534c80f37` → `bd043341dbbd1cd9`), so no stale parse is served. Full gate: ruff, ruff format, mypy --strict (190 source files), bandit and `node --check` exit 0. pytest on the code-final tree, measured before the documents were written: 7,884 passed, 531 skipped, 104 xfailed, 4 failed — two are the documents' own guards (`test_handoff_top_section_pins_the_current_pyproject_version` and DOC-014), red until this commit wrote the documents, and on the final tree they and every audit, guard, state-document, LODESTAR and installer test pass (557 passed, 4 skipped, 104 xfailed); two are `tests/reports/test_pdf_export.py`'s `pdfdetach` pair, red identically on `main` @ `bb33bd23` in this container, whose `pdfdetach` is a list-only wrapper. Parity (`pytest -m parity`): 280 passed, 34 skipped.

**Deliberately NOT fixed — open for the OPERATOR.** The Windows-1252 fallback reads any 8-bit file that is not UTF-8 as
Windows-1252, so a cp1251 file (`Привет` → `Ïðèâåò`) and a UTF-8 file with one stray byte (`Café Ω` → `CafÃ© Î©`, every
UTF-8 name in the file) still load as their Windows-1252 reading — exactly as on `main`. No byte rule tells them from a
genuine Windows-ANSI export: the rule that tries ("refuse a file mixing valid UTF-8 with non-UTF-8 bytes") refuses
genuine French text (`« CAFÉ »` with its no-break spaces holds the UTF-8 pair `c9 a0`). Two options need a ruling:
refuse "mixed" files anyway, or tell the analyst on the page that a file was read as Windows-1252 by assumption (a UI
change). Also not done: a shared encoding helper with ADR-0556 (its text was unreadable here); the upload route's MS
Project XML branch (`errors="replace"`, `web/app.py:8047`) is ADR-0556's scope.

**Traps this session paid for, by name.**
* **A mutation harness whose baseline is not green measures nothing.** Its first run printed "survived" for all fifteen
  mutants: the sandbox's overridden `HOME` hid the user site-packages, so collection failed every time. The harness now
  refuses to run unless the baseline reads "N passed" — had it counted "not passed" as "killed", it would have reported
  fifteen kills.
* **The converter pin, fetched at depth 1, becomes a graft boundary** (paid a SECOND time — the 2026-12-03 session paid
  it at 23:00Z). The shallow clone made `build_installers.py` refuse the boundary `3db94b14`; the GitHub commits API
  (`path=tools/mpxj`) named `163d1942`, the pin the installers already carry, tree-identical; fetching it with
  `--depth=1` put it in `.git/shallow` and `test_the_converter_pin_is_a_real_touch_not_a_shallow_graft_artifact` went red
  (3 cases) until `--depth=2`. **Fetch the pin at depth 2, then `SF_MPXJ_REF=163d1942030851cae63bbf6cb50e8ed37795bb5a`.**
* **Bump the version and build the installers BEFORE the long suite.** The lockstep test is red by construction until the
  wheel embeds the new `src/`; a run started earlier with `-x` would have stopped there and hidden everything after it.
* **This container had neither the project's dependencies nor `build`:** `python -m pip install -e '.[dev]'` (as CI does),
  then `python -m pip install build`. Test output that carries NUL bytes makes `grep` call it binary: `grep -a`.

**Next.** The operator merges this or not, and rules on the Windows-1252 residual. When ADR-0556 lands, compare its rule
for MS Project XML with this one; a shared helper is a follow-up. Then the campaign's queue, as the archived 2026-10-01
handoff and `docs/STATE/AUDIT-2026-09-23.md` hold it.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
