# Handoff — 2026-12-04 (b) (the XER path after its adversarial pass: a field's line separator, tab or line break, a column named twice, a doubled or contradicted byte-order mark, NUL padding after %E, an XER under a .mpp/.mpt name and a UTF-16/UTF-32 XER before the CUI guard — each read as the file states it or refused by name; eleven of ADR-0557's claims corrected · ADR-0559 · v1.0.311)

> **A Law-2 follow-up beside the AUDIT-2026-09-23 campaign.** Branch `claude/intelligent-mayer-4pee22`, restarted from
> `main` @ `676ee840`, draft pull request — the OPERATOR merges. **v1.0.311 and ADR-0559 on purpose:** #746 holds
> ADR-0556 / v1.0.308 (the Java lookup) and #748 holds ADR-0558 / v1.0.310 (MS Project XML's text from its bytes — the
> twin the 2026-12-04 brief misnamed "ADR-0556"). Whichever of #746 / #748 / this merges later re-checks both numbers,
> merges `main` and rebuilds the wheel and the nine installers.

**Recorded first — pull request #745's merge (owed by this work commit, observed through the API).** #745 (ADR-0557,
v1.0.309) was marked ready and squash-merged by the operator at 2026-12-04 09:43:36Z as `676ee840` (parent `bb33bd23`),
20 minutes after its check suite went green (11/11); squash tree `a7ec981c` is identical to its head `bb6483e0`'s; the
squash message carries no model name. `main`'s installer-smoke #881 (47309209943) for `676ee840`: success; `main`'s CI
#2114 (47309209942): success (completed 2026-12-04 10:46:17Z). It merged before the session's follow-up (below) was pushed, so this is a new pull
request, and ADR-0557's false claims stand on `main` until this merges.

**What happened.** With #745 green, the session attacked its own "done" (the operator's criterion is about what the
PRODUCT accepts, not what the decoder returns): it found the line splitter, then sent four independent reviewers
(parser, decoder, tests+claims, entry points+cache+Law 1) — 23 findings, each with an executed reproduction; the lead
re-proved every one acted on. Three implementation agents built the fixes red-first in scratch copies; the lead
integrated them in a separate worktree, resolved one conflict between them (a doubled mark: the decoder now refuses
it, so the native-name tests that expected it read moved to the refused table — same outcome as the `.xer` door, the
tests' own principle), re-placed the upload re-route beside `suffix = …` so it shares no line with #748's edits to the
same function, and added the auditor's test teeth.

**What landed (ADR-0559).** Records end only at CR LF/LF/CR; a row is read only under the columns it has (extra non-empty
values, a column named twice, a non-record line inside the tables — refused by name); a U+FEFF where no mark can stand,
and a mark its header contradicts, are refused by name; NUL padding after the final `%E` is read as before (ADR-0557 had
begun refusing it — its regression); every refusal names the file's byte offset; XER content under a `.mpp`/`.mpt` name
(`importers/loader.py::is_xer_content`, after any run of marks) is read by the XER importer at both doors, before the
Java probe; the CUI guard recognises `ERMHDR` in UTF-16/UTF-32 with or without a mark. ADR-0557 carries an amendment
block naming the eleven claims that fell (valid UTF-8 is an assumption too; the doubled mark; the byte offsets; ADR-0556's
identity; four test modules → eight; 80 of 84 cases through both doors; a fourth red-first kind; ADR-0026's text; the
property oracle; "every UTF-32"; the 557/641 figure).

**Verified.** Red first, measured by the lead on `main`'s untouched `676ee840`: `test_xer_encoding.py` 180 failed / 131
passed / 2 xfailed; `test_xer_under_an_mpp_name.py` 93 failed / 9 passed; the guard module on the base hook 57 failed /
122 passed. On the fix: 311 passed / 2 xfailed, 102, 179. Mutants: 37/37 (decoder+parser), 23/23 (door), 26/26 (guard),
5/5 (splitter), the re-placed re-route killed by four tests; the reviewers' surviving mutants of ADR-0557's tests are now
killed (one equivalent, explained in the ADR). Full gate: ruff, ruff format, mypy --strict (190 source files), bandit and `node --check` exit 0; 8,901 tests collected. pytest on the code-final tree, measured before the documents were written: 8,294 passed, 531 skipped, 106 xfailed, 4 failed — the two state-document guards (`test_handoff_top_section_pins_the_current_pyproject_version` and DOC-014), red until this commit wrote the documents, and `tests/reports/test_pdf_export.py`'s `pdfdetach` pair, red identically on `main` in this container (a list-only `pdfdetach` wrapper) and skipped by CI. After the documents, `tests/test_state_docs.py`, `tests/test_standing_rules.py`, `tests/audit` and `tests/guards`: 527 passed, 4 skipped, 104 xfailed, 0 failed. Parity (`pytest -m parity`): 280 passed, 34 skipped.

**Open for the OPERATOR — rulings, nothing changed for them:** (1) a tab inside a field of a row whose last values are
empty still shifts (pinned as a strict xfail; refuse any extra value, or a row wider than its table's others);
(2) a file with no `%E`, and short rows read as 0 (two tests pin today's behaviour); (3) both 8-bit readings are
assumptions (refuse "mixed" files, or say so on the page); (4) whitespace stripping and blank-name fallbacks.
**Found, not fixed — each wants its own pull request:** calendar spans `f|..|s|..` / 12-hour form ignored; multi-project
selection ignores `export_flag`; % complete vs `parse_datetime`; `outline_level` from dots; the parse cache's key ignores
the importer for non-XER formats. Reproductions are in ADR-0559 and the reviewers' reports.

**Traps this session paid for, by name.**
* **A merged PR's documents are on `main` the moment it merges** — #745 merged 20 minutes after green while a review it
  could not yet see was running, so its false claims are on `main` until this follow-up merges. Push a correction as
  soon as one is proven; and see the memory note on fast merges.
* **Parallel agents' patches can be right alone and wrong together**: the door tests encoded the OLD decoder's reading
  of a doubled mark. Integrate in a separate worktree and run every suite on the union before believing either.
* **`"failed" in summary` matches "xfailed"** — a mutation harness's baseline check must match whole words.
* **The `Edit` tool can turn a typed `\uXXXX` escape into the literal character** (an agent caught a literal U+FEFF in a
  regex); write escapes through a script, and grep the bytes after.

**Next.** The operator merges this or not, and rules on the four items above. Then the campaign's queue, as the archived
2026-10-01 handoff and `docs/STATE/AUDIT-2026-09-23.md` hold it.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
