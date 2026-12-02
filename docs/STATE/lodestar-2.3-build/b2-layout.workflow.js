export const meta = {
  name: 'lodestar-23-b2-layout',
  description: 'LODESTAR 2.3 build, part 2 of 5: the layout (page parameter, session, planner, decks, names and legend, marks, links, year labels, change log, the 7-pt raise); every stage followed by an independent gate run',
  phases: [
    { title: 'Layout', detail: 'S1a ... S2i in order; each: a builder, an arbiter for a disputed rule, the gate between stages, at most two fix rounds' },
  ],
}

const REPO = '/home/user/Schedule-Manipulation-Analysis-Tool-Experiment'
const S = '/tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/f4c2be1c-7a82-5681-b6db-ec9da3490bb2/scratchpad'
const CONTRACT = REPO + '/docs/STATE/LODESTAR-2.3-CONTRACT-DRAFT.md'
const NOTES = S + '/build23'
const REPO_NOTES = REPO + '/docs/STATE/lodestar-2.3-build'
const ATTACK = S + '/attack23'
const BRANCH = 'claude/lodestar-app-updates-q4xos3'
const TRAILERS = `  Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_01HDUp6kHrbPuWddWeJVGcQE`

const COMMON = (id) => `You are stage ${id} of the LODESTAR 2.3 build (ADR-0546) in the git repository at ${REPO}, on branch ${BRANCH} - the only branch you may commit or push to. The operator asked that nothing is ever omitted from the One-Pager slides because it does not fit: a 7-pt floor, pagination into a deck of slides, an optional 11 x 17 page.

READ FIRST, in this order:
1. ${CONTRACT} - the WHOLE file. Its section "## RULINGS (the lead's ...)" overrides everything above it (and "### Field contract (S0b)" after it fixes the exact fields); "## AMENDMENTS after the QC-3 attack" overrides the lead's first draft above that. Your assignment is your row of "The stage plan" table as changed by "The lead's changes to the stage plan", with every paragraph of the contract that names your stage or the decisions your row names.
2. The hand-overs of the stages before you: in each ${REPO_NOTES}/<stage>.md the section headed "## HAND-OVER" (grep -n "^## HAND-OVER" ${REPO_NOTES}/*.md). Read every one of them whole; open the rest of a notes file only for what you need.
3. ${REPO_NOTES}/ledger/state.json - the gate's ledger: the reds known before you ("known_red") and the reds earlier stages declared as owed by a later stage ("owed").
The contract's numbers and line references come from a plan attack run on commit 742f8010. They are TESTIMONY (QC-2): re-measure any number you build on, and where yours differs say so with your command. Never tune a rule or a fixture to reproduce a number. The attack's probes may still exist under ${ATTACK}/ (not durable; if one is gone, re-derive it).

HOW YOU WORK (not optional):
- Resume, do not restart: first look for an earlier attempt at THIS stage (git log --oneline --grep "LODESTAR 2.3 ${id}", and ${NOTES}/${id}.md). If there is one, continue from it.
- Notes first: create ${NOTES}/${id}.md before anything else (start time from: date -u) and append each result as it lands - commands, counts, what fell. The file ENDS with a section "## HAND-OVER (${id} -> the stages after)" of at most 80 lines: what exists now (names, fields, seams), what differs from the contract and why, what the next stages must not assume.
- Checkpoints: after every self-contained step and at least about every ten minutes of work: copy your notes to ${REPO_NOTES}/${id}.md, commit ONLY your own files by path (git add the new files by path, then: git commit -m "..." -- <paths>) and: git push -u origin ${BRANCH}. The subject starts "LODESTAR 2.3 ${id}: ". Every commit message ends with these two trailer lines:
${TRAILERS}
  Never amend, rebase, force-push, open a pull request or touch another branch. If a push is rejected: git fetch origin ${BRANCH} && git merge --no-edit FETCH_HEAD, then push again.
- Red before green (QC-1): every check you add is SEEN to fail, by its rule's or test's NAME, in a state where its claim is false, before it is trusted. Measure "before" on a pristine copy, never by breaking the working tree: mkdir -p ${S}/pristine23 && git -C ${REPO} archive 88fd0cf8 | tar -x -C ${S}/pristine23 gives main as LODESTAR 2.2 shipped it (run with PYTHONPATH=<copy>/src from inside the copy). Mutants live in scratch copies too.
- One pytest process and one browser at a time. Never run tests/web as one process (chunks of at most 40 files). Never the whole suite. Listen on no port from 8797 to 8813. Launch Chromium only through tests/web/browser_chrome.chrome_kwargs().
- This container has restarted without warning several times: that is why notes and checkpoints come first.
- Reds on main's own tree in this container (the ledger's known_red names them exactly): two pdfdetach tests in tests/reports/test_pdf_export.py, and container-font cases of tests/web/test_onepager_caption_browser.py and tests/web/test_r10_performance_contract.py. From the first src edit of this build until stage S8b the archive lockstep tests of tests/lodestar/test_lodestar_pyz.py are red too: nobody rebuilds lodestar/LODESTAR.pyz, the wheel or the installers before S8b.
- Law 1: no network client, no remote asset. Never create a file that is, or begins as, a schedule serialization (the tool's own Save JSON, an MSPDI XML, a P6 XER header) outside tests/fixtures/ - build lists in code. No real schedule files.
- Touch only what your row owns. No new module under src/ (the archive is pinned at 54 members). If the job needs a file you do not own, or a ruling you do not have, write it under OPEN FOR THE LEAD in your notes and in your result - do not guess and do not widen the stage.
- If you cannot finish in one go: checkpoint, and return status "partial" with the exact remaining steps. If something outside your control blocks you: "blocked", with the evidence.
- Before you return: ruff check and ruff format --check on the files you touched; python -m mypy src/ if you touched src/; node --check on any .js you touched; python ${REPO_NOTES}/check_instruments.py exits 0; notes copied; everything committed and pushed; git status --short empty.

YOUR RESULT is the structured object asked for: exact and short - commands and counts, not adjectives. "proofs" lists each claim with the command that showed it red and the command that shows it green.
`

