# P-V1 RETURN — lane P BUILD, first verifier, session 18 (Opus 5.5; ADR-0564's Fable first verifier NOT met). 2026-12-12T18:43Z
STATUS: FINDINGS. PRODUCT 0 · TEETH 2 · CI 1 · TEXT 3. Detail: notes/P-V1.md (scratch/P-V1/).
HELD:
- Diff = the owned files only; src = P-v3.patch except comments + the README Q-g sentence; printguard.js unchanged.
- W1-W12 red on a ba09ff5 copy (11 failed/7 passed; 41 failed), green on T (18; 41).
- Built archive (1,961,329 B, 60 members) under python3.10 -I, REAL dialog, 47 runs, 0 flakes: every sheet marked whole, K
  sheets on every lifted run (D1 k3 + twin, D2 guard/nothing/flip/no-script, D3), D7 select-all not offered -> whole deck
  marked; D8 scripted rows closed; the two scripting-off partial rows still ONE BLANK UNMARKED sheet (the disclosed limit).
  Base: D7 offered -> strips + source only; the E-04-F1 reds reproduced. Harness red first (run_red.py).
- Mutants: v3 §7 + mInkZone/mIdHide/mLayerHide red by name; mPlainHide equivalent.
- 13 pins: none loosened (12 tightened, 8b exact).
- Gate: 29 files green; pyz 4 lockstep reds = REBUILD NEEDED (36 passed rebuilt); py310 11 passed; statics clean.
FINDINGS:
- TEETH-1: guard FORCE copies (R-70 class) untested — vForceLayer/vForceId pass 59/59 yet print a BLANK UNMARKED guard sheet
  under POLARIS's hostile-hide shapes.
- TEETH-2: frame print_guard(False) survives; Unclassified + scripting off prints CUI (safe direction).
- CI-1: browser job lacks the JDK chmod; simulated runner JDK -> twin W1 FAILS (180 s timeout). ci.yml not lane P's.
- TEXT-1 README "clears any text you have selected" (title-box selection survives); TEXT-2 lodestar_launch.py docstring
  "loads nothing of Polaris²'s"; TEXT-3 two test texts.
UNVERIFIED: Chrome/Edge stable, Firefox, Safari, printers, the real CI runner, the A6-200 % long-source limit.
