"""Stage V attack 2 helper: print RAW XML facts (no repo code) for candidate (file, target, pred) triples.
Uses only xml.etree on the raw file; the module's answer is printed LAST, after the raw facts."""
import sys, xml.etree.ElementTree as ET
NS = "{http://schemas.microsoft.com/project}"
def T(e, tag):
    c = e.find(NS + tag); return None if c is None or c.text is None else c.text.strip()
path, want = sys.argv[1], sys.argv[2]
root = ET.parse(path).getroot()
tasks = {T(t, "UID"): t for t in root.find(NS + "Tasks")}
print("FILE", path.split("/")[-1], "| StartDate", T(root, "StartDate"), "| project CalendarUID", T(root, "CalendarUID"), "| MinutesPerDay", T(root, "MinutesPerDay"))
def cal(uid):
    for c in root.find(NS + "Calendars"):
        if T(c, "UID") == uid:
            out = [f"calendar {uid} '{T(c,'Name')}' base {T(c,'BaseCalendarUID')}"]
            wd = c.find(NS + "WeekDays")
            for d in ([] if wd is None else wd):
                times = [(T(w, "FromTime"), T(w, "ToTime")) for w in d.iter(NS + "WorkingTime")]
                tp = d.find(NS + "TimePeriod")
                out.append(f"   DayType {T(d,'DayType')} working {T(d,'DayWorking')} {times}" + (f" period {T(tp,'FromDate')}..{T(tp,'ToDate')}" if tp is not None else ""))
            ex = c.find(NS + "Exceptions")
            for e in ([] if ex is None else ex):
                tp = e.find(NS + "TimePeriod")
                out.append(f"   EXCEPTION {T(tp,'FromDate')}..{T(tp,'ToDate')} working {T(e,'DayWorking')} occ {T(e,'Occurrences')}")
            return "\n".join(out)
    return f"calendar {uid}: NOT IN FILE"
if want == "scan":
    # successors count per pred, to find preds with exactly ONE outgoing link
    outdeg = {}
    for uid, t in tasks.items():
        for l in t.findall(NS + "PredecessorLink"):
            outdeg[T(l, "PredecessorUID")] = outdeg.get(T(l, "PredecessorUID"), 0) + 1
    for uid, t in tasks.items():
        if T(t, "Summary") == "1": continue
        for l in t.findall(NS + "PredecessorLink"):
            p = T(l, "PredecessorUID")
            pt = tasks.get(p)
            if pt is None or outdeg.get(p) != 1 or T(pt, "Summary") == "1": continue
            lag = T(l, "LinkLag") or "0"
            interesting = lag != "0" or (T(t, "CalendarUID") or "-1") != "-1" or (T(pt, "Finish") or "")[11:16] not in ("17:00", "08:00", "16:00", "00:00")
            if interesting:
                print(f"  cand target {uid} pred {p} type {T(l,'Type')} lag {lag} fmt {T(l,'LagFormat')} | succ cal {T(t,'CalendarUID')} | pred {T(pt,'Start')}..{T(pt,'Finish')} | succ {T(t,'Start')}..{T(t,'Finish')}")
else:
    target, pred = want, sys.argv[3]
    t, p = tasks[target], tasks[pred]
    for name, e in (("PRED", p), ("TARGET", t)):
        print(f"{name} UID {T(e,'UID')} Start {T(e,'Start')} Finish {T(e,'Finish')} CalendarUID {T(e,'CalendarUID')} Summary {T(e,'Summary')} Active {T(e,'Active')}")
    for l in t.findall(NS + "PredecessorLink"):
        if T(l, "PredecessorUID") == pred:
            print(f"LINK pred {pred} -> {target}: Type {T(l,'Type')} LinkLag {T(l,'LinkLag')} LagFormat {T(l,'LagFormat')}")
    n_out = sum(1 for x in tasks.values() for l in x.findall(NS + "PredecessorLink") if T(l, "PredecessorUID") == pred)
    print(f"links out of pred {pred} in the whole file: {n_out}")
    cu = T(t, "CalendarUID")
    print(cal(cu if cu not in (None, "-1") else T(root, "CalendarUID")))
    sys.path.insert(0, "src")
    from schedule_forensics.reports import schedule_read as R, schedule_slack as S
    tab = S.driving_slack(R.read_mspdi(open(path, "rb").read()), int(target))
    print(f"MODULE: slack of {pred} to target {target} = {tab.of(int(pred))} minutes = {tab.days(int(pred))} d of {tab.per_day}")