const ROLE_B = `YOUR ROLE IS B - a builder. You change the product (src/) and the product's own tests.
- The five INSTRUMENT files (tests/reports/page_space_oracle.py, deck_oracle.py, test_onepager_page_space.py, test_onepager_deck.py, page_space_population.py) judge your work and are not yours: in them you DELETE the skip line(s) whose reason names your stage - nothing else, not a comment, not whitespace. If you believe a rule is wrong, do not work around it and do not bend the product to a wrong rule: put a DISPUTE in your result (the rule, a reproducer, the contract's words); an arbiter (role O) settles it and you are called again.
- THE GATE: after you return, an independent agent runs ${REPO_NOTES}/gate.py on the committed tree - one fixed population of test files (python ${REPO_NOTES}/gate.py files prints it; it writes nothing) compared test by test with the last accepted gate. Every test of that population you turned red, skipped, xfailed or removed comes straight back to you unless your result DECLARES it:
  * "changed_test_files": EVERY file under tests/ (and any conftest.py or pytest configuration) you added, changed or deleted - the gate names any such file missing from this list - each with why; for a test removed, renamed or re-aimed, the contract paragraph that changes what the test pinned. A 2.2 test that pins behaviour the contract CHANGES is re-aimed (preferred) or removed BY NAME; a test is never weakened, skipped or xfailed to get green. Reviewers read every file on this list against its reason.
  * "owed_reds": every test you turned red that a LATER stage's work turns green again (a painter that does not draw a new field or still carries its own copy of a size; the archive lockstep until S8b) - the test's node id (or a prefix ending in *, or a whole test file), that stage's id from the stage plan, and how you KNOW it is that stage's and not yours. A red in the layout's own tests is never owed.
  So before you return, run the gate's population yourself with pytest (by file name, chunks of at most 20 files, one process at a time; do NOT run gate.py run - the ledger is not yours) and account for every red against ledger/state.json.
- The old one-slide seams and the five painters keep working on a one-slide answer until the stages that own them change them: you do not edit a painter, a page body or an export in this part of the build unless your row names the file.
`

