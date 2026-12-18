# ATK-D2p RETURN — D2p.md at 52435142 (copy `scratch/ATK-D2p/t`; every probe printed `FILE …/ATK-D2p/t/src/…`)
STATUS: SOME-REFUTED. Probes `scratch/ATK-D2p/probes/`.

1. ANCHORS — SURVIVED. `lodestar_slide.js` PAL:40 laneHue:54 laneInk:62 doneBadge:120 legend:178 paint:204 bar:301 lss-delta:315 LSSlide:439; `onepager.js` laneVar:30 paint:96 op-bar:137 legend-else:155; compare 27/133/187/213; CSS :393/:394/:421/:441/:484; app.css 1237/1238/1246/1262. G2 changed no static file (diff --stat: 6 .py). AMEND: web file has `served`, not `_served`; LODESTAR's is `_INSIDE_INKS`.
2. P5 — SURVIVED, EXECUTED (`p5_routes.py`, TestClient, real routes). Setters: `onepager_actions.py:303,421,423` (Excel `read_list`), `session_payload.py:1198,1212` (restore, reached only from `lodestar_actions.py:216`), `lodestar_actions.py`; `app.py` lodestar refs "0"; POLARIS² routes: NO restore. `plan.xml/.mpp/.xer` → "…not a valid .xlsx file (bad zip)", doc None; LODESTAR schedule xlsx/pptx/pdf (percents `['0.0','100.0','40.0']`) → "That workbook is a LODESTAR export…", doc None; Excel "40%" control → `percents ['None'] layout px 0`. POLARIS²'s span/mark/legend/run code is UNREACHABLE today → evidence for BUILD-INERT or DROP. Latent: legend chip `var(--lane-0)` → `rgb(0, 0, 0)`. Finding: POLARIS² names a "Restore a slide" it lacks.
3. RUN DOM — SURVIVED. Oracle label box = `line + " " + " ".join(delta, slack)` in MONO (`page_space_oracle.py:912-916`). HEAD: `c2-change dom_scene problems 4 … painted 'Activity 3', the model has 'Activity 3 DS 1.00 d (was 0.00 d, +1.00 d)'`. Prototype (`run_dom.py`): INSIDE tspan → `problems 0, squeezed 0`; separate `<text>` → `problems 23`. dom_scene reads NO shapes: s1/c1 `problems 0` with `painted done elems 0`.
4. F-2 SURVIVED, wider: `eleven band[10] var(--viz-4) chip[10] var(--viz-3)`; deck (Lane.index deck-wide, color=index%10): `deck14 page 4 bands [viz-4,viz-6,viz-3,viz-1] chips [viz-3,viz-1,viz-2,viz-5]` (4/4 differ).
5. D2c: span `x0..px` (pptx.py:1407, pdf.py:968), mark iff `px < x1`, `max(x0, px-1)..px` (pptx:1413-1414, pdf:969-972), tone `LANE_TONE[color%10]`(pptx:138), mark ink `inside_ink(LANE_PALETTE[color])`; legend progress 10×5 at `(x, cy-2.5)`, tone left 6, NO mark (pptx:1424-1437, pdf:1033-1035); DS: cell `(x, cy-3.5, 10, 7)`, centred, legend pt `lp`, bold, `_MUTED` (pptx:1667-1680, pdf:1036-1047). REFUTED: BUILD 4/6 DS = 5px mono 600 start-anchored.
6. TOKENS — SURVIVED: 30 `--viz-N-done` (tokens.css 171/271/345/420/708 blocks), 40 `--lane-K-done` (sf-themes 41/58/75/103); pyz carries slide.js, studio.css, tokens.css, not onepager*.js/app.css.
7. P6 `sweep after plants []`, P8 (page_space:776,836; studio:153,1041; `.op-bar` counted :75, :91, :297) — SURVIVED. Tripwire `22 passed`, bar_ink `91 passed`, readers 44 SAME.
8. NO SHARED FILE with Px — SURVIVED (Px.md OWNS). onepager.js/compare.js/app.css: D2p may add only paint()-internal span/mark/run/legend; pager, page-list blob, boot are Pj's (G5).

AMENDMENTS
1. DS legend glyph: copy D2c (centred at x+5, `L.legend_pt`, bold, muted), not 5px mono.
2. Any DS `<text>` is furniture: prototype `label_on_glyph: 6` (c2 cases, "'DS' … on legend of legend:8"). Needs `lss-legend-ds` (and `opc-legend-ds`) in `page_space_painters.SYMBOL_CLASSES` → OWNS-CHANGE (D2b's file) or T11 is red forever.
3. T11 reads span/mark counts from the DOM itself (dom_scene is text-only); prototype matched all 33 cases.
4. T7: add a deck page (page 4).
5. app.css hover: also `.op-pickable [data-key]:hover .op-bar` (1290).
6. T1(v): sample off inside labels.
7. Lead: POLARIS² half BUILD-INERT or DROP (P5).

UNVERIFIED: clip under reveal `scaleX`; T1(v) tolerance; run width beyond c2.
