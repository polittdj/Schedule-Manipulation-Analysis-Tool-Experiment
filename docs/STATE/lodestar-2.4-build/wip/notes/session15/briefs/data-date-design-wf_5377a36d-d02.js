export const meta = {
  name: 'data-date-design',
  description: "The operator's ruling: a schedule's data date starts at the file's own status date (Compare: the most recent version). Map, design, attack the premises by executed probes, fold — nothing is built",
  phases: [
    { title: 'Map and design', detail: 'where the default is decided today, the smallest true change', model: 'opus' },
    { title: 'Attack', detail: 'premises refuted by executed probes on the untouched tree', model: 'opus' },
    { title: 'Fold', detail: 'design v2 and the rulings the lead must make', model: 'opus' },
  ],
}
const S = '/tmp/claude-0/s/563901153162/scratchpad'
const B = S + '/build'
const WT = B + '/wt/OP'
const OUT = B + '/dd'
const CTX =
  `CONTEXT (LODESTAR 2.5.0 build, lead A181, 2026-12-10). AN OPERATOR RULING to build: read \`${B}/notes/LEAD-RULINGS-A181.md\` R-84 item 3 and R-80's bullet (ii) WHOLE first. In the operator's words: asked "Start the data-date line at the file's own status date (2/7/2025) instead of today?" they answered "3 yes - and if comparing files I want you to use the most recent version". ` +
  `What was measured on the operator's own file (\`${B}/scratch/operator/out/PROBE.md\`, finding 7, confirmed by \`CHECK.md\`): the head's default data date is the computer's date ("dataDate 2026-12-10, not chosen, 'the computer's date'"), which lay outside the plotted window so no line was drawn; the reader parses the file's StatusDate (\`Schedule.status_date\`, \`reports/schedule_read.py\`) but nothing offers it. ` +
  `THE LEAD'S READING (R-84 (3)), which you may attack: on Compare "the most recent version" is the file in the CURRENT role (Swap moves it with the roles); a schedule with no status date starts at the computer's date as today and the page keeps saying which it is; an Excel list is untouched; the analyst can always type another date; nothing changes for POLARIS² (the product's One-Pager pages share modules with LODESTAR: \`web/onepager.py\`, \`web/onepager_compare.py\`, \`web/onepager_common.py\`, \`web/onepager_actions.py\`, \`web/state.py\`, \`reports/session_payload.py\` — and no POLARIS² route loads a schedule). ` +
  `THE TREE: \`${WT}\` (detached at the build's code head; READ-ONLY: no edit of a tracked file, no git that changes anything). Probes live in \`${OUT}/probes/<your id>/\`; python as \`cd ${WT} && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=${WT}/src:${WT}/tests python …\`; ONE process at a time; no tool call over ~4 minutes; named test files only (\`python -u -m pytest <file> -q -p no:cacheprovider\`); never pip install; a browser only through \`tests/web/browser_chrome.chrome_kwargs()\`; ports 8797-8813 and 47931 are taken. The operator's .mpp (\`${B}/scratch/operator/mpp/\`) is scratch-only evidence: probes may read it, nothing from it enters the tree; the committed twin is \`00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp\` (read its status date). ` +
  `Every statement about the code carries path:line and the function's name; what you did not check is marked UNVERIFIED; never invent a name. This is a NUMBERS line under LAW 2 (the data-date line on the slide and the date in the slide's subtitle are read as facts): a date shown equals its source, or the page says where it came from. `