const ROLE_O = `YOUR ROLE IS O - the instruments' author. You write the oracle, the population and their tests from the CONTRACT and from what a correct slide must be - never from how the layout happens to compute it. You never edit a file under src/. A rule that can only agree with the layout is worthless: every rule gets a hand-built twin (a plain layout or deck dict written by hand) that is red by the rule's NAME, and a clean twin that is green. A missing field is a fault, never a pass. Whatever a later stage must switch on is ONE skip line whose reason names the stage that deletes it ("LODESTAR 2.3: deleted by S2b ...").
`

const STAGES = [
  { id: 'S1a', text: `YOUR STAGE - S1a page-param. Names are fixed by the lead (section "Names fixed by the lead"): Page (frozen; name, w, h; the derived edges), PAGE_16X9, PAGE_11X17, PAGES. The 16:9 answer of every population list must stay byte-equal to the pristine tree's; at 11 x 17 the page rules R1-R6 of S0a judge you. No session, no deck, no control in this stage.` },
  { id: 'S1b', text: `YOUR STAGE - S1b page-session. The session attributes are onepager_page_size and onepager_compare_page_size with the values "16x9" (default) and "11x17" (the instruments already set them by these names). No control on any page yet (S4c, S4d). In the instruments you delete the skip line whose reason names S1b.` },
  { id: 'S2a', text: `YOUR STAGE - S2a frame-reentry: a refactor with NO change of any answer - prove it on all 648 population lists at 16:9 against the pristine tree and at 11 x 17 against S1a's head (a red control for each).` },
  { id: 'S2b', text: `YOUR STAGE - S2b planner and the Timeline deck. Besides your row:
(1) Names fixed by the lead and by the Field contract: Deck, build_deck (build_layout's arguments plus page), deck_json, LABEL_LADDER beside GUTTERS (both read as module attributes at call time - the instruments' minimal-count hook pins them), and the THIN web seam web/onepager.py::onepager_deck(st, today, prepared=None) -> Deck | None created beside the old seam, the page size read from the session. The old seam keeps its one-slide answer until S5b2.
(2) Rulings 4 (the refusal by name at intake - both programs and a restore - with the limits PROVEN by worst-case twins; you may LOWER a limit to a round number that passes and say so, never raise one), 7 (balanced: the fewest slides, then the largest label that keeps that count), 10 (Deck.other_page) and 14.
(3) The planner's budget (the RULINGS' last paragraph): measure the exhaustive ladder first, pin the time.
(4) Rulings 18 (your own proof is the FULL population at both pages; the FULL minimal-count sweep of the Timeline decks is yours to run ONCE if the measured planner time puts it under about an hour, else the largest stride that fits an hour, stated) and 21 (MEASURE the stability claim and the slide-count bound and report the numbers; they are not gates).
(5) In the instruments you delete the skip lines whose reason names S2b - nothing else.` },
  { id: 'S2c', text: `YOUR STAGE - S2c the Compare deck: build_compare_deck (build_compare_layout's arguments plus page) and the THIN web seam web/onepager_compare.py::onepager_compare_deck(st, today, prepared=None) -> Deck | None beside the old seam. The CHANGE SUMMARY boxes stay as 2.2 drew them until S2h. Ruling 18 binds you as it binds S2b (the FULL population at both pages; the full sweep of the Compare decks once, or the largest stride that fits an hour). In the instruments you delete the skip lines whose reason names S2c - nothing else.` },
  { id: 'S2d', text: `YOUR STAGE - S2d names, legend, the narrow gap. Rulings 5, 11 and 13 bind the legend (a slide's legend is exactly what that slide draws; a row wraps only when the next entry does not fit before the content's right edge), ruling 14 the wrapped line pitch. Your proof is the FULL population at both pages (ruling 18). In the instruments you delete the skip lines whose reason names S2d - nothing else.` },
  { id: 'S2e', text: `YOUR STAGE - S2e header and marks. Rulings 9 (the header edge is judged from the marks' own ink), 12 (the subtitle's TEXT is the same on every slide of a deck) and 14 (the 12-pt gap before a deck's marks) bind. Your proof is the FULL population at both pages (ruling 18). In the instruments you delete the skip lines whose reason names S2e - nothing else.` },
  { id: 'S2f', text: `YOUR STAGE - S2f links per deck: every link whole on one slide, or exactly one OUT and one IN stub of one number with its key line, as the Field contract states them. Your proof is the FULL population at both pages (ruling 18). In the instruments you delete the skip lines whose reason names S2f - nothing else.` },
  { id: 'S2g', text: `YOUR STAGE - S2g year labels. Rulings 6 (the named tiers), 15 (the data-date marker's band: an EDGE band runs its label outward keeping the marker's clearance; a MIDDLE band with no room keeps its label and the MARKER yields - today_y0 and the gap over the year row; you MEASURE that no month label stands under a lowered head) and 16 (the tier is decided by the label's own width and the air the oracle asks, never by YEAR_MIN_BAND) bind; ruling 9 names year_pt as a layout field. Your proof is the FULL population at both pages (ruling 18), and it says how many of the first 648 slides differ from 2.2's and why. Your row also owns the one place in reports/pptx.py it names (the exporters' box width) and nothing else of the deck writer. In the instruments you delete the skip lines whose reason names S2g - nothing else.` },
  { id: 'S2h', text: `YOUR STAGE - S2h the change log: the boxes at 7 pt with the reserved pointer, rule L2, the change-log slides (LogSlide, kind "log") exactly as the Field contract states their fields; ruling 12 holds on them too. Your proof is the FULL population at both pages (ruling 18). In the instruments you delete the skip lines whose reason names S2h - nothing else.` },
  { id: 'S2i', text: `YOUR STAGE - S2i the raise (ruling 1, tier B): every text painted on a slide at 7 pt or more; ruling 9 makes year_pt, sum_head_pt and caption_pt REQUIRED layout fields from here. If the raise does not close on the whole population at both pages, do NOT ship a partial raise and do not step any size down: return status "blocked" with the measured evidence (which texts on which slides, and what holding them would cost) - ruling 1 gives that decision to the lead. Ruling 20: if the raise shrinks the lanes zone so that a known answer of the instruments goes red, that is a DISPUTE with the measured zone - never something to work around. Your proof is the FULL population at both pages (ruling 18). In the instruments you delete the skip lines whose reason names S2i - nothing else.` },
]

