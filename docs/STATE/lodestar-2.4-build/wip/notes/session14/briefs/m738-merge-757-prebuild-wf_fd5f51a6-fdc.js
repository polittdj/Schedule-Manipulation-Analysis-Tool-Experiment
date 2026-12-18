export const meta = {
  name: 'm738-merge-757-prebuild',
  description: 'Pre-build #738 merging #757 (210f999f) on a local trial: conflicts, installers, H_CENSUS re-derived with proof, a deck guard test red-first; then an independent verify',
  phases: [
    { title: 'Build', detail: 'Opus builder on trial wt738t2 (373495cb + 210f999f): merge, installers, census pin, deck guard test' },
    { title: 'Verify', detail: 'independent Opus verifier: merge correctness, census proof, deck test teeth, print modules green' },
  ],
}

const S = '/tmp/claude-0/s/911154978035/scratchpad'
const R = '/home/user/Schedule-Manipulation-Analysis-Tool-Experiment'
const W2 = S + '/wt738t2'

const B_SCHEMA = {
  type: 'object',
  properties: {
    status: { type: 'string', enum: ['DONE', 'STOP'] },
    merge_commit: { type: 'string' },
    tests_commit: { type: 'string' },
    final_tree: { type: 'string' },
    conflicts_and_resolution: { type: 'string' },
    installers: { type: 'string' },
    census: { type: 'string' },
    deck_guard_test: { type: 'string' },
    red_first: { type: 'string' },
    gate: { type: 'string' },
    unverified: { type: 'array', items: { type: 'string' } },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['status', 'merge_commit', 'tests_commit', 'final_tree', 'conflicts_and_resolution', 'installers', 'census', 'deck_guard_test', 'red_first', 'gate', 'unverified', 'lead_ruling_needed'],
}

const V_SCHEMA = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['PASS', 'FAIL'] },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          kind: { type: 'string', enum: ['PRODUCT', 'TEETH', 'TEXT'] },
          what: { type: 'string' },
          evidence: { type: 'string' },
        },
        required: ['kind', 'what', 'evidence'],
      },
    },
    merge: { type: 'string' },
    census: { type: 'string' },
    deck_test_teeth: { type: 'string' },
    print_modules: { type: 'string' },
    unverified: { type: 'array', items: { type: 'string' } },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['verdict', 'findings', 'merge', 'census', 'deck_test_teeth', 'print_modules', 'unverified', 'lead_ruling_needed'],
}

const COMMON = `REPO RULES: CLAUDE.md binds you (QC-1: red before green, mutation teeth, never mutate the instrument; QC-2; QC-3; LAW 1). Steward rules for a build PR: #738 takes MERGE COMMITS from main only (never a rebase); generated files (the nine installers) are regenerated with the repo's tooling, never hand-merged.
ENVIRONMENT: venv ${S}/venv (Python 3.13, Playwright 1.63.0, Chromium 158, 'build'). ALWAYS run with PYTHONPATH=<tree you measure>/src and print schedule_forensics.__file__ once per run. No tool call may block longer than about 4 minutes: long suites in the background with output on disk, polled. Never push or touch GitHub; local commits only on a DETACHED HEAD in your own worktree.

CONTEXT:
- #738 = branch claude/nice-fermi-vwsjau (LODESTAR 2.5 build, draft, head 373495cb; it adds the One-Pager slide deck "Pj", e.g. static/app.css line ~1340 @media print{ body.op-paged>:not(.op-print-pages){display:none!important} }). Its last main-merge was 83b56373 (main 59ca3053 = #756).
- #757 = branch claude/polaris-print-guard-non-chromium, head 210f999f (ADR-0566 + R-70..R-72, v1.0.318), about to be squash-merged into main once CI is green. Its tree is what main will hold. It adds static/printguard.js (first <script> in every POLARIS page head) and a .sf-print-guard <div> before the bottom bar, plus base.css guard rules that FORCE the two .cui-banner bars and the notice in guard mode (R-70) and hide everything else even against page CSS (R-71).
- Known from earlier trials (lead + verifiers, 2026-12-09): merging #757 into #738 conflicts ONLY in docs/STATE/LESSONS-LEARNED.md (both sides added 2026-12-09 entries at the top of Part VIII) and the nine installers; everything else auto-merges. tests/web/test_onepager_deck_browser.py::test_one_slide_has_no_pager_and_the_old_dom fails on the merged tree because its H_CENSUS pin counts every element outside the slide host: (629, same hash) vs pin (627, 67b71b47…) for timeline and (979, same hash) vs (977, a2694cc0…) for compare — the +2 predicted as #757's two id-less elements (the printguard <script> and the .sf-print-guard <div>). A verifier's deck probe (${S}/pj-guard/probe.py, mech.py; ${S}/verify757/scripts/deck_probe.py) showed: with #757's FIXED base.css a non-Chromium print (init script "delete Navigator.prototype.userAgentData;") of the deck at K = 1, 2, 3 is ONE sheet with both bars and the notice (_guard_faults == []); without the force rules (the first trial f965d5e8 = 373495cb + d54ec39e, ${S}/wt738trial — DO NOT WRITE INTO IT) both bars are missing.`

