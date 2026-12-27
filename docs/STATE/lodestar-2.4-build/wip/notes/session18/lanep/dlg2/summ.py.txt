"""dlg2/summ.py — one line per run of run_ls.py's JSON log: the verdict per sheet.
A sheet is WHOLE when: two marking lines lie wholly on it (mk + umk >= 2, cut 0), two strip bands,
each band at least 80 % as tall as the run's tallest band (a strip clipped at the foot is shorter),
and — for a slide sheet — exactly one source line.  usage: python summ.py LOG [LOG ...]"""
import json, sys

def verdict(r, need_src=True):
    per = r.get("per") or []
    hs = [b - a for p in per for a, b in p["bands"]]
    tall = max(hs) if hs else 0
    bad = []
    for i, p in enumerate(per, 1):
        why = []
        if p["mk"] + p["umk"] < 2: why.append(f"marks {p['mk'] + p['umk']}")
        if p["cut"]: why.append(f"cut {p['cut']}")
        if len(p["bands"]) != 2: why.append(f"bands {len(p['bands'])}")
        short = [b - a for a, b in p["bands"] if (b - a) < 0.8 * tall]
        if short: why.append(f"short band {short} of {tall}")
        if need_src and p["src"] != 1 and not p["notice"] and not p["empty"]: why.append(f"src {p['src']}")
        if why: bad.append((i, why))
    return bad

for f in sys.argv[1:]:
    for l in open(f):
        if not l.startswith("{"): continue
        r = json.loads(l)
        if "per" not in r:
            print(r["id"], "NO RESULT", r.get("flake") or r.get("error")); continue
        per = r["per"]
        print(r["id"], "| K", r.get("K"), "| lifted", r.get("lifted"), "| sheets", r["sheets"],
              "| mk", [p["mk"] for p in per], "umk", [p["umk"] for p in per],
              "| bands", [[b - a for a, b in p["bands"]] for p in per],
              "| src", [p["src"] for p in per], "| notice", [p["notice"] for p in per], "| empty", [p["empty"] for p in per],
              "| scroll", r.get("scroll_at"), r.get("rail_at"), "| after", r.get("after"),
              "| ticket", {k: r["ticket"][k] for k in ("margins", "media", "scaling", "hf")},
              "| BAD", verdict(r) or "none")
