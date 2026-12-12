export const meta = {
  name: 'stage-e-verify',
  description: 'Stage E: one Fable verifier per check area re-checks every NUMBERS / LAW 1 line; a second Fable verifier tries to refute each PRODUCT finding',
  phases: [
    { title: 'Verify', detail: 'one verifier per check area, refute with an independent oracle', model: 'fable' },
    { title: 'Second', detail: 'refute each PRODUCT finding from scratch', model: 'fable' },
  ],
}
const S = '/tmp/claude-0/s/563901153162/scratchpad'
const B = S + '/build'
const H = 'c664873d418f0b754f4183f63d76899e805402d9'
const AREAS = args.areas
const EXTRA = {
  'E-01': 'Only Chromium is on this machine: a real Firefox / Safari print is UNVERIFIED by construction — say so, install nothing.',
  'E-07': 'Ruling R-75: stage C\'s built lines are IN stage E. Check them like any other.',
  'E-08': 'Ruling R-75: stage C\'s built lines are IN stage E. Check them like any other.',
  'E-11': 'THE REAL PAIR: the notes do not say which .mpp copies session 8\'s probe read (it takes prior and current as arguments). Settle it from `wip/notes/session8/S8-lead.md` :355-380 and `wip/notes/session8/lead-probe-g5-slack.py.txt`; the intake holds `00_REFERENCE_INTAKE/mpp/Large Test File.mpp`, `Large Test File2.mpp`, `Large Test File Leveled.mpp`, `Large_Test_File.mpp`, `SRA Large Test File2.mpp`. Run the pair(s) through LODESTAR\'s real route AND through the product\'s own driving-slack engine on the same bytes and target (Unique ID 5603 is the one the notes name), compare every row to two decimals and the signed change; derive two or three links by hand; where an SSI export exists (the notes say only for UID 152) compare to it too. "Right against MS Project" stays UNVERIFIED unless a reference export proves it.',
  'E-12': 'ZF-09 is yours: the Timeline headline "L swimlanes, M milestones, A activities on K slides" — K must equal the slides of the PPTX, the pager\'s pages and the printed sheets; L the distinct swimlane names over all slides; M + A the windowed document\'s items. Count each from the exported file and the rendered page with your own reader, on Excel lists and on a schedule, at K = 1 and K >= 2, with a date window and without. Conflict X-07 (sheet counts under two font sets) is yours to re-derive.',
  'E-13': 'Conflict X-06 (679 versus 728 decks) is yours to re-derive on the head.',
  'E-19': 'Conflict X-05 (96 versus 594 cases) is yours to re-derive on the head. A census number is checked by re-counting the population with your own counter, not by reading the test that pins it.',
  'E-21': 'This area is not a seam. For each of its lines: say which other area\'s check covers it (name the area and the entry), or check it yourself, or say it is a process line with nothing to compute (quote it). Skip the mutants.',
}
const VSCHEMA = {
  type: 'object',
  properties: {
    area: { type: 'string' },
    head_ok: { type: 'boolean' },
    entries_total: { type: 'integer' }, holds: { type: 'integer' }, fails: { type: 'integer' }, moot: { type: 'integer' }, unverified: { type: 'integer' },
    product: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, law: { type: 'string' }, title: { type: 'string' } }, required: ['id', 'title'] } },
    teeth: { type: 'integer' }, text: { type: 'integer' },
    mutants_run: { type: 'integer' }, mutants_survived: { type: 'integer' },
    return_path: { type: 'string' },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['area', 'head_ok', 'entries_total', 'holds', 'fails', 'moot', 'unverified', 'product', 'teeth', 'text', 'return_path', 'lead_ruling_needed'],
}
const RSCHEMA = {
  type: 'object',
  properties: {
    area: { type: 'string' },
    verdicts: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, verdict: { type: 'string', enum: ['CONFIRMED', 'REFUTED', 'UNREACHABLE', 'UNDECIDED'] }, one_line: { type: 'string' } }, required: ['id', 'verdict', 'one_line'] } },
    return_path: { type: 'string' },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['area', 'verdicts', 'return_path', 'lead_ruling_needed'],
}
const rows = await pipeline(AREAS,
  a => agent(
    `You are the stage E VERIFIER of check area ${a} (LODESTAR 2.5.0, lead A181). Read \`${B}/_BRIEF-E-VERIFY.md\` WHOLE first and follow it exactly; where it says A, read ${a}. ` +
    `H = ${H}. Your checkout is \`${B}/wt/${a}\` (if it does not exist yet the lead is still making the worktrees: watch \`${B}/mkwt.log\` for a line "${a} c664873" for up to 10 minutes before you STOP). ` +
    `Your notes \`${B}/notes/${a}-v1.md\`, your files \`${B}/notes/${a}-v1.json\` and \`${B}/notes/${a}-v1-RETURN.md\`, your scratch \`${B}/scratch/${a}/\`. ` +
    (EXTRA[a] ? `FOR YOUR AREA: ${EXTRA[a]} ` : '') +
    `Return the structured fields only (product = the PRODUCT findings, id and one-line title each; return_path = your RETURN file).`,
    { label: `verify:${a}`, phase: 'Verify', model: 'fable', effort: 'high', schema: VSCHEMA }),
  (v, a) => {
    if (!v) return { area: a, failed: 'verifier returned nothing — resume: notes are on disk' }
    if (!v.product || v.product.length === 0) return { v }
    return agent(
      `You are the SECOND verifier of stage E's check area ${a} (LODESTAR 2.5.0, lead A181). The first verifier reports ${v.product.length} PRODUCT finding(s): read \`${B}/notes/${a}-v1.json\` (its "findings" of class PRODUCT) and \`${B}/notes/${a}-v1-RETURN.md\`. ` +
      `Read \`${B}/_BRIEF-E-VERIFY.md\` WHOLE for the paths, the running rules and what counts as an independent oracle (where it says A, read ${a}; the checkout \`${B}/wt/${a}\` at H = ${H} is now yours; you edit no tracked file, run no git that changes anything, fix nothing). ` +
      `Your job is to REFUTE each PRODUCT finding, one at a time, FROM SCRATCH: do not re-run the first verifier's reproducer as your proof — build your own from the claim. For each, establish: (1) does the program really do this at the head, through the route it really takes, on a real input (an Excel list from \`tests/reports/page_space_population.py\`, the committed SSI pair, a file under \`00_REFERENCE_INTAKE/\`) — or only under a patched stand-in or an input no file can produce? ` +
      `(2) is the first verifier's oracle right and independent — recompute the expected value yourself? (3) did a later ruling make this the INTENDED behaviour (the rulings: \`${B}/notes/LEAD-RULINGS-A181.md\`, and under \`${B}/wt/${a}/docs/STATE/lodestar-2.4-build/wip/notes/session1[0-4]/LEAD-RULINGS-A*.md\`, CONTRACT.md's operator rulings) — quote it? ` +
      `Verdict per finding: CONFIRMED (your own reproducer + its printed line), REFUTED (why, with the evidence), UNREACHABLE (real, but no real input reaches it: say what would), UNDECIDED (what is missing). For a CONFIRMED finding add the smallest fix you would expect (one sentence, no code) and every other place the same defect could live (the class beside the case: grep for it, list the sites). ` +
      `Write \`${B}/notes/${a}-v2.json\` ({"area","verdicts":[{"id","verdict","repro","printed","ruling_quoted","same_class_sites"}]}) and \`${B}/notes/${a}-v2-RETURN.md\` (under 300 words). Notes as you go in \`${B}/notes/${a}-v2.md\`. Return the structured fields only.`,
      { label: `second:${a}`, phase: 'Second', model: 'fable', effort: 'high', schema: RSCHEMA }
    ).then(r => ({ v, second: r || { area: a, failed: 'second verifier returned nothing' } }))
  })
return {
  head: H,
  rows: rows.map((r, i) => {
    if (!r) return { area: AREAS[i], failed: 'pipeline dropped the item' }
    if (r.failed) return r
    const v = r.v
    return {
      area: v.area, head_ok: v.head_ok, n: v.entries_total, holds: v.holds, fails: v.fails, moot: v.moot, unverified: v.unverified,
      teeth: v.teeth, text: v.text, mutants: `${v.mutants_survived || 0} of ${v.mutants_run || 0} survived`,
      product: (v.product || []).map(p => p.id + ': ' + String(p.title).slice(0, 140)),
      second: r.second ? (r.second.verdicts ? r.second.verdicts.map(x => x.id + ' ' + x.verdict + ' — ' + String(x.one_line).slice(0, 160)) : [r.second.failed]) : [],
      ruling: [v.lead_ruling_needed, r.second && r.second.lead_ruling_needed].filter(Boolean).map(s => String(s).slice(0, 400)),
    }
  }),
}
