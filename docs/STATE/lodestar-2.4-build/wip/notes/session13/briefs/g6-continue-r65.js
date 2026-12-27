export const meta = {
  name: 'g6-continue-r65',
  description: 'LODESTAR 2.5 G6 / Pe after ruling R-65: one class-closing fix round (Sonnet, tests only) and its Opus re-verify, then the second independent verify with its one loop (ADR-0564)',
  phases: [
        { title: 'Verify-1', detail: 'first verifier (strongest available: Opus until Fable resets), one fix (Sonnet, tests only), re-verify (Opus)' },
    { title: 'Verify-2', detail: 'second independent verify (Fable on a LAW 1 stage; Opus while spent), one fix, re-verify' },
  ],
}

const B = '/tmp/claude-0/s/307120090921/scratchpad/build'
const M = '/home/user/Schedule-Manipulation-Analysis-Tool-Experiment'
const H = args.H6
const S = 'Pe'
const W = `${B}/wt/${S}`
const FC = `${B}/scratch/PjCI-fix/fc/fonts-ci3.conf`
const V1MODEL = args.v1model || 'opus'
const V2MODEL = args.v2model || 'opus'

const OUT = {
  type: 'object',
  properties: {
    status: { type: 'string', enum: ['BUILT', 'PARTLY', 'STOPPED', 'FIXED', 'NOT-FIXED', 'PASS', 'FIX-NEEDED', 'STOP'] },
    defects: { type: 'array', items: { type: 'string' } },
    backlog: { type: 'array', items: { type: 'string' } },
    lead_ruling_needed: { type: 'string' },
    summary: { type: 'string' },
  },
  required: ['status', 'defects', 'backlog', 'lead_ruling_needed', 'summary'],
}

const BASE = (id) => `You are agent ${id} of LODESTAR 2.5.0's build, group G6, stage Pe (session 13 / A179; the lead runs on Opus 5.5). B = ${B}. M = ${M} (the MAIN tree: READ-ONLY — never edit it; never git add/commit/push/stash/checkout/reset/rebase anywhere). H6 = ${H}. The stage's worktree = ${W} (made by the lead, detached at H6; if absent or its HEAD is not H6, STOP and say so).
READ WHOLE FIRST, in this order: ${B}/planR/briefs/_COMMON-R5.txt (its LAST block, THE A179 BLOCK, wins; then THE A178 G5 BLOCK, then THE A178 BLOCK …); ${B}/planR/LEAD-RULINGS-A178.md (R-27 … R-60 — R-58 is G6's ruling: read it twice), ${B}/planR/LEAD-RULINGS-A177.md, ${B}/planR/LEAD-RULINGS-A176.md; the brief ${B}/planR/briefs/G6/Pe.md (a DRAFT at d5935f66); its 17 amendments ${B}/notes/ATK-Pe-AMENDMENTS.md (ALL ACCEPTED as R-58 rules them: they amend the brief line by line); ${B}/notes/Pe-atk-RETURN.md; ${B}/planR/STAGE-E-G5.md. AUTHORITY: the rulings (R-58 first), then the amendments, then the brief. CLAUDE.md's QC-1 / QC-2 / QC-3 bind you: red before green, executable over inspectional, never mutate the instrument, mutants in scratch COPIES only.
Every python / pytest: cd ${W} && PYTHONPATH=${W}/src:${W}/tests python … — print schedule_forensics.__file__ once (it must be under the worktree). ONE python / pytest / browser process at a time; never a whole test directory; a browser timeout is re-run ALONE once before it is called a defect; NO tool call over about 4.5 minutes (a longer run goes to the background with its output under ${B}/scratch/${id}/ and is checked within 4 minutes); never end your turn with a background run alive. CI's font set: FONTCONFIG_FILE=${FC}. Notes AS YOU GO in ${B}/notes/${id}.md (a container restart can kill you; if your notes exist, a predecessor was stopped: read them, verify by running, continue). Scratch ${B}/scratch/${id}/. Time: date -u. RETURN file ${B}/notes/${id}-RETURN.md (<= 60 lines) AND give it as your answer's summary field. lead_ruling_needed: EMPTY unless only the lead can decide (an OWNS-CHANGE, a premise that fell and changes another file, a src defect, a behaviour change beyond your task); a non-empty one stops the chain.`

