P-F2's drivers (lane P round 2, DESIGN-P-v3). Copies of P-A2's harness with additions; they import dlg2's cdp/dialog/reader/lsrun
from /tmp/claude-0/s/670510468272/scratchpad/build/lanep/dlg2 (edit that sys.path line if the folder moves).
- run_ls3.py: the REAL dialog (as dlg2/run_ls.py) + "ctrla" (a real XTEST Ctrl+A), "tclick" (a real triple-click on a selector),
  "inputsel" (select an input's text by id, scripted), "inputkeys" (click an input, XTEST Ctrl+A in it; works with scripting off),
  and every sheet's pdftotext text in "text". Prove the harness red first: dlg2/run_red.py.
  cd TREE && PYTHONPATH=TREE/src:TREE/tests xvfb-run -a -s "-screen 0 1500x1000x24" python -u run_ls3.py OUT sel-T.json > LOG
- pdfm3.py: the CI-shaped route (headless shell, page.pdf, the repo's _Paper) + MUTANTS served in memory (MUTANTS / PYMUT),
  the N4 EVENT witness (caseset "event"), a JOINED strip reader (a strip's wrapped lines joined inside its own colour band).
  cd TREE && PYTHONPATH=TREE/src:TREE/tests python -u pdfm3.py OUT deck|guard|ink|event|a6 [MUTANT] [states,comma,list]
- chain.sh / pm.sh / pt.sh: the wrappers used (paths inside are this container's).
- sel-*.json, sel2-*.json, sel3-P.json: the selection batteries (R-168's case and the rows of DESIGN-P-v3 section 2).
- longsrc.py: the 330-character Compare source (the test module's _long_named) printed on A6 200 % etc. (the named bound).
