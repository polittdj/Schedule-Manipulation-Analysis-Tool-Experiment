# STATE-DOCS-DRAFT — HANDOFF STATUS section, SESSION-LOG entry, LESSONS-LEARNED Part VIII entries (draft, 2026-12-18)

Drafted by STAGE-F-DRAFT (read-only). **Placeholders to fill before commit:**
- `{{HIGHEST_ADR}}` — the highest ADR on disk at the commit (ADR-0574 if the six drafts land as numbered; 0558 / 0560 /
  0561 / 0562 stay reserved by open POLARIS PRs #748 / #751 / #752 / #753).
- `{{PKG_VERSION}}` — pyproject's version (recommended 1.0.321; VERSION-PLAN.md B).
- `{{LODESTAR_VERSION}}` — 2.5.0.
- `{{HEAD}}`, `{{CI}}` — the head the hand-over is built from and its check-runs (read off the API, never written from memory).
- `{{R34}}` — R3 + R4's loop result and carry-in commit; `{{ICON}}` — the icon's carry-in commit; `{{OPERATOR}}` — the
  operator's answers (icon A / B, the in-page star, question 3, the F-1 words) and their test result.

Mechanics (CLAUDE.md, ADR-0246): MOVE the current `HANDOFF.md` section (the 2026-12-17 TOOLING / v1.0.320 one) to the TOP
of `HANDOFF-ARCHIVE.md`, demoting `# Handoff` -> `# (prior) Handoff`, and REPLACE it with the section below. Keep the
single `# (prior) handoffs — archived` pointer. `test_state_docs.py`: the highest ADR in BOTH docs; the version in the top
section; <= 64 KB; one `# (prior)` heading. Also NEXT-SESSION-PROMPT's closing line (DOC-014).

---

## 1. HANDOFF.md — the new STATUS section (replaces the current one)

```markdown
# Handoff — 2026-12-18 (LODESTAR 2.5.0: schedules drawn from their own status date, every printed sheet marked, reader and record bounds, the converter pinned and named, a restored file's shading said, a compass icon · ADR-0569 … {{HIGHEST_ADR}} · v{{PKG_VERSION}})

> **Next-session card (ADR-0564):** the operator's order stands (R-186): finish LODESTAR 2.5.0, deliver it to their
> computer, THEY test, THEN #738 merges. The POLARIS critical-path audit (session19/CP-AUDIT/PLAN-APPROVED.md, the
> deferred part) begins ONLY after the operator types "GO", in a NEW session. Model: Opus 5.5 lead; a NUMBERS / LAW 1
> step gets its Fable verifiers (Fable's week reset 2026-12-17 05:00Z).

> Written by lead A186 (session 20 of the LODESTAR 2.5 build) on `claude/nice-fermi-vwsjau` (PR #738). CI's result is
> read off the pull request's checks, never off this file. The archive's top section (v1.0.320, the mypy 2.5.0 fix) and
> ADR-0568's section below it still stand.

STATUS (current) — Highest ADR on disk **{{HIGHEST_ADR}}**. Version **{{PKG_VERSION}}**; LODESTAR **{{LODESTAR_VERSION}}**
(`python LODESTAR.pyz --version`). Head {{HEAD}}; CI {{CI}}. Whether any of this is on `main` is read off `main`'s TREE,
never off this sentence. QC-1 / QC-2 / QC-3 bind every session.

## What landed on #738 (LODESTAR 2.5.0; each lane: builder, Fable first or second verifier, one fix loop, the lead's carry-in)

- **Lane P — print, LAW 1 (ADR-0569).** Each slide prints on a sheet of its own between its two strips at any paper and
  scale (the sheet is the page area); LODESTAR serves POLARIS's `printguard.js` unchanged (brand rule; the selection is
  cleared so "Selection only" is not offered); another browser, scripting off, or a page with nothing to print gives ONE
  marked sheet that says so; the guard and its children forced three ways. CI job `print-marking` runs FOUR modules,
  floor **411** = 89 + 122 + 18 + 182 (ADR-0568's archived "two modules … 211" sentence is superseded). Carried d02bbcb;
  CI 12 / 12.
- **Lane R — reader and record bounds (ADR-0570).** R1 + R2 (carried f135412; CI 12 / 12): an MS Project XML read as
  UTF-8 only or refused by name; one nesting bound (64) at every record door, its scan flat in memory (F-MEM: a 32 KB
  PDF's restore peak 2,069 MB -> 121 MB); a record's rows held to a sheet (1,048,576 rows, 16,384 wide, 20,000,000
  cells); reader refusals in fixed words. R3 + R4 {{R34}}: each side of a Compare headed by its own file; a duration's
  heading names its day ("d = 8 h"); a slide draws 0002-01-01 … 9998-12-31 only, every other date refused where it
  enters (0 HTTP 500 at 72 doors). **R4 changes POLARIS² behaviour through four shared modules** (onepager,
  onepager_risks, onepager_actions, session_payload): see the ADR.
- **Lane DD — the data date (ADR-0571).** The drawn schedule's status date (Compare: the CURRENT's); a typed date wins
  on both pages; the computer's date where a file has none; a CURRENT earlier than its PRIOR is always called out (the
  operator's answers, R-178). Carried 9ac9c8b.
- **Lane RS (ADR-0572)** and **lane CONV (ADR-0573)**, carried earlier (2a9e2f7, ace4c94): a restored file's shading is
  said on the page; a .mpp is converted only by the converter LODESTAR was built with (25 files hashed), named on the
  card and console — confirmed on the operator's Windows machine (R-158, R-159).
- **The compass icon (ADR-0574, amends ADR-0541 §6)** {{ICON}}: a nautical compass instrument, not a star, under new
  file names; `py -3 LODESTAR.pyz --shortcut` rewrites an existing shortcut (a pyz replaced in place writes nothing).
- **Lane JOIN (R-151 / R-152)**: POLARIS's `base.css` prints the One-Pager deck's strips in the page banner's ink
  (black on white) — a POLARIS print change reaching `main` with #738.

## Owed before the merge (in this order)

1. {{R34}} carried; the icon carried; stage F's README / ADRs / versions; CI 12 / 12 on the head; an independent review.
2. **Deliver the build** (R-165 owed): a hand-over zip (LODESTAR.pyz + mpxj/) with its SHA256, PowerShell one command per
   block (Invoke-WebRequest -> Get-FileHash -> Expand-Archive -> `py -3 LODESTAR.pyz --shortcut`), telling the operator it
   REPLACES the Desktop shortcut that starts TEST-CONV, and that the command also starts LODESTAR (F5 on the Desktop if
   the old picture shows). What to test: their Large Test File, print, Compare, the data date from the status date.
3. **The operator's test passes (their words)** -> #738 merges `main` (merge commit, never a rebase), CI 12 / 12, the
   lead squash-merges (ADR-0564) — after the Codex review's summary lands (R-148).

## Open questions for the operator (defaults stand until answered)

- Icon drawing A (upright needle, N on the bezel) or B — default A. Leave the in-page "✦ LODESTAR" / "Take a star fix" —
  default yes. {{OPERATOR}}
- Question 3 (R-193 N1): a chosen duration's day in its label moves the slide count 2 -> 3 on 3 of 58 files — keep as
  ruled (default) or headings only.
- The F-1 words (R-178 answer 4, "I don't understand your question"): re-asked in plain words with a screenshot.
- R-180 F8: with a status date, the only way back to today's date is typing it — acceptable?

## Carried forward

- **Disclosed limits** are in ADR-0569 … {{HIGHEST_ADR}} (each ADR's "DISCLOSED LIMITS"); the stage-E backlog is
  `docs/STATE/lodestar-2.4-build/wip/notes/{{session}}/STAGE-E-BACKLOG.md`.
- **POLARIS items after 2.5.0** (POLARIS paused, R-142): its converter (the installed copy runs the July converter; its
  Java lookup trusts JAVA_HOME — `SF_JAVA` = Zulu 22 is the operator's workaround, R-157); `tools/mpxj/setup.*` without
  `--release 17`; its print guard's missing position force (R-182); the CP audit (after "GO").
- Everything in the archive's top two sections stands.
```

---

## 2. SESSION-LOG.md — the new entry (appended at the bottom)

```markdown
## 2026-12-18 — LODESTAR 2.5.0 close-out on #738: lanes P, R (R1-R4), DD, RS, CONV, the compass icon (ADR-0569 … {{HIGHEST_ADR}}; latest {{HIGHEST_ADR}}) · v{{PKG_VERSION}}

- Leads A185 (session 19, 2026-12-17) and A186 (session 20, 2026-12-17/18) on `claude/nice-fermi-vwsjau` (PR #738).
  Notes: `docs/STATE/lodestar-2.4-build/wip/notes/session19/`, `session20/` (LEAD-RULINGS-A185 R-175 … R-187,
  LEAD-RULINGS-A186 R-188 … {{last ruling}}).
- **Carried, in the measured order P -> R1 + R2 -> DD -> R3 + R4:** d02bbcb (lane P; pyz 1,962,306 B / 60 members; CI 12 / 12
  at 02:48Z), f135412 (R1 + R2; pyz 1,974,651 B; CI 12 / 12 read 05:45Z), 9ac9c8b (DD; pyz 1,988,875 B; local gate statics
  clean, 918 passed, 2 skipped), {{R34}}, {{ICON}}. Each carry-in rebuilt LODESTAR.pyz, the wheel and nine installers
  (`SF_MPXJ_REF=163d1942…`; 9 of 9 pin it).
- **Verifiers:** lane P P-V2 (Fable second verifier), P-RV4 (411 passed); R1 + R2 R12-V1 / R12-V2 x 2 / R12-RV3 (Fable);
  DD DD-V1 / DD-V2 (Fable); R3 + R4 R34-V1 (Fable) {{and R34-V2}}; icon ICON-B / ICON-V (Opus). Lanes RS and CONV ran on
  Opus only (Fable spent until 2026-12-17 05:00Z) — said in their ADRs.
- **Found and fixed in the loops:** lane P PRODUCT-1 (a `body *` rule blanked the guard sheet; latent); R1 + R2 F-MEM
  (the depth scan's one regex frame per escape — 2,069 MB for a 32 KB PDF); R-185 F1 (the implicit row number unbounded);
  DD F1 (a typed date hid the reversed-roles alert); R-189's ruled xlsx "equivalence" refuted by DD-V2 (T-1).
- **The lead's own errors, recorded:** R-190 (a whole round re-run while the predecessor's container was alive: ~2.1 M
  subagent tokens); R-191 (a `git fetch --depth 1` made 163d1942 a graft boundary: the guard fired correctly, 3 tests);
  R-193 (a `git reset` under a running gate spoiled DD's first local gate run); R-189 (an equivalence ruled without a
  witness).
- **Operator:** R-178 (six answers), R-186 (the order: finish 2.5.0, a compass icon, their test, then merge; the CP audit
  after "GO"), {{OPERATOR}}.
- Close-out gate: {{statics; the suite in chunks; CI on the head}}.
```

---

## 3. LESSONS-LEARNED.md — Part VIII entries (newest first, inserted above "### 2026-12-17 — Green on 2026-12-12 …")

```markdown
### 2026-12-18 — A gate is an instrument: the lead reset the tree under its own running gate (R-193)

* **What happened.** DD's local gate was started on the carry-in tree; the lead then ran `git reset` in the same tree for
  the next step. The gate's first run read a tree that changed under it and its result was void; it was re-run on a
  settled tree (statics clean, 918 passed, 2 skipped).
* **The lesson.** QC-1's "never mutate the instrument" binds the lead too, not only the agents: a tree with a gate (or a
  census, or a verifier) running on it is frozen until that run ends. Run the next step in a separate worktree.

### 2026-12-18 — A guard that fires on the lead's own fetch was RIGHT: a depth-1 fetch makes a graft boundary (R-191)

* **What happened.** To rebuild the installers in a fresh shallow clone the lead fetched the pinned MPXJ commit
  163d1942 with `--depth 1`. Three converter-pin guard tests went red: the commit was now a shallow GRAFT boundary, the
  exact artifact the guard (DoD 117, fixed for worktrees in #760) exists to refuse. With `--depth 2` they passed.
* **The lesson.** When a guard goes red after your own setup step, suspect the step before the guard. Fetch a pinned
  commit with its parent (`--depth 2`) when a guard judges it as a non-graft.

### 2026-12-17 — An instrument that is not committed is lost: the DD census was rewritten three times (R-180 F4, R-189)

* **What happened.** DD's NUMBERS line (72 files, 10,375 shaded, 274 named under the clock and the default) is judged by a
  census script. It lived in an agent's scratch and was lost with DD-F2's container; the next writer counted "shaded"
  differently (8,688 vs 10,375); it was lost AGAIN with a later container. The third writing pinned the clock, defined
  "shaded" in its docstring, and was committed as `census_dd.py.txt` with its two outputs — and two later verifiers
  reproduced it to the digest.
* **The lesson.** A number's provenance includes the instrument that produced it. Commit the instrument (as `*.py.txt`
  under the notes, so the linter does not read it) in the same push as the number, with its clock and its definitions.

### 2026-12-17 — A ruled "equivalence" is a claim, and a second verifier refuted it (R-189 -> R-192)

* **What happened.** A survivor mutant (V4: a different date for the Compare Excel export) left the workbook
  byte-identical on the pair tested, so the lead ruled it an EQUIVALENCE ("the xlsx draws no data date") and a docstring
  pinned the reason. DD's Fable second verifier found the workbook's Notes sheet states the deck's slide count — and the
  count moves with the data date (6 of 12 ordered pairs). The product was right; the ruling and the docstring were wrong.
* **The lesson.** "Equivalent" is ADR-0564's strongest dismissal and needs the same proof as any claim: an argument over
  the whole input class, not one pair. Byte-identical on one pair is a sample.

### 2026-12-17 — Two blind Fable second verifiers of one round found different defects (R-190)

* **What happened.** Because the round ran twice (below), lanes R1 + R2 had two independent Fable second verifiers on the
  same tree. One found F-MEM (the depth scan kept one regex repeat frame per escape: a 31 KB PDF peaked the server at
  2,065 MB, and under a 1,500 MB limit a named refusal became a 500 — a regression this lane created); the other did not.
  They agreed on lane P and the icon.
* **The lesson.** n = 2 for "one Fable second verifier is not exhaustive". A verifier's clean verdict bounds what it
  looked at; memory under adversarial input is a dimension to name in the brief, not to hope for.

### 2026-12-17 — Two leads ran one round because the hand-off card did not say the old container was alive (R-190)

* **What happened.** Session 20 started in a new container the same minute session 19 handed off. The card said "IF THIS IS
  A NEW CONTAINER" re-run round 2; the new lead found no round-2 returns on disk and re-ran all of it. The OLD container
  had not died: its workflow finished and its results were pushed at 23:04Z, about two hours after the
  hand-off (20:55Z). Cost: about 2.1 M subagent tokens of
  duplicate work.
* **The lesson.** "This container is new" does not mean "the old one is gone". Before re-running a predecessor's in-flight
  work, read the predecessor's session status (`list_sessions` / `get_session`) and fetch the branch once more; a card that
  hands off live work names the workflow id and says how to tell whether it is still running.

### 2026-12-17 — A dry run is not the run: `git apply --check` passed and `git apply -3` did not (R-193)

* **What happened.** The hand-off card said the R3 + R4 prototype "applies with -3, no conflict" on the combined tree; the
  lead had run `--check`. The builder's real `git apply -3` returned rc=1 ("lacks the necessary blob") and one hunk had to
  be placed by hand.
* **The lesson.** Write in a card what was RUN ("`--check` passed"), not what it implies ("applies"); the next reader
  then knows to apply for real before building on it.
```

Optional (the drafter's, from the rulings; the lead decides): 2026-12-17 "Plan mode binds every running agent: three
verifiers went read-only mid-campaign" (R-186); 2026-12-12 "A notes folder is not outside the linter" (R-174) and
"Quote every heredoc the lead writes" (R-173) — not found in LESSONS on the tree by grep.