const builder = () => agent(`${BASE(S)}
YOU ARE THE BUILDER of Pe. Edit ONLY in ${W} and ONLY the three NEW test files Pe owns (tests/reports/test_onepager_deck_render.py, tests/lodestar/test_lodestar_deck_page.py, tests/web/test_onepager_deck_render.py). Pe writes NO src line; a src defect or a helper you must change: "OWNS-CHANGE REQUESTED: <file> because <printed line>" in lead_ruling_needed, and STOP that part.
R-58 RULES (read it whole): R-56's pin is OPTION B — the sheet census covers the SLIDE sheets; the module docstring and your RETURN name the gap (R-56) and the fix in flight (PR #756, ADR-0565); NO xfail. The studio's blank no-slide sheet: pinned as "no data word on it" ONLY, never "no strip". The whole suite: the LEAD runs it at the G6 join; you run your three files, the must-hold set, tests/lodestar/test_lodestar_py310.py with LODESTAR_PYTHON310=$(uv python find 3.10), and python tools/lodestar/build_lodestar.py --check — one process at a time. The real-file look: on the committed goldens tests/fixtures/golden/fuse_ltf/Large_Test_File{,2}.mspdi.xml.gz only, probes only, shots under scratch, counts and colours only in notes, never a task name. C4 (AMEND 10, LODESTAR's painter on every page of the population's K >= 2 decks, risk cases included) inside about 10 minutes on this machine; over it, STOP that part with the measured time. F-2 is FIXED (AMEND 1): A3 / C2's F-2 asserts are REGRESSION guards. Your browser module passes under BOTH font sets (this machine's and FONTCONFIG_FILE=${FC}) before you return.
QC-3 FIRST: find every anchor by name at H6; EXECUTE every E line of the brief (E1-E9 as the amendments correct them: E7 and E9 FELL) and every premise an amendment states, on the unchanged worktree; write your assumptions down, attack each, record what fell. The DEDUPLICATED list (+ AMEND 14's two): re-check each test name exists at H6 (a held test renamed or gone = a gap you fill, said in your RETURN).
BUILD A, B, C (C1, C2, C4; C3 per option B) and the LOOK (D) as the amendments amend them; every new test SEEN red first (its mutant or a scratch copy where the claim is false) and green after — command + summary line in your notes; the mutants (cap 9, as AMEND 2 / 7 / 9 replace MA1 / MA3 / MC3; MC4 is gone with option A) each in a scratch copy, each red BY NAME. THE LESSONS (_COMMON-R5): every line, count and word held at K = 1 AND K >= 2, a window that LEAVES ITEMS OFF and without, ONE item, through the route the program really takes; one unpatched control per stand-in; no count a font set moves.
Then the gate: ruff check ., ruff format --check ., mypy src/ (no src change: say so), bandit -q -r src, node --check (none touched: say so); your three files under default fonts AND the browser module under CI's; the must-hold files one at a time (tests/reports/test_record_2_2.py "22 passed"; tests/guards/test_browser_resolver.py; tests/lodestar/test_lodestar_server.py; every DEDUPE file); tests/guards and tests/installer files your new files reach (the browser census sees your browser module only; no .chromium.launch( text in the two non-browser files, comments included). RETURN: status BUILT / PARTLY / STOPPED; red/green pairs; mutants and their red names; files; E1-E9 re-printed at H6; the DEDUPE re-check; the LOOK lines; the gate's lines; each NUMBERS and LAW 1 line with its proving test id; UNVERIFIED; findings.`,
  { label: 'build:Pe', phase: 'Build', model: 'opus', effort: 'high', schema: OUT })

