export const meta = {
  name: 'g5-finish-opus',
  description: 'LODESTAR 2.5 G5, finish on Opus (Fable weekly limit spent): Pj — fix the five open v1 defects, re-verify, then the second independent verify with fixes; D2e (v1 PASS) — the second independent verify with fixes',
  phases: [
    { title: 'Build', detail: 'Pj and D2e builders, each in its own worktree at H5' },
    { title: 'Verify-1', detail: 'v1 (LENS A NUMBERS / LAW 1, LENS B teeth) and up to 2 fix rounds' },
    { title: 'Verify-2', detail: 'second independent verify from its own oracle and up to 2 fix rounds' },
  ],
}

const B = '/tmp/claude-0/s/140378229121/scratchpad/build'
const M = '/home/user/Schedule-Manipulation-Analysis-Tool-Experiment'
const H = args.H5

const VERDICT = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['PASS', 'FIX-NEEDED', 'STOP'] },
    defects: { type: 'array', items: { type: 'string' } },
    summary: { type: 'string' },
  },
  required: ['verdict', 'defects', 'summary'],
}
const BUILT = {
  type: 'object',
  properties: {
    status: { type: 'string', enum: ['BUILT', 'PARTLY', 'STOPPED', 'FIXED', 'NOT-FIXED'] },
    summary: { type: 'string' },
  },
  required: ['status', 'summary'],
}

const BRIEF = (s) => `${B}/planR/briefs/G5/${s}.md`
const ADD = (s) => `${B}/planR/briefs/G5/${s}-ADDENDUM.md`

const BASE = (id, s) => `You are agent ${id} of LODESTAR 2.5.0's build, group G5 (session 12. MODEL CHANGE: the Fable weekly limit was spent at about 07:20Z on 2026-12-08 and resets 2026-12-10 05:00Z, so the lead and EVERY agent now run on Opus 5.5 — this REPLACES _COMMON-R4's 'MODEL: you run on Fable 5.2'. Every NUMBERS / LAW 1 line still goes to stage E, which runs on Fable after the reset; list each in your RETURN as before. Ruling R-54 in LEAD-RULINGS-A178.md says what changed). B = ${B}. M = ${M} (the MAIN tree: READ-ONLY — never edit it; never git add/commit/push/stash/checkout/reset/rebase anywhere). H5 = ${H}. The stage's worktree = ${B}/wt/${s} (made by the lead, detached at H5; if absent or its HEAD is not H5, STOP and say so). The other G5 stage builds beside you in its own worktree: never read results from it, never write there.
READ WHOLE FIRST, in this order: ${B}/planR/briefs/_COMMON-R4.txt (its LAST block, THE A178 G5 BLOCK, wins); ${B}/planR/LEAD-RULINGS-A178.md (R-27 … R-51), -A177, -A176; the stage's brief ${BRIEF(s)} (a DRAFT written before G4) and its addendum ${ADD(s)} (its LAST section wins inside it); ${B}/notes/ATK-${s}-RETURN.md, ${B}/notes/ATK2-${s}-RETURN.md, ${B}/notes/G5-CRITIC-RETURN.md, ${B}/notes/G5-CRITIC2-RETURN.md (if present), ${B}/notes/Ps-RETURN.md. AUTHORITY: the rulings, then the addendum, then the brief. CLAUDE.md's QC-1/QC-2/QC-3 bind you: red before green, executable over inspectional, never mutate the instrument, mutants in scratch COPIES only.
Every python/pytest/mypy: cd ${B}/wt/${s} && PYTHONPATH=${B}/wt/${s}/src:${B}/wt/${s}/tests python … — print schedule_forensics.__file__ once (must be under the worktree). ONE python/pytest/browser process at a time; never a whole test directory; a browser timeout is re-run ALONE once before it is called a defect; never end your turn with a background run alive. Notes AS YOU GO in ${B}/notes/${id}.md (a container restart can kill you; if your notes exist, a predecessor was stopped: read them, verify by running, continue). Scratch ${B}/scratch/${id}/. Time: date -u. RETURN file ${B}/notes/${id}-RETURN.md (<= 60 lines) AND give it as your answer's summary field.`

