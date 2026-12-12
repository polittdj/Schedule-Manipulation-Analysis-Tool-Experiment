# HOT-RV1 RETURN — re-verifier after fixer 1, POLARIS print hotfix (lead A182, R-119). 2026-12-11 10:17Z
STATUS: REOPEN. One finding is PRODUCT and LAW 1. Notes: notes/HOT-RV1.md. Scratch: scratch/HOT-RV1/.

RP1 (PRODUCT, LAW 1): P1 is only partly fixed. With a chart in full screen and the Size menu above 100 % (1.25, 1.5 and 1.75), Margins None, Letter and A4, the real dialog prints EVERY sheet with NO bottom marking. The top marking is there. It happens by window.print() and by Ctrl+P (`T-fs-z175 n 12 nt - nb 1..12`, 3 of 3). At 100 % and 90 %, at Default, at Min+hf, and at rest at 175 % every sheet is marked. Removing the exit (c alone) or rule F (b alone) gives the same result, so neither causes it. Main and the builder's tree are worse here (both bars lost). The mechanism is NOT measured. The module's cheap route does NOT show it (`size 1.75 fs True … kinds {}`), so no CI witness sees it. This was found only under Xvfb, never on a desktop.

(a) The diff is the fixer's findings only. No assert was deleted or loosened. W1's floor and the reader are stricter now. The beforeprint exit is a change the user can see: it is R-119 candidate b, chosen together with c (a NOTE).
(b) Every mutant of verifier 1 is red BY NAME. That includes its survivors vZidx and vRbot, the design ten, and the CI three. The triage five survive, as verifier 1 classified them. mFsF and mExitF are red. Mine survive: vFsoft, vFvis, vFroot, vExitAll (each equivalent or unreachable). rvCollectOnly, rvAddopts and rvGrepNever survive the wiring guard (TEETH, backlog).
(c) Verifier 1's P1 reproducer is GONE at 100 %, at None, Default, Min+hf, Ctrl+P, bg and UNCLASSIFIED. It is still red on main. The guarded print with full screen is the same as at rest.
(d) /help at Letter None, Size 100 and 175 %: n 26, every sheet marked.
(e) GATE: 53 files. All pass except r10[jarvis], which is environment-only. ruff, format, mypy, bandit and node are clean.
UNVERIFIED: RP1's mechanism; RP1 on a desktop; a real CI runner; other browsers.
