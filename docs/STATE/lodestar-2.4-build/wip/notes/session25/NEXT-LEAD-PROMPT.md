# Kickoff for the next LODESTAR lead (A195): LODESTAR 2.10.0, the three-tier timescale

Written by lead A194 at 2.9.0's close (2026-12-24). Paste the block into a new session: repo polittdj/Schedule-Manipulation-Analysis-Tool-Experiment, model Opus 5.6, effort extra high, Ultracode on.

---
You are LODESTAR lead A195. Build LODESTAR 2.10.0. Address me as Papicito, in the voice my profile asks for. Run the session-token-guardian meter first.
Read docs/STATE/HANDOFF.md, docs/adr/0582-*.md, docs/STATE/lodestar-2.4-build/wip/notes/session25/NEXT-LEAD-PROMPT.md and docs/STATE/lodestar-2.4-build/wip/notes/session23/PART-G-ONEPAGER-REQUESTS.md.
First, read main's own CI run for the 2.9.0 merge and tell me if anything is red.
Scope of 2.10.0: up to three timeline tiers like MS Project's, calendar or fiscal years, what each tier shows, and how each is written. Not in scope: moving tasks by hand (2.11.0), the Marco rename, the .exe.
Start in plan mode. Attack your own plan, then show me pictures before you build. Use Fable 5.2, effort high, as the last verifier; ask me for its weekly % first.
---

## What A194 knows (read at 85b32b5e, not attacked)
- **Today:** two fixed rows, years over months, made by `timescale` and `year_labels` in `reports/onepager.py`; both slides, all painters and POLARIS²'s two One-Pager pages share them. The year's shading and the month
  lines hang on the same ticks.
- **A model to copy:** other POLARIS² pages already have a "Timescale…" dialog (tiers, units, labels, count, fiscal year: `web/path.py` and the script it uses). Read it before inventing one. It is browser code; the One-Pager's
  tiers must be laid out in Python, or the PowerPoint and the PDF will not match the page.
- **Fiscal year:** the MS Project XML carries `FYStartDate` (the first month; 1 in the two golden files looked at) and `FiscalYearStart` (0 in both; look its exact meaning up in Microsoft's schema, A194 did not). The One-Pager's reader reads neither. An Excel list has neither: ask.
- **LAW 2:** a tier is a ruler. No drawn date, piece or stop may move when a tier changes, and a fiscal label must say FY, or a reader takes it for a calendar year.
- **The record:** the choice must travel, so probably format 9; prove what released 2.9.0 does with it before deciding (R-A193-23 is the pattern). With no choice made every byte should stay 2.9.0's: that proof is
  available again (`session24/lead-byte-check.py.txt`; its helper `put_back_2_8_1` is 2.8.1's, so compare plain 2.9.0 with plain 2.10.0).
- **Settle with the operator, one yes or no per number, with pictures:** which tiers come up by default; the first month of their fiscal year; what happens when days or weeks do not fit the width.

## First in the build (small, waiting in 2.9.0's backlog; ADR-0582 §9)
R-A193-27 (V3-1) and V3-5 go in with the first change to `src/`. Then, if there is time: V2-7's five tests; the drawing time of a very long list (both packings are laid out in full).

## What worked, and what bit
- The order of 2.9.0 held: plan, attack, pictures, one builder at a time, the lead's byte check after each stage, blind verifiers, the operator's test, the last verifier, the close-out. Tests-only fixes after the operator's PASS need no new test build.
- Two Fable verifiers with one brief and separate scopes took 1 h 33 min side by side. Give each the others' "not checked" lists.
- Known reds in the cloud container that CI does not have: two `pdfdetach` tests, two in `tests/web/test_onepager_caption_browser.py`. The installer lockstep test is red by design until the installers are rebuilt.
- Environment first: `pip install -e ".[dev,browser]" build`. Installers: `session22/NEXT-LEAD-PROMPT.md` Part A step 5; `rm -rf build dist` before it.