const STAGE = {
  type: 'object',
  properties: {
    stage: { type: 'string' },
    status: { type: 'string', enum: ['done', 'partial', 'blocked'] },
    head_commit: { type: 'string' },
    summary: { type: 'string' },
    proofs: { type: 'array', items: { type: 'object', properties: { claim: { type: 'string' }, red: { type: 'string' }, green: { type: 'string' } }, required: ['claim', 'red', 'green'] } },
    differs_from_contract: { type: 'array', items: { type: 'string' } },
    disputes: { type: 'array', items: { type: 'object', properties: { rule: { type: 'string' }, reproducer: { type: 'string' }, contract_says: { type: 'string' } }, required: ['rule', 'reproducer', 'contract_says'] } },
    changed_test_files: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, why: { type: 'string' } }, required: ['file', 'why'] } },
    owed_reds: { type: 'array', items: { type: 'object', properties: { test: { type: 'string' }, by: { type: 'string' }, why: { type: 'string' } }, required: ['test', 'by', 'why'] } },
    open_for_lead: { type: 'array', items: { type: 'object', properties: { item: { type: 'string' }, blocks: { type: 'string', enum: ['next', 'later', 'closeout'] } }, required: ['item', 'blocks'] } },
    unverified: { type: 'array', items: { type: 'string' } },
    remaining: { type: 'array', items: { type: 'string' } },
    next_stage_must_know: { type: 'array', items: { type: 'string' } },
  },
  required: ['stage', 'status', 'head_commit', 'summary', 'proofs', 'differs_from_contract', 'disputes', 'changed_test_files', 'owed_reds', 'open_for_lead', 'unverified', 'remaining', 'next_stage_must_know'],
}