const LENS1 = `LENS A (LAW 1 and NUMBERS first, your own probes against the BUILD): one session of your own making served to BOTH programs (a frozen clock, AMEND 8): every page of a K >= 2 timeline deck and a K >= 2 compare deck painted alike by LODESTAR's studio (its pager) and POLARIS²'s page (its pager), page k == the deck's page k (take the deck from the Python seam yourself); each program's printed sheet k: the same keys, both strips == that program's marking (web.lodestar_shell.marking for LODESTAR — AMEND 6; web.chrome._cui_marking for POLARIS²), ONE source line == that program's route line, an UNCLASSIFIED session too; every pptx slide of both routes and every LODESTAR pdf page (an annex with a cross-slide link — AMEND 11) marked and sourced; the five marks as text and the sentinel in no member / stream / cell / sheet; the studio over HTTP at K >= 2: export, restore of each export, /marking, /undo. LENS B (teeth): every new test red BY NAME on its mutant (re-run the builder's mutants in your OWN scratch copies) plus up to 3 mutants of your own aimed at what the tests might miss — a surviving mutant that changes LAW 1 or a number is a PRODUCT-class finding (it reopens the stage); another survivor is TEETH (backlog).`
const LENS2 = `THIS IS THE SECOND, INDEPENDENT CHECK (ADR-0564: Fable on a LAW 1 stage; ${V2MODEL === 'fable' ? 'Fable' : 'Opus in its place while Fable is spent'}). Build your OWN oracle, independent of the builder's helpers where you can: for sessions of your own making (a timeline and a compare deck with K >= 2, one with a continued swimlane, one with a cross-slide link, one whose FILE NAME and a task carry the five marks, an UNCLASSIFIED session, a K = 1 of each) compute from the Python deck what every page must paint and what every printed sheet and every export page must say; then drive both programs for real (browser + HTTP) and compare, page for page, sheet for sheet, export page for export page. Judge the three new modules against that oracle: a claim the modules make that your oracle contradicts is a defect; a LAW 1 or NUMBERS property your oracle shows and no module holds is a TEETH defect. The browser module under BOTH font sets.`

const verifier = (id, phaseTitle, lens, model) => agent(`${BASE(id)}
YOU ARE AN INDEPENDENT VERIFIER (${id}) of Pe. Read the builder's notes ${B}/notes/Pe.md and RETURN ${B}/notes/Pe-RETURN.md, and every earlier Pe-v* / Pe-fix* file in ${B}/notes/ — all TESTIMONY. You do NOT edit ${W} (read and run only). Mutants and copies: cp -r the worktree under ${B}/scratch/${id}/ — never in the worktree.
${lens}
ALWAYS: (1) git -C ${W} status --porcelain and diff --stat ${H}: ONLY Pe's three new test files (anything else = a defect). (2) Read EVERY line of the three files. (3) Each BUILD item as the amendments amend it, and R-58's seven items, is built — or its STOP is stated with a printed reason. (4) Re-run the three files (the browser module under both font sets) and the must-hold files, one at a time, summary lines printed; environment-only reds named (_COMMON-R5), never chased. (5) The gate: ruff check ., ruff format --check ., bandit -q -r src; the browser census (tests/guards/test_browser_resolver.py) and no .chromium.launch( text outside the browser module. (6) QC-2 on text: every docstring and comment TRUE at H6 (execute where you can); no typed count a font set moves.
status PASS only if nothing is wrong; FIX-NEEDED with each defect as ONE string: "<PRODUCT | TEETH | TEXT>: <what is wrong> | <printed evidence: command -> output> | <the exact behaviour a fix must have>"; STOP if it cannot be fixed inside Pe's three files (say what the lead must rule, in lead_ruling_needed). Put in backlog (not defects) the TEETH / TEXT findings that do not touch a LAW 1, LAW 2 or NUMBERS guard, each with its cost. Write your RETURN file as well.`,
  { label: id, phase: phaseTitle, model, effort: 'high', schema: OUT })

