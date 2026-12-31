"""How a source file writes a date, a number and a span — read the same way everywhere.

The three readers that both the importers and the engine need: a saved MS Project filter compares a
task with a value the operator typed, and that value must be read exactly as the file's own are.
They stood in ``importers/_common.py``, so the engine imported the importers that sit above it
(ADR-0609); moved here word for word, below both. The rest of that file is an importer's alone.
"""

from __future__ import annotations

import datetime as dt
import re
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation


class ImporterError(ValueError):
    """A source file could not be parsed into a valid :class:`Schedule`.

    Subclasses :class:`ValueError`; importers wrap lower-level parse failures and
    pydantic ``ValidationError`` in this type so callers get one clean, CUI-safe
    contract (the message names *what* is wrong, never the file's contents).
    """


#: Both MS Project and P6 write "no date" as a pre-1985 sentinel (year 0/1, or a
#: 1984 placeholder). A parsed datetime before this is treated as absent.
_MIN_REAL_YEAR = 1985

#: ISO-8601 duration grammar (``PnDTnHnMnS``); every component optional, decimals
#: allowed. MS Project task durations are almost always ``PT<h>H<m>M<s>S`` (working
#: hours); the ``D`` term is the calendar-day (24 h) component per ISO-8601.
_ISO_DURATION_RE = re.compile(
    r"^P(?:(?P<days>\d+(?:\.\d+)?)D)?"
    r"(?:T(?:(?P<hours>\d+(?:\.\d+)?)H)?"
    r"(?:(?P<minutes>\d+(?:\.\d+)?)M)?"
    r"(?:(?P<seconds>\d+(?:\.\d+)?)S)?)?$"
)

_MINUTES_PER_HOUR = Decimal(60)
_MINUTES_PER_ISO_DAY = Decimal(24 * 60)  # ISO-8601 "D" is a calendar (24 h) day


def parse_datetime(value: str | None) -> dt.datetime | None:
    """Parse an ISO-8601 datetime; ``None`` for missing/empty/sentinel values.

    MSPDI (``2025-01-06T08:00:00``) and XER (``2025-01-06 08:00``) datetimes are
    both ISO-8601, so :func:`datetime.datetime.fromisoformat` parses either. An
    unparseable or pre-1985 value is the source's "not set" marker → ``None``
    (these optional fields legitimately carry junk/sentinels; structural problems
    are raised elsewhere, not here).
    """
    if value is None:
        return None
    text = value.strip()
    if not text:
        return None
    try:
        parsed = dt.datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.year < _MIN_REAL_YEAR:
        return None
    # some exports tag datetimes with an offset/Z; the working-time axis is wall-clock local,
    # and mixing aware + naive datetimes breaks comparisons downstream — keep the local time.
    return parsed.replace(tzinfo=None)


def _dec(group: str | None) -> Decimal:
    """A regex group (or ``None``) → exact :class:`Decimal` (``None``/empty → 0)."""
    return Decimal(group) if group else Decimal(0)


def iso_duration_to_exact_minutes(value: str | None) -> Decimal:
    """Convert an ISO-8601 ``PnDTnHnMnS`` span to working minutes at the file's own resolution
    (an exact :class:`~decimal.Decimal`, seconds and all), unrounded — for a caller that sums
    several spans and rounds ONCE (ADR-0508's lesson, applied to a booking's time-phased record
    by ADR-0511). ``None``/empty → ``0``; a non-ISO string raises :class:`ImporterError`."""
    if value is None:
        return Decimal(0)
    text = value.strip()
    if not text:
        return Decimal(0)
    match = _ISO_DURATION_RE.match(text)
    if match is None:
        raise ImporterError(f"unparseable ISO-8601 duration: {value!r}")
    return (
        _dec(match["days"]) * _MINUTES_PER_ISO_DAY
        + _dec(match["hours"]) * _MINUTES_PER_HOUR
        + _dec(match["minutes"])
        + _dec(match["seconds"]) / _MINUTES_PER_HOUR
    )


def iso_duration_to_minutes(value: str | None) -> int:
    """Convert an ISO-8601 ``PnDTnHnMnS`` span to whole working minutes.

    ``None``/empty → ``0`` (a 0-minute, milestone-style span). The span is summed
    in :class:`~decimal.Decimal` and rounded ``ROUND_HALF_UP`` for determinism.
    MS Project encodes *working* hours in the span (``PT16H0M0S`` == 16 working
    hours == 960 minutes == 2 working days at 480/day). A non-ISO string raises
    :class:`ImporterError` (loud — never a silent 0).
    """
    total = iso_duration_to_exact_minutes(value)
    return int(total.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def parse_float(value: str | None) -> float | None:
    """Parse an optional decimal number; ``None``/empty → ``None`` (never 0).

    ``"NaN"``/``"Infinity"`` are valid :class:`Decimal` constructions but poison
    every downstream sum/comparison — they are data noise and read as absent.
    """
    if value is None:
        return None
    text = value.strip()
    if not text:
        return None
    try:
        number = Decimal(text)
    except InvalidOperation as exc:
        raise ImporterError(f"unparseable number: {value!r}") from exc
    return float(number) if number.is_finite() else None
