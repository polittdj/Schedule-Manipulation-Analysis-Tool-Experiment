# Brief B7bfix — the bridge's Java lookup: the tests two verifiers asked for, and one small defect (D-L1)

Read $B/COMMON-S7.md first (B=/tmp/claude-0/s/145695053445/scratchpad/build). Your id: `B7bfix`. Notes: $B/notes/B7bfix.md. Scratch: $B/scratch/B7bfix/.
YOUR CHECKOUT: $B/wt/B7bfix, detached at 9c7c25f4. You OWN src/schedule_forensics/lodestar/mpp_bridge.py (item 5
ONLY) and tests/lodestar/test_lodestar_mpp_bridge.py. You change NOTHING under src/schedule_forensics/importers/ (the
product: POLARIS is winding down) — its code is the twin's reference, read-only.
Read both verifiers' notes IN FULL: this session's $B/notes/B7b-verify.md (D-T1, D-T2, D-T3, D-P1, D-L1, D-W1, D-S1;
43 mutants, 6 survivors) and session A172's /home/user/Schedule-Manipulation-Analysis-Tool-Experiment/docs/STATE/lodestar-2.4-build/wip/notes/session6/B7b-verify.md (D1 = the twin, with a scratch twin test it
describes; D2 = an UNSET PATH; nits n1-n4). The builder's notes: /home/user/Schedule-Manipulation-Analysis-Tool-Experiment/docs/STATE/lodestar-2.4-build/wip/notes/session6/B7b.md. CONTRACT.md G15, G16, G22.
1. **The twin (D-T3 = A172's D1):** no committed test ties the bridge's ported rule (`_full`, `_java_on_path`,
   `_passed_over`, the refusal's sentence) to the product's (importers/mpp_mpxj.py, ADR-0556). Write it with G22's own
   twin machinery, over the relative layouts both verifiers used; it must be GREEN on the tree and RED BY NAME under
   each one-sided product mutant the verifiers list (PX1-PX4, M30a, M30b) and under the matching bridge-side mutants.
2. **D-T2:** the naming of passed-over settings is pinned for two of the three unpinned refusal forms; pin the third
   ("Java was found at ..., but ...") — red under M36.
3. **A172's D2:** an UNSET PATH must not be named "PATH (an empty entry)" — a one-step test, red under MV20.
4. **D-T1:** the walk's 40-link limit has one holder (the twin-text test): add the 40 / 41-link boundary test for the
   BRIDGE (red under M14d). The product's side is held by the twin-text test; do not add product tests.
5. **D-L1 (src, red first):** a non-UTF-8 byte in a passed-over setting (PATH=$'caf\xe9:bin') turns the refusal into
   HTTP 500 "LODESTAR hit an unexpected error."; and A172's n1: a line break in a setting splits the one-line refusal.
   Make the echoed text of a setting printable and one line (non-UTF-8 bytes and control characters shown escaped —
   `backslashreplace` and the like), in the bridge only; reproduce the 500 through the real server first; the refusal
   must still name the setting. Say what the PINNED refusals do with the same bytes (pre-existing; fix it only if it
   is the same one-line change, else list it for stage E).
NOT yours (list for stage E, with the verifier's evidence): D-P1, D-W1 (Windows), D-S1 (lodestar/shortcut.py — pull
request #753 changes it on main).
Mutants: every mutant named above re-run by you; at most 3 more of your own. Execute the changed bridge under the real
Python 3.10. Gate: tests/lodestar/test_lodestar_mpp_bridge.py, tests/lodestar/test_lodestar_server.py,
tests/lodestar/test_lodestar_intake.py, tests/reports/test_record_2_2.py, the product's Java tests that import the
twin (tests/importers/test_mpp_*.py: read-only, must stay green), one pytest at a time; whole-tree ruff check / ruff
format --check; mypy src/; bandit -q -r src. "REBUILD NEEDED" (the bridge is an archive member). RETURN (under 250
words): per item the mutant, the red line, the green line, the test's name; the D-L1 pair through the real server;
files changed; what is left for stage E; UNVERIFIED.
