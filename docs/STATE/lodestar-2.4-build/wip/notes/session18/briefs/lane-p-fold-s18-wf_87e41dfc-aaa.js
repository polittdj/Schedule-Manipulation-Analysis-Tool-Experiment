export const meta = {
  name: 'lane-p-fold-s18',
  description: 'Lane P round 2, step 2: P-F2 folds DESIGN-P-v2 + ATTACK-P2 + R-168 into DESIGN-P-v3 (Opus high; design only)',
  phases: [{ title: 'P' }],
}
const B = '/tmp/claude-0/s/670510468272/scratchpad/build'
const SCHEMA = {
  type: 'object',
  properties: {
    id: { type: 'string' },
    status: { type: 'string', description: 'DONE | STOP | FAILED' },
    summary: { type: 'string', description: 'terse, 2-6 lines' },
    documents: { type: 'string' },
    unverified: { type: 'string' },
    lead_ruling_needed: { type: 'string', description: 'empty unless the lead must rule before anything runs on' },
  },
  required: ['id', 'status', 'summary', 'lead_ruling_needed'],
}
const prompt = `You are P-F2, the FOLDER of lane P, LODESTAR build session 18 (lead A184, Opus 5.5; every agent is Opus 5.5 — Fable is spent until 2026-12-17 05:00Z).
B = ${B}. Read ${B}/briefs/_COMMON-S18.md WHOLE first (it sends you to _COMMON-S17.md, _COMMON-S16.md, ${B}/STAGE-RULES.md and the rulings files A181, A182, A183, A184 under ${B}/notes/ — read each WHOLE; the newest rulings win; A184 now holds R-163 … R-168, and R-168 RULES the attacker's stop: N4 gets NO main hotfix, lane P closes it).
Your lane brief: ${B}/lanes/P2.md — you are P-F2, its STEP 2; do ONLY your step. This is a DESIGN round: you edit NO tracked file anywhere; prototypes live in COPIES under ${B}/scratch/P-F2/.
Your checkout T = ${B}/wt/P (detached at ba09ff5; read-only).
The attacker P-A2 is DONE: read ${B}/notes/P-A2.md, ${B}/notes/P-A2-RETURN.md and ${B}/lanep/ATTACK-P2.md WHOLE (testimony: re-run any line you build on; its harness is ${B}/lanep/dlg2/; its v2 prototype patch is ${B}/lanep/P-v2-on-ba09ff5.patch). Its §9 questions (a)-(f) are for you to word in DESIGN-P-v3 §10 with their measured reasons. R-168 adds a verifier case your design must carry: Ctrl+A (select all) + "Selection only" on K = 1 and K = 3, on T and on the build, the paper read.
THREE agents share this machine's four cores right now (two others of lane R and DD): a browser timeout is re-run ALONE once before it is called a finding.
Notes as you go: ${B}/notes/P-F2.md; RETURN file ${B}/notes/P-F2-RETURN.md (under 300 words). Every time you write comes from date -u.
No tool call blocks for more than about 4 minutes: long runs go to the background with output under ${B}/scratch/P-F2/ and are polled.
Your structured answer is TERSE (it lands in the lead's context). Put lead_ruling_needed to a non-empty string ONLY when the lead must rule before anything runs on (the §10 questions are NOT that: they are answered when the lead reads v3).`
log('P-F2 (FOLDER) starting')
const r = await agent(prompt, { label: 'P-F2', phase: 'P', schema: SCHEMA, model: 'opus', effort: 'high' })
return r
