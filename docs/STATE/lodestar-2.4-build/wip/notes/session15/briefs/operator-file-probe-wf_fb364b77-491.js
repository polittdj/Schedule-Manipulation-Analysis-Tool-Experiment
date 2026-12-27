export const meta = {
  name: 'operator-file-probe',
  description: "Run the operator's own .mpp through the head's LODESTAR and set it beside their MS Project screenshot; an independent checker tries to refute the comparison",
  phases: [
    { title: 'Probe', detail: 'file, build, render, compare', model: 'fable' },
    { title: 'Check', detail: 'independent re-read and refutation', model: 'fable' },
  ],
}
const S = '/tmp/claude-0/s/563901153162/scratchpad'
const B = S + '/build'
const O = B + '/scratch/operator'
const H = 'c664873d418f0b754f4183f63d76899e805402d9'
const CTX =
  `CONTEXT (LODESTAR 2.5.0 build, lead A181, stage E). The operator sent three things, staged READ-ONLY under \`${O}\`: ` +
  `\`mpp/Large_Test_File.mpp\` (their own copy of the reference schedule, sha256 b196f7b4…, not in the repo — it is NOT CUI, but it never goes into a worktree's tracked paths and is never committed), ` +
  `\`pptx/Large_Test_File.pptx\` (the One-Pager their INSTALLED LODESTAR made from it today: "data date 2025-02-07 · 18 items · 1 swimlane · 0 milestones · 18 activities"), and ` +
  `\`shot/msproject.webp\` (MS Project's own Gantt of the same file, filtered Flag13 = Yes: 15 non-summary rows, swimlane text "TEST", a red vertical line near the start of February 2025, dark progress lines inside the bars, and DOTTED gaps where a task is split). ` +
  `The operator's words: "it does not show the shaded 'done' parts and the task bars also don't show where work stoppage occurred on tasks. I used Text 4 for the swimlane and Flag 13 to indicate if I wanted the task to be included in the onepager or not." ` +
  `Their installed build is older than the shading (built since). The HEAD is ${H}; your checkout is \`${B}/wt/OP\` (detached at H; \`git -C ${B}/wt/OP rev-parse HEAD\` must print it). You edit NO tracked file, run no git that changes anything, build nothing, fix nothing. ` +
  `Read \`${B}/_BRIEF-E-VERIFY.md\` sections "Running things" and "The method" for the running rules (import trap: \`cd ${B}/wt/OP; PYTHONPATH=${B}/wt/OP/src:${B}/wt/OP/tests\`; one process at a time; no tool call over ~4 minutes; the browser only through \`tests/web/browser_chrome.chrome_kwargs()\`; never pip install; ports 8797-8813 and 47931 are taken). ` +
  `Python that reads the operator's files runs with \`python3 -I\` from a script kept in \`${O}/py/\`; outputs go to \`${O}/out/\`. The .mpp converts with the vendored MPXJ: \`java -cp tools/mpxj/classes:tools/mpxj/lib/* MpxjToMspdi <in.mpp> <out.xml>\` (from the checkout; Java 21 is installed). `
