export const meta = {
  name: 'lane-p-build-s18',
  description: 'Lane P build round: P-B builds P1+P2 (DESIGN-P-v3, R-169), then P-V1 verifies; stops for the lead on any finding (Opus high)',
  phases: [{ title: 'Build' }, { title: 'Verify' }],
}
const B = '/tmp/claude-0/s/670510468272/scratchpad/build'
const SCHEMA = {
  type: 'object',
  properties: {
    id: { type: 'string' },
    status: { type: 'string', description: 'DONE | STOP | FAILED | PASS | FINDINGS' },
    summary: { type: 'string', description: 'terse, 2-6 lines' },
    files_changed: { type: 'string' },
    pins_moved: { type: 'string' },
    gate: { type: 'string', description: 'the gate summary lines, terse' },
    rebuild_needed: { type: 'string' },
    unverified: { type: 'string' },
    lead_ruling_needed: { type: 'string', description: 'empty unless the lead must rule before anything runs on' },
  },
  required: ['id', 'status', 'summary', 'lead_ruling_needed'],
}
const steps = [
  { id: 'P-B', role: 'BUILDER', n: 1, phase: 'Build' },
  { id: 'P-V1', role: 'FIRST VERIFIER', n: 2, phase: 'Verify' },
]
const results = []
for (const step of steps) {
  const prior = results.map(r => `${r.id}: ${r.status} — ${r.summary}${r.unverified ? ' | UNVERIFIED: ' + r.unverified : ''}`).join('\n')
  const prompt = `You are ${step.id}, the ${step.role} of lane P's BUILD round, LODESTAR build session 18 (lead A184, Opus 5.5; every agent is Opus 5.5 — Fable is spent until 2026-12-17 05:00Z).
B = ${B}. Read ${B}/briefs/_COMMON-S18.md WHOLE first (it sends you to _COMMON-S17.md, _COMMON-S16.md, ${B}/STAGE-RULES.md and the rulings files A181, A182, A183, A184 under ${B}/notes/ — read each WHOLE; the newest rulings win; A184's R-168 and R-169 rule this round).
Your lane brief: ${B}/lanes/P-BUILD.md — you are ${step.id}, its STEP ${step.n}; do ONLY your step.
Your checkout T = ${B}/wt/PB (detached at ba09ff5). ${step.id === 'P-B' ? 'You edit ONLY the files the brief says you own, ONLY in T; never git add / commit / stash.' : 'You edit NO tracked file anywhere; copies and mutants live under ' + B + '/scratch/' + step.id + '/.'}
Up to THREE agents share this machine's four cores (lane R and DD design agents run beside you): a browser timeout is re-run ALONE once before it is called a finding.
Notes as you go: ${B}/notes/${step.id}.md (if it exists a predecessor was stopped: read it, verify by running, continue); RETURN file ${B}/notes/${step.id}-RETURN.md (under 300 words). Every time you write comes from date -u.
No tool call blocks for more than about 4 minutes: long runs go to the background with output under ${B}/scratch/${step.id}/ and are polled.
${prior ? 'Earlier steps of this chain (their notes and RETURN files are in ' + B + '/notes/ — READ them whole; they are testimony):\n' + prior : ''}
Your structured answer is TERSE (it lands in the lead's context). Put lead_ruling_needed to a non-empty string ONLY when the lead must rule before anything runs on.`
  log(`${step.id} (${step.role}) starting`)
  const r = await agent(prompt, { label: step.id, phase: step.phase, schema: SCHEMA, model: 'opus', effort: 'high' })
  if (!r) { results.push({ id: step.id, status: 'FAILED', summary: 'agent returned null', lead_ruling_needed: 'agent died' }); break }
  results.push(r)
  log(`${step.id}: ${r.status}${r.lead_ruling_needed ? ' (LEAD RULING NEEDED)' : ''}`)
  if (r.lead_ruling_needed && r.lead_ruling_needed.trim()) break
}
return results
