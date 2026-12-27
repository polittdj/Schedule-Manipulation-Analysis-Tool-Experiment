export const meta = {
  name: 'cui-every-printed-sheet',
  description: 'LAW 1 POLARIS fix (operator 2Y, 2026-12-08): every printed sheet of every POLARIS page carries the CUI marking. Builder (QC-3: measure the mechanisms first) → verifier → one fix → re-verify, then a second independent LAW 1 verify (ADR-0564; Opus while Fable is spent)',
  phases: [
    { title: 'Build', detail: 'measure mechanisms, then build (Opus high)' },
    { title: 'Verify-1', detail: 'first verifier, one fix, re-verify (Opus high)' },
    { title: 'Verify-2', detail: 'second independent LAW 1 verify (Opus in Fable\'s place)' },
  ],
}
const B = '/tmp/claude-0/s/140378229121/scratchpad/build'
const W = `${B}/wt/cui`
const PROBES = '/home/user/Schedule-Manipulation-Analysis-Tool-Experiment/docs/STATE/lodestar-2.4-build/wip/notes/session12/audit/lead-law1'
const OUT = { type: 'object', properties: { status: { type: 'string', enum: ['BUILT', 'FIXED', 'PARTLY', 'STOPPED', 'PASS', 'FIX-NEEDED'] }, defects: { type: 'array', items: { type: 'string' } }, lead_ruling_needed: { type: 'string' }, summary: { type: 'string' } }, required: ['status', 'defects', 'lead_ruling_needed', 'summary'] }
const BASE = (id) => `You are ${id}. Worktree W = ${W}: branch ${'$'}(cat ${B}/cui-branch.txt), fresh from origin/main c04193ae (POLARIS v1.0.313). Work ONLY in W and ${B}/scratch/${id}/. NEVER git add/commit/push/stash/reset — the lead commits. Every python/pytest: cd ${W} && PYTHONPATH=${W}/src:${W}/tests python … (print schedule_forensics.__file__ once). ONE pytest/browser process at a time; NO tool call over 4.5 minutes (background + check within 4). Notes ${B}/notes/${id}.md; RETURN ${B}/notes/${id}-RETURN.md (<= 50 lines) and as summary. CLAUDE.md binds you: LAW 1, QC-1/2/3, docs/DESIGN-SYSTEM.md for any UI change (tokens only; all four themes), the strict CSP (no inline style or script), the air-gap. lead_ruling_needed: anything only the lead may decide (empty if none); a behaviour change beyond the task is a STOP, not a RECORD.`
const TASK = `THE DEFECT (LAW 1; ruling R-56 on PR #738's branch; the lead's reproduction probes: ${PROBES}/noslide.py.txt and otherpages.py.txt — read them): a POLARIS page that prints to more than one sheet carries the CUI marking (the .cui-banner top and bottom, web/chrome.py lines ~104 and ~144, styled in static/base.css) on its FIRST and LAST sheet only. Measured: /onepager with a date window that holds nothing prints 6 Letter sheets, marked [1,0,0,0,0,1], sheets 2-5 holding task names; /help prints 21 sheets [1, 0 x 19, 1]. THE GOAL: EVERY printed sheet of EVERY POLARIS page carries the session's marking (the same text and class as the page's banner: _cui_marking — CUI or the UNCLASSIFIED variant — and in a Spanish session the banner's own text), at the top of the sheet and, where the page has a bottom banner, at the bottom; on screen nothing changes. The One-Pager's slide sheets (stage Pj, on PR #738 only — NOT on main) are out of scope here; do not assume them.`
phase('Build')
const b = await agent(`${BASE('CUI-b')}
${TASK}
QC-3 FIRST (before any edit): write down every load-bearing assumption and MEASURE the candidate mechanisms in this Chromium's print (page.pdf on Letter and A4, per-sheet text with pdftotext which is on this machine — note CI's browser job has NO poppler, so the TEST must read the paper another way: e.g. per-page content streams as tests/web/test_onepager_deck_browser.py's _pdf_paints does on PR #738's branch, or a print-media DOM / layout measurement that you PROVE agrees with pdftotext here) — at least: (a) position:fixed banners under @media print; (b) @page margin boxes with content (check Chromium supports them here, and how the session's text would reach them under the strict CSP); (c) a repeating table header/footer or similar. For each: per-sheet marking counts on /help, /onepager (no-slide window), one long schedule page of your choice (e.g. /activities with a population session), the marking text exact, the screen unchanged (a DOM / computed-style diff under screen media), nothing covering page content (no text under the banner), all four themes. Choose the mechanism the measurements support; record what fell.
THEN BUILD in W: the print CSS (and only if unavoidable, chrome.py markup — keep the screen byte-identical), and a NEW browser test module (tests/web/, CI's browser census runs it; it must not skip) that prints at least /help and the no-slide /onepager on Letter and A4 and asserts EVERY sheet carries the marking — red on c04193ae's code (prove: run it with the CSS change reverted in a scratch copy), green on W; plus an UNCLASSIFIED session and a Spanish session; plus a mutant (the rule removed / scoped to the first page) red by name. Also: the screen unchanged (a test or a proof), all four themes print the banner legibly (ink on ground >= 4.5:1). Then the state docs the session-close skill requires for a shipped change (ADR-0565, HANDOFF rotation, SESSION-LOG, LESSONS if real, NEXT-SESSION-PROMPT's highest ADR) and the version bump + wheel + nine installers ONLY IF the skill says a CSS change needs them (read it; check what tests/installer says) — open PRs #748, #751, #753 claim v1.0.314-316: take v1.0.317 and say so. Run: ruff check ., ruff format --check ., mypy src/ (if src .py changed), bandit, node --check on touched js, your test under default fonts, tests/test_state_docs.py, tests/test_standing_rules.py, the air-gap / CSP tests (grep tests for csp and airgap). Return BUILT, PARTLY or STOPPED.`, { label: 'CUI-b', phase: 'Build', model: 'opus', effort: 'high', schema: OUT })
if (!b || b.status === 'STOPPED') return { b, stopped: 'builder' }
log('CUI: the lead ruled on the builder\'s six questions (notes/CUI-lead-ruling.md) and merged main into the branch')
const r = await agent(`${BASE('CUI-rule')}
${TASK}
READ ${B}/notes/CUI-lead-ruling.md WHOLE (the lead committed the builder's work, MERGED main into W and ruled). YOU apply RULING 1 ONLY: a print-only rule in base.css that hides jarvis's scanline overlay (html[data-theme=jarvis] body::after), plus a test in tests/web/test_cui_marking_every_sheet_browser.py that a jarvis print shows its content on every sheet (text present per sheet by the module's own PDF reader) — red on W without the rule, green with it; the screen unchanged in jarvis (compare a screen screenshot or computed styles before/after). Update ADR-0565, HANDOFF's STATUS and SESSION-LOG's entry for this PR in one sentence each. Re-run the whole new test module, ruff, format, test_state_docs; rebuild the wheel and nine installers (SF_MPXJ_REF=163d1942030851cae63bbf6cb50e8ed37795bb5a) since base.css changed again, and run tests/installer/test_installers.py. Return FIXED or STOPPED.`, { label: 'CUI-rule', phase: 'Build', model: 'opus', effort: 'high', schema: OUT })
if (!r || r.status === 'STOPPED' || (r.lead_ruling_needed || '').trim()) return { b, r, stopped: 'rule' }
const verify = (id, lens, model) => agent(`${BASE(id)}
${TASK}
YOU ARE AN INDEPENDENT VERIFIER (${id}). Do NOT edit W. Read ${B}/notes/CUI-b.md and RETURN, ${B}/notes/CUI-lead-ruling.md (the lead's rulings; the lead merged main into W), ${B}/notes/CUI-rule.md and RETURN, and every earlier CUI-* note — TESTIMONY. ${lens}
ALWAYS: git -C ${W} status/diff: every changed file belongs to this task; read every changed line; the screen is unchanged (YOUR OWN screen-media DOM + computed-style diff of /help, /onepager, /activities between c04193ae's static files and W's, served by page.route); YOUR OWN per-sheet check (pdftotext here) on pages the builder did not test (at least two more POLARIS pages that print to several sheets, with a population session loaded), Letter AND A4 AND Legal, the four themes, CUI / UNCLASSIFIED / Spanish; the new test red on c04193ae's CSS by name and green on W; a mutant of your own red by name; nothing of the page hidden under a repeated banner (read a text that sits at a sheet's top edge); the gate (ruff, format, mypy if .py changed, bandit, node --check), the CSP / air-gap tests, test_state_docs, test_standing_rules, and if the installers were rebuilt the installer lockstep test.
status PASS or FIX-NEEDED; defects "<PRODUCT | TEETH | TEXT>: <what> | <evidence> | <fix>".`, { label: id, phase: id.startsWith('CUI-v2') ? 'Verify-2' : 'Verify-1', model, effort: 'high', schema: OUT })
const fixer = (id, defects) => agent(`${BASE(id)}
${TASK}
YOU ARE THE FIXER (${id}). Fix EXACTLY these defects in W or refute one with printed evidence: ${JSON.stringify(defects)}. Prove each (red before green). A change beyond them is a STOP in lead_ruling_needed. Return FIXED, PARTLY or STOPPED.`, { label: id, phase: 'Verify-1', model: 'sonnet', effort: 'high', schema: OUT })
phase('Verify-1')
const out = { b, v1: [], v2: [] }
let v = await verify('CUI-v1', 'LENS: LAW 1 first — every sheet, every page you can reach; then teeth.', 'opus')
out.v1.push(v)
if (!v) { out.stopped = 'v1'; return out }
log('CUI: the lead ruled on v1\'s question (notes/CUI-lead-ruling.md 8-9); the fixer takes v1\'s defects plus rulings 7-8')
if (v.status !== 'FIX-NEEDED') v = Object.assign({}, v, { status: 'FIX-NEEDED' })
v = Object.assign({}, v, { defects: v.defects.concat(['RULING 7 of notes/CUI-lead-ruling.md (CI prints /help on 22 sheets: derive the counts, run under CI fonts)', 'RULING 8 of notes/CUI-lead-ruling.md (non-Chromium browsers: state the limit in ADR-0565 and HANDOFF)']) })
if (v.status === 'FIX-NEEDED') {
  const f = await fixer('CUI-fix-v1', v.defects); out.v1.push(f)
  if (!f || f.status === 'STOPPED') { out.stopped = 'fix-v1'; return out }
  log('CUI: the lead answered the fixer (ruling 10) — on to the re-verify')
  v = await verify('CUI-v1-r1', 'LENS: the fix diff AND the LAW 1 checks again on every page and paper. Read notes/CUI-lead-ruling.md WHOLE.', 'sonnet'); out.v1.push(v)
  if (!v || v.status !== 'PASS' || (v.lead_ruling_needed || '').trim()) { out.stopped = 'v1-r1'; return out }
}
phase('Verify-2')
let w = await verify('CUI-v2', 'THIS IS THE SECOND, INDEPENDENT LAW 1 CHECK (ADR-0564: Fable on a LAW 1 stage; Opus while Fable\'s weekly limit is spent). Build your OWN oracle of what each sheet must say from _cui_marking and the language, and judge every sheet of every multi-sheet page you can reach.', 'opus')
out.v2.push(w)
if (w && w.status === 'FIX-NEEDED' && !(w.lead_ruling_needed || '').trim()) {
  const f2 = await fixer('CUI-fix-v2', w.defects); out.v2.push(f2)
  if (f2 && f2.status === 'FIXED' && !(f2.lead_ruling_needed || '').trim()) {
    w = await verify('CUI-v2-r1', 'THE SECOND VERIFIER\'S RE-VERIFY: the fix diff AND every LAW 1 check again.', 'opus'); out.v2.push(w)
  }
}
return out
