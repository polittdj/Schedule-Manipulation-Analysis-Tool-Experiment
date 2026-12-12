# S18-lead — session 18 (lead A184, Opus 5.5, Ultracode on), started 2026-12-12 14:47Z — the lead's running notes (WORKING FILE)
Times UTC; ET to the operator. Testimony for the next lead: the tree and the API are the truth.

## 14:47Z-14:52Z — start
- Read: session17 NEXT-LEAD-PROMPT, LEAD-RULINGS-A183 whole, S17-lead whole, CLAUDE.md; memory notes (lead owns merges; context
  wall; operator question style; first-push docs; print-marking note now stale — #759 merged). get_session: max_tokens 1,000,000.
- R-163 (ground), R-164 (backup branch: 6 pieces only on the backup; carried before deleting), R-165 (tell the operator when a
  newer build replaces the TEST-CONV shortcut).
- CI #2258 on 35bb85e running; the carry commit waits for it.

## 14:55Z-14:58Z — the machine, $B, the design round
- The container was bare: the lead installed the project's deps editable (MAIN's tree; agents use PYTHONPATH=T/src:T/tests),
  Playwright 1.63.0 (chrome_kwargs -> chromium-headless-shell 158.0.8127.88, smoke-tested from wt/b738: import under T),
  Python 3.10.20 (uv). The full Chromium for the real dialog: /opt/pw-browsers/chromium-1243/chrome-linux64/chrome (158).
- $B re-made from #738's committed notes (223 notes, lanes, briefs, lanep / dd / splits / hot / wip); the three old S paths are
  symlinks to this S. Worktrees wt/b738, wt/P, wt/R, wt/DD at ba09ff5.
- QC-3 on lane P before any build: DESIGN-P-v2 was measured on c664873d, before ADR-0568 changed printguard.js (scroll to 0,0 and
  back; selection cleared) — and LODESTAR's print makes .ls-root and the K = 1 .ls-print-zone position:fixed;inset:0, the layer
  ADR-0568 measured Chromium clipping at Margins None when the page is scrolled. LODESTAR has no fullscreen and no CSS zoom (grep).
- LAUNCHED wf_2eb1d918-328 (lane-designs-s18; Opus high; design only): P-A2 -> P-F2 (lanes/P2.md), R-D -> R-A -> R-F
  (lanes/R.md), DD-A2 -> DD-F2 (lanes/DD2.md). Two agents at a time.