const PSCHEMA = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    rows_match_msproject: { type: 'string' },
    q14_answer: { type: 'string' },
    eighteen_vs_fifteen: { type: 'string' },
    splits: { type: 'string' },
    findings: { type: 'array', items: { type: 'string' } },
    pictures: { type: 'array', items: { type: 'string' } },
    notes_path: { type: 'string' },
    unverified: { type: 'array', items: { type: 'string' } },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['summary', 'q14_answer', 'eighteen_vs_fifteen', 'splits', 'findings', 'pictures', 'notes_path', 'unverified', 'lead_ruling_needed'],
}
phase('Probe')
const p = await agent(CTX +
  `YOU ARE THE PROBE. Keep running notes in \`${O}/out/PROBE.md\` as you go (if it exists, a predecessor was stopped: read it and continue). Do, in order: ` +
  `(1) THE SCREENSHOT: Read the image yourself and transcribe every row (ID, Unique ID, % complete, duration, start, finish) and, per bar, what is drawn: each solid segment's start and end (dates read off the two-tier timescale, with your stated error in days), each dotted gap, where the dark progress line ends, and the date of the red line. ` +
  `The lead's own transcription to cross-check (list every disagreement): 6997 51% 49d 11/1/2024-3/14/2025 · 6533, 6532, 6534, 6535 each 0% 32d 3/3/2025-4/15/2025 · 6530 100% 19d 10/8/2024-11/1/2024 · 6531 45% 64d 12/27/2024-3/31/2025 · 5542 90% 154d · 5541 95% 104d · 5540 88% 116d · 5543 90% 153d (all four 7/22/2024-3/3/2025) · 6998 79% 70d 11/18/2024-3/3/2025 · 5571 0% 21d 3/17/2025-4/14/2025 · 5738 0% 5d 4/15/2025-4/21/2025 · 5739 0% 1d 4/22/2025; split bars: 6997, 5541, 5540, 5543. ` +
  `(2) THE FILE: convert the .mpp to MSPDI in \`${O}/out/\`; with your own std-lib reader print, for every task whose Flag13 is true: ID, UID, Name, Summary, Text4, PercentComplete, Start, Finish, ActualStart, Stop, Resume, Duration, ActualDuration, RemainingDuration, and the project's StatusDate / CurrentDate. Which three flagged rows does the MS Project view hide, and why (are they summaries)? Does every screenshot row equal the file? ` +
  `What does the converted XML carry about SPLITS for 6997, 5541, 5540, 5543 (Stop / Resume only? timephased data? anything else) — and what does MPXJ itself know: a small Java probe in \`${O}/py/\` compiled against \`tools/mpxj/classes:tools/mpxj/lib/*\` that prints each task's split segments if the library exposes them (look the method up in the jar's classes with \`javap\`; do not guess a method name). ` +
  `(3) THE HEAD'S LODESTAR on the same file, through the route the program really takes: start the BUILT ARCHIVE \`lodestar/LODESTAR.pyz\` as its own process (see how \`docs/STATE/lodestar-2.4-build/wip/notes/session8/lead-probe-g1.py.txt\` and \`lead-probe-g5.py.txt\` drive it over HTTP; read the current routes in \`src/schedule_forensics/web/lodestar_*.py\` rather than trusting those old scripts), load the .mpp, map swimlane = Text4 and the include flag = Flag13, and record: the item count and names (are the three summaries in?), each item's dates, percent and done part as the state returns them, the headline sentence. Export the PPTX and the PDF; render the slide to PNG at 2x (\`${O}/out/lodestar-2.5-slide.png\`; also a studio-page screenshot through Chromium if cheap) and LOOK at it (Read tool): say what you see for the eight tasks with progress. ` +
  `(4) Q14 — "does the shaded done part end where MS Project's progress line ends?": for 6530, 6997, 6531, 5542, 5541, 5540, 5543, 6998 give three dates side by side — where the head's shading ends (from the done part: recompute it BY HAND from the file's Start / Finish / Stop under rulings L-15, L-15a, L-16 of \`docs/STATE/lodestar-2.4-build/wip/notes/session10/LEAD-RULINGS-A176.md\` and the code \`web.lodestar_schedule._done_part\`, printing the arithmetic), the file's Stop date, and where MS Project's dark line ends in the screenshot (with your reading error). Say plainly, per task: SAME (within your reading error), or DIFFERENT by how many days, and why. ` +
  `(5) THE OPERATOR'S DECK against the head's deck for the same mapping: same 18 items, same dates? What else differs besides the shading? Which build made theirs (docProps, the record part \`customXml/item1.xml\`: its format number and what it says)? ` +
  `(6) WORK STOPPAGE: does the head draw anything at a split (look at your render: is 6997's bar solid from 11/1/2024 to 3/14/2025 and shaded from its start to its Stop, across the weeks MS Project shows as a dotted gap)? State the LAW 2 question in one sentence with 6997's dates: does the shading claim work on days the file says had none? Then what drawing the gaps would take — which data reaches LODESTAR today, and every module a split would have to pass through (bridge / reader, model, layout, the studio's painter, the PPTX and PDF writers, the record, the tests), named from the code you read, with an honest size (small / medium / large, and why). Build NOTHING. ` +
  `RETURN the structured fields: summary (under 350 words), rows_match_msproject, q14_answer (the per-task table in one compact string), eighteen_vs_fifteen, splits (what data exists, what it would take), findings (each one line; mark any PRODUCT defect "PRODUCT:"), pictures (absolute paths), notes_path, unverified, lead_ruling_needed.`,
  { label: 'probe:operator-file', phase: 'Probe', model: 'fable', effort: 'high', schema: PSCHEMA })
if (!p) return { failed: 'probe returned nothing — notes are in ' + O + '/out/PROBE.md' }
phase('Check')
const CSCHEMA = {
  type: 'object',
  properties: {
    verdicts: { type: 'array', items: { type: 'object', properties: { claim: { type: 'string' }, verdict: { type: 'string', enum: ['CONFIRMED', 'REFUTED', 'UNDECIDED'] }, why: { type: 'string' } }, required: ['claim', 'verdict', 'why'] } },
    notes_path: { type: 'string' },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['verdicts', 'notes_path', 'lead_ruling_needed'],
}
const c = await agent(CTX +
  `YOU ARE THE INDEPENDENT CHECKER of a probe another agent just ran (its notes: \`${O}/out/PROBE.md\`; its outputs in \`${O}/out/\`). Assume its conclusions are wrong until your own check agrees (CLAUDE.md QC-1). Keep notes in \`${O}/out/CHECK.md\`. ` +
  `Do NOT reuse its scripts as your proof: (a) Read the screenshot yourself and read the five rows 6997, 6531, 5541, 5540, 6998 off it (values and where the dark progress line ends against the timescale); (b) with your OWN std-lib reader of the converted XML (re-convert the .mpp yourself into \`${O}/out/check/\`) print Start / Finish / Stop / Resume / PercentComplete for those five and recompute each done part by hand under L-15 / L-15a / L-16; ` +
  `(c) Read the probe's PNG(s) yourself and say whether what it says it saw is what is there (measure the shaded span's end in pixels against the month lines if you can: open the exported PPTX with zipfile and read the shape offsets of the "Done part: …" / "Done mark: …" shapes and of the bar, in EMU — that is an exact measure, compare it with the done part). ` +
  `Then rule on each of the probe's claims: ${JSON.stringify({ q14: p.q14_answer, eighteen_vs_fifteen: p.eighteen_vs_fifteen, splits: p.splits, rows: p.rows_match_msproject || '', findings: p.findings })}. ` +
  `Verdict per claim: CONFIRMED (your own evidence), REFUTED (what is true instead), UNDECIDED (what is missing). Return the structured fields only.`,
  { label: 'check:operator-file', phase: 'Check', model: 'fable', effort: 'high', schema: CSCHEMA })
return { probe: p, check: c || { failed: 'checker returned nothing' } }
