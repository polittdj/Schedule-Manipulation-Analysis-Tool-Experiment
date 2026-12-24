# Common rules for every LODESTAR 2.9.0 agent (lead A193)
- READ FIRST, whole: `../PLAN-A193.md`, `../LEAD-A193-LOG.md` (rulings R-A193-1 to 22 win over the plan where they differ). By part: `../READERS-A193.json`, `../PLAN-ATTACK-A193.json` (file:line maps; testimony).
- QC-1: every new check is seen RED first (state the command and its output); each guard has a mutant that turns it red BY NAME. No existing assert is deleted or loosened without `lead note:` beside it saying
  why the old value is no longer true. A test that lost its witness gets a new witness, seen red. Never skip, xfail or quarantine.
- LAW 1: no schedule content leaves the machine; no name in a message where a Unique ID does. LAW 2: no drawn date changes and nothing false is drawn.
- STOP, not RECORD: if a rule cannot be built as written, or you would change behaviour beyond it, return `lead_ruling_needed` and stop there. A small default you took goes in `defaults_taken`.
- Notes on disk as you go (the file your brief names), so a restart loses nothing. Commit small, on `claude/tender-fermi-5b8l4g`, never push, never force, never touch another branch. End commit messages with:
  `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>` and `Claude-Session: https://claude.ai/code/session_01DbUKyus3wj8LJoPn4MA6S1`.
- Commands finish in about a minute; split test runs into independent parts and run them side by side (4 cores; never more than 4 processes). A longer suite runs in the background with its output on disk.
- Statics before each commit: `ruff check .`, `ruff format --check .`, `python -m mypy src/`, `bandit -q -r src`, `node --check` on each changed script. After any edit of a file LODESTAR carries:
  `python tools/lodestar/build_lodestar.py`, and commit the archive with it.
- Hand-written browser probes: `executable_path='/opt/pw-browsers/chromium'`. Known reds in this container that CI does not have: two `pdfdetach` tests, two in `tests/web/test_onepager_caption_browser.py`; the
  installer lockstep test is red by design until the close-out.
- No model identifier in code, comments, documents or commit bodies beyond the trailer above. Plain English, short sentences, in every sentence a user reads.
