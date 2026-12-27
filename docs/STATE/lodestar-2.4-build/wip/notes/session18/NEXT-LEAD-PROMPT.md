# NEXT SESSION CARD (ADR-0564 decision 3) — pick these BEFORE you start the session
- MODEL: Opus 5.5 as the lead. EFFORT high (not max / xhigh: the lead's turns are the costliest). Ultracode ON.
- FABLE IS BACK (its week and the weekly limit reset 2026-12-17 05:00Z; get_session at 12:24Z read rate_limit_info seven_day
  "allowed", next reset 2026-12-24 05:00Z). Spend Fable where ADR-0564 measured its value: the VERIFIERS of LAW 1 / NUMBERS stages
  (lane P's second verifier first). Lead, builders, attackers: Opus high; chores and text / test fixes: Sonnet.
- FIRST: `get_session` (context_usage, autocompact_state, rate_limit_info). While rate_limit_info says "allowed_warning", ask the
  operator their weekly % before any fan-out (R-171: the warning appeared at 85 %).
- Push to #738 works from a cloud session; branch DELETES do not (proxy, R-166). Notes-only pushes during a code CI run carry
  `[skip ci]`. NEVER commit a `.py` (or any linted file) under the notes folder: CI's `ruff check .` lints the whole tree — store
  scripts as `*.py.txt` (R-174). Every shell heredoc the lead writes is QUOTED ('EOF'); times come from `date -u` (R-173).

# STATE — AUDITED 2026-12-17 ~12:31Z by lead A184 (first stamped "~12:40Z" from memory; corrected from date -u) (read-only audit: the repo, GitHub, every session of this build). THIS FILE WINS.
READ, in order: this file · `session18/LEAD-RULINGS-A184.md` WHOLE (R-163 … R-174) · `session18/S18-lead.md` from its last entry
up · `session17/LEAD-RULINGS-A183.md` (R-137 … R-162) and `session16/LEAD-RULINGS-A182.md` as named. The audit's own notes:
`session18/notes/AUDIT-GH.md`, `session18/notes/AUDIT-SESSIONS.md`. Everything is testimony; the tree and the API are the truth.

## GitHub (verified through the API)
- MAIN = ad6bfebe (#759, ADR-0568, v1.0.319), no commit since 2026-12-11. Highest ADR 0568 on main and on #738.
- #738 (`claude/nice-fermi-vwsjau`, DRAFT, "WIP — do not merge"): its CODE equals 35bb85e (lane RS carried); every commit after it is
  notes only. CI #2258 on 35bb85e: 12 of 12 GREEN (R-167). CI #2260 on 64f5279 was RED — test 3.11 / 3.13 at "Lint (ruff)", on the
  18 harness scripts committed as `.py` under `session18/lanep/dlg2/` (the lead's defect, R-174): renamed to `.py.txt` in the commit
  that wrote this card (eb40a2a4; ruff check "All checks passed!", format clean — measured LOCALLY only).
  **THE REPO IS PRIVATE AGAIN** (API, 12:31Z: private true). CI #2261 and installer-smoke #970 on eb40a2a4 were REFUSED BY GITHUB
  BILLING: every job runner "", 0 steps, annotation "The job was not started because recent account payments have failed or your
  spending limit needs to be increased." (the R-153 / R-154 shape). So NOTHING on #738 can be called green, and nothing merges,
  until the operator makes the repo public again (as R-155) or fixes billing. Ask them FIRST; then re-run CI on the head. #738 is 0 behind main (no merge of main owed today).
- `docs/STATE/HANDOFF.md` / SESSION-LOG on #738 still carry MAIN's ADR-0568 hand-off: LODESTAR 2.5.0's state documents, ADR(s) and
  LESSONS entries are written at stage F / close-out, never piecemeal.
- Other open PRs: #748, #750, #751, #752, #753 — POLARIS, last touched 2026-12-04/05; POLARIS is paused (R-142). Do not touch.
- Branches: `claude/a183-backup` is GONE (deleted on the operator's side; R-166's ask is done). No other branch moved since 12-12.

## The work, lane by lane
- LANE P (print; LAW 1): DESIGN-P-v3 RULED (R-169). BUILT by P-B (16 files: `session18/wip/P-B.patch`, applies clean to ba09ff5 AND to
  the current head) and FIRST-VERIFIED by P-V1 (Opus: 0 PRODUCT; 47 real-dialog runs, every sheet marked). OWED, ruled by R-173:
  P-FIX1 (Sonnet, anti-weakening): TEETH-1 (witnesses for the guard's id-boosted / layered FORCE copies under hostile hide rules),
  TEETH-2 (the guard's bars follow an Unclassified session with scripting off), CI-1 (ci.yml `browser` job gains the `test` job's
  `sudo chmod -R go-w /usr/lib/jvm` step — the lead's allowed edit), TEXT-1..3 -> P-RV1 (Opus) -> P-V2 (FABLE second verifier) ->
  the lead's carry-in (apply the patch, rebuild LODESTAR.pyz + wheel + nine installers, gate) -> CI. Brief: `session18/lanes/
  P-BUILD.md`. Harness: `session18/lanep/dlg2/` (scripts are `*.py.txt`: copy to scratch, drop `.txt`, prove red with run_red first).
  Disclosed limit: scripting off + a partial selection + "Selection only" prints one blank unmarked sheet (content-free; Q-g).
- LANE R (reader / record robustness: E-08-F2, E-11-F1/F2, E-20-F1, R-110 D1/D2/H1/N3): `session18/R-design/DESIGN-R-v2.md`
  (+ DESIGN-R, ATTACK-R, R-proto-v2.patch). NOT RULED: §10 Q1-Q16. Q8 changes POLARIS product code (onepager.py /
  onepager_risks.py) while POLARIS is paused — rule it explicitly. Order (measured): R1 + R2 apply clean beside DD-v3 and P-v3;
  R3 + R4 conflict with DD in two hunks -> after DD.
- DD (the data date starts at the file's status date; Compare: CURRENT's — the operator's R-84 (3)): `session18/dd/DESIGN-DD-v3.md`
  (+ ATTACK-DD2, DD-v3.patch). NOT RULED: its §10. KNOWN CONFLICT (found by R-F and again by the read-only session A184A):
  DD-v3 F-8 rests on a "no bound on the data date" premise that R-v2's A-2 disproved (a list ending 9998-12-31 with a data date of
  9999-06-30 answers HTTP 500 at five doors) — rule DD and R together; DD's builder bounds the data date (R-v2 Q10b). Census held
  by DD: 0 of 8,688 shaded / 274 named bars move across 72 files. A7 / A8 remain the operator's (MS Project's own fallback).
- AFTER THOSE: stage E's TEETH / TEXT backlog (R-152, R-162 N1/N2, R-110 H2 / P1, …); stage F (README / ADR sentences of CONV, P,
  R, DD, RS; the named limits; LESSONS-LEARNED — this session's lessons are in R-164, R-166, R-173, R-174); a TEST build for the
  operator; the 2.5.0 close-out; the lead merges (ADR-0564). POLARIS item after 2.5.0 (R-142 / R-156 / R-157).

## Other sessions of this build (read-only audit, AUDIT-SESSIONS.md)
- A184 (this lead) — to be CLOSED by the operator after this card is pushed; nothing unpushed.
- A184A and "Lodestar 2.4 build notes summary" — read-only Duet tests; no commits, no branches pushed.
- A183 — stood down 2026-12-12 (#738 green on 35bb85e); no conflict.
- A181 — still shows "blocked, needs a ruling" on whether a restored file may lower the marking: ANSWERED on 2026-12-10 (R-105:
  NEVER). Stale; the operator may archive it.
- "Clone repo to LodeStar" — mirrored this repo's 24 branches into the separate repo `polittdj/LodeStar` (2026-12-15). LodeStar was
  PUBLIC for about 4 days with the full source, `00_REFERENCE_INTAKE/` included (operator-declared non-CUI build material); it is
  private now. 7-8 extra LodeStar branches await the operator's delete (the proxy refuses deletes). The mirror is a snapshot: it
  does not follow later pushes to this repo.

## The operator
- Talk to them: open with "YOU DO:", times in ET, numbered yes / no questions with a default; PowerShell one command per block.
- LODESTAR is the priority; POLARIS is paused. 2.5.0 has NO deadline (their word, 2026-12-15).
- Their Desktop "LODESTAR" shortcut starts the SECOND TEST build (LODESTAR-2.5.0-TEST-CONV). OWED (R-165): tell them in plain
  words, with PowerShell steps, when a newer build replaces it.
- CLAUDE DUET CREDIT (memory note `operator-claude-duet-credit`): $500 of promotional credit a week until 2027-01-08, unused credit
  expires weekly. Whether a Claude Code session STARTED FROM DUET is paid by it is UNKNOWN: two small tests were inconclusive
  (session $0.74 vs credit +$1.98; session $1.62 vs credit +$2.41). Settle it with NEEDED work: the operator starts the lead from
  Duet; the lead reads its own `get_session` cost_usd after its first stage and the operator reads the credit and "This week" %.
- OPEN QUESTION FROM THE OPERATOR (2026-12-17): move LODESTAR development to `polittdj/LodeStar` and keep this repo for POLARIS?
  The lead's answer (R-174): NOT mid-build. LODESTAR is built FROM this repo's shared modules (reports/, importers twin rules,
  printguard.js, session_payload's shared restore path; lane R Q8 even edits POLARIS files) and its pyz test holds the archive
  byte-identical to `src/` — a split makes two copies that drift (the class R-149 / R-151 fought). Also: #738's PR history, CI
  wiring and the "Protect main" ruleset do not move with a mirror; the memory notes are per repository and would not follow; a
  PRIVATE repo's CI draws on paid Actions minutes (R-154: CI was refused for billing when this repo was private). Do it, if wanted,
  AFTER 2.5.0 merges, as its own designed and attacked item (QC-3) with an ADR.
- The prompt they paste into a new session (or into Duet as "start a Claude Code session … and send it only this message"):
  `Continue as the LODESTAR lead: read docs/STATE/lodestar-2.4-build/wip/notes/session18/NEXT-LEAD-PROMPT.md on branch claude/nice-fermi-vwsjau; its top block wins.`