const fixer = (id, defects, phaseTitle) => agent(`${BASE(id)}
YOU ARE THE FIXER (${id}) of Pe. Read ${B}/notes/Pe.md, Pe-RETURN.md and every Pe-v* / Pe-fix* file in ${B}/notes/. Fix ONLY these defects, in ${W}, ONLY in Pe's three test files (a src file or any other file needed: "OWNS-CHANGE REQUESTED: <file> because <printed line>" in lead_ruling_needed, that defect NOT-FIXED):
${defects.map((d, i) => `  D${i + 1}. ${d}`).join('\n')}
ANTI-WEAKENING (ADR-0564): no existing assert deleted or loosened without saying why in your RETURN for the lead; every mutant the verifier named red must still go red BY NAME after your change (re-run each). Each fix: a check SEEN red before and green after (a TEETH defect: the named mutant, and its twins at every other site of the same kind, red BY NAME after; a TEXT defect: a probe that executes the sentence's claim). Re-run the three files (browser module under both font sets) and every must-hold file your fix reaches, one at a time; ruff / format. A defect you judge WRONG: refute it with printed evidence (REFUTED, no change). Status FIXED or NOT-FIXED; RETURN file as well.`,
  { label: id, phase: phaseTitle, model: 'sonnet', effort: 'high', schema: OUT })

const stop = (o, why) => { o.lead_ruling_needed = why; log(`Pe: STOP for the lead — ${why}`); return o }
const out = { stage: S, v1: [], v2: [], backlog: [], lead_ruling_needed: '' }
const R65 = `THE LEAD'S RULING R-65 (read it whole at the END of ${B}/planR/LEAD-RULINGS-A179.md; it WINS for this round). Testimony: ${B}/notes/Pe-v1-RETURN.md, Pe-fix-v1-RETURN.md, Pe-v1-r1-RETURN.md (its mutants O3 and O4 and its probes under ${B}/scratch/Pe-v1-r1/).`
phase('Verify-1')
const DEFECTS = [
  'PRODUCT (LAW 1 guard survivor, R-65 — close the CLASS): every marking assertion in Pe\'s three files runs under a CUI session AND an UNCLASSIFIED session, for BOTH programs and EVERY sink Pe judges: each program\'s pptx slides (POLARIS² SessionState with ai_config.classification UNCLASSIFIED; LODESTAR LodestarState(unclassified=True) or its /marking form), LODESTAR\'s pdf pages with the annex, each program\'s printed sheets (C1 — fix-v1 added it: keep it), the studio over HTTP (B1). Expected strips == web.chrome._cui_marking(st)[1] / web.lodestar_shell.marking(True)[1] == htmlkit.UNCLASSIFIED_MARKING, ONE source line as typed. Red by name, in YOUR scratch copies: Pe-v1-r1\'s O3 (POLARIS²\'s pptx routes in web/app.py hard-code the CUI text), its LODESTAR twin (lodestar/server.py\'s export routes hard-code it) and Pe-v1\'s V1 (the studio strip hard-coded). K and the annex counts stay as typed.',
  'TEETH on a LAW 1 pin (R-65): A2 asserts, on each program\'s pptx, that the shape named "Lane name: " + MARKS holds MARKS whole (and LODESTAR\'s pdf lane block likewise); the task\'s text separately. Pe-v1-r1\'s O4 (pptx _lane_name drops "<b>") red by name.',
  'TEXT (R-65): C2\'s docstrings and the module docstring say what C2 judges on POLARIS² (the inside-bar texts), never "every text"; C1\'s bullet "the same, byte for byte" becomes "equal as values; A1 holds the bytes".',
]
const f = await fixer('Pe-fix-v1-r2', DEFECTS.map(d => d + ' ' + R65), 'Verify-1')
out.v1.push(f)
if (!f || (f.lead_ruling_needed || '').trim() || f.status !== 'FIXED') return stop(out, (f && f.lead_ruling_needed) || 'Pe-fix-v1-r2 did not return FIXED')
let v = await verifier('Pe-v1-r2', 'Verify-1', `THE FIRST VERIFIER'S SECOND RE-VERIFY, after ruling R-65. ${R65} Check the fix's diff (git -C ${W} diff is the three untracked files: compare against your own copy of them as Pe-v1-r1 left them, ${B}/scratch/Pe-v1-r1/ if it kept one, else read every line) AND re-run, in YOUR scratch copies, EVERY mutant named so far: the builder's MA1, MA2, MA3, MB1, MB2, MC1, MC2, MC3, MC4b; Pe-v1's V1 and V5 (alt-text sentinel) and the fixer's dates mutant; Pe-v1-r1's O3 (+ the LODESTAR twin) and O4 — each red BY NAME. The CLASS: grep the three files for every assertion on a marking and show each runs under CUI AND UNCLASSIFIED. A survivor of a NEW kind goes to lead_ruling_needed (R-65's boundary), not to defects. ${LENS1}`, 'opus')
out.v1.push(v)
if (!v) return stop(out, 'Pe-v1-r2 died')
out.backlog.push(...(v.backlog || []))
if (!args.r66 && ((v.lead_ruling_needed || '').trim() || v.status !== 'PASS')) return stop(out, v.lead_ruling_needed || `Pe-v1-r2 ended ${v.status} — the lead rules`)
if (args.r66) log('Pe-v1-r2 STOP ruled by the lead (R-66): on to the second verify')

