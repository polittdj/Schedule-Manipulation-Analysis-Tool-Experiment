"""Stage V: run one MSPDI text through product+engine and through the replica; classify per target."""
from __future__ import annotations

import logging
from decimal import Decimal

logging.disable(logging.CRITICAL)

from schedule_forensics.engine.driving_slack import compute_driving_slack  # noqa: E402
from schedule_forensics.importers.mspdi import parse_mspdi_text  # noqa: E402
from schedule_forensics.reports import schedule_read as R  # noqa: E402
from schedule_forensics.reports import schedule_slack as S  # noqa: E402


def run(name: str, xml: str | bytes, targets=None, show=True):
    """returns dict target -> (verdict, engine, replica)"""
    data = xml.encode("utf-8") if isinstance(xml, str) else xml
    text = xml if isinstance(xml, str) else None
    out = {}
    try:
        prod = parse_mspdi_text(text if text is not None else data.decode("utf-8"), source_file="x.xml")
        perr = None
    except Exception as exc:  # noqa: BLE001
        prod, perr = None, f"{type(exc).__name__}: {str(exc)[:90]}"
    try:
        mine = R.read_mspdi(data, "x.xml")
        merr = None
    except R.ScheduleError as exc:
        mine, merr = None, f"ScheduleError: {exc}"
    except Exception as exc:  # noqa: BLE001
        mine, merr = None, f"CRASH {type(exc).__name__}: {exc}"
    if prod is None or mine is None:
        verdict = ("FILE both refuse" if prod is None and mine is None else
                   "FILE product refuses, replica READS" if prod is None else "FILE replica refuses, product reads")
        if show:
            print(f"[{name}] {verdict}\n     product: {perr}\n     replica: {merr}")
        out["__file__"] = (verdict, perr, merr)
        if mine is None:
            return out
    if targets is None:
        targets = sorted({t.uid for t in mine.tasks} | {987654})
    for target in targets:
        if prod is not None:
            try:
                eng = {u: r.driving_slack_minutes for u, r in compute_driving_slack(prod, target).items()}
                engd = {u: Decimal(r.driving_slack_days) for u, r in compute_driving_slack(prod, target).items()}
                eerr = None
            except Exception as exc:  # noqa: BLE001
                eng, eerr = None, f"{type(exc).__name__}: {str(exc)[:70]}"
        else:
            eng, eerr = None, "no product schedule"
        try:
            tab = S.driving_slack(mine, target)
            rep = dict(tab.minutes)
            rerr = None
        except S.SlackUnavailable as exc:
            tab, rep, rerr = None, None, f"SlackUnavailable[{exc.kind}] {exc.reason}"
        except Exception as exc:  # noqa: BLE001
            tab, rep, rerr = None, None, f"CRASH {type(exc).__name__}: {exc}"
        if eng is not None and rep is not None:
            verdict = "EQUAL" if eng == rep else "DIFF"
            if verdict == "EQUAL" and any(tab.days(u) != engd[u] for u in eng):
                verdict = "DIFF-DAYS"
        elif eng is None and rep is not None:
            verdict = "REPLICA-ONLY"
        elif eng is not None and rep is None:
            verdict = "CRASH" if rerr.startswith("CRASH") else "ENGINE-ONLY"
        else:
            verdict = "CRASH" if rerr.startswith("CRASH") else "BOTH-REFUSE"
        out[target] = (verdict, eng if eng is not None else eerr, rep if rep is not None else rerr)
        if show:
            print(f"[{name}] target {target}: {verdict}\n     engine : {eng if eng is not None else eerr}\n     replica: {rep if rep is not None else rerr}")
    if show and mine is not None and mine.notes:
        for n in mine.notes:
            print(f"     note: {n}")
    return out
