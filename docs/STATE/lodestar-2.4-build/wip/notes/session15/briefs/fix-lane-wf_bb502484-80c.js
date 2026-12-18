export const meta = {
  name: 'fix-lane',
  description: 'One stage E fix lane: an Opus builder fixes the confirmed findings red-first in its own worktree; a Fable first verifier, then a Fable second verifier, each followed by fix and re-verify',
  phases: [
    { title: 'Build', detail: 'reproduce, red test, smallest fix', model: 'opus' },
    { title: 'Verify 1', detail: 'first verifier, then fix and re-verify', model: 'fable' },
    { title: 'Verify 2', detail: 'second verifier, then fix and re-verify', model: 'fable' },
  ],
}
const S = '/tmp/claude-0/s/563901153162/scratchpad'
const B = S + '/build'
const L = args.lane            // e.g. "LS"
const T = B + '/wt/' + L
const BRIEF = B + '/lanes/' + L + '.md'
const HEAD_NOTE = `Your checkout T = \`${T}\` (a detached worktree the lead made at ${args.head}; earlier members of this lane's chain have edited it — \`git -C ${T} status --short\` shows their files). ` +
  `Read \`${B}/_COMMON-S15-BUILD.md\` WHOLE first and follow it exactly; then \`${B}/notes/LEAD-RULINGS-A181.md\` (the rulings the lane brief names; the file WINS over any brief); then THE LANE BRIEF \`${BRIEF}\` WHOLE. ` + (args.note ? args.note + ' ' : '')
const RET = {
  type: 'object',
  properties: {
    id: { type: 'string' },
    status: { type: 'string' },
    built_or_checked: { type: 'string' },
    files_changed: { type: 'array', items: { type: 'string' } },
    findings: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, cls: { type: 'string', enum: ['PRODUCT', 'TEETH', 'TEXT', 'NOTE'] }, title: { type: 'string' } }, required: ['id', 'cls', 'title'] } },
    pins_moved: { type: 'array', items: { type: 'string' } },
    gate: { type: 'string' },
    rebuild_needed: { type: 'boolean' },
    unverified: { type: 'array', items: { type: 'string' } },
    return_path: { type: 'string' },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['id', 'status', 'built_or_checked', 'files_changed', 'findings', 'gate', 'unverified', 'return_path', 'lead_ruling_needed'],
}
const short = r => r ? { id: r.id, status: String(r.status).slice(0, 220), files: (r.files_changed || []).length, findings: (r.findings || []).filter(f => f.cls !== 'NOTE').map(f => f.id + ' ' + f.cls + ': ' + String(f.title).slice(0, 110)), ruling: String(r.lead_ruling_needed || '').slice(0, 500), ret: r.return_path } : { failed: true }
const chain = []
const stop = why => ({ lane: L, stopped: why, last: chain.slice(-1), steps: chain.map(o => Object.keys(o)[0]) })

phase('Build')
const b = await agent(
  `You are the BUILDER of fix lane ${L} (LODESTAR 2.5.0, stage E's fix round, lead A181). Your id is ${L}-B. ` + HEAD_NOTE +
  `Do what the lane brief says, item by item, in its order: reproduce on the untouched checkout FIRST, then the red test, then the smallest fix, then the mutants in copies. A finding you cannot reproduce is returned "not reproduced" with what you ran — never fixed on faith. STOP, NOT RECORD: anything beyond a brief item, or a file you do not own, is a \`lead_ruling_needed\`. Return the structured fields (pins_moved: every existing assert you changed, file::test, old -> new, why).`,
  { label: `build:${L}`, phase: 'Build', model: 'opus', effort: 'high', schema: RET })
chain.push({ B: short(b) })
if (!b) return stop('builder returned nothing')
if (b.lead_ruling_needed && !args.ruled) return stop('builder needs the lead')  // args.ruled: the lead answered in the rulings file

