export const meta = {
  name: 'lane-p-design',
  description: "Lane P: LODESTAR marks every PHYSICAL printed sheet (E-04-F1 + the operator's yes to a print guard). Measure the real print dialog, map both programs' print paths, design, attack by executed probes, fold — nothing is built",
  phases: [
    { title: 'Measure and design', detail: 'the real print dialog; map; the smallest true port', model: 'opus' },
    { title: 'Attack', detail: 'premises refuted by executed probes', model: 'opus' },
    { title: 'Fold', detail: 'design v2 and the rulings the lead must make', model: 'opus' },
  ],
}
const S = '/tmp/claude-0/s/563901153162/scratchpad'
const B = S + '/build'
const WT = B + '/wt/OP'
const OUT = B + '/lanep'
const CTX =
  `CONTEXT (LODESTAR 2.5.0, stage E's fix round, lead A181). Read \`${B}/notes/LEAD-RULINGS-A181.md\` R-77 (1), R-79, R-89 and R-91 WHOLE first. THE DEFECT (LAW 1, confirmed twice: \`${B}/notes/E-04-v1-RETURN.md\`, \`E-04-v2-RETURN.md\`, their probes under \`${B}/scratch/E-04/\`): a LODESTAR deck of K >= 2 printed on paper whose short side is under 8.1 in, or scaled (Letter >= 120 %, A4 >= 110 %), puts whole slides on physical sheets with NO marking strip and no source line; one site, \`src/schedule_forensics/web/static/lodestar_studio.css\` \`.ls-print-page{height:7.3in}\`. ` +
  `THE OPERATOR'S ANSWER: asked "Should LODESTAR's own pages force the CUI marking onto every printed sheet in any browser, the way POLARIS now does?" — "1 yes". And "Chrome offers to translate the LODESTAR page. Turn that offer off?" — "4 yes" (stage E's E-03: \`${B}/notes/E-03-v1-RETURN.md\`, LAW1-057). ` +
  `WHAT POLARIS DOES (on main, merged into this build): ADR-0565 (\`docs/adr/0565-*.md\`: every printed sheet marked by @page margin boxes on named pages, Chromium only) and ADR-0566 (\`docs/adr/0566-*.md\`: a browser that cannot mark every sheet prints ONE sheet with the two marking bars and a notice) with rulings R-70 … R-73 (\`docs/STATE/lodestar-2.4-build/wip/notes/session14/LEAD-RULINGS-A180.md\`). Stage E re-checked both and they HELD (\`${B}/notes/E-01-v1-RETURN.md\`), with ONE question left open that YOU must settle by MEASURING: whether Chromium's REAL print dialog at "Margins: None" or "Minimum" still prints the @page margin boxes (ADR-0565 :132-133 says UNVERIFIED; E-01's verifier wrote \`${B}/scratch/E-01/probe4.py\` for it: a HEADED Chromium under \`xvfb-run\`, \`--kiosk-printing\`, sticky margins, Save as PDF, read back with pdftotext). ` +
  `THE TREE: \`${WT}\` (detached at the build's code head; READ-ONLY: no edit of a tracked file, no git that changes anything). Probes and prototypes in \`${OUT}/probes/<your id>/\`; python as \`cd ${WT} && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=${WT}/src:${WT}/tests python …\`; ONE browser at a time; no tool call over ~4 minutes; never pip install, never \`playwright install\`. FOR THE PRINT-DIALOG MEASUREMENT ONLY the lead allows the FULL Chromium at \`/opt/pw-browsers/chromium-1243/chrome-linux64/chrome\` (or what \`ls /opt/pw-browsers\` shows) launched headed under \`/usr/bin/xvfb-run\` with \`--no-sandbox\`; everything else goes through \`tests/web/browser_chrome.chrome_kwargs()\`. Ports 8797-8813 and 47931 are taken. Every statement about code carries path:line and a name; what you did not run is UNVERIFIED; never invent an API or a CSS feature — test it in the browser. `