const VERDICTS = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    head_commit: { type: 'string' },
    verdicts: { type: 'array', items: { type: 'object', properties: { rule: { type: 'string' }, verdict: { type: 'string', enum: ['instrument-fixed', 'stands', 'lead'] }, why: { type: 'string' }, builder_must: { type: 'string' } }, required: ['rule', 'verdict', 'why', 'builder_must'] } },
  },
  required: ['summary', 'head_commit', 'verdicts'],
}

const GATE = {
  type: 'object',
  properties: {
    gate: { type: 'string' },
    head: { type: 'string' },
    accepted: { type: 'boolean' },
    problems: { type: 'array', items: { type: 'string' } },
    fixed: { type: 'array', items: { type: 'string' } },
    tests: { type: 'integer' },
    passed: { type: 'integer' },
    failed: { type: 'integer' },
    skipped: { type: 'integer' },
    xfailed: { type: 'integer' },
    seconds: { type: 'integer' },
    evidence: { type: 'string' },
  },
  required: ['gate', 'head', 'accepted', 'problems', 'fixed', 'tests', 'passed', 'failed', 'skipped', 'xfailed', 'seconds', 'evidence'],
}

const ARBITER = (id, round, disputes) => COMMON(id + '-arbiter') + ROLE_O + `
YOUR STAGE - the arbiter for stage ${id} (round ${round}). The builder of ${id} disputes the instrument rules below. You own the five instrument files and the Field contract section of the contract; you never edit src/ and you do not do the builder's work. For EACH dispute: run its reproducer; read the contract's own words (the RULINGS first). Then one verdict:
- "instrument-fixed": the rule accuses what the contract allows, or forces what the contract does not ask. Fix the instrument, red first, with a hand-built twin for the corrected rule; today's suite of the two instrument test modules stays green apart from the skip lines.
- "stands": the rule says what the contract says. Say why in the contract's words, and in "builder_must" exactly what the builder has to change.
- "lead": the contract is silent or contradicts itself on the point. Change nothing; say what ruling is needed.
Disputes:
` + JSON.stringify(disputes, null, 1) + '\n'

const GATE_PROMPT = (gate, stage, declared) => `You run the gate between stages of the LODESTAR 2.3 build in the git repository at ${REPO} (branch ${BRANCH}). It is a MEASUREMENT: you fix nothing, you judge nothing, you edit no file of the repository, and you never run a test a second time to see whether it passes.
1. cd ${REPO}. If "git status --short" is not empty, do nothing else: return accepted false with the single problem "tree not clean: <the output>" (do not commit, stash or clean anything).
2. mkdir -p ${NOTES}/gate and write EXACTLY this JSON to ${NOTES}/gate/${gate}-declared.json:
${JSON.stringify(declared)}
3. Run:  python ${REPO_NOTES}/gate.py run ${gate} --stage ${stage} --declare ${NOTES}/gate/${gate}-declared.json
   It takes 10 to 40 minutes: start it in the BACKGROUND with the longest timeout you have and wait for its completion notification - never poll with sleep, and start no other pytest meanwhile. It is resumable: if it printed MORE, or was interrupted, run the same command again. It ends by printing a JSON verdict and the word DONE (exit 1 only means the verdict has problems).
4. Commit the ledger and nothing else:  git add ${REPO_NOTES}/ledger && git commit -m "LODESTAR 2.3 G-${gate}: the gate's ledger" -m "<tests> tests, <failed> failing, <n> problems" -m "Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01HDUp6kHrbPuWddWeJVGcQE" -- ${REPO_NOTES}/ledger && git push -u origin ${BRANCH}
5. Return the verdict's fields exactly as printed. In "evidence": for each problem that begins "new red" or "owed due" (at most 15 of them), the failing assertion or error line(s) for that test from ${NOTES}/gate/${gate}/chunk-*.log - at most 5 lines per test; for a "statics" problem the first 15 lines of the file it names under ${NOTES}/gate/${gate}/. Otherwise an empty string.
`

