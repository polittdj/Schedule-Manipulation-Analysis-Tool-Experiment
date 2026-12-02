# LODESTAR 2.3 — the lead's own probes and measurements (deleted at close-out with this directory)

The lead's rulings live in `../LODESTAR-2.3-CONTRACT-DRAFT.md` ("## RULINGS"). This file keeps the evidence
a ruling rests on when the lead measured it himself: the probe's source as it was run, and its output.

## Probe 1 (2026-12-02, 01:25Z) — where shipped 2.2 leaves the data-date marker's year band unlabelled

For ruling 15. Run from the repository root on the build branch while `git diff 88fd0cf8 HEAD -- src/` was
empty (the layout is LODESTAR 2.2's): `python <scratch>/lead_probes/marker_band.py` (58 s).

```python
"""Lead's probe for ruling 15: on the current tree (src == LODESTAR 2.2), which population
slides leave the data-date marker's year band without its label, and is any month labelled there?"""
import sys, time
sys.path.insert(0, "tests")
from reports import page_space_population as pop

def as_dict(layout):
    return layout if isinstance(layout, dict) else __import__("dataclasses").asdict(layout)

t = time.time()
cases = [*pop.timeline_cases(), *pop.compare_cases(), *pop.appended_cases()]
bare, built, with_today, errors = [], 0, 0, []
for case in cases:
    try:
        layout, _ = pop.build(case)
    except Exception as exc:  # a case the 2.2 intake cannot build is its own finding
        errors.append((getattr(case, "ident", "?"), type(exc).__name__, str(exc)[:80]))
        continue
    L = as_dict(layout)
    built += 1
    tx = L.get("today_x")
    if tx is None:
        continue
    with_today += 1
    for i, band in enumerate(L["years"]):
        if band["x0"] <= tx < band["x1"]:
            width = band["x1"] - band["x0"]
            if band.get("label_x") is None and width > 18.0:
                month_labels = [m for m in L["months"] if m.get("label") and band["x0"] <= m["x"] < band["x1"]]
                gaps = [g for g in L.get("today_gaps", []) if g[0] < 72.0]
                bare.append((getattr(case, "ident", "?"), f"band {i + 1} of {len(L['years'])}", round(width, 1), round(tx - band["x0"], 1), len(month_labels), gaps))
print(f"cases {len(cases)}, built {built}, with a drawn data date {with_today}, errors {len(errors)}, {time.time()-t:.0f} s")
print(f"marker's band wider than 18 pt and left WITHOUT its label by 2.2: {len(bare)}")
for row in bare:
    print("  ", row)
for row in errors[:8]:
    print("  ERR", row)
```

Output:

```text
cases 697, built 697, with a drawn data date 683, errors 0, 58 s
marker's band wider than 18 pt and left WITHOUT its label by 2.2: 6
   ('timeline-042-many-lanes+long-lanes', 'band 1 of 4', 21.2, 0.7, 1, [])
   ('timeline-063-long-tasks', 'band 1 of 4', 32.6, 14.7, 1, [(60.0, 72.0)])
   ('timeline-298-long-files', 'band 1 of 5', 21.2, 4.8, 1, [(60.0, 72.0)])
   ('timeline-A20-years-40', 'band 21 of 40', 20.8, 9.4, 0, [])
   ('timeline-A28-years-44', 'band 23 of 44', 18.9, 8.6, 0, [])
   ('compare-A19-years-38', 'band 21 of 39', 18.6, 8.4, 0, [])
```

Columns: the case, which band, the band's width (pt), the marker's distance from the band's left edge
(pt), month labels inside the band, the data-date line's gaps in the header rows (y from, y to).
Reading: the three of the first 648 are EDGE bands holding a month label (the contract's outward rule is
theirs); the three appended are MIDDLE bands with no month label (ruling 15's "the marker yields").
