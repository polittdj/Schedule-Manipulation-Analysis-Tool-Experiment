# DD — the data date starts at the file's status date: BUILD ROUND (session 19, lead A185). DD-a then DD-b, ONE builder, ONE worktree.

THE DESIGN: $B/dd/DESIGN-DD-v3.md (read WHOLE), as RULED by R-180 (session19/LEAD-RULINGS-A185.md under /home/user/b738/docs/STATE/
lodestar-2.4-build/wip/notes/), which AMENDS it with the joint attack $B/dd/ATTACK-DDR.md (read WHOLE; its notes $B/notes/DDR-A.md,
its probes copied to $B/dd/instr/ — typed.py, census*.py, doors*.py, law1_w6.py, apitoday.py, untouched.py). The operator's own
answers are R-178. Testimony: ATTACK-DD2.md, notes/DD-A2.md, DD-F2.md. Prototype: $B/dd/DD-v3.patch (applies clean to f197e16) —
a STARTING POINT, not evidence.
$B = /tmp/claude-0/s/288750596897/scratchpad/build. T = $B/wt/DD = #738's head f197e16 (detached). Lane P ($B/wt/PB) and lane R
R1 + R2 ($B/wt/R12) are being built beside you — do not touch them. The lead carries P, then R1 + R2, then DD (with `git apply -3`
for the one palette hunk at lodestar_studio.js :797/:800), then R3 + R4 ($B/dd/R34-on-DD-resolved+Q10b.patch, which ADDS the
record-key bound — R-180 F2). DD's files are measured disjoint from R1 + R2's functions.
IMPORT TRAP: editable install points at /home/user/b738/src. Every run: PYTHONPATH=<tree>/src:<tree>/tests; print the module
path once. Python 3.10: `uv python find 3.10`. RULES: QC-1/2/3; times from `date -u`; QUOTED heredocs; no tool call over ~4.5 min
(background + poll); mutants in COPIES; do NOT rebuild lodestar/LODESTAR.pyz or the installers in T ("REBUILD NEEDED"; build the
archive in a COPY when needed). Commit nothing, push nothing. LAW 1: no schedule content in a log or error. 4 CPUs shared with two
other lanes: ONE pytest at a time; browser modules only at your gate; a browser timeout re-run ALONE once.

THE AMENDMENTS (R-180) — build them IN, each with a witness seen RED first:
- F1 (PRODUCT; the operator's R-178 answer 3 is unconditional): the reversed-roles alert W6 shows whenever CURRENT's status date
  is earlier than PRIOR's, ALSO when a data date is typed (drop the `st.onepager_today is None` guard; under a typed date the words
  drop the "data date follows" clause — default words, the operator's). Witness + a mutant re-adding the guard RED BY NAME.
- F3 (TEETH; R-178 answer 2 "leave the ability for the user to adjust it"): a DIRECT witness that a typed date wins over the file's
  status date AND the clock — Timeline and Compare, after Swap, after a restore of each carrier, after a reload; clearing returns to
  the status date (or the clock with W4u). Mutant MT2 (typed date ignored on the Timeline) RED BY NAME in that witness.
- F4 (NUMBERS line): the census instrument COMMITTED (the lead commits it under notes as *.py.txt from your copy: write it as
  $B/dd/instr/census_dd.py), its clock PINNED (a fixed `today`, stated), "shaded" DEFINED in its docstring (what counts), run on
  T before and after: 72 files / 67 with a status date / differ 0 / named 274 / K moves exactly Hard_File.mpp + golden Hard_File
  2 -> 1 under the pinned clock — and the same K move shown on pristine f197e16 with the status date TYPED (the typed-date geometry).
- F5 (TEXT): `onepager_actions.set_today`'s docstring and `OnePagerSession.onepager_today`'s comment made true, with DD-b's others.
- F6 (disclose): after any restore the alert cannot fire (L1 records no PRIOR status date) — README limit line + the ADR's text
  (default words); a test that pins the behaviour (no alert after a restored reversed pair, no PRIOR date in any export byte).
- F8 (NOTE, no build): with a status date the way back to the clock is typing today's date (it stays fixed). Say it in the README's
  data-date sentence (default words); the operator may ask for a "use today" button later.
DD-v3 §10 as RULED: Q1, Q1b, Q2 (re-pin, not compare=False), Q3, Q4, Q5, Q5b, Q6, Q7, Q8 (accepted: typed-date geometry, census
clock pinned), Q9 (+ F5's two), Q10 (T8 built in DD-a), Q11 (P first; -3) — all YES as written. R-88's carried answers stand.

## STEP 1 — DD-B, the BUILDER (Opus high). Notes $B/notes/DD-B.md; RETURN $B/notes/DD-B-RETURN.md.
QC-3 first (the premises DD-a / DD-b rest on, attacked on pristine T; ATTACK-DDR's verdicts are testimony). Then DD-a, then DD-b;
every witness of DD-v3 §6 + F1 / F3 / F6 RED on a pristine copy first, GREEN after; the §7 mutants + MT2 + the F1 mutant each RED
BY NAME in copies; the §8 pins BY NAME (old line in a comment, R-180 as the reason); the census (F4) before / after; POLARIS²'s
guards (A3) green UNEDITED + T8. GATE: ruff / ruff format --check / mypy src/ / bandit (exit); every test file naming a thing you
changed (one per run; grep tests/); test_lodestar_py310.py with LODESTAR_PYTHON310 on an archive rebuilt in a COPY;
test_lodestar_pyz.py on that copy (36 expected); node --check lodestar_studio.js. Return files, witnesses, mutants, census, gate,
UNVERIFIED, and every operator-facing sentence you wrote (default words).

## STEP 2 — DD-V1, the FIRST VERIFIER (FABLE, effort high). Notes $B/notes/DD-V1.md; RETURN $B/notes/DD-V1-RETURN.md. Edits nothing
tracked. Verify against DESIGN-DD-v3 + R-178 + R-180, NOT against the builder's notes (read those after your campaign is written):
(1) `git -C T diff f197e16` WHOLE — only DD's files; (2) every witness red on pristine f197e16 and green on T, 3.13 and 3.10 where the
archive runs; (3) YOUR OWN mutant hunt on the data-date seam (data_date, data_date_basis, the record key, _preview's copy, set_today,
swap_compare, the four bases, W6): what can be dropped / flipped with no test red?; (4) the NUMBERS line: re-run the committed census
yourself with its pinned clock — and an INDEPENDENT oracle for the drawn data date (read each file's StatusDate with ElementTree /
the converter's MSPDI, never through the code under test); (5) R-178: typed wins everywhere; the alert under a typed date; the
operator's defaults; (6) LAW 1: no PRIOR status date in any export byte; no schedule text in any new message; (7) the moved pins
(anti-weakening); (8) the gate. Findings PRODUCT / TEETH / TEXT / NOTE with reproducer + printed line. lead_ruling_needed = one-line
list of PRODUCT / TEETH / NUMBERS ids, else empty.
