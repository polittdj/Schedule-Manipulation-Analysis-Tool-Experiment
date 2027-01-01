"""Marco as part of Polaris² (ADR-0612): the two One-Pager pages are his, and this module is what
he is told about the program he stands in.

* **One marking.** His pages, prints and exports carry the marking Polaris² carries
  (:func:`~schedule_forensics.web.chrome._cui_marking`, set in AI Settings). His code may RAISE it
  to CUI for the whole session, when a CUI slide is opened or stepped back to; nothing of his can
  lower it (:class:`HostedState`).
* **One session object.** :func:`desk_of` hangs his :class:`~.lodestar_desk.Desk` on the session;
  a wipe drops it whole.
* **One converter.** A ``.mpp`` is read with the converter and the Java of the Import page, so a
  file that opens there opens here; the XML then goes through Marco's own reader.
* **True words.** :func:`program` says what differs from Marco as a program of his own.

Lock order: Marco's own lock first, then the session's (:meth:`Marks.raise_to_cui`), never the
other way round. A wipe takes the session's alone and does not wait for a slide being laid out.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from schedule_forensics.ai import Classification
from schedule_forensics.importers import ImporterError
from schedule_forensics.importers.mpp_mpxj import mspdi_of_mpp
from schedule_forensics.lodestar import intake
from schedule_forensics.reports.schedule_read import Schedule
from schedule_forensics.web.chrome import (
    _banner_html,
    _compliance_drawer,
    _cui_marking,
    _observed_banner,
)
from schedule_forensics.web.lodestar_desk import Desk, Host, LodestarState
from schedule_forensics.web.lodestar_shell import Program
from schedule_forensics.web.state import SessionState

#: who an export of the two pages says made it, as before the swap
MAKER = "POLARIS²"


class Marks:
    """Polaris²'s one marking, as Marco's pages read it and may raise it."""

    def __init__(self, session: SessionState) -> None:
        self._session = session

    @property
    def unclassified(self) -> bool:
        return _cui_marking(self._session)[0] == "unclassified"

    def raise_to_cui(self) -> None:
        """Mark the whole session CUI, as AI Settings would, until it ends (the saved settings are
        the operator's, and stay). Nothing else of the settings changes."""
        st = self._session
        with st._lock:
            if self.unclassified:
                st.ai_config = replace(st.ai_config, classification=Classification.CLASSIFIED)
                st.backend_cache = None  # routed again, as after any change of the settings
                st.second_cache = None


@dataclass
class HostedState(LodestarState):
    """Marco's session inside Polaris²: everything of his own but the marking."""

    marks: Marks | None = None

    @property  # type: ignore[misc]
    def unclassified(self) -> bool:
        return self.marks is not None and self.marks.unclassified

    @unclassified.setter
    def unclassified(self, value: bool) -> None:
        """A restore, an undo and a redo write the marking their content was made under. ``False``
        (CUI) is taken, for the whole session; ``True`` is not: only AI Settings lowers a marking
        (the operator's ruling R-105)."""
        marks = self.__dict__.get("marks")  # none yet while the object is being made
        if marks is not None and not value:
            marks.raise_to_cui()


def _read_schedule(data: bytes, name: str | None, sniffed: intake.Sniffed) -> Schedule | str:
    """A dropped schedule: a ``.mpp`` through the Import page's converter, then Marco's reader."""
    shown = intake.shown(name)
    if sniffed.kind != intake.MPP:
        return intake.read(data, name, sniffed)
    try:
        xml = mspdi_of_mpp(data, shown)
    except ImporterError as refusal:
        return f"{shown} was not loaded: {refusal}"
    return intake.schedule_of(xml, name)


def program(st: SessionState) -> Program:
    """What Marco's pages say and offer inside Polaris², for the session as it is now."""
    return Program(
        maker=MAKER,
        tab=f"Marco in {MAKER}",
        api="/onepager/api/",
        undo="/onepager/undo",
        redo="/onepager/redo",
        home="/",
        home_title=f"Back to {MAKER}",
        back=f"Back to {MAKER}",
        stands_alone=False,
        marking_at="/settings",
        marking_link="Marking: AI Settings",
        drawer=_compliance_drawer(st),
        # the warning every Polaris² page owes while an AI that is not local is set up
        warning=_banner_html(st) if _observed_banner(st).cloud_active else "",
        chip="LOCAL · 127.0.0.1 · NO AI ON THIS PAGE",
        promise="Nothing you load on this page leaves this computer.",
        tour_marking=(
            "These pages, every PowerPoint and PDF, and the Excel files' printed header and "
            f"footer carry the marking of the whole {MAKER} session. It is set in AI Settings. "
            "Nothing you load on this page leaves this computer, and no AI reads it."
        ),
        restore_marking=(
            f"A file marked CUI marks the whole {MAKER} session CUI; a file marked Unclassified "
            "leaves the session's marking as it is."
        ),
        kept_cui=(
            "This file was saved as Unclassified. The session stays marked CUI; the marking is "
            "set in AI Settings."
        ),
        converter=f"the .mpp converter {MAKER} installs",
        gone=f"{MAKER} is not answering — is it still running?",
        scripts=("heartbeat.js", "marking.js"),
    )


def desk_of(st: SessionState) -> Desk:
    """The session's Marco, made when a page first asks for him and after every wipe."""
    with st._lock:
        if st.marco is None:
            host = Host(program=lambda: program(st), read_schedule=_read_schedule)
            st.marco = Desk(HostedState(marks=Marks(st)), host=host)
        return st.marco
