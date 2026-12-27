export const meta = {
  name: 'splits-premise-attack',
  description: 'QC-3: attack the 15 premises of the split-bars design with executed probes on the untouched tree, then fold what fell into the design',
  phases: [
    { title: 'Attack', detail: 'three attackers, one per layer of premises', model: 'opus' },
    { title: 'Fold', detail: 'design v2: what survived, what fell, what changed', model: 'opus' },
  ],
}
const S = '/tmp/claude-0/s/563901153162/scratchpad'
const B = S + '/build'
const O = B + '/scratch/operator'
const OUT = B + '/splits'
const WT = B + '/wt/OP'
const CTX =
  `CONTEXT (LODESTAR 2.5.0, lead A181). The operator wants the bars to show where work stopped (split tasks), like MS Project. A read-only mapping and a design exist: \`${OUT}/DESIGN-OPTIONS.md\` (read it WHOLE first), the four maps \`${OUT}/M1-data.md\` … \`M4-record-tests-docs.md\`, the lead's rulings \`${B}/notes/LEAD-RULINGS-A181.md\` (R-78, R-80), and a probe of the operator's own file (\`${O}/out/PROBE.md\`, \`CHECK.md\`, \`splitprobe.txt\`, the converted XML \`${O}/out/Large_Test_File.xml\`, the scratch Java \`${O}/py/\`). ` +
  `NOTHING IS BUILT YET. You are a PLAN ATTACKER (CLAUDE.md QC-3: "the plan is wrong until it survives your attempt to refute it"): each premise below is a claim; you try to produce the observation that CONTRADICTS it, by an EXECUTED probe on the untouched tree. ` +
  `RULES: the tree is \`${WT}\` (detached at the build's head; you edit NO tracked file and run no git that changes anything). Probes and prototypes live in \`${OUT}/probes/<your id>/\` and never inside the tree; run python as \`cd ${WT} && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=${WT}/src:${WT}/tests python …\` (print \`schedule_forensics.__file__\` once: it must be under ${WT}); the operator's files are read with scripts kept outside their folders; ONE python / java process at a time, no tool call over ~4 minutes (background + poll), named test files only (\`python -u -m pytest <file> -q -p no:cacheprovider\`), never a whole directory. Never pip install. The operator's .mpp and its XML are never copied into the tree. ` +
  `A prototype you write to test a premise is a PROBE, not the build: keep it small, say so in its docstring. Never invent an API: look a Java method up with javap, a Python name with grep. ` +
  `For EACH premise write in your findings file: the premise, the probe (command), the printed line, and a verdict SURVIVED / FELL / UNDECIDED (what is missing) — and when it FELL, what is true instead and what that changes in the design. Also write down any premise the design rests on that is NOT in its list and that you found false. `