const B_BRIEF = `${COMMON}

YOU ARE THE BUILDER. Notes as you go: ${S}/m738/NOTES.md (create ${S}/m738/).
1. git -C ${R} worktree add --detach ${W2} 373495cb ; then in W2: git merge --no-ff --no-commit 210f999f (the commit is in the object store; origin/claude/polaris-print-guard-non-chromium points at it). Resolve: (a) LESSONS-LEARNED.md: keep EVERY entry of both sides, Part VIII newest first — #757's two 2026-12-09 entries in the order #757 has them, then #738's 2026-12-09 entry; prove with diffs that W2's file = #738's file + exactly #757's added lines (no line lost or duplicated). (b) the nine installers: take either side, then rebuild from W2's merged tree: python -m build --wheel --outdir ${S}/m738/dist ; SF_MPXJ_REF=163d1942030851cae63bbf6cb50e8ed37795bb5a python tools/installer/build_installers.py ${S}/m738/dist/schedule_forensics-1.0.318-py3-none-any.whl. Commit the merge locally (author Claude <noreply@anthropic.com>), message "TRIAL2 (local only): merge #757 head 210f999f into #738 373495cb". Record the merge commit and its tree.
2. Then, as ONE further local commit "TRIAL2 (local only): #738 tests for the merged print guard", tests only:
   (a) Re-derive H_CENSUS in tests/web/test_onepager_deck_browser.py: 627 -> 629 and 977 -> 979, hashes unchanged, with a dated comment (2026-12-09, ADR-0566: the printguard <script> in the head and the .sf-print-guard <div>, neither with an id). PROVE it before editing: on W2, the census with those two elements excluded equals the OLD pin exactly, with them the new one; and name the two elements the +2 is made of.
   (b) A deck guard test in tests/web/test_onepager_deck_browser.py (the deck is #738's): under the not-Chromium init script, printing the One-Pager deck at K = 1, 2 and 3 (use the module's own deck cases, e.g. TIMELINE_K1, TIMELINE_K2, COMPARE_K3), Letter and A4, gives ONE sheet with both bars and the notice: judge with #757's own _guard_faults (import it the way this repo's tests import shared helpers — read how the deck module imports tests/web/browser_chrome.py; CI's plain pytest does not put the CWD on sys.path). Plus ONE mutation twin in the suite: the same print with base.css's R-70 force rules stripped (rewrite the served base.css through a route, as tests/web/test_print_guard_non_chromium_browser.py's helpers do — reuse them if importable) goes red BY NAME with the two bar faults. Keep it small (the browser CI job's whole budget is ~25 minutes): at most ~10 prints in the new tests.
   RED FIRST: show the new deck test red BY NAME (bar faults) on a scratch copy of the first trial ${S}/wt738trial's tree (f965d5e8: the guard WITHOUT the force rules) with your new test file copied in; then green on W2.
3. GATE on W2 (PYTHONPATH=${W2}/src): ruff check . ; ruff format --check . ; python -m mypy src/ ; bandit -q -r src ; node --check on every static/*.js ; python tools/lodestar/build_lodestar.py --check (must be current; if NOT, STOP) ; tests/installer/ (the lockstep) ; tests/test_state_docs.py tests/test_standing_rules.py tests/guards/test_intake_manifest.py tests/web/test_axis_titles.py tests/web/test_i18n.py tests/web/test_monolith_split_contract.py tests/lodestar/test_lodestar_pyz.py ; and the print modules: tests/web/test_print_guard_non_chromium_browser.py tests/web/test_cui_marking_every_sheet_browser.py tests/web/test_onepager_deck_browser.py tests/web/test_onepager_deck_render.py tests/web/test_print_noprint.py tests/web/test_ui_control_effect_census.py tests/reports/test_onepager_deck_render.py tests/lodestar/test_lodestar_deck_page.py (all green). Leave nothing untracked in W2 but git-ignored build output.
STOP RULE: anything beyond this brief (a product change, a pin you cannot prove, a red you cannot explain) -> status STOP + lead_ruling_needed; else leave lead_ruling_needed EMPTY. Do not edit any docs/STATE file except resolving the LESSONS conflict.`