const loop = async (n, lens) => {
  phase('Verify ' + n)
  const v = await agent(
    `You are VERIFIER ${n} of 2 (the strongest model) of fix lane ${L} (LODESTAR 2.5.0, stage E's fix round — ${args.law}). Your id is ${L}-V${n}. ` + HEAD_NOTE +
    `The builder's return: \`${B}/notes/${L}-B-RETURN.md\` and its notes beside it${n === 2 ? `; the first verifier's \`${B}/notes/${L}-V1-RETURN.md\`, \`${L}-V1.json\`, and any fix notes \`${L}-FIX1*\`, \`${L}-RV1*\`: do NOT repeat its probes — go where it did not` : ''}. All testimony. You edit no tracked file; probes and mutant copies under \`${B}/scratch/${L}-V${n}/\`. ` +
    `REFUTE, per item of the lane brief: (1) is the ORIGINAL defect gone — rebuild the reproducer yourself from the original verifier's claim (their files are named in the lane brief), through the route the program really takes (build the archive in a COPY with \`python tools/lodestar/build_lodestar.py\` and run it under Python 3.10 where the finding was measured on the archive), and show the same input now ends right? ` +
    `(2) is the fix the SMALLEST true one — read the whole diff (\`git -C ${T} diff\` plus untracked files): any behaviour changed beyond the findings, any existing assert deleted or loosened, any new sink of schedule content, any new program started, any new file on disk, any network? (3) the CLASS beside the case: every other site of the same shape (grep), fixed or shown unreachable. ` +
    `(4) LAW 1 hostile feed where a fix touches a page, a banner, an error or a log: the five marks \`Area & "Team" <b>'s\` and the sentinel \`S1<b>&"'\` through the real route. (5) What did the fix BREAK that a user does today — the ordinary flows of the touched modules, in a real Chromium where a page is involved (scripted AND with JavaScript off), start-up with and without \`--no-shortcut\` / \`--no-browser\`, a restore of an untouched export in each format? ` +
    `(6) TEETH: the builder's mutants re-run, plus about 8 of your own in copies where a regression would be worst — each red BY NAME. (7) The gate: touched test files one at a time, ruff, format, mypy, bandit, the 3.10 probe. ` + lens +
    ` Write \`${B}/notes/${L}-V${n}.json\` and \`${B}/notes/${L}-V${n}-RETURN.md\`. Return the structured fields (status "PASS" only with zero PRODUCT finding and zero surviving mutant on a LAW guard).`,
    { label: `verify:${L}-V${n}`, phase: 'Verify ' + n, model: 'fable', effort: 'high', schema: RET })
  chain.push({ ['V' + n]: short(v) })
  if (!v) return { stop: `V${n} returned nothing` }
  if (v.lead_ruling_needed && args.ruledV !== n) return { stop: `V${n} needs the lead` }  // args.ruledV: the lead answered verifier n in the rulings file and the lane brief
  const hard = (v.findings || []).filter(f => f.cls === 'PRODUCT' || f.cls === 'TEETH')
  if (hard.length === 0) return { ok: true }
  const fx = await agent(
    `You are the FIXER after verifier ${n} of fix lane ${L} (LODESTAR 2.5.0). Your id is ${L}-FIX${n}. ` + HEAD_NOTE +
    `Verifier ${n} found ${hard.length} PRODUCT / TEETH finding(s): read \`${B}/notes/${L}-V${n}.json\` and \`${L}-V${n}-RETURN.md\` WHOLE; reproduce each FIRST; "not reproduced" is an answer. You OWN exactly what the lane brief gives its builder. PRODUCT: a red test first, then the smallest fix. TEETH: the test that kills the verifier's mutant BY NAME (red on the mutant copy, green on the tree). TEXT: fix the sentence. ANTI-WEAKENING: no existing assert deleted or loosened. STOP, NOT RECORD. The full gate of the common brief. Return the structured fields (findings = fixed / not, by the verifier's ids).`,
    { label: `fix:${L}-FIX${n}`, phase: 'Verify ' + n, model: 'opus', effort: 'high', schema: RET })
  chain.push({ ['FIX' + n]: short(fx) })
  if (!fx) return { stop: `FIX${n} returned nothing` }
  if (fx.lead_ruling_needed) return { stop: `FIX${n} needs the lead` }
  const rv = await agent(
    `You are the RE-VERIFIER after fixer ${n} of fix lane ${L} (LODESTAR 2.5.0). Your id is ${L}-RV${n}. ` + HEAD_NOTE +
    `Read \`${B}/notes/${L}-V${n}.json\` and \`${B}/notes/${L}-FIX${n}-RETURN.md\`. You edit no tracked file. (a) the fix's diff: any assert deleted or loosened, any behaviour beyond its findings? (b) EVERY mutant of verifier ${n} (\`${B}/scratch/${L}-V${n}/\`) against the fixed tree: each red BY NAME now — a survivor on a LAW guard reopens the lane; (c) verifier ${n}'s reproducers for each PRODUCT finding: gone? (d) the lane's LAW guards re-run (the lane brief's items, each original reproducer once more); (e) touched test files one at a time, ruff, format, mypy, bandit, the 3.10 probe. Return the structured fields (status "PASS" or "REOPEN"; findings = what still stands).`,
    { label: `reverify:${L}-RV${n}`, phase: 'Verify ' + n, model: 'opus', effort: 'high', schema: RET })
  chain.push({ ['RV' + n]: short(rv) })
  if (!rv) return { stop: `RV${n} returned nothing` }
  if (rv.lead_ruling_needed || /REOPEN/i.test(String(rv.status))) return { stop: `RV${n}: ${String(rv.status).slice(0, 200)}` }
  return { ok: true }
}
const l1 = await loop(1, args.lens1 || 'YOUR LENS: every item of the lane brief, in order.')
if (l1.stop) return stop(l1.stop)
const l2 = await loop(2, args.lens2 || 'YOUR LENS as the second verifier: what the first left UNVERIFIED, the inputs it did not build, and the ordinary flows it did not walk.')
if (l2.stop) return stop(l2.stop)
return { lane: L, done: true, steps: chain.map(o => Object.keys(o)[0] + ': ' + String(Object.values(o)[0].status || '').slice(0, 70)) }