function builder(s) {
  return agent(`${BASE(s, s)}
YOU ARE THE BUILDER of sub-stage ${s}. Edit ONLY in ${B}/wt/${s} and ONLY the files the brief + addendum + rulings let ${s} own (a file you need and do not own: "OWNS-CHANGE REQUESTED: <file> because <printed line>", STOP that part). QC-3 FIRST: find every anchor by name in your worktree; EXECUTE every premise of the brief (its P lines and every AFTER-G4 line) and every "A" line of the addendum on the unchanged worktree; write your assumptions down, attack each, record what fell (a premise that falls and changes another stage's file: STOP that part and say so). Build every BUILD item as the addendum amends it; every new or re-pinned test SEEN red on H5's code first (a scratch git archive copy of H5 with your test file copied in, or your diff reverted in a cp -r copy) and green after — command + summary line in your notes; your mutants (the addendum's cap) each in a scratch copy, each red BY NAME. THE LESSONS OF Ps (_COMMON-R4) are your test design rules: every line, count and word held at K = 1 AND K >= 2, with a window that LEAVES ITEMS OFF and without, at ONE item, through the route the program really takes; one unpatched control per stand-in. Then the gate per _COMMON-R4: ruff check ., ruff format --check ., mypy src/, bandit -q -r src, node --check on each .js you touched; your test files; the must-hold list (one file at a time) incl. tests/guards and tests/installer files your change reaches (REBUILD NEEDED expected for the pyz / wheel lockstep where your src is an archive member); grep tests/ for EVERY name, id, class, key and sentence you added or changed and run each file that names it. Renders only where your brief gives a budget (LOOK and write one line each). RETURN: status BUILT / PARTLY / STOPPED; red/green pairs; pins moved old -> new and why; mutants and their red names; files changed; each NUMBERS and LAW 1 line with its proving line; every NEW sentence a person will read, verbatim, and where it shows; UNVERIFIED; findings; anything STOPPED and why.`,
    { label: `build:${s}`, phase: 'Build', model: 'opus', effort: 'high', schema: BUILT })
}

