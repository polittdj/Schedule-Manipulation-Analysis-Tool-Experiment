export const meta = {
  name: 'splits-understand',
  description: 'Map every place a task bar passes through, from the .mpp to the slide, so drawing work stoppage (split tasks) can be designed; read-only',
  phases: [
    { title: 'Map', detail: 'four read-only mappers, one per layer', model: 'opus' },
    { title: 'Design', detail: 'options, sizes, premises to test, questions for the operator', model: 'opus' },
  ],
}
const S = '/tmp/claude-0/s/563901153162/scratchpad'
const B = S + '/build'
const W = S + '/wt-738'
const O = B + '/scratch/operator'
const OUT = B + '/splits'
const CTX =
  `CONTEXT (LODESTAR 2.5.0 build, lead A181, 2026-12-10). The operator asked for something that is NOT in the contract: the bars should show where WORK STOPPED on a task, "like MS Project does" (a split task: solid segments joined by a dotted stretch). Their words: "the task bars also don't show where work stoppage occurred on tasks"; asked whether to draw the gaps they answered "YES". WHEN it ships is not decided. ` +
  `Read \`${B}/notes/LEAD-RULINGS-A181.md\` R-78 first. Facts already measured on the operator's own file (read \`${O}/out/splitprobe.txt\` whole — MPXJ's own answer — and \`${O}/out/PROBE.md\` as far as it is written; the MS Project screenshot is \`${O}/shot/msproject.webp\`, Read it): the vendored MPXJ exposes \`task.getWorkSplits()\`; Unique ID 6997 has two segments (2024-11-01 one day; 2025-01-06 to 2025-03-14) with no work between; its Stop is 2025-02-07 17:00, the status date; the MSPDI that LODESTAR reads carries Stop / Resume only. ` +
  `Today's 2.5.0 shading (the "done part") runs from a task's start to its Stop (the operator's ruling 24: the finished part ends "At the Stop date" — "match how Microsoft project does it"; rulings L-1, L-15, L-15a, L-16 in \`docs/STATE/lodestar-2.4-build/wip/notes/session10/LEAD-RULINGS-A176.md\`). ` +
  `THE TREE: \`${W}\` (branch claude/nice-fermi-vwsjau, the build's head). You are a MAPPER: READ-ONLY — no edit in the tree, no git that changes anything, no test suite (a grep, a one-line python probe with \`PYTHONPATH=${W}/src:${W}/tests\`, \`javap\` on the vendored jars are fine). Every statement about the code carries path:line and the name of the function; a statement you did not check in the code is marked UNVERIFIED. Never invent a function, a field or an API: if you did not see it, say so. ` +
  `Write your map to the file named below AS YOU GO (if it exists, a predecessor was stopped: read it and continue). `
