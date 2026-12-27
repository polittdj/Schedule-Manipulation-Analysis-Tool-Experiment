export const meta = {
  name: 'lane-designs-s18',
  description: 'Session 18 design round: lane P re-attack+fold, lane R design+attack+fold, DD re-attack+fold (Opus high; design only, no tracked edits)',
  phases: [{ title: 'P' }, { title: 'R' }, { title: 'DD' }],
}
const B = '/tmp/claude-0/s/670510468272/scratchpad/build'
const SCHEMA = {
  type: 'object',
  properties: {
    id: { type: 'string' },
    status: { type: 'string', description: 'DONE | STOP | FAILED' },
    summary: { type: 'string', description: 'terse: what was measured / designed / found, 2-6 lines' },
    documents: { type: 'string', description: 'paths of the documents and patches written' },
    unverified: { type: 'string' },
    lead_ruling_needed: { type: 'string', description: 'empty unless the lead must rule before anything runs on' },
  },
  required: ['id', 'status', 'summary', 'lead_ruling_needed'],
}
async function runChain(chain) {
  const results = []
  for (const step of chain.steps) {
    const prior = results.map(r => `${r.id}: ${r.status} — ${r.summary}${r.unverified ? ' | UNVERIFIED: ' + r.unverified : ''}`).join('\n')
    const prompt = `You are ${step.id}, the ${step.role} of lane ${chain.lane}, LODESTAR build session 18 (lead A184, Opus 5.5; every agent is Opus 5.5 — Fable is spent until 2026-12-17 05:00Z).
B = ${B}. Read ${B}/briefs/_COMMON-S18.md WHOLE first (it sends you to _COMMON-S17.md, _COMMON-S16.md, ${B}/STAGE-RULES.md and the rulings files A181, A182, A183, A184 under ${B}/notes/ — read each WHOLE; the newest rulings win).
Your lane brief: ${B}/lanes/${chain.brief} — you are ${step.id}, its STEP ${step.n}; do ONLY your step. This is a DESIGN round: you edit NO tracked file anywhere; prototypes live in COPIES under ${B}/scratch/${step.id}/.
Your checkout T = ${chain.T} (detached at ba09ff5; read-only).
Notes as you go: ${B}/notes/${step.id}.md (if it exists a predecessor was stopped: read it, verify by running, continue); RETURN file ${B}/notes/${step.id}-RETURN.md (under 300 words).
No tool call blocks for more than about 4 minutes: long runs go to the background with output under ${B}/scratch/${step.id}/ and are polled.
${prior ? 'Earlier steps of this chain (their notes and RETURN files are in ' + B + '/notes/ — READ them whole; they are testimony):\n' + prior : ''}
Your structured answer is TERSE (it lands in the lead's context). Put lead_ruling_needed to a non-empty string ONLY when the lead must rule before anything runs on.`
    log(`${chain.lane}: ${step.id} (${step.role}) starting`)
    const r = await agent(prompt, { label: step.id, phase: chain.phase, schema: SCHEMA, model: 'opus', effort: 'high' })
    if (!r) { results.push({ id: step.id, status: 'FAILED', summary: 'agent returned null', lead_ruling_needed: 'agent died' }); break }
    results.push(r)
    log(`${chain.lane}: ${step.id} -> ${r.status}${r.lead_ruling_needed ? ' (LEAD RULING NEEDED)' : ''}`)
    if (r.lead_ruling_needed && r.lead_ruling_needed.trim()) break
  }
  return { lane: chain.lane, results }
}
const out = await parallel(args.chains.map(c => () => runChain(c)))
return out.filter(Boolean)
