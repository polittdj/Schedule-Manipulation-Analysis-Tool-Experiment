# Builder 6 notes (worktree S/b6, branch wip-b6 from d97671d)
Plan
- 1a Compare toast: st where Compare's data date (status dates) differs from the Timeline's; weeks alone at a Sunday data date.
- 1b palette reset while choices wait. 1c "Two more have": typed row in AT_THE_LINE. 1d role=status in the served box.
- 2a new WHY value "alone" (edge band whose short name has room, but no neighbour says its year): ONE extra sentence; oracle counts it itself.
- 2b Hide's message goes on the page's banner too (the R-113 (2) way: with scripting off there is no toast). Script removes the banner when the toast says the same.
- 2c a data-ls-nojs line in the box.
Done so far: product (tiers "alone", banner on Hide, box line lsTimescaleOnApply), tests, README + USER-GUIDE. Reds seen first. Mutants: b6-mut.log (12 red; two-more-count re-run after a -k typo).
README example (Apr 16 2024 to Nov 28 2025, data date May 14 2024) reproduced on the operator's 18 tasks: April blank, "May", "Jun '24".
Trap: kit.deck_of passes TODAY, not the data date; PYTHONPATH must be set per call (b6run.sh).
COMMITTED on wip-b6. Suites: 1,015 passed + 2 pyz reds (b6-suite.log); 744 passed (b6-suite2.log); docs/README readers 89 passed. Statics green.
