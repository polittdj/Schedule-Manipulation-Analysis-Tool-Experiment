# Fix round and test build 1
**F1 (main checkout):** R-A193-24, 25, 26 in LEAD-A193-LOG.md, with VERIFY-A193-opus1.json's own evidence as the red-first witness for each. And `tests/lodestar/test_lodestar_py310.py:353`: `pytest.raises(http.client.RemoteDisconnected)`
becomes `pytest.raises(ConnectionResetError)` with a lead note (RemoteDisconnected is one; a server that closes with the upload unread sends RST, and macOS then raises the parent: CI job 158791901045); show that the healthy
archive still says DID NOT RAISE (`uv python install 3.10`, `LODESTAR_PYTHON310=$(uv python find 3.10)`), and run the whole 3.10 module.
**F2:** the stage-3 verifier's PRODUCT, LAW and TEETH findings; TEXT too where it is one line.
**Test build 1** (after the re-verify): session23/test-build is the pattern. `session24/test-build/LODESTAR-2.9.0-test1.zip`: `LODESTAR.pyz` of the frozen commit with ONLY its version line changed to
`2.9.0 TEST1 <date> <short sha>`, `LODESTAR.bat`, `mpxj/`; `SHA256-test1.txt`; a smoke script run through that exact pyz on Python 3.10 with real .mpp files (Large Test File with splits, Hard_File pair): upload, map, both
slides, every export, every restore, both markings, version line; `TEST-BUILD-1.md` in session23's form with at most ten checks, each one action and one thing to see, in words a 13-year-old follows: version; waterfall;
summaries above their own tasks; two a row on a long list and one a row on a short one; the line (White, Grey, tint; Compare); split bars against his MS Project screen (6997, 5541, 5540, 5543); PowerPoint in real
PowerPoint; PDF or print; restore an export; the marking. His fields: swimlane Text4, include flag Flag13. Commit it; do not push.
