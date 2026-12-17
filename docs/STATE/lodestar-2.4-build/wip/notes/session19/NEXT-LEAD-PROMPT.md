# NEXT SESSION CARD (ADR-0564 decision 3) — pick these BEFORE you start the session
- MODEL: Opus 5.5 as the lead. EFFORT high. Ultracode ON. Fable's week reset 2026-12-17 05:00Z: spend it on the LAW 1 / NUMBERS
  verifiers (DD-V2, R12-V2, and the R3+R4 verifiers).
- FIRST: `get_session` (context, rate_limit_info). If rate_limit_info says "allowed_warning", ask the operator their weekly % before
  any fan-out (R-171).
- Push to #738 works from a cloud session; branch DELETES do not (R-166). Notes-only pushes carry `[skip ci]`. NEVER commit a `.py`
  under the notes folder (store `*.py.txt`, R-174); the CUI guard sniffs MSPDI / XER / Save-json literals even in `.txt` (R-186:
  redact the root literal). Every heredoc QUOTED; times from `date -u`.

# STATE — written 2026-12-17 ~21:00Z by lead A185 (session 19). THIS FILE WINS over older cards. The tree and the API are the truth.
READ, in order: this file · `session19/LEAD-RULINGS-A185.md` WHOLE (R-175 … R-187) · `session19/S19-lead.md` ·
`session19/CP-AUDIT/PLAN-APPROVED.md` (the operator-approved plan) · `session19/lane-notes/S19-ROUND2.md` (the round in flight).

## THE OPERATOR'S ORDER (R-186) — do not deviate
1. FINISH LODESTAR 2.5.0 (PR #738). 2. Put it on their computer with a NEW Desktop icon that is NOT a star — their choice "A nautical
compass" (an instrument: bezel, ticks, two-tone needle, N — NOT a multi-point rose); show them the PNG preview first.
3. They test. 4. ONLY after their test passes: merge #738 (lead, ADR-0564). 5. The POLARIS critical-path audit plan
(CP-AUDIT/PLAN-APPROVED.md "Deferred") starts ONLY after they type "GO", in a NEW session. POLARIS stays paused until then.

## GitHub (verified through the API at ~20:55Z)
- main = 16368b22 (#760 merged by A185 with the operator's "Merge 760 when green": mypy 2.5.0 typing fix + the installer
  shallow guard reads --git-common-dir; v1.0.320; CI 12/12). Highest ADR 0568.
- #738 (`claude/nice-fermi-vwsjau`, DRAFT): code head 8771201d = main merged in (installers regenerated with the TRUE MPXJ ref
  163d1942…), CI 12/12. Later commits are notes only ([skip ci]). The repo is PUBLIC (billing refused CI while private, R-174/175).

## THE WORK IN FLIGHT (uncommitted builds; patches of their 20:48Z state in session19/wip/*.patch)
- Lane P (print, LAW 1): built + loops 1-3 + Fable 2nd verifier (0 PRODUCT). Round 2 = loop 4 (TEETH-CI wiring, TEETH-2, texts).
- R1+R2 (reader / record bounds): built + loops 1-2 (incl. F1 Excel rows without r=, N3 fixed refusal words). Round 2 = X1 words +
  battery, then R12-V2 FABLE.
- DD (data date from the status date; the operator's R-178 answers): built (F1 alert under a typed date, F3 typed-wins) + Fable
  1st verifier (0 PRODUCT, NUMBERS held). Round 2 = 8 TEETH, re-verify, DD-V2 FABLE.
- ICON (compass): Round 2 = ICON-B builds + previews, ICON-V verifies.
- ROUND 2 (wf_67bbbd87-b5b) COMPLETED ~23:10Z — results SAVED: session19/wip/{PB,R12,DD}-round2-on-f197e16.patch,
  wip/ICON-on-8771201d.patch, lane-notes/*RETURN.md + ROUND2-workflow-result.json, icon/*.png. USE THE round2 PATCHES.
  * Lane P: DONE (P-FIX4 + P-RV4: 0 PRODUCT / TEETH; print-marking job runs all 4 modules, floor 211 -> 397; one TEXT nit). Carry it.
  * R1+R2: R12-FIX3 done (X1 words). R12-V2 (FABLE) OWES A RULING: F-MEM (PRODUCT candidate: session_payload._JSON_TOKEN's
    string token holds one repeat frame per escape: +60 MB per MiB of \\" pairs on 3.13, freed after; build a memory-flat scan or
    accept + disclose) and TEETH-1 (a grid of 20,000,001-20,000,019 cells unwitnessed), TEETH-2 (a repeated row number
    unwitnessed). Rule, fix loop, re-verify.
  * DD: DD-FIX1 done (V4 + 15 mutants witnessed, module 55 passed). It STOPPED on DDV1-X1 / X2 (src TEXT: two onepager.py
    docstrings + W8's default words in session_payload.py) — rule (Sonnet text-only fix allowed; W8's words are default words,
    the operator's at close-out), then DD-RV1 (Opus) and DD-V2 (FABLE second verifier) — NOT YET RUN.
  * ICON: built (compass instrument; lodestar-compass.* file names; README documents `py -3 .\LODESTAR.pyz --shortcut` because a
    new archive in the OLD folder does not replace the shortcut). ICON-V: TEETH-1 (add the 16-px frame to the not-star witness;
    probe witness16.py) fix now; TEETH-2 (red needle points north) backlog; X1 / X2 texts. The operator was SHOWN the preview
    (icon/sheet-old-star-vs-compass-light.png) at hand-off: record their yes / no before shipping.
- IF THIS IS A NEW CONTAINER: the round-2 trees are gone. Re-create $B/wt/{PB,R12,DD} at f197e16 + session19/wip/*.patch and
  $B/wt/ICON at 8771201d; read every RETURN that reached session19/lane-notes/; re-run whatever round-2 step has no RETURN there.

## THEN (Part A of the approved plan)
Carry P -> R1+R2 -> DD (`git apply -3`, palette hunk) -> build + verify R3+R4 (session19/dd-instr/R34-on-DD-resolved+Q10b.patch;
the rejected page_model hunk after the W6 block) -> the icon; each carry-in rebuilds LODESTAR.pyz + wheel + nine installers with
SF_MPXJ_REF=163d1942030851cae63bbf6cb50e8ed37795bb5a, CI 12/12. Stage E backlog, stage F (ADRs: P, R, DD, RS, CONV, icon; README
limits; LESSONS; VERSION 2.5.0). Deliver: a zip (LODESTAR.pyz + mpxj/) + SHA256, fetched by their PowerShell from raw.githubusercontent
(as TEST-CONV, R-158), steps one command per block, `py -3 LODESTAR.pyz --shortcut` replacing the TEST-CONV Desktop shortcut (R-165).

## The operator
- Open with "YOU DO:", times in ET, numbered yes / no questions with a default; PowerShell one command per block.
- LODESTAR first; POLARIS paused; 2.5.0 has no deadline. The Duet credit question (R-171 note) is still open.
