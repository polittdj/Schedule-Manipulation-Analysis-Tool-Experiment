export const meta = {
  name: 'lane-chain-s17',
  description: 'Run one lane chain (design/attack/fold or build/review) step by step; stop on lead_ruling_needed',
  phases: [{ title: 'Chain' }],
}
const B = '/tmp/claude-0/s/802787920585/scratchpad/build'
const SCHEMA = {
  type: 'object',
  properties: {
    id: { type: 'string' },
    status: { type: 'string', description: 'DONE | STOP | FAILED | PASS | CLEAN | FINDINGS' },
    summary: { type: 'string', description: 'terse: what was built/measured/found, 2-6 lines' },
    files_changed: { type: 'string' },
    gate: { type: 'string', description: 'the gate lines (summary lines), terse' },
    unverified: { type: 'string' },
    lead_ruling_needed: { type: 'string', description: 'empty when nothing needs the lead' },
  },
  required: ['id', 'status', 'summary', 'lead_ruling_needed'],
}
const lane = args.lane
const results = []
for (const step of args.steps) {
  const prior = results.map(r => `${r.id}: ${r.status} — ${r.summary}${r.unverified ? ' | UNVERIFIED: ' + r.unverified : ''}`).join('\n')
  const prompt = `You are ${step.id}, the ${step.role} of lane ${lane}, LODESTAR / POLARIS build session 17 (lead A183, Opus 5.5).
B = ${B}. Read ${B}/briefs/_COMMON-S17.md WHOLE first (it sends you to _COMMON-S16.md, STAGE-RULES.md and the rulings files A181, A182, A183 — read each WHOLE; the newest rulings win).
Your lane brief: ${B}/lanes/${step.brief} — you are the ${step.role} (${step.id}); do ONLY your part of it.
Your checkout T = ${step.T}. Notes as you go: ${B}/notes/${step.id}.md; RETURN file ${B}/notes/${step.id}-RETURN.md (under 300 words).
${step.extra || ''}
${prior ? 'Earlier steps of this chain (their notes and RETURN files are in ' + B + '/notes/; READ them whole, they are testimony):\n' + prior : ''}
Your structured answer is TERSE. Put lead_ruling_needed to a non-empty string ONLY when the lead must rule before anything runs on.`
  log(`${step.id} (${step.role}) starting`)
  const r = await agent(prompt, { label: step.id, phase: 'Chain', schema: SCHEMA })
  if (!r) { results.push({ id: step.id, status: 'FAILED', summary: 'agent returned null', lead_ruling_needed: 'agent died' }); break }
  results.push(r)
  log(`${step.id}: ${r.status}`)
  if (r.lead_ruling_needed && r.lead_ruling_needed.trim()) break
}
return results