const LENS1 = {
  Pj: `LENS A (NUMBERS / LAW 1, your own probes in a real browser against the BUILD): on K >= 2 decks of both pages (and a K = 1 of each) — the pager's K, "Slide k of K", the painted keys of slide k == page k of the deck (take the deck from the Python seam yourself, not only from #opPages), links per page; the one-shot slide across the four forms, a plain reload, an upload, a window that holds nothing; print on Letter AND A4: sheets == K, each LANDSCAPE, two strips == the session's own marking (an UNCLASSIFIED session and Spanish included), ONE source line == the data-source the server served, in an ink that reads on white in all four themes; K = 1 of both pages prints ONE marked sheet; the five marks (task, swimlane, FILE NAME) as text; the unselected sentinel nowhere in the print-media DOM. LENS B (teeth): every new or re-pinned test red on H5's scripts BY NAME; up to 4 mutants of your own aimed at what the tests might miss (start from ATK2-Pj's list of survivors, then find your own) — a surviving mutant that changes behaviour is a defect.`,
  D2e: `LENS A (NUMBERS / LAW 1, your own probes against the BUILD): the state's source == the source= you CAPTURE at LODESTAR's four export routes — Excel list and pair, schedule and schedule pair, K = 1 and K >= 2, a window that leaves items off and none, ONE item, the data date different from the clock, after every state-changing route; the sheet's line == that source on EVERY printed sheet (K = 1 by goto and after a state change; a deck; mid-preview), visible under print media, one per sheet; the pair's K and per-page counts and the hand totals (26 / 17 / 121; unflagged 120) by YOUR arithmetic; the painters agree per slide; the page line and the help true in every state ATK-D2e-05 names; the five-marks file name as text; the sentinel and the undrawn target nowhere. EXPORTS MUST NOT MOVE: hash the pptx / pdf / xlsx of several sessions on H5 and on the build — any byte that moves is a defect unless a ruling names it. LENS B (teeth): every new or re-pinned test red on H5's code BY NAME; up to 4 mutants of your own (start from ATK2-D2e's survivors, then find your own) — a surviving mutant that changes behaviour is a defect.`,
}
const LENS2 = {
  Pj: `THIS IS THE SECOND, INDEPENDENT CHECK. Build your OWN oracle: for sessions of your own making (an Excel timeline and an Excel pair that need K >= 2, one with a continued swimlane, one with links across slides, one whose FILE NAME and a task carry the five marks, one K = 1 of each page) compute from the Python deck (reports / web seams) what every slide must paint and what every sheet must say, then drive the real pages in a browser: walk the pager with buttons AND keys, in all four themes for one deck; compare painted items, subtitles, links, rings after a pick across slides; print Letter AND A4 and compare sheets, orientation, strips, source line; the one-shot slide. Then K = 1: the screen DOM of both pages on H5's scripts vs the build's — nothing may differ outside what a ruling names. Any disagreement between your oracle and the page is a defect; so is any difference at K = 1.`,
  D2e: `THIS IS THE SECOND, INDEPENDENT CHECK. Build your OWN pair (your own MSPDI writer or the real forms — not the builder's function) needing K >= 2, work its numbers BY HAND first (items per slide, shaded spans, done marks, slack runs, flagged and unflagged target), then read each painter yourself: the studio per slide through the pager, the printed sheets (DOM under print media + /Type /Page), the pptx shape names and the pdf comments per page, the restored record — every one must equal your hand numbers. Your OWN capture of the source= each export route hands its renderer vs the state's source and every sheet's line, byte for byte, for sessions of your making (window leaving items off, ONE item, data date != clock, five-marks file name, mid-preview). EXPORT BYTES: H5 vs build, your own sessions — none may move. K = 1 studio DOM census and the 18 digest cases: unchanged.`,
}

function verifier(s, id, phaseTitle, lens) {
  return agent(`${BASE(id, s)}
YOU ARE AN INDEPENDENT VERIFIER (${id}) of sub-stage ${s}. Read the builder's notes ${B}/notes/${s}.md and RETURN ${B}/notes/${s}-RETURN.md, and every earlier verifier / fixer file of ${s} in ${B}/notes/ (${s}-v*, ${s}-fix*) — all TESTIMONY. You do NOT edit ${B}/wt/${s} (read and run only; nobody edits it while you run). Mutants and copies: cp -r the worktree's src (or a git archive of H5 plus the applied diff) under ${B}/scratch/${id}/ — never in the worktree.
${lens}
ALWAYS: (1) git -C ${B}/wt/${s} status --porcelain and diff --stat ${H}: every changed file is owned by ${s} under brief + addendum + rulings (an unowned file = defect). (2) Read EVERY changed line. (3) Each BUILD item as the addendum amends it, and each ruling that names ${s}, is built — or its STOP is stated with a printed reason. (4) Re-run the stage's own test files and the must-hold files the change reaches, one at a time, summary lines printed; environment-only reds named (_COMMON-R4), never chased. (5) The gate: ruff check ., ruff format --check ., mypy src/, bandit -q -r src, node --check on touched .js. (6) QC-2 on text: every changed comment, docstring and sentence a person reads is TRUE at this head (execute where you can).
VERDICT: PASS only if nothing is wrong; FIX-NEEDED with each defect as ONE string: "<PRODUCT | TEETH | TEXT>: <what is wrong> | <printed evidence: command -> output> | <the exact behaviour a fix must have>"; STOP only if the stage cannot be fixed inside its OWNS (say what the lead must rule). Write your RETURN file as well.`,
    { label: id, phase: phaseTitle, model: 'opus', effort: 'high', schema: VERDICT })
}

