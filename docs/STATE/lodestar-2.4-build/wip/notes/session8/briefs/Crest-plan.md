# Brief — RE-PLAN the REST of stage C (LODESTAR 2.5.0), ruling 16 aside, against the tree as stage C's core left it

Read $B/COMMON-S8.md first (B=/tmp/claude-0/s/422178489013/scratchpad/build). Your id: `Crest-plan`. Notes: $B/notes/Crest-plan.md.
Scratch: $B/scratch/Crest-plan/. You write a PLAN and BRIEFS; you build nothing and edit no file of the repository.

WHY. Session 7 planned stage C as fifteen sub-stages (docs/STATE/lodestar-2.4-build/wip/notes/session7/plan/STAGE-C-PLAN.md, its
briefs under plan/briefs/, its revision plan/REVISION-C.md; maps under session7/maps/). Then a CUT of it — "C-core" — was built
in one piece (commit `ced1bfd1`; what it built, changed, left out and did not verify: session8/Ccore.md and session8/S8-lead.md
under docs/STATE/lodestar-2.4-build/wip/notes/). The old briefs no longer match the tree. The builders of the rest will run on
a model that is NOT the lead's: a brief must say exactly what to build, where, and how it is proven.

SCOPE.
- IN: everything of stage C that C-core did not build and that is NOT ruling 16: C0 (the instruments), C1a's rest (the
  cross-origin GET rule, a repeated JSON key refused, the Windows bind), C1b (the script: no page reload, a select that
  commits, queued submissions, kept panels / text / focus, a drop on a card — `upload()` builds `FormData(zone)` and throws
  on a non-form zone: Ccore.md finding 2), C1c (the page's hygiene: the browser opt-outs, what is hidden and shown with
  scripting off), C2b's rest (A1 a schedule that REPLACES a mapped one keeps its fields where the new file carries them, A3
  a target of up to 18 digits, A5, A9, A10), C5b's rest ("Use the PRIOR schedule's fields", `SCHEDULE_HELP`'s words, what the
  tables do with an extra the other slot lacks), C6's rest (the picker of the rows the CURRENT schedule selects — never a
  list of the schedule's tasks: R-L1 (2)), C10 (the whole-page census, tests and findings), and what Ccore.md lists as
  UNVERIFIED (each becomes a named test in the sub-stage that owns its file). Also B11's V1 and V3 (session7's hand-off:
  three sentences of a schedule pair still say "row(s)" / "list"; the paused one-file patch
  session7/B11fix-worktree-PAUSED.patch and its brief session7/briefs/B11fix.md) — place them in the sub-stage that owns the file.
- OUT, and say so in the plan: ruling 16 in every form (C3, C4, C7, C8, C9: it touches NUMBERS and waits for the operator's
  answers and for the lead's model); every painter / layout change (stage D2); stage E; stage F; `lodestar/README.md`.

DO, IN THIS ORDER.
1. Read: CONTRACT.md's operator sections (the ask; rulings 1-18), D5, D7, G35, G39, G49, G51, R-L1; STAGE-RULES.md; the old
   plan whole; REVISION-C.md; the old briefs of the IN list; Ccore.md; S8-lead.md; map C-M1 and C-M4 (what exists, the
   census of options), C-M2 §§ on the GET surface. (All under docs/STATE/lodestar-2.4-build/.)
2. ESTABLISH WHAT THE TREE HOLDS NOW, by reading the code at `89e70076` and RUNNING it (a scratch copy; the existing tests,
   a live server through tests/lodestar/lodestar_probe.py, the new tests/lodestar/test_lodestar_studio_schedule_controls.py):
   for every sentence of each old IN brief say BUILT (name the function / test), PARTLY (what is missing), NOT BUILT, or
   SUPERSEDED by a decision of C-core (name it: e.g. `waits_for_fields` lives in reports/onepager.py; the card is no drop
   zone; every select has a visible submit button; the script is untouched).
3. Write `$B/plan8/REST-OF-C-PLAN.md`: (a) that table; (b) the sub-stages that remain — id, one line, files OWNED (one owner
   at a time; a table), what it depends on, and GROUPS whose members share no file and may be built at the same time in
   separate worktrees; keep the number small (merge old sub-stages where C-core already merged their files — aim for six
   to eight, each a few hours of one builder); (c) QC-3: every load-bearing assumption of YOUR plan, each attacked with an
   executed check and its printed line; (d) what stays UNVERIFIED; (e) questions for the LEAD (design choices, each with
   your default) and for the OPERATOR (plain words; only what is theirs).
4. Write one brief per sub-stage, `$B/plan8/briefs/<id>.md`, that STANDS ALONE for a builder who has read only
   COMMON-S8.md, CONTRACT.md's named parts and STAGE-RULES.md: checkout; files owned; IN (numbered, exact: the function,
   the route, the words on the page, the ids and data- hooks); OUT; the red-first tests BY NAME in a named file (each must
   be able to fail: say the state in which it is red); pins that move by name; the gate (named test files, one pytest at
   a time; whole-tree ruff / format; mypy src/; bandit; node --check for a script; the changed archive members under the
   real Python 3.10; "REBUILD NEEDED"); the renders to save and look at; the return shape (under 300 words). Mark in each
   brief any item that touches Law 1 (what may be read or may leave) with "LAW 1 — the lead's model checks this".
5. Keep C-core's decisions unless you REFUTE one by execution; then say so under "what fell".

RULES THAT SHAPE THE PLAN (from the contract and the old plan; re-check each): every control is a plain form that works with
scripting off — never a checkbox; an option the loaded files cannot support is HIDDEN with ONE plain line (ruling 15), OFF and
clear stay wherever a document holds the state; page-only names never leave (G35, G49, R-L1 (2)) and no response lists the
schedule's tasks; `/api/state` gains no key; no new session attribute; an Excel list's world does not move
(tests/reports/test_record_2_2.py is the tripwire); B11's words census reads the SOURCE (a literal with "row", "column",
"sheet", "skipped", "usable" must be typed in its TABLE); the archive carries std-lib-only, Python-3.10 code; the tour stays 7.

RETURN (under 350 words): the path of the plan; the sub-stages (id — one line — group); what you found BUILT that the old
plan still asked for; what fell; the three assumptions you trust least; the questions for the lead and for the operator.
