# NEXT SESSION CARD (ADR-0564 decision 3) — pick these BEFORE you start the session
- STAGE E's FIX ROUND: MODEL Fable 5.2 · EFFORT high · Ultracode ON.
- FIRST TWO ACTIONS: type `/autocompact 1m`; then call `get_session` and WRITE DOWN `context_usage.max_tokens` as the session
  STARTED (before the command): 1,000,000 means ADR-0567's repo setting won; 400,000 means it did not (its UNVERIFIED item).

# STATE AT 2026-12-10 21:19Z (A181's FINAL hand-off) — THIS BLOCK WINS over everything in session14 and older
READ, in this order: this block · `session15/LEAD-RULINGS-A181.md` WHOLE (R-74 … R-100; it wins over every brief, design and
map) · `session15/S15-lead.md` from its last entry upward as far as you need. Everything is testimony: the tree and the API are the truth.

- **NOTHING BUT NOTES was carried into #738 by A181**: its head is b8ac3528's CODE plus `wip/notes/session15/`.
  `main` is a6e81648 = #758 (ADR-0567, Fable 5.2's 1M entry in `.claude/settings.json`), squash-merged by the lead, tree equal
  to the reviewed head. main's own run at 21:19Z: CI #2231 on a6e81648: completed/success — READ IT FIRST. **#738 OWES a merge of main** (a merge commit; HANDOFF,
  HANDOFF-ARCHIVE, SESSION-LOG, LESSONS, NEXT-SESSION-PROMPT: both sides kept, newest first; then the state-docs tests).
  ADR 0567 is TAKEN.
- **LAW 1 ON `main`, OWED FIRST (R-100):** in Chromium's REAL print dialog at Margins "None", POLARIS prints the middle sheets
  of every multi-sheet page with NO marking (measured three ways; ADR-0565 :132-133 refuted). Its own POLARIS pull request
  from `main`, like #757 — never inside #738. Evidence and measured design input: `session15/lanep/`. The operator was told
  the workaround (Margins "Default").
- **THE OPERATOR'S RULINGS OF 2026-12-10** (verbatim in the rulings file): ruling 16 / finish variance "Don't do this now." (R-74) ·
  LODESTAR gets the print guard, the workbook's header follows the session's marking, the Spanish banner in its own POLARIS
  pull request after 2.5.0, Chrome's translate offer off — "1 yes, 2 yes, 3 yes, 4 yes" (R-77) · the work gaps are drawn
  LATER, a flagged summary stays IN, the data date starts at the file's status date (Compare: the most recent version),
  an .xml from MS Project is a future ask, Fable 5.2 into the repo's settings (R-84) · "send me the early test build once it
  is ready however once that is done continue with the rest of the build" (R-87).
  UNANSWERED (ask in chat as a numbered yes / no line, never as a dialog): may a restored file ever LOWER the session's
  marking? (The lead recommends never; until answered only the silent banner is fixed.)
- **STAGE E's RE-CHECK IS DONE (R-91):** 21 areas, 335 lines: 306 HOLD, 11 FAIL, 9 MOOT, 9 UNVERIFIED; nine PRODUCT findings,
  all confirmed. The slack numbers on the real pair and ZF-09 are RIGHT. Every verifier's files: `session15/verify/`.
