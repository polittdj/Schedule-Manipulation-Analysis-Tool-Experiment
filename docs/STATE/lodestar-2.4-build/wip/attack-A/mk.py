"""Stage V: a tiny MSPDI writer for hand-built attack inputs (std-lib only, no repo import)."""
from __future__ import annotations

STD_TIMES = (("08:00:00", "12:00:00"), ("13:00:00", "17:00:00"))


def weekday(day_type: int, working: bool, times=STD_TIMES) -> str:
    if not working:
        return f"<WeekDay><DayType>{day_type}</DayType><DayWorking>0</DayWorking></WeekDay>"
    wt = "".join(f"<WorkingTime><FromTime>{a}</FromTime><ToTime>{b}</ToTime></WorkingTime>" for a, b in times)
    return f"<WeekDay><DayType>{day_type}</DayType><DayWorking>1</DayWorking><WorkingTimes>{wt}</WorkingTimes></WeekDay>"


def calendar(uid, name="Standard", work=(2, 3, 4, 5, 6), times=STD_TIMES, exceptions=(), base=None, weekdays_xml=None) -> str:
    """exceptions: (from_iso, to_iso, working:bool)"""
    if weekdays_xml is None:
        weekdays_xml = "".join(weekday(d, d in work, times) for d in range(1, 8))
    exc = "".join(
        f"<Exception><TimePeriod><FromDate>{a}</FromDate><ToDate>{b}</ToDate></TimePeriod><Occurrences>1</Occurrences><DayWorking>{1 if w else 0}</DayWorking>"
        + ("<WorkingTimes><WorkingTime><FromTime>08:00:00</FromTime><ToTime>12:00:00</ToTime></WorkingTime><WorkingTime><FromTime>13:00:00</FromTime><ToTime>17:00:00</ToTime></WorkingTime></WorkingTimes>" if w else "")
        + "</Exception>"
        for a, b, w in exceptions
    )
    b = f"<BaseCalendarUID>{base}</BaseCalendarUID>" if base is not None else "<BaseCalendarUID>-1</BaseCalendarUID>"
    wk = f"<WeekDays>{weekdays_xml}</WeekDays>" if weekdays_xml else ""
    return f"<Calendar><UID>{uid}</UID><Name>{name}</Name><IsBaseCalendar>1</IsBaseCalendar>{b}{wk}<Exceptions>{exc}</Exceptions></Calendar>"


def link(pred, kind=1, lag=0, fmt=7, extra="") -> str:
    f = "" if fmt is None else f"<LagFormat>{fmt}</LagFormat>"
    return f"<PredecessorLink><PredecessorUID>{pred}</PredecessorUID><Type>{kind}</Type><CrossProject>0</CrossProject><LinkLag>{lag}</LinkLag>{f}{extra}</PredecessorLink>"


def task(uid, start=None, finish=None, *, name=None, dur="PT8H0M0S", summary=False, active=None, cal=None,
         links=(), milestone=False, pct=0, extra="", null=False, idn=None) -> str:
    parts = [f"<UID>{uid}</UID>", f"<ID>{uid if idn is None else idn}</ID>"]
    if null:
        parts.append("<IsNull>1</IsNull>")
    parts.append(f"<Name>{name or 'T%s' % uid}</Name>")
    if start is not None:
        parts.append(f"<Start>{start}</Start>")
    if finish is not None:
        parts.append(f"<Finish>{finish}</Finish>")
    if dur is not None:
        parts.append(f"<Duration>{dur}</Duration><DurationFormat>7</DurationFormat>")
    parts.append(f"<Milestone>{1 if milestone else 0}</Milestone><Summary>{1 if summary else 0}</Summary>")
    parts.append(f"<PercentComplete>{pct}</PercentComplete>")
    if active is not None:
        parts.append(f"<Active>{1 if active else 0}</Active>")
    if cal is not None:
        parts.append(f"<CalendarUID>{cal}</CalendarUID>")
    parts.append(extra)
    parts.extend(links)
    return "<Task>" + "".join(parts) + "</Task>"


def project(tasks, calendars=None, *, start="2026-03-02T08:00:00", cal_uid=1, mpd=480, head="", ns=True, extra_root="", decl='<?xml version="1.0" encoding="UTF-8" standalone="yes"?>') -> str:
    if calendars is None:
        calendars = [calendar(1)]
    x = ' xmlns="http://schemas.microsoft.com/project"' if ns else ""
    cu = "" if cal_uid is None else f"<CalendarUID>{cal_uid}</CalendarUID>"
    m = "" if mpd is None else f"<MinutesPerDay>{mpd}</MinutesPerDay>"
    s = "" if start is None else f"<StartDate>{start}</StartDate>"
    return (f"{decl}{head}<Project{x}><Name>attack</Name><Title>attack</Title>{s}{cu}{m}{extra_root}"
            f"<Calendars>{''.join(calendars)}</Calendars><Tasks>{''.join(tasks)}</Tasks></Project>")
