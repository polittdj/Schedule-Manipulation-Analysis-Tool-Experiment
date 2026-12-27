# Pe-fix-v1-r2 notes (started Wed Dec  9 01:32:02 UTC 2026)
- read: A179 block, R-58, R-65, Pe-v1-RETURN, Pe-fix-v1-RETURN, Pe-v1-r1-RETURN+notes. wt/Pe HEAD H6 OK, 3 untracked test files.
- 01:55Z D1/D2 A2 edited: parametrized (cui, unclassified) x kind, _exports(unclassified), Lane name + Label whole asserts on pptx last slide and pdf last SLIDE page (pages[k-1]). tests_before copy in scratch. next: run pristine, O3/O4/twin mutants
- A2: O3 [t,c]-unclassified red, O3L red, O4 4 red (pptx lane), O4P (pdf lane, mine) 4 red; pristine 10 passed. next B1 under O3L, O4, O3; then D3 text, docs, C1 browser reruns
- B1: added flip-back-to-CUI step (mutant MK sticky-unclassified red x3), O3L red x3, docstrings updated. next D3 (web file docstrings) + C1/C3 UNCL review
- D3 text edited in web file module+C2+_sweep_polaris docstrings, C1 bullet. next: probe for D3 claims (inside-bar), then browser run both fonts (bg), C1 UNCL pptx? mutants V1/V4/O3 in browser
- D3 probe d3.py: 177 integral floats, equal as values True / bytes False. starting browser module default fonts (bg) -> /tmp/claude-0/s/307120090921/scratchpad/build/scratch/Pe-fix-v1-r2/web-default.out
- web module default fonts: 14 passed in 138s. CI fonts running -> web-ci.out
- all-mutants run started (mutrun.sh -> mutrun.out), bg
- all mutants (MA1-3 MB1-2 MC1-4b V1 V4 V5 O3 O3L O4 O4P MK) red by name on final files (mutrun.out); V3 run for the D3 claim
