export const meta = {
  name: 'pj-ci-r59',
  description: 'R-59 (test only): Pj\'s name-cap print pin judges each sheet\'s painter against its own rendering; Sonnet fixer under the anti-weakening check, Sonnet re-verify (ADR-0564)',
  phases: [{ title: 'Fix', detail: 'Sonnet: test-only' }, { title: 'Verify', detail: 'Sonnet re-verify' }],
}
const B = '/tmp/claude-0/s/140378229121/scratchpad/build'
const W = `${B}/wt/PjCI`
const FC = `${B}/scratch/PjCI-fix/fc/fonts-ci3.conf`
const OUT = { type: 'object', properties: { status: { type: 'string', enum: ['FIXED', 'STOPPED', 'PASS', 'FIX-NEEDED'] }, defects: { type: 'array', items: { type: 'string' } }, lead_ruling_needed: { type: 'string' }, summary: { type: 'string' } }, required: ['status', 'defects', 'lead_ruling_needed', 'summary'] }
const BASE = (id) => `You are ${id}. W = ${W} (detached at 10bf48f9, the pushed head of PR #738). Edit ONLY tests/web/test_onepager_deck_browser.py in W (never src/). No git writes. pytest: cd ${W} && PYTHONPATH=${W}/src:${W}/tests python -m pytest -q -p no:cacheprovider … ; ONE browser process at a time; NO tool call over 4.5 minutes (background + check within 4). CI's font set: FONTCONFIG_FILE=${FC}. Notes ${B}/notes/${id}.md; RETURN ${B}/notes/${id}-RETURN.md (<= 30 lines) and as summary. QC-1 binds you. lead_ruling_needed: empty unless only the lead can decide.`
const RULE = `THE RULING: R-59 at the END of ${B}/notes/LEAD-RULINGS-A178-current.md (read R-57 and R-59 whole). The CI log: /tmp/claude-0/s/140378229121/scratchpad/browserjob2.log (lines with "held apart"). The function to change: _held_alike and its two call sites (the print test, about line 1525, and test_a_source_line_at_the_name_cap_prints_whole_on_one_sheet_per_slide, about line 1686).`
phase('Fix')
const f = await agent(`${BASE('PjCI-r59')}
${RULE}
DO (ANTI-WEAKENING, ADR-0564: no existing assert deleted or loosened beyond what R-59 rules; the mutants must still go red): replace the screen-vs-sheet comparison with R-59's per-sheet self-consistency check — for every text of the sheet's slide (as _FIT_JS reads it: [cell or null, own length]): its own length > 0; held (cell not null) EXACTLY when its own length exceeds its cell by more than the hair (_HAIR × cell); a held text's cell equals the cell the layout gave it (the screen's same text's cell when the screen holds it, else the textLength value — keep it simple and true). Keep the screen's own texts checked the same way on the screen (call it on the screen's list too). PROVE: (1) mutants in a scratch copy of src: M1 (the sheet holds every text: squeeze always sets textLength), M2 (the sheet holds nothing: squeeze never sets it) — each red BY NAME on the two call sites under BOTH font sets; (2) the whole deck file green under the default fonts AND under CI's (FONTCONFIG_FILE); (3) ruff check ., ruff format --check . Update the docstrings that describe the check (true at this head). Return FIXED or STOPPED.`, { label: 'PjCI-r59', phase: 'Fix', model: 'sonnet', effort: 'high', schema: OUT })
if (!f || f.status === 'STOPPED' || (f.lead_ruling_needed || '').trim()) return { f, v: null }
phase('Verify')
const v = await agent(`${BASE('PjCI-r59-v')}
${RULE}
YOU ARE THE INDEPENDENT RE-VERIFY. Do NOT edit W. Read ${B}/notes/PjCI-r59.md and RETURN (testimony). CHECK by running: git -C ${W} diff: only the test file, only the check and its docstrings; the new check is what R-59 rules and is not weaker than it (read every line); M1 and M2 (your own scratch copies) red by name at both call sites under CI's fonts; the whole deck file green under both font sets; ruff and format. status PASS or FIX-NEEDED, defects "<TEETH | TEXT>: <what> | <evidence> | <fix>".`, { label: 'PjCI-r59-v', phase: 'Verify', model: 'sonnet', effort: 'high', schema: OUT })
return { f, v }