const V_BRIEF = (b) => `${COMMON}

YOU ARE THE INDEPENDENT VERIFIER of the builder's trial in W2 = ${W2}. NEVER WRITE INTO W2 or ${S}/wt738trial: copy what you mutate to ${S}/m738v/ (notes: ${S}/m738v/NOTES.md).
The builder's report (testimony — re-measure it):
${JSON.stringify(b, null, 2)}
TRY TO REFUTE, each executably:
1. MERGE: an independent merge (e.g. git merge-tree --write-tree 373495cb 210f999f, or a fresh worktree merge in ${S}/m738v/) — every file that auto-merges must be byte-identical to W2's merge commit; LESSONS-LEARNED.md = #738's lines + exactly #757's added lines (nothing lost, nothing doubled, newest first); the nine installers embed W2's merged src (tests/installer/ lockstep) and pin MPXJ at 163d1942.
2. CENSUS: compute the deck module's census yourself on W2 and on 373495cb (a fresh detached worktree in ${S}/m738v/): 373495cb gives the OLD pin; W2 gives the NEW pin; W2 minus exactly the printguard <script> and the .sf-print-guard <div> gives the OLD pin; the id hash is unchanged. Any other difference is a finding.
3. DECK TEST TEETH: the new deck guard test(s) red BY NAME on a copy of f965d5e8 (the guard without force rules) and green on W2; the twin red by name; also mutate W2's base.css in a copy (each R-70 force rule removed; the R-71 hide copies removed) and say which the new deck test catches.
4. PRINT MODULES on W2, whole: the eight print modules listed in the builder's brief + tests/web/test_onepager_deck_browser.py whole — all green (report counts and time; the browser CI job budget is ~25 min: say what the new tests add).
5. Chromium unchanged: the deck printed in Chromium as served on W2 vs on 373495cb — same sheet count, sizes and per-sheet text (reuse ${S}/pj-guard/cmp_paper.py or the module's reader; freeze /api/system).
Class PRODUCT / TEETH / TEXT. Verdict FAIL on any PRODUCT or LAW 1 TEETH finding (set lead_ruling_needed then), else PASS with any TEXT listed.`

phase('Build')
const b = await agent(B_BRIEF, { label: 'M738-b', phase: 'Build', schema: B_SCHEMA, effort: 'high' })
if (!b) return { error: 'builder returned nothing' }
if (b.status !== 'DONE' || (b.lead_ruling_needed && b.lead_ruling_needed.trim())) return { stopped_at: 'Build', build: b }
phase('Verify')
const v = await agent(V_BRIEF(b), { label: 'M738-v', phase: 'Verify', schema: V_SCHEMA, effort: 'high' })
return { build: b, verify: v }
