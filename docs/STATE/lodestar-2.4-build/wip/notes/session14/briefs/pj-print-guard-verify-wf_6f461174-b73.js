export const meta = {
  name: 'pj-print-guard-verify',
  description: 'Verify on the trial merge (#738 + #757) that a non-Chromium print of the deck One-Pager is ONE marked sheet, red on #738 alone, and Chromium prints unchanged',
  phases: [{ title: 'Verify', detail: 'one Opus verifier, own scratch dir, red-first' }],
}

const SCHEMA = {
  type: 'object',
  properties: {
    c1_verdict: { type: 'string', enum: ['PASS', 'FAIL', 'UNVERIFIED'] },
    c1_evidence: { type: 'string' },
    red_first_on_baseline: { type: 'string' },
    c2_verdict: { type: 'string', enum: ['PASS', 'FAIL', 'UNVERIFIED'] },
    c2_evidence: { type: 'string' },
    class_check: { type: 'string' },
    probe_files: { type: 'array', items: { type: 'string' } },
    unverified: { type: 'array', items: { type: 'string' } },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['c1_verdict', 'c1_evidence', 'red_first_on_baseline', 'c2_verdict', 'c2_evidence', 'class_check', 'probe_files', 'unverified', 'lead_ruling_needed'],
}

const S = '/tmp/claude-0/s/911154978035/scratchpad'
const BRIEF = `You are a LAW 1 verifier for the POLARIS/SMAT repo (read CLAUDE.md's QC-1/QC-2/QC-3; they bind you). You VERIFY; you change no product code and no test in any tree.

THE TREES
- T = ${S}/wt738trial — a LOCAL trial merge commit f965d5e8: pull request #738's head 373495cb (LODESTAR 2.5 build, which adds the One-Pager's slide sheets, "Pj") merged with pull request #757's head d54ec39e (ADR-0566: static/printguard.js sets html.sf-print-marks only when navigator.userAgentData.brands has "Chromium" >= 131; otherwise base.css's @media print block hides every body>* except the two .cui-banner bars and the .sf-print-guard notice, so the print is ONE sheet). DO NOT WRITE ANYTHING INTO T: a pytest run is using it right now.
- B = the baseline, #738's head 373495cb WITHOUT #757. Create it yourself: git -C /home/user/Schedule-Manipulation-Analysis-Tool-Experiment worktree add --detach ${S}/pj-guard/B 373495cb
- Write ONLY under ${S}/pj-guard/ (create it). Keep running notes in ${S}/pj-guard/NOTES.md as you go (what you ran, what you saw), so a container restart can resume from them. Never commit, push, or touch GitHub. Never write into the main checkout /home/user/Schedule-Manipulation-Analysis-Tool-Experiment except creating B's worktree.

ENVIRONMENT
- venv: ${S}/venv (Python, Playwright 1.63.0 + Chromium 158; activate it). Its editable install points at T; PYTHONPATH=<tree>/src selects a tree (verified by the lead: PYTHONPATH wins over the editable path entry). Run B's code with PYTHONPATH=${S}/pj-guard/B/src and T's with PYTHONPATH=${S}/wt738trial/src, and print schedule_forensics.__file__ in each run to PROVE which tree you measured.
- Launch Chromium the way the tests do (tests/web/test_onepager_deck_browser.py: pw.chromium.launch(**chrome_kwargs())). Serve on 127.0.0.1 port 0 (random), as that module's _serve does.
- Reuse the test modules' own helpers by importing them by file path (importlib) from the tree you measure — e.g. tests/web/test_onepager_deck_browser.py (_session, _where, _serve, _open, _painted, _pdf_sheets and the deck cases that give K >= 2 slide sheets) and tests/web/test_print_guard_non_chromium_browser.py (NOT_CHROMIUM = "delete Navigator.prototype.userAgentData;", its PDF reader _Paper / _Sheet). Read those modules first.
- No tool call may block longer than about 4 minutes: run long scripts in the background with their output on disk and poll.

THE CLAIMS TO TRY TO REFUTE
C1 (LAW 1, "the guard covers Pj's slide sheets too"): on T, with the init script NOT_CHROMIUM (the simulated non-Chromium browser), page.pdf() of POLARIS's One-Pager in DECK mode (a case with K >= 2 slide sheets; confirm K from the page before printing) gives exactly ONE sheet whose content is only: the top marking bar, the notice "This browser cannot mark every printed sheet. Print this page from Microsoft Edge or Google Chrome.", and the bottom marking bar (plus the @page margin-box marking, which Chromium still paints in the simulation — say so). Nothing of the slides. Check Letter and A4, themes console and jarvis at least, and a CUI session plus an UNCLASSIFIED session if the helpers allow it (the bar text differs).
RED FIRST: the SAME C1 check must FAIL on B (no guard there: several sheets carrying slide content). If it does not fail on B, the check has no teeth: say so.
C2 (no regression where the guard is lifted): Chromium as served (no init script) prints the same deck page on T and on B identically — same sheet count and sizes, same per-sheet text (use the module's reader or pdftotext if present). Nondeterminism: the sysmon HUD (/api/system) changes text between prints, and some pages have an animated shape — freeze /api/system with a route as #757's module does, or show that any difference also appears between two prints of B itself.
CLASS CHECK: on T, document.documentElement.classList.contains('sf-print-marks') is true in Chromium as served and false under NOT_CHROMIUM.

RETURN (structured): c1_verdict + evidence (per theme x format x classification: sheet count and the text found), red_first_on_baseline, c2_verdict + evidence, class_check, probe_files (absolute paths), unverified (anything you could not run, e.g. a real Firefox/Safari print), lead_ruling_needed (EMPTY unless something needs the lead's decision, e.g. C1 or C2 FAILS, or the deck mode cannot be reached).`

phase('Verify')
const r = await agent(BRIEF, { label: 'Pj-guard-v', phase: 'Verify', schema: SCHEMA, effort: 'high' })
return r