const DS = {
  type: 'object',
  properties: {
    design_path: { type: 'string' },
    summary: { type: 'string' },
    files_to_change: { type: 'array', items: { type: 'string' } },
    premises: { type: 'array', items: { type: 'string' } },
    operator_words: { type: 'array', items: { type: 'string' } },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['design_path', 'summary', 'files_to_change', 'premises', 'operator_words', 'lead_ruling_needed'],
}
phase('Map and design')
const d1 = await agent(CTX +
  `YOU ARE THE MAPPER AND DESIGNER. Write \`${OUT}/DESIGN-DD.md\` as you go. (1) MAP, by reading and by a probe of the running program (start LODESTAR from source or its archive as \`docs/STATE/lodestar-2.4-build/wip/notes/session8/lead-probe-g1.py.txt\` does, load a schedule, read \`/api/state\`): every place the data date is decided, defaulted, labelled, stored and drawn — the session's state (\`web/state.py\`), the "Data date" control and its "Use the computer's date" button and words (\`web/onepager.py\` ~:500-530, \`web/lodestar_studio.py\` ~:2657, \`web/static/lodestar_studio.js\`), the actions (\`web/onepager_actions.py\`), \`web/onepager_common.py\` (~:100-153), LODESTAR's server (\`lodestar/server.py\` ~:634 "a fixed one when a test gave it one, else the computer's date"), the layout's data-date line and its legend entry ("Data date (2/7/25)"), the subtitle ("Prepared … · data date …"), the source line, the exports (PPTX, PDF, XLSX), the RECORD (\`reports/session_payload.py\`: is a CHOSEN date stored? a default one? what does a restored deck show without the .mpp?), Compare (two documents, PRIOR and CURRENT; Swap), and where LODESTAR builds a document from a schedule (\`web/lodestar_schedule.py\`) and whether \`Schedule.status_date\` reaches it. Which of these modules does POLARIS² also run, and with what inputs? ` +
  `(2) DESIGN the smallest change that is TRUE: when a schedule is the document and the analyst has chosen no date, the data date is the schedule's status date (its DATE: say exactly how a 17:00 stamp becomes a date, and what MS Project means by a status date at 17:00 — the operator's screen shows the red line at the END of Fri 2025-02-07 while LODESTAR draws a date at the START of its day: say what the slide would show and whether that is one day off to the eye); on Compare the CURRENT role's; the page SAYS where the date came from ("the file's status date" / "the computer's date" / "set with the Data date control" — propose the exact words; they are the operator's to change); "Use the computer's date" — what does that button do and say once a file's date exists (keep it? add "Use the file's status date"?); a file with no status date; two files with different status dates; a status date outside the plotted window; a record restored without the .mpp shows the SAME date its export showed (what must the record carry, and does that move the record's shape — format 4 has never been released; say which pins move); nothing moves for an Excel list or for POLARIS² (name the guard that proves it). ` +
  `(3) List: every file to change (path:line, function), every test that pins today's behaviour (find them by grep and say which move BY NAME and why), the red-first witness for each new behaviour, the independent oracle (the status date read from the .mpp by MPXJ, and from the XML by your own std-lib reader — never by the reader under test), and the size (sub-stages: builder Opus high, Fable verifiers — a NUMBERS line). (4) PREMISES your design rests on, each with the probe that would refute it. (5) Words for the operator to approve, each with your default. ` +
  `Return the structured fields (summary under 250 words).`,
  { label: 'design:DD', phase: 'Map and design', model: 'opus', effort: 'high', schema: DS })
if (!d1) return { failed: 'designer returned nothing' }
phase('Attack')
const AS = {
  type: 'object',
  properties: {
    findings_path: { type: 'string' },
    verdicts: { type: 'array', items: { type: 'object', properties: { premise: { type: 'string' }, verdict: { type: 'string', enum: ['SURVIVED', 'FELL', 'UNDECIDED'] }, one_line: { type: 'string' } }, required: ['premise', 'verdict', 'one_line'] } },
    new_premises_found_false: { type: 'array', items: { type: 'string' } },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['findings_path', 'verdicts', 'new_premises_found_false', 'lead_ruling_needed'],
}
const a1 = await agent(CTX +
  `YOU ARE THE PLAN ATTACKER (CLAUDE.md QC-3: the plan is wrong until it survives). The plan: \`${OUT}/DESIGN-DD.md\` (read it WHOLE). Its premises as the designer lists them: ${JSON.stringify(d1.premises)}. For EACH, run the probe that would refute it on the untouched tree and write the premise, the command, the printed line and SURVIVED / FELL / UNDECIDED into \`${OUT}/ATTACK-DD.md\`; when one FELL say what is true instead and what it changes. ` +
  `THEN attack what the design did NOT list: (a) does the status date really reach the place the design reads it, through the REAL route (upload of the committed .mpp through the bridge), for the Timeline AND for each Compare slot, after Swap, after a second file is dropped on a slot, after a restore from a record? (b) every committed schedule's status date: how many have none, how many lie outside their own task span (a line that would not be drawn), any that differ between the .mpp (MPXJ) and the XML the reader gets, any time-zone or 17:00-versus-08:00 edge that changes the DATE; (c) which existing tests and pinned populations load a schedule and currently get the computer's date frozen by a test clock — list each that would move (run them in a scratch COPY of the tree with a one-line prototype of the default, one file at a time) and say whether the design named it; (d) POLARIS²: prove by running its One-Pager pages' tests in that copy that nothing moves; (e) LAW 1: a status date is schedule content — does showing it put anything of an UNSELECTED task or field on the slide (no: it is a project property — but the build's rule is that the nine project properties never reach a sink: read how \`tests\` state that rule and whether the status date is one of the nine; if showing it contradicts a pinned LAW 1 rule, that is the most important finding you can make); (f) the record: what a 2.5 record with the new field does in the head's reader and what the released 2.4.0 does with it. ` +
  `Return the structured fields.`,
  { label: 'attack:DD', phase: 'Attack', model: 'opus', effort: 'high', schema: AS })
phase('Fold')
const d2 = await agent(CTX +
  `YOU ARE THE DESIGNER, second pass (still building nothing). Read \`${OUT}/ATTACK-DD.md\` WHOLE (its verdicts: ${JSON.stringify(a1 ? { verdicts: (a1.verdicts || []).map(v => v.premise.slice(0, 70) + ' -> ' + v.verdict), new_false: (a1.new_premises_found_false || []).map(s => s.slice(0, 160)) } : { failed: true })}). An attack is testimony: re-run the probe behind any FELL you build on. Write \`${OUT}/DESIGN-DD-v2.md\`: the premise table with printed lines; what fell and how the design changes; THE RULE restated precisely enough to build from (inputs, the date conversion, each case: one schedule, Compare, Swap, no status date, an Excel list, a restored record, the analyst's own date, clearing it); the words on the page and the slide with defaults; the files owned per sub-stage, the independent oracle and the red-first witness for each; the pins that move BY NAME; what is UNVERIFIED and what would settle it; the rulings the lead must make as yes / no questions with your default; the questions only the operator can answer, in plain words. ` +
  `Return the structured fields (summary under 250 words; premises = those still UNDECIDED; lead_ruling_needed = the yes / no list).`,
  { label: 'fold:DD', phase: 'Fold', model: 'opus', effort: 'high', schema: DS })
return { design: d2 || d1, attack: a1 ? { verdicts: (a1.verdicts || []).map(v => v.verdict + ' | ' + v.premise.slice(0, 60) + ' | ' + v.one_line.slice(0, 180)), new_false: (a1.new_premises_found_false || []).map(s => s.slice(0, 220)), ruling: String(a1.lead_ruling_needed || '').slice(0, 400) } : { failed: true }, folded: !!d2 }
