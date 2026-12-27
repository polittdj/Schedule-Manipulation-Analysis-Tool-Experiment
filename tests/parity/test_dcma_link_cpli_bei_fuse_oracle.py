"""Acumen Fuse's "2. Leads", "3. Lags", "4. SS/FF Relations", "4. SF Relations", "13. CPLI" and
"14. BEI" tiles, reproduced from the engine on every save this repo holds (ADR-0585).

The NASA library (``NASA Metrics_Complete_*.aft``) declares, for the DCMA ribbon:

* ``2. Leads`` ``SUM(NumberOfLeads)``, ``3. Lags`` ``SUM(NumberOfLags)``, each over
  ``SUM(NumberOfPredecessors)``;
* ``4. SS/FF Relations`` ``SUM(NumberofPredecessors-NumberofFSPredecessors-NumberofSFPredecessors)``
  and ``4. SF Relations`` ``SUM(NumberofSFPredecessors)``, over the same denominator;
* every one of them under ``PrimaryFilter`` planned + in-progress, ``Baseline Duration > 0``.

So a tile counts LINKS, not activities, and its denominator is the links INTO the filtered
activities, not every link of the file. ``13. CPLI`` reads ``ProjectMinimumTotalFloat`` in Fuse's
days (each activity's own day) and ``14. BEI`` reads its Baseline Duration FIELD.

The expected values are the operator's own Fuse v8.11.0 workbooks, read cell by cell by the
column-addressed reader of :mod:`tests.parity.test_fuse_invalid_dates_oracle`; nothing here was
produced by this tool.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from tests.parity.test_fuse_invalid_dates_oracle import (
    _ALL,
    _ANALYST_LTF,
    _H24,
    _LTF,
    _SCORED,
    _UPD12,
    _books_present,
    _cells,
    _fixture,
    _is_na,
    _ribbon,
    _shown,
    pytestmark,
)

from schedule_forensics.engine.metrics import CheckStatus, compute_dcma14

__all__ = ["pytestmark"]  # the parity marker and the intake skip, applied to this module too

_LINK_TILES = (
    ("2. Leads", "DCMA02"),
    ("3. Lags", "DCMA03"),
    ("4. SS/FF Relations", "DCMA04_SSFF"),
    ("4. SF Relations", "DCMA04_SF"),
)
_KEYS = sorted(_SCORED, key=lambda k: (k[0].name, k[1]))


@pytest.mark.parametrize(("book", "label"), _KEYS)
def test_fuses_four_link_tiles_reproduce_from_the_engine(book: Path, label: str) -> None:
    """Every link count AND every ratio Fuse displays, on the save it scored."""
    _books_present()
    dcma = compute_dcma14(_fixture(_SCORED[(book, label)]), acumen_parity=True)
    for tile, key in _LINK_TILES:
        count, ratio = _cells(book, label, tile)
        r = dcma[key]
        where = f"{book.name} · {label} · {tile}"
        if _is_na(count) or _is_na(ratio):
            assert r.population == 0, f"{where}: Fuse prints N/A; engine pop {r.population}"
            continue
        assert r.count == count, f"{where}: engine {r.count} != Fuse {count}"
        assert _shown(r.count / r.population) == ratio, (
            f"{where}: engine {r.count}/{r.population} != Fuse {ratio}"
        )


@pytest.mark.parametrize(("book", "label"), _KEYS)
def test_fuses_cpli_and_bei_tiles_reproduce_from_the_engine(book: Path, label: str) -> None:
    _books_present()
    counts, _ratios = _ribbon(book)
    dcma = compute_dcma14(_fixture(_SCORED[(book, label)]), acumen_parity=True)
    for tile, key in (("13. CPLI", "DCMA13"), ("14. BEI", "DCMA14")):
        fuse, r = counts[label][tile], dcma[key]
        where = f"{book.name} · {label} · {tile}"
        if r.status is CheckStatus.NOT_APPLICABLE:
            # Fuse divides 0 by 0 as 0 where nothing is due yet and prints N/A without a population
            assert _is_na(fuse) or fuse == 0, f"{where}: engine N/A; Fuse {fuse}"
            continue
        assert isinstance(fuse, int | float), f"{where}: Fuse {fuse!r}; engine {r.value}"
        assert r.value == _shown(float(fuse)), f"{where}: engine {r.value} != Fuse {fuse}"


def test_the_oracle_discriminates_every_reading_it_replaced() -> None:
    """The cells that refute the old readings, by name: a corpus that could not tell them apart
    would make the two tests above agree with anything."""
    _books_present()
    lags, share = _cells(_ANALYST_LTF, "Large Test File", "3. Lags")
    assert (lags, share) == (8, 0.01)  # 5 activities carry them; 8 / 2,702 links prints 0.00
    assert _shown(8 / 2702) == 0.0
    assert _cells(_ANALYST_LTF, "Large Test File", "4. SS/FF Relations") == (93, 0.06)
    assert _shown(93 / 2702) == 0.03  # over every link of the file
    counts12, _ = _ribbon(_UPD12)
    counts, _ = _ribbon(_ALL)
    assert counts12["Hard_File_updated2"]["13. CPLI"] != 0.78  # float in PROJECT days
    assert _shown(float(counts["Hard_File_updated3"]["13. CPLI"])) == 0.11  # -1.66 likewise
    assert _shown(float(counts[_H24]["14. BEI"])) == 0.85  # 0.83 on the project's day


def test_a_link_tile_cites_the_activities_that_carry_the_links() -> None:
    """Fuse's own detail grid lists 5 activities under its 8 lags; the tool cites those 5."""
    r = compute_dcma14(_fixture(_LTF), acumen_parity=True)["DCMA03"]
    assert r.count == 8
    assert sorted(r.offender_uids) == [751, 3951, 4611, 6890, 7206]