const DS = {
  type: 'object',
  properties: {
    design_path: { type: 'string' },
    summary: { type: 'string' },
    dialog_measurement: { type: 'string' },
    files_to_change: { type: 'array', items: { type: 'string' } },
    premises: { type: 'array', items: { type: 'string' } },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['design_path', 'summary', 'dialog_measurement', 'files_to_change', 'premises', 'lead_ruling_needed'],
}
phase('Measure and design')
const d1 = await agent(CTX +
  `YOU ARE THE MEASURER AND DESIGNER. Write \`${OUT}/DESIGN-P.md\` as you go. (1) MEASURE FIRST, because the design stands on it: run the print-dialog probe (adapt \`probe4.py\`; say exactly what you ran) on a POLARIS page of several sheets AND, to see today's LODESTAR, on a LODESTAR deck of K = 3 — for Margins Default, Minimum, None and a custom margin, on Letter and on a short paper (Executive or A5), at 100 % and at a scale above 110 %: per physical sheet, is the marking there (pdftotext AND a raster count of the strip's colour)? If the headed browser cannot be driven to the real dialog here, say precisely how far you got and what is still UNVERIFIED — do not substitute \`page.pdf()\` and call it the dialog. If the margin boxes VANISH at Margins: None on a POLARIS page, that is a LAW 1 finding on main: put it FIRST in your return and in \`lead_ruling_needed\`. ` +
  `(2) MAP both print paths by reading and by printing: POLARIS's (the @page rules, the named pages \`cui\` / \`unclassified\`, \`printguard.js\`, the \`.sf-print-guard\` element, the hide rule and the force rules, the layer and the unlayered copies) and LODESTAR's (\`web/lodestar_shell.py\`, \`web/lodestar_launch.py\`, \`web/lodestar_studio.py\`, \`web/static/lodestar_studio.css\` and \`.js\`: \`#lsPrintPages\`, \`.ls-print-page\`, the strips, the printed source line, \`beforeprint\`; the no-slide studio; the launch page; LODESTAR's four views; both markings; K = 1 and K >= 2; Compare) — and which of POLARIS's files LODESTAR's archive already carries (\`tools/lodestar/build_lodestar.py\` MODULES and the server's static allowlist). ` +
  `(3) DESIGN the smallest change that makes EVERY physical sheet LODESTAR prints carry the session's marking, on any paper and at any scale, in Chromium — and prints ONE marked sheet that says so in a browser that cannot (the operator's yes): what replaces the fixed-height sheet; whether the slide's in-flow strips stay (a slide is also a picture that carries its own strips into a PDF or a screenshot) and what then happens to a sheet with BOTH; the source line on every sheet (R-32: one line per sheet); the K sheets == K slides pin (the pager and headline counts stage E just held — what does a slide that spills onto two sheets do to "sheets == K"?); the launch page and the empty studio; \`<html translate="no">\` / \`<meta name="google" content="notranslate">\` for the operator's answer 4 (test in Chromium what each does; never assume). Everything the archive carries is std-lib Python 3.10 and vendored static files; the CSP stays strict (no inline script the policy forbids: read the policy). ` +
  `(4) LIST: every file to change (path:line), every test and pin that moves BY NAME (the H census counts of page markup, the print tests, the byte pins of pages), the red-first witness per behaviour (short paper, scaled, K = 1, 2, 3, both markings, four views, Compare, the non-Chromium simulation, scripting off), the independent oracle (the printed PDF read by pdftotext and a raster count — never the DOM alone), sub-stages with builder / verifiers per the repo's rules (LAW 1: Fable first and second verifier), and what stays UNVERIFIED on this machine (a real printer, Firefox, Safari, Edge). (5) PREMISES, each with the probe that would refute it. ` +
  `Return the structured fields (summary under 250 words; dialog_measurement = the table in one compact string).`,
  { label: 'design:P', phase: 'Measure and design', model: 'opus', effort: 'high', schema: DS })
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
  `YOU ARE THE PLAN ATTACKER (CLAUDE.md QC-3). The plan: \`${OUT}/DESIGN-P.md\` (read it WHOLE; the designer's dialog measurement: ${JSON.stringify(d1.dialog_measurement).slice(0, 900)}). Its premises: ${JSON.stringify(d1.premises)}. For EACH run the probe that would refute it and write premise / command / printed line / SURVIVED-FELL-UNDECIDED into \`${OUT}/ATTACK-P.md\`. RE-RUN THE DIALOG MEASUREMENT YOURSELF with your own script (it is the design's foundation): do you get the same table? ` +
  `THEN attack what the design did not list: (a) PROTOTYPE the design's CSS / markup in a scratch COPY of the tree (\`cp -r\`) — a prototype, not the build — and PRINT it: Executive, B5, A5, Statement, Letter, A4, Legal; 100 %, 103 %, 110 %, 120 %, 150 %; K = 1, 2, 3; CUI and UNCLASSIFIED; the four views; Compare; a deck whose slide is taller than the sheet: is ANY physical sheet without the marking? does any slide lose its own strips or its source line? does anything print twice? (b) the counts stage E just held: sheets == K, the pager, the headline — which fall under the prototype, and is that named? (c) the non-Chromium simulation and scripting off under the prototype: ONE marked sheet with the notice, and nothing of a schedule on it? (d) the CSP: does the prototype need anything the policy forbids? (e) which pinned byte counts / census numbers of LODESTAR's pages move, by running their test files in the copy; (f) POLARIS²: nothing of its print moves (run its print tests in the copy); (g) the translate opt-out: what Chromium 158 actually does with each candidate attribute (offer shown or not — if you cannot observe the offer headless, say UNVERIFIED and what would settle it). ` +
  `Return the structured fields.`,
  { label: 'attack:P', phase: 'Attack', model: 'opus', effort: 'high', schema: AS })
phase('Fold')
const d2 = await agent(CTX +
  `YOU ARE THE DESIGNER, second pass (still building nothing). Read \`${OUT}/ATTACK-P.md\` WHOLE (verdicts: ${JSON.stringify(a1 ? { verdicts: (a1.verdicts || []).map(v => v.premise.slice(0, 70) + ' -> ' + v.verdict), new_false: (a1.new_premises_found_false || []).map(s => s.slice(0, 160)) } : { failed: true })}). Re-run the probe behind any FELL you build on. Write \`${OUT}/DESIGN-P-v2.md\`: the dialog measurement (both runs) and what it means for POLARIS on main and for LODESTAR; the premise table with printed lines; what fell and how the design changes; THE DESIGN restated precisely enough to build from (the CSS and markup rules, the guard, each case); the files owned per sub-stage, the oracle and the red-first witness for each; the pins that move BY NAME; what stays UNVERIFIED; the rulings the lead must make as yes / no questions with your default; any question only the operator can answer, in plain words. ` +
  `Return the structured fields (summary under 250 words; premises = those still UNDECIDED; lead_ruling_needed = the yes / no list, a LAW 1 finding on main FIRST if there is one).`,
  { label: 'fold:P', phase: 'Fold', model: 'opus', effort: 'high', schema: DS })
return { design: d2 || d1, attack: a1 ? { verdicts: (a1.verdicts || []).map(v => v.verdict + ' | ' + v.premise.slice(0, 60) + ' | ' + v.one_line.slice(0, 170)), new_false: (a1.new_premises_found_false || []).map(s => s.slice(0, 200)), ruling: String(a1.lead_ruling_needed || '').slice(0, 400) } : { failed: true }, folded: !!d2 }