const cut = (s, n) => (typeof s === 'string' && s.length > n ? s.slice(0, n) + ' ...' : s)
const brief = (r) => r && {
  status: r.status, head: r.head_commit, summary: cut(r.summary, 700),
  differs: (r.differs_from_contract || []).map((x) => cut(x, 400)),
  open_for_lead: (r.open_for_lead || []).map((o) => ({ blocks: o.blocks, item: cut(o.item, 500) })),
  unverified: (r.unverified || []).slice(0, 8).map((x) => cut(x, 300)),
  owed: (r.owed_reds || []).length, changed_test_files: (r.changed_test_files || []).map((c) => c.file),
}

const START = (args && args.start) || null
const CLEARED = (args && args.cleared) || []
// a relaunch after a stop passes a new tag, so that no gate id (and its pinned HEAD) is used twice
const TAG = (args && args.tag) || ''
const report = []
const stop = (id, why, detail) => ({ finished: false, stopped_at: id, why, detail: detail || null, report })

async function builder(id, prompt, label) {
  let r = await agent(prompt, { label, phase: 'Layout', schema: STAGE })
  let tries = 0
  while (r && r.status === 'partial' && tries < 3) {
    tries++
    log(label + ' returned partial; continuation ' + tries)
    r = await agent(prompt + '\nCONTINUATION ' + tries + ': an earlier run of this stage returned "partial". Its notes and commits are in place. Do the remaining steps it listed: ' + JSON.stringify(r.remaining) + '\nYour result repeats every declaration (changed_test_files, owed_reds) the stage has made so far, not only this run\'s.\n', { label: label + '-cont' + tries, phase: 'Layout', schema: STAGE })
  }
  return r
}

