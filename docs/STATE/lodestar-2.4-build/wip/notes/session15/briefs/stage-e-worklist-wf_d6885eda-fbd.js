export const meta = {
  name: 'stage-e-worklist',
  description: 'Merge the stage E inventory into one work-list, attack it from two lenses, fold the findings in',
  phases: [
    { title: 'Synthesize', detail: 'dedupe, status, pointers, check areas', model: 'opus' },
    { title: 'Attack', detail: 'completeness lens and plan lens', model: 'opus' },
    { title: 'Fold', detail: 'work-list v2', model: 'opus' },
  ],
}
const S = '/tmp/claude-0/s/563901153162/scratchpad'
const O = S + '/notes/inv'
const W = S + '/wt-738'
const SUM = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    areas: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, title: { type: 'string' }, law: { type: 'string' }, num: { type: 'integer' }, law1: { type: 'integer' } }, required: ['id', 'title'] } },
    open_counts: { type: 'object', additionalProperties: { type: 'integer' } },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['summary', 'areas', 'lead_ruling_needed'],
}
const FIND = {
  type: 'object',
  properties: {
    findings_path: { type: 'string' },
    count: { type: 'integer' },
    worst: { type: 'array', items: { type: 'string' } },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['findings_path', 'count', 'worst', 'lead_ruling_needed'],
}
phase('Synthesize')
const v1 = await agent(
  `You are the SYNTHESIZER of the LODESTAR 2.5.0 stage E inventory. Read the brief \`${O}/_BRIEF-SYNTH.md\` WHOLE and do exactly what it says. ` +
  `Keep running notes in \`${S}/build/notes/SYNTH.md\` (what is done, what is next) so a successor can continue if you are stopped; if that file exists, read it and continue. ` +
  `The inventory has 2,516 raw lines in 17 JSONL files: work with python scripts kept under \`${S}/build/scratch/synth/\`, never by eye. Return the structured fields only (summary under 450 words).`,
  { label: 'synth', phase: 'Synthesize', model: 'opus', effort: 'high', schema: SUM })
if (!v1) return { failed: 'synth returned nothing' }
const RULING = `THE LEAD HAS RULED on the synthesizer's X-01 (ruling 16): read \`${S}/build/notes/LEAD-RULINGS-A181.md\` R-74 WHOLE first; it wins. `
phase('Attack')
const COMMON = RULING + `You are a PLAN ATTACKER (CLAUDE.md QC-3: the plan is wrong until it survives). The plan is stage E's work-list \`${S}/build/STAGE-E-WORKLIST.md\` and \`${S}/build/worklist.json\`, ` +
  `made from the raw inventory \`${O}/*.jsonl\` (brief: \`${O}/_BRIEF-INVENTORY.md\`; the synthesizer's brief: \`${O}/_BRIEF-SYNTH.md\`). The notes it was made from are under N = \`${W}/docs/STATE/lodestar-2.4-build\`; the tree is \`${W}\` (head b8ac3528). ` +
  `Change nothing in the tree, run no test suite (a one-line python probe or a grep is fine), no git. Write your findings as you go to the file named below: each finding = what is wrong, the evidence (path:line, quoted), and the fix to the work-list. ` +
  `Try to REFUTE; a finding you could not support with a quoted passage is not a finding. Return only: the findings file, the count, the worst five in one line each, and lead_ruling_needed (empty unless the lead must rule). `
const attacks = await parallel([
  () => agent(COMMON +
    `YOUR LENS — COMPLETENESS AND FIDELITY. (1) The lead's coverage check left 21 marker lines with no item: \`${O}/coverage-uncovered.txt\` — read each in its file and say item or not. ` +
    `(2) Pick 24 RETURN files spread over sessions 10-13 (use \`ls ${O}/assign/R*.txt\` lists; take every 7th path) and, for each, read its NUMBERS / LAW 1 / UNVERIFIED / findings sections in N and check every line reached the work-list as an OPEN entry or sits in the closed appendix with a passage that really closes it. ` +
    `(3) Check 30 entries the work-list marks closed or superseded: read the closing passage; a NUMBERS / LAW 1 line may be closed only by the lead's own model or by a ruling that drops it. ` +
    `(4) Check 30 deduped entries: did the merge join two claims that differ in a number, a name or a condition? (5) Read \`wip/notes/session14/NEXT-LEAD-PROMPT.md\`, \`wip/notes/session13/NEXT-LEAD-PROMPT.md\` and \`wip/notes/session12/LEAD-RULINGS-A178.md\` :140-212 WHOLE and check each stage E / stage F / RECORD item there is in the work-list. ` +
    `Findings file: \`${S}/build/notes/ATTACK-complete.md\`.`,
    { label: 'attack:complete', phase: 'Attack', model: 'opus', effort: 'high', schema: FIND }),
  () => agent(COMMON +
    `YOUR LENS — IS THE PLAN CHECKABLE AND RIGHT. For EACH check area: (1) do its files and tests exist today (grep the tree), and does the seam it names really hold those lines (open the code, find the function by name)? ` +
    `(2) Is the proposed oracle INDEPENDENT of the rule under test, and does the reference it needs exist (\`ls ${W}/00_REFERENCE_INTAKE\`, the committed SSI pair, the product's own function)? Name a better oracle where it is not. ` +
    `(3) Which lines of the area were built at an old head and then CHANGED by a later ruling (R-1 … R-73 in the LEAD-RULINGS files of sessions 10-14)? A verifier checking the old wording would check the wrong thing: name each. ` +
    `(4) Is any area too big for one verifier (more than ~40 lines or more than ~6 source files)? Propose the split. (5) What does stage E owe that is in NO area and NO list (think: the print guard merged from main in 8bdeb674 / 811be591, the archive's 3.10 floor, the installers, the exports)? ` +
    `(6) Ruling 16, ZF-09 and "the slack numbers on the real pair": read the passages the work-list cites and say, for each, exactly what a check would have to compute and against what, or that the operator must decide first. ` +
    `Findings file: \`${S}/build/notes/ATTACK-plan.md\`.`,
    { label: 'attack:plan', phase: 'Attack', model: 'opus', effort: 'high', schema: FIND }),
])
phase('Fold')
const v2 = await agent(
  RULING + `You are the SYNTHESIZER of the LODESTAR 2.5.0 stage E work-list, second pass. Apply R-74 to the work-list (X-01 closed that way; the R16 list marked "awaits the operator"; no area holds a ruling-16 line). The areas may be split or re-cut where an attack shows it (no area above ~40 canonical lines after you ALSO merge near-duplicate restatements inside each area by hand-checked rules); add to each area in worklist.json a field "brief": the 5-10 lines a verifier needs to know that are NOT in the entries (what the seam is, where to start reading, the witness data to use). Read \`${O}/_BRIEF-SYNTH.md\` (your first brief), your notes \`${S}/build/notes/SYNTH.md\`, then the two attack files ` +
  `\`${S}/build/notes/ATTACK-complete.md\` and \`${S}/build/notes/ATTACK-plan.md\` WHOLE. For EACH finding: verify it yourself against the passage it quotes (a finding is testimony too), then either apply it to ` +
  `\`${S}/build/STAGE-E-WORKLIST.md\` and \`${S}/build/worklist.json\`, or reject it with the reason. Keep a table "finding -> applied / rejected, why" in \`${S}/build/notes/FOLD.md\`. ` +
  `Then add to the work-list a section "ORDER" : the areas ranked by risk (LAW 1 first, then numbers a reader sees on a slide or an export, then the rest), and for each area the final oracle. ` +
  `Each area in worklist.json must carry everything a verifier needs to start: id, title, law, the canonical entries (id, claim, srcs, pointers found / missing), files, tests, oracle, and "changed_by" (later rulings that moved a line). ` +
  `Return the structured fields only: summary (under 450 words: counts raw / canonical / open by category; ruling 16, the real pair, ZF-09 each in one sentence with what a check must compute; the backlog's summed cost; how many questions for the operator; findings applied / rejected; UNVERIFIED), the areas, open_counts, lead_ruling_needed.`,
  { label: 'fold', phase: 'Fold', model: 'opus', effort: 'high', schema: SUM })
return { v2: v2 || v1, attacks: attacks.map(a => a ? { count: a.count, worst: a.worst, ruling: a.lead_ruling_needed } : null), v1_only: !v2 }
