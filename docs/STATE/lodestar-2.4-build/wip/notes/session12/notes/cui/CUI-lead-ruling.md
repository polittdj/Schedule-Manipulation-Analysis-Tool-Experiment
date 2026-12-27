# CUI — the lead's rulings on CUI-b's lead_ruling_needed (2026-12-08 ~18:20Z)
STATE: the lead COMMITTED CUI-b's work (fd232dfb) and MERGED origin/main (231cc3bf = #755, ADR-0564) into the branch (a31525e3):
the four state-doc conflicts resolved by the documented rotation (HANDOFF = ADR-0565's section; ADR-0564's section moved to
HANDOFF-ARCHIVE's top, demoted; SESSION-LOG 0564 then 0565; LESSONS both; NEXT-SESSION-PROMPT main's wording with Highest ADR
0565 / Version 1.0.317). Tests after the merge: state docs, standing rules, doc audit, tst audit, the leftovers guard, installers —
"93 passed, 25 xfailed". Pushed; draft PR #756. W is the branch's worktree at a31525e3.
1. The jarvis scanline overlay (html[data-theme=jarvis] body::after) whites out every printed page: IN THIS PR. Add the print-only
   rule that hides it, with a test that a jarvis print shows its content (text present on the sheets) — red before the rule.
2. The marking strings duplicated in base.css, pinned to htmlkit by the test: ACCEPTED.
3. The in-flow bars stay in print (first and last sheets marked twice — over-marking, never under): ACCEPTED.
4. build_installers' shallow guard in a linked worktree: a SEPARATE task (suggested to the operator); not this PR.
5. The sysmon HUD printing on sheets: a SEPARATE task (suggested); not this PR.
6. ADR-0565 / v1.0.317: ACCEPTED (ADR-0564 is #755's, now on main).
7. (18:56Z) CI's browser job on a31525e3: 3 failed / 822 passed — the three ids of test_mutation_the_paper_check_goes_red_by_name
   ([c04193ae], [first-sheet-only], [top-only]) assert `len(sheets) == 21` at line ~731: on CI's fonts /help prints 22 Letter
   sheets. Every other test of the module passed on CI. The fix (TEST ONLY, the verifier's defect for the fixer): never type a sheet
   count measured on one machine's fonts — derive the expected faults from the sheets the PDF actually has (n = len(sheets),
   expected = every sheet 1..n / 2..n / every bottom band), and keep a lower bound (n >= 2) so the test still proves a multi-sheet
   print. Check every other typed count in the module for the same trap. The CI font set is at
   /tmp/claude-0/s/140378229121/scratchpad/build/scratch/PjCI-fix/fc/fonts-ci3.conf (FONTCONFIG_FILE): run the module under it too.
8. (19:15Z, on CUI-v1's question) NON-CHROMIUM BROWSERS: the margin-box marking is a Chromium feature. RULED: the supported print path is
   a Chromium-based browser (Edge — Windows' default — and Chrome); Firefox / Safari still print the in-flow bars on the first and
   last sheet. ADR-0565 states this as a LIMIT in plain words (not only as UNVERIFIED), and the HANDOFF repeats it in one line; the
   lead tells the operator. No browser detection or print-time warning in this PR.
9. The fixer applies, in ONE round: CUI-v1's four TEXT defects, ruling 7 (the typed sheet count — derive it; run under CI's font set)
   and ruling 8's text.
10. (19:40Z, on CUI-fix-v1's questions) The PR's own SESSION-LOG entry is corrected by the lead (ADR-0564 is #755's on main; 25
    tests; 25 passed / 25 failed + 1 error). No wheel / installer rebuild is owed for a docs-and-test round (CUI-rule rebuilt them
    after its base.css change; tests/installer: "75 passed"). ADR-0565's CSP sentence is TRUE: security.py:29 sends
    "style-src 'self' 'unsafe-inline'". The chain goes on to the re-verify.
