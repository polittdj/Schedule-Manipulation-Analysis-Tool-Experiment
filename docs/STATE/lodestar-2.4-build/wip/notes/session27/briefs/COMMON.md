# Common rules for every agent of lead A196 (LODESTAR 2.10.0, last stage)
- READ FIRST: `../LEAD-A196-LOG.md` (rulings R-A196-1 to 5), then `../../session26/LEAD-A195-LOG.md` (rulings R-A195-N) and `../../session26/briefs/COMMON.md`: its rules on QC-1, LAW 1, LAW 2, STOP, notes, copies and known reds hold here word for word. S = `/tmp/claude-0/s/200256565992/scratchpad`. Base tree of 2.10.0 before this stage: `S/base` (d97671d), read only.
- 4 cores are shared by three agents: at most 2 processes of yours at once (the builder 2, the others 1). No command longer than 4 minutes in the foreground; longer runs in the background with output on disk, looked at every 3 minutes.
- Browser probes: `executable_path='/opt/pw-browsers/chromium'`. LibreOffice (`soffice --headless --convert-to pdf`) and `pdftoppm` are here. Python 3.10: `uv python find 3.10`.
- Commit messages end with these two lines, and no other mention of a model anywhere:
  `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`
  `Claude-Session: https://claude.ai/code/session_01DbUKyuraB8YB2MRpH5WLXy`
- Never push. Never force anything. No version change, no wheel, no installers.
- Plain English and short sentences in everything a user reads.
