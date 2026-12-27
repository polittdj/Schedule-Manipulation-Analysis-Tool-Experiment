# DD + lane R (R3 + R4) — JOINT PLAN ATTACK before the lead rules (session 19, lead A185). QC-3. Nothing tracked is edited.

$B = /tmp/claude-0/s/288750596897/scratchpad/build. Base tree for copies: $B/wt/T0 (35bb85e) — copy it (`cp -r` without .git, or
`git -C /home/user/b738 worktree add --detach $B/scratch/DDR-A/<name> f197e16`; remove your worktrees at the end). Lane P is in
$B/wt/PB (f197e16 + P-B.patch + a fix round in progress) and lane R's R1 + R2 build in $B/wt/R12 — read-only for you.
IMPORT TRAP: the editable install points at /home/user/b738/src: every run sets PYTHONPATH=<copy>/src:<copy>/tests and prints
`schedule_forensics.__file__` once. Python 3.10: `uv python find 3.10`. Times from `date -u`. Quoted heredocs. No tool call over
~4.5 min (background + poll). 4 CPUs shared with two builds: one pytest at a time; no browser battery unless a claim needs it.
READ WHOLE: $B/dd/DESIGN-DD-v3.md, $B/dd/ATTACK-DD2.md, $B/R-design/DESIGN-R-v2.md (§2, §3, §7, §8, §9, §10, §11 at least —
whole is better), the rulings session18/LEAD-RULINGS-A184.md and session19/LEAD-RULINGS-A185.md (R-175 … R-179; the OPERATOR's
answers are R-178) under /home/user/b738/docs/STATE/lodestar-2.4-build/wip/notes/. Patches: $B/dd/DD-v3.patch, $B/R-design/R-proto-v2.patch.
Notes $B/notes/DDR-A.md (as you go); document $B/dd/ATTACK-DDR.md; RETURN $B/notes/DDR-A-RETURN.md.

ATTACK, each with an EXECUTED probe and its printed line (SURVIVED / FELL / UNDECIDED):
1. APPLY ORDER on today's tree. `git apply --check` of DD-v3.patch on f197e16, on f197e16 + P-B.patch, and the R-proto-v2 R3 + R4
   hunks (functions per DESIGN-R-v2 §9) on f197e16 + DD-v3 (+ P-B). Name every failed hunk and the smallest correct resolution.
   The planned order is: lane P carry -> R1 + R2 carry -> DD -> R3 + R4. Does any step's prototype stop applying? Does R1/R2's
   session_payload.py / server.py change collide with DD's (same file, other functions — measure)?
2. THE KNOWN CONFLICT (DD-v3 F-8 vs R-v2 A-2 / Q10b). On a DD-v3-only prototype: drive a schedule whose StatusDate is 9999-06-30
   (and 0001-01-01), a restored record whose `status_date` key is 9999-12-31, and a typed data date 9999-06-30, through EVERY door a
   data date enters after DD (upload, Compare's two slots, Swap, clear, restore of each carrier pptx / pdf / xlsx, /api/preview, the
   page's control) — count the HTTP 500s. Then on DD-v3 + R3 + R4 (with Q10b's bound on `status_date` and the schedule door's
   StatusDate refusal): 0 HTTP 500, each refusal by name, no input echoed. List any door NEITHER design bounds.
3. THE OPERATOR's R-178 answer 2 ("leave the ability for the user to adjust it"): on the DD-v3 prototype, a TYPED data date wins
   over the file's status date AND the clock, on the Timeline and on Compare, after Swap, after a restore, and survives a reload;
   clearing it returns to the status date (or the clock with W4u). A hole here is a PRODUCT-class finding.
4. R-178 answer 3: CURRENT's status date earlier than PRIOR's -> the alert shows (L5 / W6), on both slot orders and after Swap.
5. Each still-open ruling, attacked where a probe is cheap, with your recommendation and its measured reason: DD-v3 §10 Q1, Q1b,
   Q2, Q3, Q4, Q5, Q5b, Q6, Q7, Q8 (K 2 -> 1 on Hard_File: is that the typed-date geometry, re-measured?), Q9, Q10, Q11; DESIGN-R-v2
   §10 Q3, Q4, Q6, Q9, Q10, Q10b, Q12, Q13, Q16. Where you would rule against a default, say why with a printed line.
6. Anything else load-bearing that neither design measured (e.g. the archive under python3.10 -I for DD's new code; DD's census
   0 of 8,688 shaded / 274 named bars re-run on f197e16 — a NUMBERS line).
RETURN: per item the verdict + printed line; the recommended order and resolutions; the rulings table; UNVERIFIED.
lead_ruling_needed: always set it to a one-line summary (the lead rules from your document).