phase('Layout')
let started = !START
for (const st of STAGES) {
  if (!started) {
    if (st.id !== START) continue
    started = true
  }
  const base = COMMON(st.id) + (st.role === 'O' ? ROLE_O : ROLE_B) + '\n' + st.text + '\n'
  let r = await builder(st.id, base, st.id)
  if (!r) return stop(st.id, 'the stage agent died')
  if (r.status !== 'done') return stop(st.id, 'the stage returned ' + r.status, brief(r))
  const entry = { id: st.id, stage: brief(r), arbiters: [], gates: [] }
  report.push(entry)

  let round = 0
  while (r.disputes.length) {
    if (round >= 2) return stop(st.id, 'a dispute is still open after two arbiter rounds', r.disputes)
    round++
    log(st.id + ': ' + r.disputes.length + ' dispute(s) to the arbiter, round ' + round)
    const a = await agent(ARBITER(st.id, round, r.disputes), { label: st.id + '-arbiter' + round, phase: 'Layout', schema: VERDICTS })
    if (!a) return stop(st.id, 'the arbiter died')
    entry.arbiters.push({ summary: cut(a.summary, 500), verdicts: a.verdicts.map((v) => ({ rule: cut(v.rule, 200), verdict: v.verdict, why: cut(v.why, 400) })) })
    if (a.verdicts.some((v) => v.verdict === 'lead')) return stop(st.id, 'the arbiter needs a ruling from the lead', a.verdicts)
    r = await builder(st.id, base + '\nAFTER THE ARBITER (round ' + round + '): your stage raised disputes and an arbiter has settled them. Its verdicts - an "instrument-fixed" rule is corrected in the instrument now (pull nothing: it is in the working tree); a rule that "stands" is yours to satisfy as "builder_must" says. Finish the stage. Your result repeats every declaration the stage has made so far.\n' + JSON.stringify(a.verdicts, null, 1) + '\n', st.id + '-after-arbiter' + round)
    if (!r) return stop(st.id, 'the stage agent died after the arbiter')
    if (r.status !== 'done') return stop(st.id, 'the stage returned ' + r.status + ' after the arbiter', brief(r))
    entry.stage = brief(r)
  }

  let fix = 0
  let gateId = st.id + TAG
  let g = await agent(GATE_PROMPT(gateId, st.id, { owed: r.owed_reds, changed_files: r.changed_test_files }), { label: 'G-' + gateId, phase: 'Layout', schema: GATE })
  while (g && g.problems.length) {
    entry.gates.push({ gate: g.gate, head: g.head, tests: g.tests, failed: g.failed, seconds: g.seconds, problems: g.problems.slice(0, 40).map((p) => cut(p, 240)) })
    if (fix >= 2) return stop(st.id, 'the gate still names problems after two fix rounds', { problems: g.problems, evidence: cut(g.evidence, 4000) })
    fix++
    log(st.id + ': the gate names ' + g.problems.length + ' problem(s); fix round ' + fix)
    r = await builder(st.id, base + '\nGATE ROUND ' + fix + ': your stage returned "done", and the gate that ran on your committed tree (' + g.head + ') names the problems below. Each is yours unless you can DECLARE it honestly (a red a LATER stage owns goes in owed_reds with that stage and how you know; a test you re-aimed or removed by the contract goes in changed_test_files). Reproduce each first (the logs: ' + NOTES + '/gate/' + g.gate + '/chunk-*.log), fix what is yours - never by a skip, an xfail or a deletion - and return a result that repeats EVERY declaration the stage has made so far, the earlier ones included. If you believe an instrument rule is wrong, return it as a dispute and change nothing for it.\nPROBLEMS:\n' + JSON.stringify(g.problems, null, 1) + '\nEVIDENCE:\n' + g.evidence + '\nYOUR EARLIER DECLARATIONS:\n' + JSON.stringify({ owed_reds: r.owed_reds, changed_test_files: r.changed_test_files }, null, 1) + '\n', st.id + '-fix' + fix)
    if (!r) return stop(st.id, 'the stage agent died in a fix round')
    if (r.status !== 'done') return stop(st.id, 'the stage returned ' + r.status + ' in a fix round', brief(r))
    if (r.disputes.length) return stop(st.id, 'a dispute was raised in a fix round', r.disputes)
    entry.stage = brief(r)
    gateId = st.id + TAG + '-r' + fix
    g = await agent(GATE_PROMPT(gateId, st.id, { owed: r.owed_reds, changed_files: r.changed_test_files }), { label: 'G-' + gateId, phase: 'Layout', schema: GATE })
  }
  if (!g) return stop(st.id, 'the gate agent died')
  entry.gates.push({ gate: g.gate, head: g.head, tests: g.tests, failed: g.failed, skipped: g.skipped, seconds: g.seconds, problems: [], fixed: g.fixed.length })
  log(st.id + ' done and gated at ' + g.head + ' (' + g.tests + ' tests, ' + g.failed + ' failing, all known or owed)')

  const blocking = r.open_for_lead.filter((o) => o.blocks === 'next')
  if (blocking.length && !CLEARED.includes(st.id)) return stop(st.id, 'an open item blocks the next stage: rule on it, then start again with args.start = the next stage', blocking)
}
return { finished: true, report }
