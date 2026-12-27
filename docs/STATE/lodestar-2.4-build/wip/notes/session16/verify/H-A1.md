# H-A1 — plan attacker on DESIGN-H (POLARIS R-104 hotfix). Notes as I go. Started 2026-12-11 01:28Z.
Probes: hot/probes/H-A1/ (own driver drvA.py + xt.py, own reader rdA.py, own server srvA.py; nothing of H-D1's reused
except its scratch witness FILE, run only as the witness under test (dw_test.py)).
- Import proof: wt/HOT python -c "import schedule_forensics" -> .../wt/HOT/src/schedule_forensics/__init__.py
- Copies: main/ (git archive a6e81648 src tests), proto/ (= main + DESIGN-H s9 block verbatim, scoped body:not(.op-paged)),
  mutants mT mB mR mU mH mC, b738/ (git archive /home/user/wt/b738 HEAD 40419ef2), b738P (= b738 + proto base.css;
  b738's base.css == main's, asserted).
- Servers: main 8861 CUI; proto 8863 CUI / 8864 UNC / 8865 empty; LODESTAR b738 8866 / b738P 8867 (K=3 list 107);
  POLARIS K=3 b738 8868 / b738P 8869.
## done
- (g) CSP header byte-equal main vs proto; tests/web/test_airgap.py 5 passed, test_sec_hardening.py 9 passed (proto).
- LODESTAR (b738 vs b738P): 24 responses (4 pages + 20 STATIC_ASSETS) sha1-equal; /static/base.css 404 on both; studio
  links lodestar_studio.css / lodestar_tokens.css only.
- audit test: proto 7 failed 3 passed 1 skipped 1 xfailed == main copy (archive lacks docs/.git: environment).
- H13 cause READ from the dialog's own code (isHeaderFooterAvailable_.toString()): NO_MARGINS -> false; MINIMUM -> true;
  else true iff this.margins top or bottom > 0; on /help the reported document margins are {0,0,0,0} at Default.
## RED on main by MY driver (out-main/, main.log; tab.py = rdA per run + the dialog model read back at Save)
- /help Letter D 32 all | None 23, no marking on 2..22 | Minimum = None (23, 2..22) | Custom4 = None (23, 2..22)
- /help A4 D 30 all | None 21 (2..20) | Min = None | Custom4 = None.  A5 D 48 all | None 40 (2..39) | Min = None | Custom4: driver race (re-run in main2? no: NOT RE-RUN)
- /analysis TP5 Letter D 10 all | None 11, 2..9 AND 11 | Min = None.  Every ticket read back = asked (margins 0/1/2/3, media, 100 %).
- = DESIGN-H s2 sheet for sheet. Minimum = None by the select route (agrees with H-D1, disagrees with ATTACK-P/DESIGN-P-v2 run 2).
- crop LOOKED AT crops/main-s2-default-vs-none.png: Default marking top+bottom; None: content at the top edge, HUD at the bottom, no marking.
- hfAvail read back: true at Minimum, false at Default/None/Custom4 on /help.