function fixer(s, id, defects, phaseTitle) {
  return agent(`${BASE(id, s)}
YOU ARE THE FIXER (${id}) of sub-stage ${s}. Read ${B}/notes/${s}.md, ${s}-RETURN.md and every ${s}-v* / ${s}-fix* file in ${B}/notes/. Fix ONLY these defects, in ${B}/wt/${s}, ONLY in files ${s} owns (an unowned file needed: "OWNS-CHANGE REQUESTED: <file> because <printed line>", that defect NOT-FIXED):
${defects.map((d, i) => `  D${i + 1}. ${d}`).join('\n')}
Each fix: a test SEEN red before and green after (a TEETH defect: the named mutant, and its twins at every other site of the same kind, red BY NAME after; a TEXT defect: a probe that executes the sentence's claim, red before, green after). When you fix a TEETH defect, ask what the NEXT verifier's mutant will be — the same change at another K, another count, another route, the default state — and hold those too (the lesson of Ps). Re-run the stage's test files and every must-hold file your fix reaches, one at a time; the gate. A defect you judge WRONG: refute it with printed evidence (REFUTED, no change). Status FIXED or NOT-FIXED; RETURN file as well.`,
    { label: id, phase: phaseTitle, model: 'opus', effort: 'high', schema: BUILT })
}

async function finishPj() {
  const out = { stage: 'Pj', v1tail: [], v2: [] }
  out.v1tail.push(await fixer('Pj', 'Pj-fix-v1-r3', [`ALL FIVE open defects of Pj-v1-r2 (the v1 fix rounds were spent; ruling R-54 hands them to you): read them VERBATIM in ${B}/notes/Pj-v1-r2-DEFECTS.md (D1-D5) and the verifier's evidence in ${B}/notes/Pj-v1-r2.md and Pj-v1-r2-RETURN.md — fix each, or refute it with printed evidence.`], 'Verify-1'))
  let v = await verifier('Pj', 'Pj-v1-r3', 'Verify-1', LENS1.Pj)
  out.v1tail.push(v)
  if (v && v.verdict === 'STOP') { log('Pj: v1-r3 says STOP — the lead decides'); return out }
  if (v && v.verdict === 'FIX-NEEDED') log('Pj: v1-r3 still FIX-NEEDED — its defects go to the second verify as testimony; the lead reads them at the join')
  let w = await verifier('Pj', 'Pj-v2', 'Verify-2', LENS2.Pj)
  out.v2.push(w)
  for (let r = 1; r <= 2 && w && w.verdict === 'FIX-NEEDED'; r++) {
    out.v2.push(await fixer('Pj', `Pj-fix-v2-r${r}`, w.defects, 'Verify-2'))
    w = await verifier('Pj', `Pj-v2-r${r}`, 'Verify-2', LENS2.Pj)
    out.v2.push(w)
  }
  if (w && w.verdict !== 'PASS') log(`Pj: second verify ended ${w.verdict} with fix rounds spent — the lead decides`)
  return out
}

async function finishD2e() {
  const out = { stage: 'D2e', v2: [] }
  let w = await verifier('D2e', 'D2e-v2', 'Verify-2', LENS2.D2e)
  out.v2.push(w)
  for (let r = 1; r <= 2 && w && w.verdict === 'FIX-NEEDED'; r++) {
    out.v2.push(await fixer('D2e', `D2e-fix-v2-r${r}`, w.defects, 'Verify-2'))
    w = await verifier('D2e', `D2e-v2-r${r}`, 'Verify-2', LENS2.D2e)
    out.v2.push(w)
  }
  if (w && w.verdict !== 'PASS') log(`D2e: second verify ended ${w.verdict} with fix rounds spent — the lead decides`)
  return out
}

phase('Verify-1')
const results = await parallel([() => finishPj(), () => finishD2e()])
return results