const MSCHEMA = {
  type: 'object',
  properties: {
    map_path: { type: 'string' },
    headline: { type: 'string' },
    must_change: { type: 'array', items: { type: 'string' } },
    traps: { type: 'array', items: { type: 'string' } },
    unverified: { type: 'array', items: { type: 'string' } },
  },
  required: ['map_path', 'headline', 'must_change', 'traps', 'unverified'],
}
const MAPPERS = [
  { id: 'M1-data', ask:
    `YOUR LAYER — THE DATA, from the .mpp to LODESTAR's own model. (1) The converter: what is under \`tools/mpxj/\` (is there Java SOURCE for \`MpxjToMspdi\`, or only classes; how is it built; what else does it write beside the MSPDI — the probe's output folder holds a \`*.xml.views.json\` sidecar: find who writes it and what is in it); which MPXJ version the jars are; with \`javap\` list what the library exposes about splits (\`getWorkSplits\`, anything about timephased data, any MSPDI writer switch for timephased data — names from javap only). ` +
    `(2) Who calls the converter: \`src/schedule_forensics/importers/mpp_mpxj.py\`, \`lodestar/mpp_bridge.py\` or wherever the bridge lives today (grep), the judgments it makes about the Java runtime, and the test that holds the two copies identical. (3) The reader: where LODESTAR and the product read a task's Start / Finish / Stop / Resume / PercentComplete from MSPDI (\`importers/mspdi.py\`, the LODESTAR schedule reader — grep \`Stop\`), and what model field each lands in (\`model/\` Task; LODESTAR's own row type). ` +
    `(4) What MS Project's OWN XML export carries about a split (TimephasedData on assignments, Stop, Resume): look it up in Microsoft's documentation with the Microsoft Learn tools (load them through ToolSearch: "microsoft docs search") and quote the page; if you cannot reach it, say UNVERIFIED — do not answer from memory. ` +
    `(5) The ways split segments could reach LODESTAR, each with what it touches and what it risks: (a) the sidecar the converter already writes; (b) MSPDI timephased data turned on in the writer and gaps derived in Python; (c) Stop / Resume alone (what it can and cannot say: one gap at most? only the gap at the status date?); (d) anything else you find. Name for each: does it change \`tools/mpxj/**\` (the nine installers pin an MPXJ ref — \`SF_MPXJ_REF\`, \`tools/installer/build_installers.py\`, and lockstep tests under \`tests/installer\`: say exactly what a converter change would force), does it work for an MSPDI file the operator saved from MS Project themselves (no converter), and for Primavera / Excel inputs (no splits: must draw as today). ` +
    `Map file: \`${OUT}/M1-data.md\`.` },
  { id: 'M2-model-layout', ask:
    `YOUR LAYER — THE MODEL AND THE LAYOUT. Follow one schedule task from the reader's row to a drawn bar's numbers: \`src/schedule_forensics/web/lodestar_schedule.py\` (\`_done_part\` and what builds an item), \`reports/onepager.py\` (\`OnePagerItem\` and its fields, \`ADDED_2_5_ITEMS\`, \`shade_part\`, \`shade_shows\`, \`progress_x\`, \`build_layout\`, \`build_deck\`, the bar's x / width computation, windows that cut a bar on the left or right, milestones, the dates at the bar), \`reports/onepager_compare.py\` (\`CompareRow\`, \`current_done_part\`, \`current_shade\`, the two bars per row), and the JSON the painters get (\`deck_json\`, \`/api/state\`). ` +
    `Answer: (1) where would a list of segments live on an item, and which digests / pins strip or hash item fields (\`SWITCH_OFF_POPULATION_SHA256\`, \`_MAIN_BYTES\`, the Z digests, \`ADDED_2_5\`) so that a new field moves no byte for a task with ONE segment; (2) what in the layout assumes a bar is one rectangle (label placement, the dates at the bar, link anchors of \`reports/onepager_links.py\`, the done span and done mark, the slack run, a window cutting the bar: a cut that falls INSIDE a gap); (3) the LAW 2 arithmetic: with segments, what is the "done part" — today a share of start->finish in whole drawn days; state exactly what the shading would cover for UID 6997 under today's rule (dates), and the candidate rules with splits (shade only worked segments up to the Stop; …) with what each needs from the data; (4) summaries (never shaded, L-1): what does MS Project draw for a summary over split children — nothing to do? (5) Compare: PRIOR and CURRENT each with their own segments. ` +
    `Map file: \`${OUT}/M2-model-layout.md\`.` },
  { id: 'M3-painters-exports', ask:
    `YOUR LAYER — EVERY PAINTER AND EXPORT that draws a bar. Find them all by grepping for the done-part names (\`done-span\`, \`done_part\`, \`Done part:\`, \`lss-done-span\`, \`op-done-span\`, \`opc-done-span\`, \`shade_part\`): LODESTAR's studio painter (\`web/static/lodestar_slide.js\`), POLARIS²'s Timeline and Compare painters (\`web/static/onepager*.js\`), the PPTX writer (\`reports/pptx.py\` and friends: shape names "Done part: <item name>", "Done mark: <item name>", alt text), the PDF writer, the XLSX tables (is there a per-item row that would carry segments?), the print sheets, the legend (\`PROGRESS_LEGEND\`, legend kinds), the test oracles that READ painted output (\`tests/reports/deck_oracle.py\` glyphs \`done-span\`, \`done-mark\`). ` +
    `For each painter: the function that draws a bar (path:line), what it would take to draw N solid segments joined by a dotted stretch (does the writer already draw any dashed line — grep \`dash\`, \`prstDash\`, \`stroke-dasharray\`), how the done span is clipped today, and what else sits on the bar (labels, dates, link anchors, the slack run, the "cut" arrow at a window edge). List every place where colours come from tokens (the design system: \`docs/DESIGN-SYSTEM.md\`, \`--viz-N-done\`, \`--lane-K-done\`, \`LANE_TONE\`) so a gap needs no new colour, or say which token it needs. LAW 1: a new shape's name / alt text carries what (an item name already selected: nothing new?). ` +
    `Map file: \`${OUT}/M3-painters-exports.md\`.` },
  { id: 'M4-record-tests-docs', ask:
    `YOUR LAYER — THE RECORD, THE TESTS AND THE DOCUMENTS. (1) The record (the custom XML part an export carries and LODESTAR restores from): where it is written and read (grep \`VALUES_WIDTH\`, \`"Done part"\`, \`session_payload\`), its format number, what a 2.4.x reader does with a wider row (a note says it refuses "wider than eleven cells"), and what carrying segments would mean (a 13th cell? a new format?); whether a restored record must redraw the gaps without the .mpp. ` +
    `(2) The tests a per-item "segments" field or a new drawn shape would move — find them by running greps, not by guessing: the censuses and ledgers (\`H_CENSUS\`, the \`round(\` ledger, glyph censuses in \`tests/reports/deck_oracle.py\`, shape-count pins in the PPTX / PDF tests, \`tests/reports/test_record_2_2.py\` — the tripwire that an Excel list's one-slide deck does not move), the byte pins and digests, the archive lockstep (\`tests/lodestar/test_lodestar_pyz.py\`, \`tools/lodestar/build_lodestar.py\` MODULES), the 3.10 floor. Count them and name the ten that matter most. ` +
    `(3) The documents: \`docs/STATE/lodestar-2.4-build/CONTRACT.md\` — quote the operator's rulings 22-28 on the finished part (read by heading: \`grep -n '^#\\|^[0-9]*\\. \\*\\*'\`), and say which words a split changes; \`lodestar/README.md\` and the USER-GUIDE lines that describe the shading; the ADR the build will write. ` +
    `(4) THE SIZE, honestly, as a list of sub-stages in the build's own shape (a builder on Opus, a Fable verifier on a NUMBERS / LAW 1 stage, red before green, an independent oracle — MS Project's own screenshot of the operator's file is one, MPXJ's getWorkSplits another): what is the smallest slice that is TRUE on its own (for example: "a split task draws its gaps and is shaded only on worked segments, in the studio, the PPTX and the PDF; the record carries the segments; Compare and POLARIS² unchanged") and what can follow. ` +
    `Map file: \`${OUT}/M4-record-tests-docs.md\`.` },
]
phase('Map')
const maps = await parallel(MAPPERS.map(m => () => agent(CTX + m.ask + ` Return the structured fields only: the map's path, a two-sentence headline, must_change (files / functions, one per line with path:line), traps (what would bite a builder), unverified.`,
  { label: `map:${m.id}`, phase: 'Map', model: 'opus', effort: 'high', schema: MSCHEMA }).then(r => r ? { id: m.id, ...r } : { id: m.id, failed: true })))