const ASCHEMA = {
  type: 'object',
  properties: {
    findings_path: { type: 'string' },
    verdicts: { type: 'array', items: { type: 'object', properties: { premise: { type: 'string' }, verdict: { type: 'string', enum: ['SURVIVED', 'FELL', 'UNDECIDED'] }, one_line: { type: 'string' } }, required: ['premise', 'verdict', 'one_line'] } },
    new_premises_found_false: { type: 'array', items: { type: 'string' } },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['findings_path', 'verdicts', 'new_premises_found_false', 'lead_ruling_needed'],
}
const ATT = [
  { id: 'PA1-data', ask:
    `YOUR PREMISES — THE DATA RULE: P1, P2, P3, P12, P13 (and P10 as far as the tree allows). Concretely: (a) extend the scratch SplitProbe to dump, for EVERY task MPXJ calls split (getWorkSplits().size() > 1), its Unique ID, percent, calendar and ranges — on the operator's .mpp AND on each committed copy under \`00_REFERENCE_INTAKE/mpp/\` whose name starts "Large" (five files): which committed file, if any, carries the same four split tasks 6997 / 5541 / 5540 / 5543 with the same segments (P3)? Do the committed MSPDI fixtures (\`tests/fixtures/golden/fuse_ltf/*.mspdi.xml.gz\`, anything the in-suite SSI pair reads) carry their timephased blocks? ` +
    `(b) Write a scratch std-lib Python rule that derives worked segments from the converted XML's assignment TimephasedData (unassigned bookings INCLUDED), calendar-aware as the design describes, and diff it against MPXJ on ALL split tasks, to the day: name every task where they differ and WHY (the design says 33 of 34 — find the 34th and its class; then try to break the rule further: tasks with several bookings, a gap that is only a weekend or a holiday of the task's own calendar, a gap at the very start or end, elapsed-duration tasks, a booking whose blocks overlap). (c) P12: split tasks at 0 %. (d) P13: the many-gap bars (621, 5259, 5767): real splits per MPXJ, or a writer artefact? what would a slide draw? ` +
    `Findings file: \`${OUT}/ATTACK-PA1-data.md\`.` },
  { id: 'PA2-reader', ask:
    `YOUR PREMISES — THE ROUTE AND THE READER: P8, P9, P11, P14. (a) P8: run LODESTAR's real bridge (\`mpp_bridge\` — find where it lives today with grep; call its public convert on a committed intake .mpp in scratch, exactly as the server does) and show the XML it hands the reader carries the TimephasedData blocks for a split task; say whether any step between the converter and the reader strips or caps them (size caps, the sniff, the element cap noted in the build's notes). ` +
    `(b) P9: with a scratch prototype (a copy of the reader module OUTSIDE the tree, patched to also walk unassigned bookings — say exactly which lines you changed), read EVERY committed schedule the suite uses (the golden MSPDI files, the intake .mpp files through the bridge, the hostile fixtures the reader's tests build): zero NEW refusals, and name every existing refusal test whose input would now be read differently. Also: does anything in the reader's caps (blocks per booking, bytes) bite on the 23 MB XML? ` +
    `(c) P11: time the head's read and the prototype's read on the operator's XML, five runs each, median. (d) P14: list every place where LODESTAR's reader is documented or tested as reading "as the product reads it" (grep the phrase and its cousins in src/, tests/, lodestar/README.md, docs/): each is a sentence or a test a departure would falsify. And confirm by reading that the product's importer and engine need no edit under the design (the design's own claim), or name the edit it missed. ` +
    `Findings file: \`${OUT}/ATTACK-PA2-reader.md\`.` },
  { id: 'PA3-layout-record', ask:
    `YOUR PREMISES — THE DRAWING AND THE RECORD: P4, P5, P6, P7, P15. (a) P4: BEFORE any edit exists, list which pinned populations contain a split task at all — for each digest / byte pin the design names (\`Z_DIGESTS\`, \`SWITCH_OFF_POPULATION_SHA256\`, \`_MAIN_BYTES\`, \`F3_DIGESTS\`, \`tests/reports/test_record_2_2.py\`, both \`H_CENSUS\`), say what input it hashes (Excel lists? the SSI pair? a real file?) and whether any of its tasks would get more than one segment (use PA1's rule if \`${OUT}/ATTACK-PA1-data.md\` has it; else the zero-work-block test); then, in a scratch COPY of the tree (\`cp -r\`), add the design's new LAST field with its default to the item and the placed item exactly as the design says and RUN those pins: which move? (That is the design's central claim: "a task with one segment moves no byte".) ` +
    `(b) P5 / P6: by hand arithmetic, with the numbers printed, compute for 6997, 5541, 5540, 5543 the x-runs the design's rule R1 and its drawn-day convention would paint, and compare them with the screenshot's pixel runs recorded in \`${O}/out/PROBE.md\` section 1 (and Read the screenshot yourself): within one day on every segment, gap and shaded run? What happens to 6997's ONE-DAY first segment under each candidate convention, to a gap shorter than a drawable width, to a date window that cuts inside a gap, to the done mark when the done point falls exactly on a segment's end (5541, 5540)? ` +
    `(c) P7: at the head, feed the record reader a 13-cell row, a row with a blank 12th and a filled 13th after an xlsx round-trip (trailing-blank trim), and a new unknown key: what does each do, by name? What does the RELEASED 2.4.0 reader do with format 4 (the archive on origin/main: \`git -C ${WT} show origin/main:lodestar/LODESTAR.pyz > scratch\`)? (d) P15: does a restored Compare record reach the current bar's shading decision with only item-level segments? ` +
    `Findings file: \`${OUT}/ATTACK-PA3-layout-record.md\`.` },
]
phase('Attack')
const atts = await parallel(ATT.map(a => () => agent(CTX + a.ask + ` Return the structured fields only.`,
  { label: `attack:${a.id}`, phase: 'Attack', model: 'opus', effort: 'high', schema: ASCHEMA }).then(r => r ? { id: a.id, ...r } : { id: a.id, failed: true })))
phase('Fold')
const FSCHEMA = {
  type: 'object',
  properties: {
    design_path: { type: 'string' },
    summary: { type: 'string' },
    fell: { type: 'array', items: { type: 'string' } },
    undecided: { type: 'array', items: { type: 'string' } },
    changed_in_design: { type: 'array', items: { type: 'string' } },
    size_after_attack: { type: 'string' },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['design_path', 'summary', 'fell', 'undecided', 'changed_in_design', 'size_after_attack', 'lead_ruling_needed'],
}
const f = await agent(CTX +
  `YOU ARE THE DESIGNER, second pass (you still build nothing and edit no tracked file). Read the three attack files WHOLE: \`${OUT}/ATTACK-PA1-data.md\`, \`ATTACK-PA2-reader.md\`, \`ATTACK-PA3-layout-record.md\` (their verdicts: ${JSON.stringify(atts.map(a => ({ id: a.id, failed: a.failed || false, verdicts: (a.verdicts || []).map(v => v.premise.slice(0, 60) + ' -> ' + v.verdict) })))}). An attack is testimony: re-run the probe behind any FELL you build on. ` +
  `Write \`${OUT}/DESIGN-v2.md\`: (1) a table premise -> SURVIVED / FELL / UNDECIDED with the printed line; (2) for each premise that FELL: what is true instead and exactly how options A, B, C change (the rule, the sub-stages, the tests, the size); (3) the data rule restated precisely enough to build from (inputs, the calendar rule, every refusal by name, what a task with no timephased blocks draws), with the cases it is known NOT to match MPXJ on and what the slide does for them (LAW 2: equal, or refused by name — never a guess); (4) the sub-stage list for each option with, per sub-stage: files owned, the independent oracle, the red-first witness, builder and verifier per the repo's rules; (5) what is still UNVERIFIED and what would settle it; (6) the rulings the lead must make, each as a yes / no question with your default. Keep the operator's questions as they were unless an attack changes one. ` +
  `Return the structured fields only (summary under 300 words; size_after_attack = sub-stages and an honest day range per option).`,
  { label: 'fold:design-v2', phase: 'Fold', model: 'opus', effort: 'high', schema: FSCHEMA })
return { attacks: atts.map(a => ({ id: a.id, failed: a.failed || false, verdicts: (a.verdicts || []).map(v => v.verdict + ' | ' + v.premise.slice(0, 50) + ' | ' + v.one_line.slice(0, 200)), new_false: (a.new_premises_found_false || []).map(s => s.slice(0, 220)), ruling: (a.lead_ruling_needed || '').slice(0, 300) })), design: f || { failed: 'fold returned nothing' } }
