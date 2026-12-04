# The prompt for the next session (paste it as the first message)

Continue the LODESTAR 2.4 / 2.5 work. Two draft pull requests are open:

- **NEWEST (2026-12-04 03:55Z): #744 IS MERGED** — `main` is `bb33bd23`, a squash of an UNFINISHED snapshot: the program is right (LODESTAR 2.4.0, v1.0.307, ADR-0555), but `main`'s close-out documents are unaudited and hold three `@@…GATE@@` markers. A documents-only follow-up pull request from `claude/zealous-hamilton-4ldkzt` finishes them; check whether it exists and has merged before anything else. Read NEXT-SESSION.md Session 4's 03:55Z UPDATE first; it wins over every bullet below.
- **Newest state (2026-12-04 02:15Z): read NEXT-SESSION.md Session 4's 02:15Z UPDATE first.** #744 has FIVE commits, the last `2067c991`; the nine installers are ALREADY rebuilt at 1.0.307; the documents are written but unaudited; the full gate has not run; the operator holds a pre-release zip of LODESTAR 2.4.0 for hands-on testing. Where the two bullets below say otherwise, this wins.
- **#744** — branch `claude/zealous-hamilton-4ldkzt`, LODESTAR 2.4.0, the dates at the bar. Its third commit, `b09bcf17`, is an UNFINISHED
  snapshot of the close-out (a container restart killed the rest). Finish the close-out FIRST, on that branch. Do NOT
  cut another branch for it.
- **#738** — branch `claude/nice-fermi-vwsjau`, the native-`.mpp` unit, LODESTAR 2.5.0. Push there with merge commits
  only; never rebase or force.

Before anything else: run the session-token-guardian meter (the context wall was measured at about 357 k tokens, with
about 150 k of working room — work through agents and push early); `git fetch origin`; list the open pull requests; in a
new container run `pip install -e '.[dev,browser]'` (nothing is installed) and `uv python install 3.10`.

Read `docs/STATE/lodestar-2.4-build/NEXT-SESSION.md` on #738 — its **Session 4** section first; it wins over the older
ones — then `CONTRACT.md` (my ask, my rulings 1-11, flags G1-G37) and `STAGE-RULES.md` as far as the step in hand needs.
The tree and the API are the truth; every document is testimony — verify before acting on it.

Then, in order:

1. **#744.** Finish the close-out there (Session 4's UPDATE lists what `b09bcf17` holds and what is missing; nothing
   in it was audited): ADR-0555's pending sections, product
   v1.0.307, the documents that still call the dates part of the label, the state documents, the wheel and nine
   installers LAST, the full gate in shards. Read each red CI job's OWN log line; spend no re-run without me. I merge.
2. **After I merge #744:** #738 merges `main`, is retitled as the native-`.mpp` unit (LODESTAR 2.5.0) and drops every
   "format 3" reservation (ruling 9).
3. **Still owed on #738:** the bridge's R10 fix, red first; then stage B, built from G23-G37 v2 as amended by rulings 6-11.

The model (ADR-0240): I last said the strongest available one, for the lead and every agent. Ask me only if it is not
available.