phase('Verify-2')
const R66 = args.r66 ? ` LEAD RULING R-66 (read it at the END of ${B}/planR/LEAD-RULINGS-A179.md): POLARIS²'s export RECORD says cui in an UNCLASSIFIED session (reports/session_payload.py :368) — RECORDED for the operator as a POLARIS fix, NOT a Pe defect; A1 is a CUI-session test by that ruling. Do not re-raise it; a survivor of a NEW kind goes to lead_ruling_needed.` : ''
let w = await verifier('Pe-v2', 'Verify-2', LENS2 + R66, V2MODEL)
out.v2.push(w)
if (!w) return stop(out, 'Pe-v2 died')
out.backlog.push(...(w.backlog || []))
if (!args.r67 && ((w.lead_ruling_needed || '').trim() || w.status === 'STOP')) return stop(out, w.lead_ruling_needed || 'Pe-v2 STOP')
if (args.r67) log('Pe-v2 question ruled by the lead (R-67): the K = 1 UNCLASSIFIED sheet is R-65 class — fix it in the v2 loop')
if (w.status === 'FIX-NEEDED') {
  const R67 = args.r67 ? [` LEAD RULING R-67 (read it at the END of ${B}/planR/LEAD-RULINGS-A179.md): this defect is R-65's class at K = 1 — fix it as R-67 says.`] : ['']
  const extra = args.r67 ? ['TEXT (Pe-v2 backlog, R-67): the reports module docstring says LODESTAR\'s list is "uploaded the way a browser uploads it" — true of A1 only (A2 loads by the action, A3 sets state): say so.', 'TEXT (Pe-v2 backlog, R-67): tests/lodestar/test_lodestar_deck_page.py\'s docstring names /onepager/clear for both pages; the Compare case posts /onepager-compare/clear: say so.'] : []
  const f2 = await fixer('Pe-fix-v2', w.defects.map(d => d + R67[0]).concat(extra), 'Verify-2')
  out.v2.push(f2)
  if (!f2 || (f2.lead_ruling_needed || '').trim() || f2.status !== 'FIXED') return stop(out, (f2 && f2.lead_ruling_needed) || 'Pe-fix-v2 did not return FIXED')
  w = await verifier('Pe-v2-r1', 'Verify-2', `THE SECOND VERIFIER'S RE-VERIFY (one loop): the fix's diff AND every LAW 1 / NUMBERS check of Pe-v2 again, against its mutants and every mutant named before it. ${LENS2}`, 'opus')
  out.v2.push(w)
  if (!w) return stop(out, 'Pe-v2-r1 died')
  out.backlog.push(...(w.backlog || []))
  if ((w.lead_ruling_needed || '').trim() || w.status !== 'PASS') return stop(out, w.lead_ruling_needed || `Pe-v2-r1 ended ${w.status}: the loop is spent — the lead rules`)
}
log('Pe: chain ended PASS — the lead joins it')
return out