- **THE FIX ROUND — every lane's work is UNCOMMITTED and lives ONLY in `session15/wip/*.patch`** (each is `git diff`, untracked
  files included, of the lane's worktree at 21:19Z, A181 having STOPPED its chain mid-agent). To pick one up:
  `git worktree add --detach <dir> b8ac3528 && git -C <dir> apply --index <patch>`, run the lane's test files, read the lane's
  notes in `verify/`, then continue. A181's workflow journals are GONE with its container: do not "resume" a run id — launch
  a NEW chain for what is left (the generic script `briefs/fix-lane-wf_bb502484-80c.js` shows the shape; keep returns terse).
  * **C' — a stopped task is unshaded** (`SPL.patch`; R-83, R-85, R-86, R-90, R-95, R-99): S0 (oracle), S1 (reader), C2A built.
    The FIRST verifier (Fable) FAILED the RULE: a stop of one or two whole working days is missed when the stamps sit ON the
    stop's day — and the oracle shared the rule's date arithmetic (`verify/SPL-V1-RETURN.md`). **R-99 rules L1's words**
    (working time on the task's calendar, by instants; the oracle's generator AND the reader change; the table regenerated;
    never a guess). The R-99 fixer was MID-RUN (`verify/SPL-FIX1.md`; the patch holds its partial edits — VERIFY before trusting): owed = that fix, a re-verify, the SECOND Fable verifier, its fix and
    re-verify. Then the lead carries it in and builds **the early test build** (R-87; `briefs/mk_test_build.sh.txt`).
  * **Lane S — server, start-up, restore** (`LS.patch`; R-89, R-93, R-94, R-96, R-98): items 1-7 built; the first verifier
    (Fable) held all seven, MEASURED that LODESTAR opens no connection, and found one more LAW 1 defect (an unreadable
    marking -> CUI) and Windows' opener fallback. The R-98 fixer AND its re-verify had RETURNED when A181 stopped the chain
    (`verify/LS-FIX1-RETURN.md`, `LS-RV1-RETURN.md` — A181 did NOT read them: read both first); owed = the second Fable verifier, its fix and re-verify.
  * **Lane X — the workbook's marking** (`LX.patch`; R-92, R-97): built; first verifier done; the R-97 fixer AND its re-verify had RETURNED
    (`verify/LX-FIX1-RETURN.md`, `LX-RV1-RETURN.md` — NOT read by A181); the second verifier was mid-run (`verify/LX-V2.md`): owed = it, to the end.
    **NEVER carried in before lane S** (R-97's last bullet: a LAW 1 ordering). It touches the PRODUCT (`web/app.py`).
  * **Lane P — LODESTAR's printed sheets and guard**: DESIGNED and RULED (R-100; `lanep/DESIGN-P-v2.md`), NOT built. After S, X, C'.
  * **Lane R — reader and Compare** (E-08-F2, E-11-F1, E-11-F2, E-20-F1; typed dates' two-interpreter class): NOT started. After C'.
  * **DD — the data date from the file** (R-84 (3), R-88; `dd/DESIGN-DD-v2.md`): designed and ruled, NOT built. After C'.
  * **The TEETH / TEXT backlog** (the costed 135 min + what every verifier added): ONCE, last. Then the whole suite (CI).
- **CARRY-IN**: the lead reads each lane's whole diff and every moved assert (anti-weakening: R-95, R-100 item 7), re-runs the
  gate, rebuilds `lodestar/LODESTAR.pyz` after the last `src` edit. Lanes S and X both edit `lodestar/server.py`; C' and lane X
  both edit `web/lodestar_studio.py` — different functions: merge three-way and READ the result.
- **THEN stage F** (R-48): LODESTAR 2.5.0's version bump, the wheel and nine installers, README / USER-GUIDE, the ADR (it says in
  words: ruling 16 and the work gaps are NOT in 2.5.0; what an unshaded bar means; every UNVERIFIED limit), the records, the
  questions left in `worklist/worklist.json`, and `session15/splits/` + `dd/` + `lanep/` moved somewhere durable.
- **ASK THE OPERATOR ON THE TEST BUILD** (only their Windows machine can show these): the Desktop shortcut and the browser
  opening; real PowerPoint against LibreOffice; Edge's print dialog and a real printer; whether Chrome or Edge still OFFER to
  translate the page; MS Project's own bars for Unique IDs 621 and 7376 (optional, Q8).

# ENVIRONMENT — session14's block stands, plus what A181 paid for
- A new container: `pip install -e '.[dev,browser]'`, `pip install 'playwright==1.63.0'`, `uv python install 3.10`.
- NEVER build in the MAIN checkout (the stop hook sees it and asks for a commit mid-flight): one worktree per lane, made by the lead.
- A workflow's return lands in the lead's context: keep `short()` terse and return only the last step (A181 lost ~95k tokens
  in 40 minutes to chains that repeated their history). Push notes about hourly: every push cancels #738's own CI run.
- Do NOT subscribe to #738. The proxy reports refused connections by TIME WINDOW, machine-wide. The REAL print dialog needs the
  full Chromium (`/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`) headed under `xvfb-run`; `page.pdf()` does not show it.
- Take every time from `date -u` in the command that writes it. How to talk to the operator: begin with "YOU DO:". Times in ET.
