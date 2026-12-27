# Kickoff for the next LODESTAR lead (A196): finish 2.10.0 (one look, Fable, close-out, merge)
Written by lead A195, 2026-12-26. Model Opus 5.6, effort extra high, Ultracode on. The operator pastes a short text that names the look; this file is the rest.

## Where it stands
- Branch `claude/amazing-archimedes-78n7r7`, draft PR #769. The operator allows you to work on it and push to it. `main` was `bee6f306`. Everything of 2.10.0 is built and verified but ONE wish: R-A195-36. Read `LEAD-A195-LOG.md` (rulings R-A195-1 to 36) and `PLAN-A195.md` first; the rest by need.
- Test 1 (2a3cea7): the version line seen, every line passed, one wish: "I want when I tell it to show % complete to be uniformly shown the same way in all swimlanes in the same color."
- Red on purpose in CI until the installers are rebuilt: `tests/installer/...lockstep_with_the_source_tree` (three shards and the jobs that sum them up). One comment on the PR says so; none more is needed. `tools/ci-reds.sh.txt SHA` lists every red job with its failed tests.

## 1. Stage 5: the uniform look (R-A195-36), a builder, then a blind verifier
- The look the operator names (picture 7; mock in `uniform/`). Look 1: one done colour in all ten swimlane colours, `#1A1A1A` in Bright, print and the exports, a light neutral in the dark views (`#E9EDF3` was tried in Dark only), with the 1-pt end mark; the number a small tag, one ground, one ink, one size, after the name, inside or beside the bar.
- **To decide before building (attack it):** in Orange, Gold and Teal the names are black; over a black done part they must be white, and a name can cross the end of the done part. The mock clips a second copy; PowerPoint cannot. Options: colour the letters run by run at the boundary; or set the name beside the bar when it crosses; or one name ink for all ten colours. Measure what each
  does to rows and type on the 761 cases before choosing. The tag at 85 % of the name's size is 4.25 pt on a 5-pt slide: legible?
- A summary keeps its number and no done part (ruling 24; its Stop is the earliest among its tasks). The legend's "Shaded" and "%" keys follow the new look. The two backlog lines about faint finished pieces in the dark views (ADR-0582 §7.11) end with this.
- It changes DEFAULT slides: the byte check needs a constant that puts the old tones and the old number back (as `PERCENT_NUMBERS`); then prove that nothing else moved, and list by name what did.
- With it, verifier 4's leftovers (VERIFY-A195-opus4.json): two witnesses (Compare's toast asks Compare's dates; the palette's "Back to the usual timeline" while choices wait), two minor ones, three TEXT points.
## 2. Test 2
`test-build/mkzip.sh.txt COMMIT 2 DATE` builds the zip (its paths are this session's: adapt them; it needs session24's zip unpacked for the .jar files). Drive it with `smoke10.py.txt` first. Give the operator the download command, the hash, and four or five lines only: the version line, the look in every swimlane, PowerPoint, Hide and Show, Restore. Ask for a screenshot of the version line
(test 1's screenshots showed a test file, the operator says; a real schedule must not come into the chat).
## 3. Fable 5.2, effort high, the LAST verifier, two agents with separate scopes
Ask the operator for its weekly % first. Send them to what the four Opus verifiers did not check: real `.mpp` files through the whole door with a chosen timescale; the three dark views, print and full screen by eye; Python 3.10; PDF marking with a choice; the README's sentences; hostile workbooks of format 9; stage 5. VERIFY-A195-opus1 to 4.json hold their "not checked" lists.
## 4. Close-out (session25's log is the model)
ADR-0583 (premises that fell are in PLAN-A195.md and the log; R-A193-27 withdrawn; ruling 24 stands for shading; formats: 9), HANDOFF (move the old section to the archive), SESSION-LOG, LESSONS-LEARNED, README's version line, `web/lodestar_shell.py` VERSION 2.10.0, `pyproject.toml` 1.0.327, the version pins (PLAN-ATTACK-A195.json, area record, lists the places), the pyz, then the wheel and the nine installers LAST
(`rm -rf build dist` first; session22/NEXT-LEAD-PROMPT.md, Part A step 5). Two fact checkers on the documents before the push. CI green on a head with the latest `main`; the macOS job is often cancelled by GitHub (0 steps): one re-run is the operator's standing OK. Squash-merge, then read main's own run.
## 5. After it
2.11.0 (moving tasks by hand), Part E (Marco), Part F (the .exe). Backlog: V3-1; the demo's late preview (R-A195-31); the Date window box loses unsent dates on a redraw; messages go after 4.2 s however long; a lone surrogate to `/api/*` answers 500; an Arabic name before a "%" in LibreOffice; ADR-0582's and ADR-0581's lists.

## What worked, and what bit
- One builder at a time with a blind verifier on a frozen clone beside it; the lead's byte check from `git archive` of each stage (8 minutes; `lead-byte-check.py.txt`, `LB_NUMBERS=off`; the baseline must be made again from `bee6f306`).
- Driving the zip through the operator's own checklist BEFORE the hand-over found what no verifier did (the box that sorted itself between two picks).
- Pictures judged by the lead missed the uneven done tone that the operator saw at once: look at every swimlane colour, not at two.
- Environment first: `pip install -e ".[dev,browser]" build`; `uv python install 3.10`.
