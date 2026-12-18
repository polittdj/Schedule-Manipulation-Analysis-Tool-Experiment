# LANE X — the workbook's printed header and footer follow the session's marking (LAW 1). Lead A181; rulings R-77 (2), R-89.

THE OPERATOR, asked "The Excel workbook's print header and footer say CUI even when the session is marked UNCLASSIFIED. Should
they follow the session's marking?": "2 yes". The record: `worklist.json` Q8 ("reports/xlsx.py:69-78, over-marking, pre-existing")
and stage E's E-02 (`/tmp/claude-0/s/563901153162/scratchpad/build/notes/E-02-v1.json`, `E-02-v1-RETURN.md`: its NOTE F2 "LAW1-313 is wider (LODESTAR's workbook,
POLARIS²'s .docx too)" — read both; testimony).
1. REPRODUCE on the untouched checkout, through the real routes: LODESTAR's workbook export of an Excel list and of a schedule,
   in a CUI session and in an UNCLASSIFIED one; read the .xlsx with zipfile (the sheet XML's `headerFooter`, every sheet) and
   print what each says. Then POLARIS²'s One-Pager workbook the same way (the module is shared).
2. FIX in `src/schedule_forensics/reports/xlsx.py` (and only where the marking reaches it — find how the PPTX / PDF writers are
   handed the session's marking sentence and hand the workbook THE SAME sentence by the same road; invent no second source of
   the words): every sheet's print header and footer carry the session's marking sentence, CUI or UNCLASSIFIED, exactly as the
   slide's strips do; red first (an UNCLASSIFIED session's workbook says CUI today).
3. WHAT MUST NOT MOVE: a CUI session's workbook, byte for byte (hash the members before and after on the pinned populations —
   `tests/reports/test_record_2_2.py` is the tripwire; the F3 digests' xlsx halves; `_MAIN_BYTES`). A pin that moves in an
   UNCLASSIFIED case is named with its reason; one that moves in a CUI case is a DEFECT of your change.
4. THE .docx (POLARIS²'s own report writer) is NOT yours: say exactly what it prints in each marking and where
   (`lead_ruling_needed` is not needed for it: it is recorded for a POLARIS pull request after 2.5.0).
5. LAW 1 hostile feed: a marking sentence cannot carry schedule content, but the header / footer XML is a new sink of a string:
   show it is escaped and that a file name or title with the five marks reaches no header.

YOU OWN: `src/schedule_forensics/reports/xlsx.py`; the ONE call site per program that hands it the marking (name them in your
return before you touch them; if a call site sits in a file another lane holds — `web/onepager_actions.py`,
`reports/session_payload.py`, `lodestar/server.py`, `web/lodestar_actions.py` (lane S), `web/lodestar_schedule.py`,
`reports/onepager*.py`, `reports/schedule_read.py` (the C' unit) — STOP with `lead_ruling_needed`); a NEW test module
`tests/reports/test_workbook_marking.py`; an existing test file only to move a pin BY NAME.
The module is carried by the archive: Python 3.10 syntax, std-lib only, a 3.10 probe, "REBUILD NEEDED". MUTANTS in copies, each
red BY NAME: the marking hard-wired to CUI; to UNCLASSIFIED; taken from the wrong session field; missing on the second sheet.

## AMENDED BY R-92 (read it WHOLE in the rulings file; it WINS over items 2 and 3 above and over "YOU OWN")
- THE SEAM: `render_xlsx(tableset, *, marking: str | None = None)`; None = today's bytes (prove every CUI pin unmoved: the three
  pinning files green with NO pin touched); a call site passes the session's UNCLASSIFIED sentence only in an UNCLASSIFIED
  session — the same constant the slide's strips use there (find it; one source of the words).
- YOU ALSO OWN: `src/schedule_forensics/web/app.py` — ONLY `_export_response`'s call (list every export route that passes
  through it, and show each in both markings); `src/schedule_forensics/lodestar/server.py` — ONLY the export call-site lines of
  `_get` (the `_EXPORT_MEDIA` loop and the risks-template route). Touch nothing else in either file: lane S is editing other
  functions of `server.py` in another worktree and the lead merges the two.
- `web/app.py` is exempt from E501 and is NOT carried by LODESTAR's archive; `server.py` and `xlsx.py` ARE (3.10 probe).

## AMENDED BY R-97 (it WINS) — for the FIXER after the first verifier
- T1: a NEW test module `tests/web/test_workbook_marking_per_request.py` (POLARIS): flip the marking by the real `POST /settings`
  after `create_app`, both directions, read each workbook's header with zipfile; red BY NAME on the verifier's mutant.
- X1: you also OWN, for the false sentences ONLY (list each in pins_moved with old -> new): the tour's sentence in
  `src/schedule_forensics/web/lodestar_studio.py`, the switch's title in `src/schedule_forensics/web/lodestar_shell.py` and
  its pinned test, `lodestar/README.md`, `README.md`, and any other shipped sentence the verifier's RETURN names. Say what is
  TRUE now: the workbook's printed header and footer follow the session's marking. Touch nothing else in those files.

## AMENDED BY R-108 (LEAD-RULINGS-A182.md; it WINS) — for the FIXER after the SECOND verifier
- Fix T-W1, T-X1 and X3 of `notes/LX-V2.json` (tests and test comments ONLY): the per-request module reaches EVERY route through
  `_export_response`, enumerated from the app's own route table, both markings, red BY NAME on W1a / W1b (re-create them from
  `scratch/LX-V2/probes/mutants.py`); the corrected tour and README sentences pinned (red when reverted); the two test comments.
- Do NOT touch X2 (the toast: lane S's file) or J1 (the join test): both are the carry-in JOIN step's (R-108).
