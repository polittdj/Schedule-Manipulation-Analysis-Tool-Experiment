# LS-RV2 RETURN — re-verifier after fixer 2, lane S (T = wt/LS @ 1bd831ae). 2026-12-11 02:32Z. STATUS: REOPEN (gate red; the fix itself holds).

- (a) Fixer 2's diff read whole (`git diff` + 2 new modules): one marking site (absent/padded/other = CUI; a file never lowers, KEPT_CUI said),
  Nd refusal, G1 `_OWN_SITES`, E1 `_format_named`, docstrings X1/X2. Nothing beyond the findings. 4 pin moves read: none loosened (each lost
  assert re-held: U->U round trip, KEPT_CUI pinned). POLARIS reaches no restore route (grep).
- (b) LS-V2's 41 mutants (mut.py verbatim; 5 marking anchors re-expressed at fixer 2's site) + 12 of mine on fixer 2's code: 53 of 53 RED BY NAME,
  0 survive. LS-V2's 8 survivors (M1 M2 M3 M5 M6 M11 M14 M15) each red by fixer 2's tests by name.
- (c) LS-V2-F1 reproducer (marking.py, 3.10): fixed 0 of 312 PRODUCT; control (LS-V2's NEW.pyz) 16. R-105 / Nd / G1 / E1 via rv2.py: all gone, red on control; 3.10 == 3.13.
- (d) e14, pathrule, listen, doors (Chromium subset), strace connect() 0 on the fixed archive: hold.
- (e) 70 test files one at a time: green except the pyz lockstep pair (REBUILD NEEDED), the 2 env-only pdfdetach, and
  **tests/reports/test_pptx_libreoffice_interop.py 4 FAILED [timeline]** — a LOWERING restore pin (`_timeline_session` unclassified=True restored into a
  fresh CUI state) that R-105 required moved BY NAME; green on pre-fixer-2 source, red after (measured in copies). Fixer 2's gate never ran the file.
  ruff / format (2278) / mypy (195) / bandit rc 0; 3.10 compile x6; py310 11 passed.
- NOTE: Nd's refusal is not said on the no-script form route (banner empty); scripted toast says it.
- UNVERIFIED: Windows, macOS, real xdg-open, 3.11/3.12, other browsers.
- LEAD: rule the 4 interop pin moves (test-only, e.g. restore into a session already Unclassified as test_session_payload_uid did), and whether Nd must
  be said on the form route (`_warn`).
Detail: notes/LS-RV2.md; scratch/LS-RV2/{mutants.txt,gate.txt,out/}.
