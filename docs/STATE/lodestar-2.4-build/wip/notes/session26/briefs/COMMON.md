# Common rules for every LODESTAR 2.10.0 agent (lead A195)
- READ FIRST, whole: `../PLAN-A195.md`, `../LEAD-A195-LOG.md` (rulings R-A195-N win over the plan). By part: `../READERS-A195.json`, `../PLAN-ATTACK-A195.json` (file:line maps; testimony, not proof).
- QC-1: every new check is seen RED first (state the command and its output); each guard has a mutant that turns it red BY NAME. No existing assert is deleted or loosened without `lead note:` beside it saying why the
  old value is no longer true. A test that lost its witness gets a new one, seen red. Never skip, xfail or quarantine.
- LAW 1: no schedule content leaves the machine; no task name in a message where a Unique ID does. LAW 2: no drawn date moves and nothing false is drawn or said.
- STOP, not RECORD: if a rule cannot be built as written, or you would change behaviour beyond it, return `lead_ruling_needed` and stop there. A small default you took goes in `defaults_taken`.
- Notes on disk as you go (the file your brief names), so a restart loses nothing.
- Commands finish in about a minute; split test runs into independent parts and run them side by side (4 cores, never more than 4 processes in all). A longer suite runs in the background with its output on disk.
- Hand-written browser probes: Playwright with `executable_path='/opt/pw-browsers/chromium'`. The editable install points at the main checkout: in a copy, run with `PYTHONPATH=<copy>/src` and assert
  `schedule_forensics.__file__` starts with your tree. Known reds in this container that CI does not have: two `pdfdetach` tests, two in `tests/web/test_onepager_caption_browser.py`; the installer lockstep test is
  red by design until the close-out.
- No model identifier in code, comments, documents or commit bodies beyond the trailer the brief gives. Plain English, short sentences, in every sentence a user reads.