phase('Design')
const DSCHEMA = {
  type: 'object',
  properties: {
    design_path: { type: 'string' },
    summary: { type: 'string' },
    options: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, one_line: { type: 'string' }, size: { type: 'string' }, risks: { type: 'string' } }, required: ['id', 'one_line', 'size'] } },
    recommended: { type: 'string' },
    premises_to_test: { type: 'array', items: { type: 'string' } },
    operator_questions: { type: 'array', items: { type: 'string' } },
    law2_today: { type: 'string' },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['design_path', 'summary', 'options', 'recommended', 'premises_to_test', 'operator_questions', 'law2_today', 'lead_ruling_needed'],
}
const d = await agent(CTX +
  `YOU ARE THE DESIGNER (still read-only: you write only \`${OUT}/DESIGN-OPTIONS.md\`). Read the four maps WHOLE: \`${OUT}/M1-data.md\`, \`M2-model-layout.md\`, \`M3-painters-exports.md\`, \`M4-record-tests-docs.md\` (the mappers' own headlines: ${JSON.stringify(maps.map(m => ({ id: m.id, headline: m.headline, failed: m.failed || false })))}). A map is testimony: open the code behind any statement your design rests on. Also re-read \`${O}/out/PROBE.md\` (it may be finished now: it holds what the head really draws for the operator's file). ` +
  `Write: (1) LAW 2 TODAY, in three sentences with UID 6997's dates: what the head's shading covers on a split task, and whether that states work on days the file records none. (2) TWO OR THREE OPTIONS, each a complete answer to "what ships": e.g. A — full: segments reach LODESTAR, every painter and export draws the gaps, shading only on worked segments, the record carries them, Compare too; B — the smallest TRUE slice for 2.5.0 (say exactly what is in and out, and what 2.5.0 does on a split task where it does not draw the gap); C — 2.5.0 draws no gap but does not shade across one (name the rule). For each: the data route (with whether \`tools/mpxj/**\` and the nine installers move), every file touched (from the maps), the sub-stages in order with builder / verifier per the repo's rules (builder Opus high; Fable verifier on NUMBERS / LAW 1), the tests that move, a size in sub-stages and an honest wall-clock range, and what could fail. ` +
  `(3) YOUR RECOMMENDATION and why, attacked by yourself: the three strongest reasons it is wrong. (4) PREMISES TO TEST BEFORE ANY EDIT (CLAUDE.md QC-3): each with the command or probe that would refute it (e.g. "MPXJ's getWorkSplits agrees with MS Project's drawn segments on all four split tasks of the screenshot"; "a task with one segment moves no byte of any export"; "the sidecar survives the bridge's temp-folder rules"). (5) QUESTIONS ONLY THE OPERATOR CAN ANSWER, each one plain sentence a non-programmer can answer, with a default. ` +
  `Return the structured fields only (summary under 300 words).`,
  { label: 'design:splits', phase: 'Design', model: 'opus', effort: 'high', schema: DSCHEMA })
return { maps: maps.map(m => ({ id: m.id, failed: m.failed || false, headline: m.headline, must_change: (m.must_change || []).length, traps: (m.traps || []).slice(0, 4), unverified: (m.unverified || []).slice(0, 4) })), design: d || { failed: 'designer returned nothing' } }
