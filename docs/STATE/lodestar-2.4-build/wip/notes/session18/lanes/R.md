# Lane R — the reader's and the record's robustness: DESIGN, ATTACK, FOLD (session 18, lead A184). Nothing is built in this round.

THE ITEMS (each a ruling already made; the designer finds HOW, by measurement, and may not trade a ruling away without a question):
- E-08-F2 (LAW 2; R-89): an MS Project XML that DECLARES a single-byte encoding (ISO-8859-1 / windows-1252), or declares UTF-8 over
  bytes that are not valid UTF-8, is read as UTF-8 and draws U+FFFD with a PASS toast. RULED: REFUSED BY NAME (a declared encoding
  that is not UTF-8; bytes that are not valid UTF-8) — never read by the declaration (G14 stands), never drawn garbled.
  Evidence: `$B/notes/E-08-v1.md`, `E-08-v2.md` (+ RETURN, .json). NOTE: POLARIS's product side got ADR-0558 on main
  ("an MSPDI file's text is established from its bytes or refused by name") — PR #748, NOT merged (POLARIS paused): read it via
  `gh` for its measured lessons only; LODESTAR's reader is its own.
- E-11-F1 (LAW 2; R-91): Compare pairs an EXTRA field by its id alone, so where the two files give one id two NAMES, PRIOR's values
  stand under CURRENT's label (page and Excel). RULED: each side's values are headed by ITS OWN file's label; where they differ
  the page says so in words; the same for the swimlane and include fields copied by "use the other schedule's fields". Never a
  silent pairing. Evidence: `$B/notes/E-11-v1.md`, `E-11-v2.md`.
- E-11-F2 (LAW 2; R-91): a DURATION extra's day is named nowhere ("19 d" beside "15.2 d" for one 9,120-minute task under an 8- and
  a 10-hour day). RULED: the day is named TO THE READER where the figure stands (the extra's heading: the hours of the day it is
  counted in), not only in the ADR.
- E-20-F1 (TEETH; R-89): no test reads a SCHEDULE on Python 3.10 (the archive's floor). Evidence: `$B/notes/E-20-v1.md`.
- R-110 D1 (LAW 2 / R-94's "one input, one answer"): one record, two answers on 3.10 and 3.13 by nesting depth.
- R-110 D2: RecursionError escapes `read_pptx` -> HTTP 500 with the session untouched.
- R-110 H1: a record's row number builds one row per number (10**400 never returns, the one lock held) -> refused by name when
  the row number is outside the list.
- R-110 N3: a record window ending 9999-12-31 -> HTTP 500 at the page's render AFTER a correct restore; the page's own control too.
  Evidence for D1 / D2 / H1 / N3: `$B/notes/LS-V2.md`, `LS-V2.json` (ids LS-V2-D1, -D2, -H1, -N3), `LS-V2-RETURN.md`.
NOT this lane (stage E's costed backlog): R-110 H2 (render quadratic in a cell's length), P1 (a POST with neither fetch metadata
nor Origin), every TEETH / TEXT backlog line.

T = `$B/wt/R` (detached at ba09ff5 = #738's head 35bb85e + notes). Read-only for all three agents (prototypes in COPIES).
Lane P (print) and DD (the data date) are designed IN PARALLEL this session: name every file you would own so the lead can
serialize builds; lane P will own `web/static/lodestar_studio.css`, `web/lodestar_shell.py`, `web/lodestar_launch.py`,
`lodestar/server.py` (STATIC_ASSETS), one sentence in `web/lodestar_studio.py`, one label in `web/static/lodestar_studio.js`.

## STEP 1 — R-D, the DESIGNER (Opus high). Notes `$B/notes/R-D.md`; document `$B/lanes/R-design/DESIGN-R.md`.
For EACH item: (a) reproduce it RED on T by an executed command through the REAL door a user reaches it by (the upload, the
restore of each carrier, Compare's two slots, the page's own control), printed line in your notes — an item that does NOT
reproduce on T is a FINDING for the lead (say why: fixed by a later lane? measured wrongly?); (b) find every code site BY NAME
(grep), and every OTHER site of the same class (E-11-F1's same-class site is already named; hunt for more: where else is a field
paired by id, a duration shown without its day, a nesting depth judged, a number turned into a range); (c) design the SMALLEST
fix in the ruling's terms, prototype it in a COPY (`cp -r T $B/scratch/R-D/proto`) and measure it (the item green, the census of
every committed schedule unchanged where the fix must not move a value — print the census); (d) the witnesses (each red on T),
the mutants (each to go red BY NAME), the pins that would move BY NAME (run the lane's test files on the prototype); (e) the
files owned. Python 3.10 and 3.13 BOTH, for anything the archive carries (`tools/lodestar/build_lodestar.py` MODULES). LAW 1: no
schedule content in a log or an error; a refusal's words are fixed, never the input echoed. Save the prototype's diff as
`$B/lanes/R-design/R-proto-v1.patch`. End with the questions the lead must rule (yes / no, your default in brackets).

## STEP 2 — R-A, the ATTACKER (Opus high). Notes `$B/notes/R-A.md`; document `$B/lanes/R-design/ATTACK-R.md`.
Read R-D's notes and DESIGN-R WHOLE (testimony). List every load-bearing premise (the mechanism each item names, the seam, the
witness, the population, the claim "this moves no committed value"); attack each with an EXECUTED probe on T and on the
prototype (apply `R-proto-v1.patch` to your own copy): a witness that is not red on T, a fix that leaves a same-class site open,
a refusal that echoes input, a 3.10 / 3.13 difference, a census that moved, a fix that breaks a real file of the committed
population (run it on all of them). Verdicts SURVIVED / FELL / UNDECIDED, each with its printed line.

## STEP 3 — R-F, the FOLDER (Opus high). Notes `$B/notes/R-F.md`; document `$B/lanes/R-design/DESIGN-R-v2.md`; patch `R-proto-v2.patch`.
Read both WHOLE. Write DESIGN-R-v2 as a COMPLETE design: per item the measured red, the fix, the seam by name, the witnesses,
the mutants, the pins that move (measured on a v2 prototype in a COPY), the files owned, the order of sub-stages (one builder
lane, or split where files are disjoint), what stays UNVERIFIED, and RULINGS THE LEAD MUST MAKE (yes / no, one decision each,
default in brackets, the measured reason beside it). Operator-facing words are marked "default words, the operator's to change".
