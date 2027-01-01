"""LODESTAR's studio on the DECK (LODESTAR 2.5, stage Pb — PLAN-R 1.2 / P-PLAN b.6; the operator,
2026-12-06: "One at a time, arrows"): what the studio's state says of a list that needs more than
one slide, and that a list which fits one slide is handed EXACTLY what it was handed before.

* **A list that fits one slide** is the old studio, byte for byte, plus three keys — ``pages``,
  ``continued``, ``more`` — each ``null`` (LEAD-RULINGS-A178 R-28). The ONLY other moves are named:
  the five lists drawn at 4.6 pt before (``AT_THE_FLOOR``: drawn at 5.0 now, R-25 (2)) and
  compare-030's 4.6-pt sentence with them, and the rail's export words (R-31). Each is pinned by
  name against H's digest (d20f393d, printed by ``scratch/Pb/probes/q2.py`` on an H copy).
  Stage D2e (R-43, R-50) adds ONE more key, ``source`` — the exports' source line, just before
  the three pages keys — and rewords the driving-slack section's last sentence (ruling 15: the
  slide draws driving slack now): both are undone BY NAME in ``_as_h``, and H's digests stay.
* **A list past one slide** is drawn on K slides and NOTHING is left off: the state's ``pages``
  hold every page (page 1 is ``layout``), each item once across them; no left-off notice; the
  deck's sentence opens "Read with an assumption".
* **The headline and the HUD count the deck** — its slides and every swimlane on any of them
  (ZF-09, R-27). NUMBERS — the lead's model checks this.
* **Logic links** are drawn and counted over the deck: the notice counts the links drawn on NO
  slide (R-29). NUMBERS.
* **The preview** answers the deck; the HTML boot block carries no ``pages`` (its weight bound,
  R-28); LAW 1: the pages carry layout data only — a selected field's text as JSON text, an
  unselected field's nowhere.

Expected values are typed from the DECK the seams build and from H's printed literals — never
from the studio code under test.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import pytest
import test_lodestar_studio_api as sa
import test_lodestar_surface_uid as su
from lodestar_probe import request
from test_lodestar_several_schedules import item12_split

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reports"))
import deck_population as dp
import test_onepager_deck_exports as dx

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager as eng
from schedule_forensics.reports.onepager_compare import PUSH_HEADERS, compare_layout_json
from schedule_forensics.reports.schedule_push import NOT_SCHEDULES
from schedule_forensics.web import lodestar_studio as studio
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.lodestar_history import History

PAGES_KEYS = ("pages", "continued", "more")

#: H's digest (d20f393d) of ``studio_state`` (regions in) for every one-slide case of the sample —
#: every 20th list of ``deck_cases()`` and every case of the d2b / deck23 / schedule families —
#: printed by ``scratch/Pb/probes/q2.py`` on an H copy: sha256 (16 hex) of the state's JSON,
#: sorted keys. Typed, never computed here.
#:
#: RE-PINNED for LODESTAR 2.6 (the operator's request of 2026-12-18) — EVERY value here and in
#: ``H_DIGESTS_NO_LAYOUT``: H's own are the values at origin/main 4dc85376. Measured 2026-12-19
#: on both trees (the build's notes): 4dc85376 reproduces H's digest for all 100 cases; with the
#: layout's ``summaries`` and the DATA drawer taken off, the two trees' states are EQUAL for all
#: 100; the drawer's tables differ only by the columns appended at their end ("Schedule"; "Prior
#: schedule" / "Current schedule"), their captions' closing words, and Change-log sentences that
#: read start first; the 38 Compare cases' boxes name each task once, start first. Nothing else.
#: RE-PINNED for LODESTAR 2.7, build 2 (one class only; measured on this tree and on abc21c37,
#: the 2.6 tree): with the moves build 2 NAMES undone (``_as_2_6``: item 10's control words and
#: debt A's notice of bars in progress with no Stop) every state is 2.6's digest for digest BUT
#: those whose slide carried extras — item 10 takes the fields off every label, so their
#: ``layout`` (and nothing else) is laid out again: the 10 entries marked "item 10; was …" —
#: and the six schedule decks that fit ONE slide only since 2.7 (marked "one slide since 2.7";
#: 2-4 slides on 2.6, so they were not in this sample's one-slide set).
H_DIGESTS: dict[str, str] = {
    "timeline-000-template": "b3127cb831e185e7",
    "timeline-020-long-lanes+risks": "550ed0f2f96c5740",
    "timeline-040-caps": "2191740ce10adf2c",
    "timeline-080-full-span+long-lanes": "37a8b0d7c04c8587",
    "timeline-100-long-files": "c693e177cbd3311f",
    "timeline-120-long-lanes+dense+edge": "7e78e1c3f3e57a00",
    "timeline-140-many-lanes+long-lanes": "5182e3ecce1ee606",
    "timeline-160-full-span+long-tasks": "789b881bb04c8ccf",
    "timeline-180-template": "bbdb486da628120c",
    "timeline-200-long-lanes": "9114d9c65719044b",
    "timeline-220-caps": "db1f6f40831c1ae5",
    "timeline-240-many-lanes": "4f36027697b61112",
    "timeline-260-full-span": "71b00d38f27b480d",
    "timeline-280-long-files+risks": "538b0e7dcbb8a6e2",
    "timeline-300-long-lanes+dense": "08835bd535fa6864",
    "timeline-320-many-lanes+long-lanes+links": "28baed9349eb5d23",
    "compare-016-full-span+long-tasks+long-lanes+renames": "35f6eb1a7439d9a8",
    "compare-036-template": "fde010dfb849b8be",
    "compare-056-long-lanes+long-files+renames+reordered": "b5d2649b8372609f",
    "compare-076-caps+renames+reordered": "8c577881398e45ef",
    "compare-116-full-span+reordered": "a2089c254ed2fafa",
    "compare-136-long-files+long-tasks+full-span+renames+reordered": "bdfa4add01b11158",
    "compare-156-long-lanes+dense+caps+reordered": "c60abfd66a0322bb",
    "compare-196-full-span+long-tasks+renames": "d35e9994f19ac0d5",
    "compare-216-template": "8110096a98e9e24a",
    "compare-236-long-lanes": "4c4ba3bf50ad99f5",
    "compare-256-caps+renames": "8faba978faf4c7a9",
    "compare-296-full-span": "6b932712ca14a186",
    "compare-316-long-files": "0212d254669e74dd",
    "s1-data-date-3-1": "3f04190529f4aafa",
    "s1-data-date-3-10": "24c61bf3b05446ac",
    "s2-floor": "002e108bff25d18b",
    "s3-k-2-of-3-on-the-first-day-timeline": "1ad6bb0e09cbfa95",
    "s3-k-2-of-3-on-the-first-day-compare": "f3914711b70c14fa",
    "s3-k-1-of-3-on-the-first-day-timeline": "00e0e896cd0311f9",
    "s3-k-1-of-3-on-the-first-day-compare": "a893774a7a02da1e",
    "s3-k-2-of-4-on-the-first-day-timeline": "a4887c0a58543cca",
    "s3-k-2-of-4-on-the-first-day-compare": "e98fdc3803c68ca6",
    "s3-k-2-of-3-a-day-past-the-first-day-timeline": "5a7faac3669ecf34",
    "s3-k-2-of-3-a-day-past-the-first-day-compare": "a1c329bfd0a733eb",
    "s3-k-2-of-6-rounds-down-a-day-past-the-first-day-timeline": "e2a94be597af776b",
    "s3-k-2-of-6-rounds-down-a-day-past-the-first-day-compare": "4d8c8528deb2e3bc",
    "s4-before-the-window-timeline": "ee45e1efaeb7ad19",
    "s4-before-the-window-compare": "283959a33c7e9eaf",
    "s4-inside-the-window-timeline": "3c1ee41d8875f5ec",
    "s4-inside-the-window-compare": "ef17f9070c463728",
    "s4-past-the-window-timeline": "cb3142c245c34da2",
    "s4-past-the-window-compare": "0643e76cd1a92e75",
    "s5-complete-relocated": "43b7860ba3555aaa",
    "s7-extras": "91a0c738345ff6b9",  # item 10; was 0b709622
    "s8-extras-no-date-runs-timeline": "1272f41b9224748b",  # item 10; was dfa91d4e
    "s8-extras-no-date-runs-compare": "72cf29356446ee4d",  # item 10; was ad842e86
    "c1-shaded-pair": "890e02aa924fdf69",
    "c2-change": "c596041a6cfb9554",
    "c2-negative": "1c9683f1a4e43c9e",
    "c2-two-day-lengths": "9b01f23a75561de2",
    "c2-show-off": "c5635414d703cad8",
    "c2-target-unflagged": "e433524a00ff5d18",
    "c2-target-255": "2a0d497f84c44b6a",
    "c2-target-1000": "51a181885d1835de",
    "timeline-A00-tall-stack-39": "dd5d1a599ef41919",
    "timeline-A01-tall-stack-40": "471325851be723e7",
    "compare-A00-tall-stack-40": "6b638de776f5b3bc",
    "timeline-A17-far-row-base": "e417c3a63f8ef06e",
    "timeline-A19-far-row-plus-one-inside": "cce70b4514ca1981",
    "timeline-A20-years-40": "6e065b6e3f1eccc5",
    # verify F7 (lead A189's ruling): a label writes two digits only for 2000-2068, so this
    # list's labels in 2069-2099 gain two digits and its layout moved; was c57c177258bf79ac.
    # PROVEN the only cause: with ``mdy``'s old 2000-2099 window patched back in, all four F7
    # cases here give their old digest exactly (scratchpad ``f7probe2.py``)
    "timeline-A21-years-60": "d2db76eae44c4f59",
    # debt B (LODESTAR 2.7, build 2): this 90-year list runs 2026-2115 and 2.6 labelled 2102 as
    # "8/2/02" — a label now writes four digits outside 2000-2099 ("8/2/2102"; the scrubber's
    # caption "1/1/26 to 12/31/2115"), so its labels and layout moved; was cbd4f02f. Verify F7:
    # its labels of 2069-2099 gain two digits too; was 59bf263a2e6fdc26
    "timeline-A22-years-90": "d3fd1a54ebfcc451",
    "compare-A05-years-40": "e4ea86702a19c439",
    "compare-A06-years-60": "b8ecd74c23d46fdf",  # F7 (2069-2099); was 5d4f2c04
    "timeline-A23-links-cross-45": "cd83139b43dffd9b",
    "compare-A07-links-cross-45": "f44ea18c4713206d",
    "compare-A08-log-one-lane-160": "a51f0cecbb6a7d6c",
    "compare-A12-log-none": "58e713e027fd4514",
    "compare-A13-log-fits": "84fd4fd1878708f5",
    "compare-A14-log-new-and-removed": "68003ab6beea81d4",
    "timeline-A26-limits-widest": "e036402de6944d98",
    "timeline-A27-limits-words": "5b6942d0195fb7b7",
    "compare-A17-limits-widest": "d70548c9d0c61ae2",
    "compare-A18-limits-words": "9a2876f7cc814ffe",
    "timeline-A28-years-44": "5c3da3cc2390411d",  # F7 (2069 labels); was 2a6566c4
    "compare-A19-years-38": "5a7095759e27442d",
    "schedule-30-tasks-1-lanes-0-extras": "73be1e733ef05c49",
    "schedule-30-tasks-1-lanes-2-extras": "754248d1ce14a7c7",  # item 10; was ef94fae9
    "schedule-30-tasks-1-lanes-6-extras": "ac9f76e9e6179331",  # item 10; was 4518af27
    "schedule-30-tasks-3-lanes-0-extras": "301418d9e64e6584",
    "schedule-30-tasks-3-lanes-2-extras": "b76ccd9f9ad92c39",  # item 10; was 84e16628
    "schedule-30-tasks-3-lanes-6-extras": "719c279de67fcf0c",  # item 10; was f82b3bba
    "schedule-30-tasks-8-lanes-0-extras": "a3e2b93f05f26b8c",
    "schedule-30-tasks-8-lanes-2-extras": "ab79cea4057249ae",  # item 10; was d679f736
    "schedule-30-tasks-8-lanes-6-extras": "784411f2846b62e2",  # item 10; was cfaa189d
    "schedule-120-tasks-1-lanes-0-extras": "28be2767a11edf52",
    "schedule-120-tasks-3-lanes-0-extras": "b6bd4c6a63f8ce4d",
    "schedule-compare-30-tasks": "e9b32def06812930",  # item 10; was 85faa6d9
    "schedule-measured-54-in-6": "38cb1382b0b24dec",
    "schedule-120-tasks-1-lanes-2-extras": "47d315c82946c7fe",  # item 10: one slide since 2.7
    "schedule-120-tasks-1-lanes-6-extras": "de7e540ed0eafb7b",  # item 10: one slide since 2.7
    "schedule-120-tasks-3-lanes-2-extras": "320a040777b6e59e",  # item 10: one slide since 2.7
    "schedule-120-tasks-3-lanes-6-extras": "6f31da640e14dec8",  # item 10: one slide since 2.7
    "schedule-120-tasks-8-lanes-2-extras": "59311d000f292ef6",  # item 10: one slide since 2.7
    "schedule-compare-120-tasks": "3aa4cd808afb8ea8",  # item 10: one slide since 2.7
}
#: ... and for the five lists H drew at 4.6 pt (``AT_THE_FLOOR``): H's digest WITHOUT ``layout``
#: (their page 1 is the deck's own at 5.0 pt — R-25 (2), d.12 — pinned apart).
H_DIGESTS_NO_LAYOUT: dict[str, str] = {
    "timeline-228-long-lanes+dense+long-tasks+risks": "ac1aba0c5a074b81",
    "compare-030-long-lanes+dense+risks": "cb6cd980bcfa2c68",
    "compare-066-long-lanes+dense+long-tasks": "f204d5e4a669b707",
    "compare-084-long-lanes+dense+renames+reordered": "1092c433fa8769f5",
    "compare-282-long-lanes+dense+full-span+renames": "3180668c60de0b63",
}
#: RE-PINNED for LODESTAR 2.8 (build 3, item 12 — class PAGE RE-HOMED): the rail's controls moved
#: into the menu bar and its panes (the studio's third region, ``bar``); the side panel holds only
#: REQUIRED fields. The H chain above compared the rail through ``_as_h`` / ``_as_2_6``; the rail
#: is re-homed, so each one-slide state is now held two ways (``item12_split``):
#: ``ITEM12_REST`` — every key and the MAIN region (item 12's one MAIN word taken back by name),
#: MEASURED on the stage-1 tree ``028a859c`` (where the H chain above held for every case) and
#: EQUAL on this tree for all 107: no byte but the re-homed controls moved; and
#: ``ITEM12_CONTROLS`` — the side panel and the menu bar, byte for byte, measured on this tree.
#: ``H_DIGESTS`` / ``H_DIGESTS_NO_LAYOUT`` stay as the population (which cases fit one slide).
ITEM12_REST: dict[str, str] = {
    "timeline-000-template": "ddd187a5cb5ed9d5",
    "timeline-020-long-lanes+risks": "cb806fb7660db756",
    "timeline-040-caps": "ecb43e6463aa3873",
    "timeline-080-full-span+long-lanes": "571f34af99721bd6",
    "timeline-100-long-files": "60c1a9edffbfe0ee",
    "timeline-120-long-lanes+dense+edge": "db13653125152a46",
    "timeline-140-many-lanes+long-lanes": "e9fc346f1ba025fd",
    "timeline-160-full-span+long-tasks": "e89aa7aacf28f1a2",
    "timeline-180-template": "9e66222fbcea8246",
    "timeline-200-long-lanes": "2b89fc7923d9a216",
    "timeline-220-caps": "06cc8aca6ab96d58",
    "timeline-228-long-lanes+dense+long-tasks+risks": "12fcf91c2458e331",
    "timeline-240-many-lanes": "dd3860060c82ca66",
    "timeline-260-full-span": "4196fe4c9db76c04",
    "timeline-280-long-files+risks": "a876676ef033092e",
    "timeline-300-long-lanes+dense": "951b9083811bbfd8",
    "timeline-320-many-lanes+long-lanes+links": "96a92c0c4934c0af",
    "compare-016-full-span+long-tasks+long-lanes+renames": "d9ab3b6f0f1344ef",
    "compare-030-long-lanes+dense+risks": "6ea589bfbcc4dccb",
    "compare-036-template": "ae4f0151021e1b6b",
    "compare-056-long-lanes+long-files+renames+reordered": "c14f8f0ebd8eea2f",
    "compare-066-long-lanes+dense+long-tasks": "8563f7d7bde5103b",
    "compare-076-caps+renames+reordered": "568f8b83ff2b45bd",
    "compare-084-long-lanes+dense+renames+reordered": "21384289df836a05",
    "compare-116-full-span+reordered": "4ac0266fad5556a7",
    "compare-136-long-files+long-tasks+full-span+renames+reordered": "a9386bd9af12b19f",
    "compare-156-long-lanes+dense+caps+reordered": "9bd2f99737c3a140",
    "compare-196-full-span+long-tasks+renames": "f6b2fb92264e6ede",
    "compare-216-template": "371acc73b4c234bc",
    "compare-236-long-lanes": "1b28304061fce12d",
    "compare-256-caps+renames": "62017525b903a918",
    "compare-282-long-lanes+dense+full-span+renames": "ec43300694ca746d",
    "compare-296-full-span": "dcbbadbe5b34a67a",
    "compare-316-long-files": "b3d77c38ad6e27c4",
    "s1-data-date-3-1": "30d69fe8045bc1a6",
    "s1-data-date-3-10": "7783390a769072db",
    "s2-floor": "690179f1fc7cbff7",
    "s3-k-2-of-3-on-the-first-day-timeline": "d658b16666502bb1",
    "s3-k-2-of-3-on-the-first-day-compare": "f542342e53ea69d2",
    "s3-k-1-of-3-on-the-first-day-timeline": "8e8eb6281b14b083",
    "s3-k-1-of-3-on-the-first-day-compare": "9686c127e1eee0d6",
    "s3-k-2-of-4-on-the-first-day-timeline": "1d7ce179de45926e",
    "s3-k-2-of-4-on-the-first-day-compare": "5c57219d6a58678c",
    "s3-k-2-of-3-a-day-past-the-first-day-timeline": "c7ced774a741f0bb",
    "s3-k-2-of-3-a-day-past-the-first-day-compare": "4d87cc2bceefa19b",
    "s3-k-2-of-6-rounds-down-a-day-past-the-first-day-timeline": "178c627e3c438497",
    "s3-k-2-of-6-rounds-down-a-day-past-the-first-day-compare": "eaf34b7f4038cd6b",
    "s4-before-the-window-timeline": "d1302db5b7fe122e",
    "s4-before-the-window-compare": "0c71536d16b4482c",
    "s4-inside-the-window-timeline": "8b63d9016b6fe480",
    "s4-inside-the-window-compare": "873eb63c34f5f870",
    "s4-past-the-window-timeline": "82c2f341c90158eb",
    "s4-past-the-window-compare": "776890cff50d5df7",
    "s5-complete-relocated": "de143aeba6834d96",
    "s7-extras": "c622fa47f290a43c",
    "s8-extras-no-date-runs-timeline": "8860a21a1a4d904a",
    "s8-extras-no-date-runs-compare": "e782b61191debcda",
    "c1-shaded-pair": "390d86875efca516",
    "c2-change": "ee19ac092d5161ec",
    "c2-negative": "fcbd018794b148ca",
    "c2-two-day-lengths": "6948ef78b0d35ff0",
    "c2-show-off": "b9bc543511c302b6",
    "c2-target-unflagged": "1b084001d45e0306",
    "c2-target-255": "10cf77b50c2842f9",
    "c2-target-1000": "fd4bd9095bfeea20",
    "timeline-A00-tall-stack-39": "210ba4875922fa59",
    "timeline-A01-tall-stack-40": "0b8f8b17b2b8e423",
    "compare-A00-tall-stack-40": "2d590f76346af067",
    "timeline-A17-far-row-base": "e18d1f21f4a29003",
    "timeline-A19-far-row-plus-one-inside": "33c113f5cc6bce9a",
    "timeline-A20-years-40": "597d349b604baeed",
    "timeline-A21-years-60": "99063be24e37f3d9",
    "timeline-A22-years-90": "3d4a2d5973f2ba34",
    "compare-A05-years-40": "7be0e95913de01aa",
    "compare-A06-years-60": "5ea2efe3819d4da5",
    "timeline-A23-links-cross-45": "e9796f839a5d8b0e",
    "compare-A07-links-cross-45": "fb11ec5121e4316a",
    "compare-A08-log-one-lane-160": "87d84b5728c23173",
    "compare-A12-log-none": "4bcda0bea1165af1",
    "compare-A13-log-fits": "140ec79026399522",
    "compare-A14-log-new-and-removed": "4564fcc3f2e7f2c8",
    "timeline-A26-limits-widest": "a7e5257ce0e57eeb",
    "timeline-A27-limits-words": "51b1ba132eef964c",
    "compare-A17-limits-widest": "954ef6a6e809b37f",
    "compare-A18-limits-words": "d96b6d62eb7c0573",
    "timeline-A28-years-44": "5ec6c79b4b8d10d6",
    "compare-A19-years-38": "0cdf2951bc919c7a",
    "schedule-30-tasks-1-lanes-0-extras": "3f492bf3d77625af",
    "schedule-30-tasks-1-lanes-2-extras": "add5d61b2dfa1bf2",
    "schedule-30-tasks-1-lanes-6-extras": "640ae22bc832902f",
    "schedule-30-tasks-3-lanes-0-extras": "baf8c3e85844312f",
    "schedule-30-tasks-3-lanes-2-extras": "2d1747fa49dc607e",
    "schedule-30-tasks-3-lanes-6-extras": "af0884e8bcb63d50",
    "schedule-30-tasks-8-lanes-0-extras": "aba615c151d18b7d",
    "schedule-30-tasks-8-lanes-2-extras": "428935f6d7816e2f",
    "schedule-30-tasks-8-lanes-6-extras": "14e5c3958700d047",
    "schedule-120-tasks-1-lanes-0-extras": "7df426e5ed8576bf",
    "schedule-120-tasks-1-lanes-2-extras": "30e13e6fb9dd6a0c",
    "schedule-120-tasks-1-lanes-6-extras": "7ef2faacd414bfee",
    "schedule-120-tasks-3-lanes-0-extras": "7f3ba03c82cc584e",
    "schedule-120-tasks-3-lanes-2-extras": "1969d8d632bd3fc1",
    "schedule-120-tasks-3-lanes-6-extras": "af1ccaef6a2074b5",
    "schedule-120-tasks-8-lanes-2-extras": "c1dd91de5938ea9e",
    "schedule-compare-30-tasks": "fece133f4e56c639",
    "schedule-compare-120-tasks": "c2bbf48e3ead0fbd",
    "schedule-measured-54-in-6": "29f8f182aaf931e8",
}
ITEM12_CONTROLS: dict[str, str] = {
    "timeline-000-template": "1d54069811f22dfd",
    "timeline-020-long-lanes+risks": "d40183a052387a03",
    "timeline-040-caps": "69ee9f3a51fc3c71",
    "timeline-080-full-span+long-lanes": "86bdb1afd6c85b5b",
    "timeline-100-long-files": "c3a02af71c372ba9",
    "timeline-120-long-lanes+dense+edge": "af0c241e6a487f84",
    "timeline-140-many-lanes+long-lanes": "0cd75983cb96eeae",
    "timeline-160-full-span+long-tasks": "d7118aa82eb2d290",
    "timeline-180-template": "1d54069811f22dfd",
    "timeline-200-long-lanes": "b5c9b2d16294765a",
    "timeline-220-caps": "5711bcd5f92b336f",
    "timeline-228-long-lanes+dense+long-tasks+risks": "c70128b911f6a335",
    "timeline-240-many-lanes": "5c8abf32ed36667b",
    "timeline-260-full-span": "91769cf8c1cf901b",
    "timeline-280-long-files+risks": "85f84a8ffbeeccdb",
    "timeline-300-long-lanes+dense": "6cf06d30307e1614",
    "timeline-320-many-lanes+long-lanes+links": "6c387f6c6f75994d",
    "compare-016-full-span+long-tasks+long-lanes+renames": "12847c30adc01610",
    "compare-030-long-lanes+dense+risks": "a4418e7ee2e2898a",
    "compare-036-template": "0fa0e07274811d29",
    "compare-056-long-lanes+long-files+renames+reordered": "0091b362c5eb9e56",
    "compare-066-long-lanes+dense+long-tasks": "4c2b889ce35be570",
    "compare-076-caps+renames+reordered": "a41d529a3bdc92a4",
    "compare-084-long-lanes+dense+renames+reordered": "11a943e95c129826",
    "compare-116-full-span+reordered": "220c74a15a690248",
    "compare-136-long-files+long-tasks+full-span+renames+reordered": "757b752a147d732f",
    "compare-156-long-lanes+dense+caps+reordered": "30769b26e9adb8e9",
    "compare-196-full-span+long-tasks+renames": "4e39e3fef0739eb1",
    "compare-216-template": "0fa0e07274811d29",
    "compare-236-long-lanes": "30c1e43866008549",
    "compare-256-caps+renames": "5b69261bbd9f58f7",
    "compare-282-long-lanes+dense+full-span+renames": "a056ccdc8009646e",
    "compare-296-full-span": "ed86ab00834e2189",
    "compare-316-long-files": "42881f861c4dcc4a",
    "s1-data-date-3-1": "9687897ed6411749",
    "s1-data-date-3-10": "9687897ed6411749",
    "s2-floor": "4a9417f3c58a878a",
    "s3-k-2-of-3-on-the-first-day-timeline": "2dbe93b77c3a2d6e",
    "s3-k-2-of-3-on-the-first-day-compare": "bd2a67f955061ad1",
    "s3-k-1-of-3-on-the-first-day-timeline": "af937e78eb52fb15",
    "s3-k-1-of-3-on-the-first-day-compare": "80d46e5724817e0b",
    "s3-k-2-of-4-on-the-first-day-timeline": "4e1ee2bf0ae08121",
    "s3-k-2-of-4-on-the-first-day-compare": "b226e51f0bb012e8",
    "s3-k-2-of-3-a-day-past-the-first-day-timeline": "af937e78eb52fb15",
    "s3-k-2-of-3-a-day-past-the-first-day-compare": "80d46e5724817e0b",
    "s3-k-2-of-6-rounds-down-a-day-past-the-first-day-timeline": "4f80b8dab8209268",
    "s3-k-2-of-6-rounds-down-a-day-past-the-first-day-compare": "a2f9707f6b6ce00b",
    "s4-before-the-window-timeline": "57d24ade1541767b",
    "s4-before-the-window-compare": "b27e5964d1e83174",
    "s4-inside-the-window-timeline": "57d24ade1541767b",
    "s4-inside-the-window-compare": "b27e5964d1e83174",
    "s4-past-the-window-timeline": "57d24ade1541767b",
    "s4-past-the-window-compare": "b27e5964d1e83174",
    "s5-complete-relocated": "2c4be4ef6e0d63a3",
    "s7-extras": "96c4f1c907d58665",
    "s8-extras-no-date-runs-timeline": "7ab8fdc423e2928c",
    "s8-extras-no-date-runs-compare": "6c67eae5daec04ca",
    "c1-shaded-pair": "0f13b595e3e2d81f",
    "c2-change": "a35dce84d6a64716",
    "c2-negative": "8055d5a12623bb2a",
    "c2-two-day-lengths": "772b1082a661c342",
    "c2-show-off": "5f54d225707aeb29",
    "c2-target-unflagged": "3fc0f6eb1b724757",
    "c2-target-255": "78ff9cdd2920e216",
    "c2-target-1000": "1c241e58b4fcbbc5",
    "timeline-A00-tall-stack-39": "03598c5279d29ebe",
    "timeline-A01-tall-stack-40": "ce0ba85759863fae",
    "compare-A00-tall-stack-40": "a6ca8c690cf9af52",
    "timeline-A17-far-row-base": "fe46ea7faa6db5ec",
    "timeline-A19-far-row-plus-one-inside": "e6b9851cad3b6a2d",
    "timeline-A20-years-40": "8f686a43f4defbc6",
    "timeline-A21-years-60": "e952488857bebb38",
    "timeline-A22-years-90": "2d61b66ef4fb541d",
    "compare-A05-years-40": "677d2e76e844bbbe",
    "compare-A06-years-60": "3d4d813c77e811e5",
    "timeline-A23-links-cross-45": "8ac3afed66daee83",
    "compare-A07-links-cross-45": "bb7b6fa8837816a2",
    "compare-A08-log-one-lane-160": "a90fba01e764fb27",
    "compare-A12-log-none": "22c73cfb70ecd939",
    "compare-A13-log-fits": "ba628c941be7d386",
    "compare-A14-log-new-and-removed": "3a980ba7441e0bba",
    "timeline-A26-limits-widest": "8a76386598760d8c",
    "timeline-A27-limits-words": "76255f0183b7a115",
    "compare-A17-limits-widest": "3c17b5cb967f0709",
    "compare-A18-limits-words": "309a7c4e3f951226",
    "timeline-A28-years-44": "7cd1c23aa4de432d",
    "compare-A19-years-38": "6fc97f742458386f",
    "schedule-30-tasks-1-lanes-0-extras": "52df84d1335fda8f",
    "schedule-30-tasks-1-lanes-2-extras": "6ca6cd09f16ea5c1",
    "schedule-30-tasks-1-lanes-6-extras": "073bfb6c034dce71",
    "schedule-30-tasks-3-lanes-0-extras": "6a45b18e28bdb10e",
    "schedule-30-tasks-3-lanes-2-extras": "855c4b8351ae6e42",
    "schedule-30-tasks-3-lanes-6-extras": "6fa0ba4f2bd0b4b7",
    "schedule-30-tasks-8-lanes-0-extras": "261f378af3cdc0ae",
    "schedule-30-tasks-8-lanes-2-extras": "6308605e973537df",
    "schedule-30-tasks-8-lanes-6-extras": "32382289d8d3e295",
    "schedule-120-tasks-1-lanes-0-extras": "c3df43e3be73b7bf",
    "schedule-120-tasks-1-lanes-2-extras": "dd397aec709df028",
    "schedule-120-tasks-1-lanes-6-extras": "33062f8757fb4794",
    "schedule-120-tasks-3-lanes-0-extras": "215aea194bae243b",
    "schedule-120-tasks-3-lanes-2-extras": "4e4ca1617b6e1d14",
    "schedule-120-tasks-3-lanes-6-extras": "b41e63d6e4ccf354",
    "schedule-120-tasks-8-lanes-2-extras": "48f10c74c3e75d7a",
    "schedule-compare-30-tasks": "f517f003d301d2d4",
    "schedule-compare-120-tasks": "28a94fb7ed8888e4",
    "schedule-measured-54-in-6": "18f87eec00d02866",
}
NOTED_ITEM12 = ("51e48858934f09a5", "e2a2ef7ca8004a9f")


#: A Timeline whose DOCUMENT carries a note ("finish before start"): the sample's Timeline lists
#: carry none (``scratch/Pb/probes/q5.py``: 186 one-slide cases with document notes, all Compare),
#: so without it a studio that dropped a list's notes would pass (ATK-Pb-07's M5 survived) —
#: H's digest printed by ``q6.py`` on an H copy.
NOTED_ROWS = (
    su.HEAD6,
    ("", 1, "Kickoff", "01/04/2027", "01/20/2027", ""),
    ("Build", 2, "Frame", "03/10/2027", "02/01/2027", ""),
    ("Build", 3, "Fit out", "03/01/2027", "04/15/2027", ""),
)
#: RE-PINNED for LODESTAR 2.6 with the two dicts above (was 09f7d9dfdf301b49, H's): the DATA
#: drawer's Timeline table ends with "Schedule" now.
NOTED_H_DIGEST = "d643ae77f0443577"
#: compare-030's 4.6-pt sentence, which H's "Read with an assumption" opened with (its deck draws
#: it at 5.0 pt and says nothing of a size: P2).
COMPARE_030_DENSE = (
    "Dense comparison: 95 items across 9 swimlanes — labels reduced to 4.6 pt to fit one slide."
)
#: The rail's export words: H's, and the words true at every K (R-31; the operator may reword).
H_FINE = (
    "Every export carries the slide — its lists, dates, logic links and risks — so dropping it on "
    "“Restore a slide” brings the slide back. Print makes a page for paper; a PDF saved from the "
    "Print dialog cannot be restored."
)
NEW_FINE = (
    "Every export carries every slide — their lists, dates, logic links and risks — so dropping it "
    "on “Restore a slide” brings the slides back. Print makes a page for each slide in Microsoft "
    "Edge or Google Chrome (another browser prints one page that says it cannot mark every page); "
    "a PDF saved from the Print dialog cannot be restored."
)
# MOVED BY NAME (lane P, R-169; R-100 Q6 — a sentence the guard makes false is corrected in the
# change, R-97): "a page for each slide" is true only where the guard lifts. Was:
#     "… brings the slides back. Print makes a page for each slide; a PDF saved "
#     "from the Print dialog cannot be restored."
#: The driving-slack section's last sentence (a pair of schedules' rail): H's, which said the
#: slide draws no driving slack, and stage D2e's (ruling 15; the operator may reword).
H_SLACK = (
    "The two switches are kept with the slide and its exports; the slide itself does not draw "
    "driving slack yet."
)
NEW_SLACK = (
    "The two switches are kept with the slides and their exports; while driving slack is shown "
    "and both slots hold a schedule, a task that has a CURRENT value carries it after its label "
    "on its slide (DS, in working days) — the target task marked as the target, any other with "
    "PRIOR's value and the change when the change is shown and PRIOR has a value."
)


#: LODESTAR 2.7 (item 2) moves the Compare DATA drawer BY NAME, and nothing else of the state:
#: a pair with a list in it gains one caption sentence (nothing to trace), and a pair of
#: schedules gains a caption clause and two columns ending both drawer tables. ``_as_h`` undoes
#: exactly those, so the census still holds every other byte to H.
_NOTHING_TRACED = html.escape(f". {NOT_SCHEDULES}")
_TRACED_CLAUSE = html.escape(
    "; then, for a slipped task, the Unique IDs of the predecessors that pushed it — or why none "
    "did"
)
_PUSH_HEADS = "".join(f"<th>{html.escape(h)}</th>" for h in PUSH_HEADERS)


def _without_item_2(main: str, ident: str) -> str:
    """``main`` with item 2's drawer moves undone — each asserted present where it belongs."""
    if "<caption>Compared" not in main:  # no Compare drawer: nothing of item 2's
        assert _NOTHING_TRACED not in main and _PUSH_HEADS not in main, ident
        return main
    if _PUSH_HEADS not in main:  # a pair with a list in it
        assert main.count(_NOTHING_TRACED) == 1, ident
        return main.replace(_NOTHING_TRACED, "")
    assert main.count(_TRACED_CLAUSE) == 1 and main.count(_PUSH_HEADS) == 2, ident
    main = main.replace(_TRACED_CLAUSE, "")
    parts = main.split("<table")
    for at, part in enumerate(parts):
        if _PUSH_HEADS in part:
            part = part.replace(_PUSH_HEADS, "")
            part = re.sub(r"(?:<td[^>]*>(?:(?!</td>).)*</td>){2}</tr>", "</tr>", part, flags=re.S)
            colspan = re.search(r"<td colspan=(\d+)>", part)
            if colspan is not None:  # the empty change log's one cell spans the two columns too
                wide = int(colspan.group(1))
                part = part.replace(f"<td colspan={wide}>", f"<td colspan={wide - 2}>", 1)
            parts[at] = part
    return "<table".join(parts)


def _digest(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[
        :16
    ]


def _studio_state(st: Any, page: str, today: dt.date, regions: bool = True) -> dict[str, Any]:
    return studio.studio_state(st, History(), page, today, today, regions=regions)


def _page(dc: dp.DeckCase) -> str:
    return "compare" if dc.kind == "compare" else "timeline"


def _deck(st: Any, page: str, today: dt.date) -> eng.Deck:
    seam = page_compare.onepager_compare_deck if page == "compare" else page_timeline.onepager_deck
    deck = seam(st, today, today)
    assert deck is not None
    return deck


def _page_json(page: str, lay: Any) -> dict[str, Any]:
    return compare_layout_json(lay) if page == "compare" else eng.layout_json(lay)


def _sample() -> list[dp.DeckCase]:
    return [
        dc
        for i, dc in enumerate(dp.deck_cases())
        if dc.family in ("d2b", "schedule", "deck23")
        or i % 20 == 0
        or dc.ident.startswith(dp.AT_THE_FLOOR_2_8_1)
    ]


def _as_h(state: dict[str, Any], ident: str) -> dict[str, Any]:
    """The state with the moves this stage NAMES undone — anything else that moved stays moved."""
    out = dict(state)
    for key in PAGES_KEYS:
        out.pop(key)
    # stage D2e's two moves (R-43): the ``source`` key — a string wherever there is a slide — and
    # the driving-slack section's last sentence, on the rail of a pair of schedules only
    assert isinstance(out.pop("source"), str), ident
    regions = dict(out["regions"])
    new_slack = html.escape(NEW_SLACK)
    assert H_SLACK not in regions["rail"] and html.escape(H_SLACK) not in regions["rail"], ident
    assert regions["rail"].count(new_slack) == regions["rail"].count("id=lsSlack"), ident
    regions["rail"] = regions["rail"].replace(new_slack, html.escape(H_SLACK))
    assert regions["rail"].count(NEW_FINE) == 1, ident
    regions["rail"] = regions["rail"].replace(NEW_FINE, H_FINE)
    regions["main"] = _without_item_2(regions["main"], ident)
    out["regions"] = regions
    if ident.startswith(dp.AT_THE_FLOOR_2_8_1):
        out.pop("layout")
    if ident.startswith("compare-030"):
        notices = [dict(n) for n in out["notices"]]
        (assumed,) = [n for n in notices if n["key"] == "assumed"]
        assumed["items"] = [COMPARE_030_DENSE, *assumed["items"]]
        out["notices"] = notices
        first = f"<li>{studio._e(assumed['items'][1])}</li>"
        assert regions["main"].count(first) == 1
        regions["main"] = regions["main"].replace(
            first, f"<li>{studio._e(COMPARE_030_DENSE)}</li>{first}"
        )
    return _as_2_6(out, ident)


#: LODESTAR 2.7, build 2 — the moves it NAMES on the studio's state, undone by :func:`_as_2_6`:
#: item 10's control words (2.6's first) and debt A's notice of a bar in progress with no Stop.
ITEM10_WORDS = (
    ("Add a field</label>", "Add an Excel column</label>"),
    ("Add a field…</option>", "Add an Excel column…</option>"),
    (">Add field</span>", ">Add column</span>"),
    # the lead's item-10 wording of the six-field line (A188, 2026-12-20), named like the rest
    ("Six fields are shown — remove", "Six Excel columns are added — remove"),
)
NO_STOP_REASON = "in progress, the file records no Stop date"
#: LODESTAR 2.7, build 2, item 9 — the "Add another schedule" drop zone, the one control item 9
#: adds to a ONE-FILE Timeline's studio (every other byte of it is held to 2.6's here).
ITEM9_ADD = re.compile(r"<form class=ls-drop id=lsDropAdd .*?</form>", re.S)
_UNSHADED_HTML = re.compile(
    r'<div class="aismat-caveat aismat-caveat--warn" role=alert data-notice="unshaded">.*?'
    r"</ul></div></div></div>",
    re.S,
)


#: LODESTAR 2.8 (build 3, item 11): the swimlane colours' form, either page's.
ITEM11_COLOURS = re.compile(
    r'<form action="/onepager(?:-compare)?/colours" method=post class=ls-form id=lsColours>'
    r".*?</form>",
    re.S,
)


#: LODESTAR 2.8 (build 3, item 8): the "Added by hand" section, the Timeline's only (its forms
#: add, list, remove and switch the mark of the items added by hand).
ITEM8_HAND = re.compile(r"<section class=ls-sec id=lsHand>.*?</section>", re.S)


def _as_2_6(state: dict[str, Any], ident: str) -> dict[str, Any]:
    """The state with build 2's NAMED moves undone — anything else that moved stays moved: the
    rail's "Add another schedule" drop zone taken off (item 9's one new control on a one-file
    Timeline: :data:`ITEM9_ADD`), the
    rail's "Add an Excel column" control read back as 2.6's "Add a field" (item 10's words), and
    the "Bars drawn without shading" notice taken off where it names ONLY bars in progress with
    no Stop (debt A: 2.6 said nothing of them). Item 10's LABELS are not undone: a slide whose
    labels lost their fields is pinned as 2.7 draws it (``H_DIGESTS``' item-10 entries)."""
    out = dict(state)
    regions = dict(out["regions"])
    for old, new in ITEM10_WORDS:
        assert regions["rail"].count(old) == 0, (ident, old)
        regions["rail"] = regions["rail"].replace(new, old)
    # item 9's ONE new control, named and taken off: "Add another schedule" — its drop zone, on
    # the rail of a Timeline schedule whose swimlane field and include flag are chosen (2.6 had
    # none). At most one, and only on the Timeline
    added = ITEM9_ADD.findall(regions["rail"])
    assert len(added) <= 1 and (not added or out["page"] == "timeline"), ident
    regions["rail"] = ITEM9_ADD.sub("", regions["rail"])
    # LODESTAR 2.8 (build 3, item 11): the swimlane colours' form, a NEW rail control on every
    # slide — named and taken off; with no colour chosen nothing else of the state moves
    colours = ITEM11_COLOURS.findall(regions["rail"])
    assert len(colours) == 1, ident
    regions["rail"] = ITEM11_COLOURS.sub("", regions["rail"])
    # LODESTAR 2.8 (build 3, item 8): the "Added by hand" section, a NEW rail section on every
    # Timeline (none on Compare) — named and taken off; with no hand item nothing else moves
    hand = ITEM8_HAND.findall(regions["rail"])
    assert len(hand) == (1 if out["page"] == "timeline" else 0), ident
    regions["rail"] = ITEM8_HAND.sub("", regions["rail"])
    notices = [n for n in out["notices"] if n["key"] == "unshaded"]
    if notices and all(item.endswith(NO_STOP_REASON) for item in notices[0]["items"]):
        out["notices"] = [n for n in out["notices"] if n["key"] != "unshaded"]
        assert len(_UNSHADED_HTML.findall(regions["main"])) == 1, ident
        regions["main"] = _UNSHADED_HTML.sub("", regions["main"])
    out["regions"] = regions
    return out


@pytest.mark.usefixtures("as_2_8_1")
def test_a_fitting_list_is_the_old_studio_plus_three_keys() -> None:
    """Every one-slide case of the sample: the three pages keys are there, LAST before the
    regions, and ``null``; with the moves stages Pb and D2e name undone (``_as_h``: the three
    keys, D2e's fourth — ``source`` — and the two reworded sentences; LODESTAR 2.7 build 2's
    named moves, ``_as_2_6``; and LODESTAR 2.7 item 2's (the Compare drawer's sentence or push
    columns: ``_without_item_2``) the state is H's, digest for digest — so no other byte moved,
    but the item-10 layouts pinned as 2.7 draws them (``H_DIGESTS``' note). The five
    ``AT_THE_FLOOR`` lists by name: their ``layout`` is the deck's page 1 (5.0 pt), which is NOT
    H's slide. Red at H: the three keys are
    missing; red on 7c0fed12 (before D2e): ``KeyError: 'source'``."""
    seen, wrong = set(), []
    for dc in _sample():
        st, today, page = dp.session(dc), dp.today(dc), _page(dc)
        deck = _deck(st, page, today)
        if len(deck.pages) != 1:
            continue
        seen.add(dc.ident)
        state = _studio_state(st, page, today)
        if list(state)[-4:] != [*PAGES_KEYS, "regions"] or any(
            state[k] is not None for k in PAGES_KEYS
        ):
            wrong.append((dc.ident, "pages keys", list(state)[-4:]))
            continue
        if dc.ident.startswith(dp.AT_THE_FLOOR_2_8_1):
            old = dp.old_layout(dc)
            assert state["layout"] == _page_json(page, deck.pages[0]), dc.ident
            assert state["layout"] != _page_json(page, old), dc.ident
        # PAGE RE-HOMED (LODESTAR 2.8, item 12): was ``_digest(_as_h(state, dc.ident))`` against
        # ``H_DIGESTS`` / ``H_DIGESTS_NO_LAYOUT`` — the rail, now re-homed, was part of it
        rest, controls = item12_split(state)
        got = (_digest(rest), _digest(controls))
        want = (ITEM12_REST[dc.ident], ITEM12_CONTROLS[dc.ident])
        if got != want:
            wrong.append((dc.ident, got, want))
    noted = _studio_state(su._list(NOTED_ROWS, "noted.xlsx"), "timeline", dt.date(2027, 5, 1))
    rest, controls = item12_split(noted)
    if any(noted.get(k, 0) is not None for k in PAGES_KEYS):
        wrong.append(("noted", "pages keys", list(noted)[-4:]))
    elif (_digest(rest), _digest(controls)) != NOTED_ITEM12:  # was _as_h vs NOTED_H_DIGEST
        wrong.append(("noted", (_digest(rest), _digest(controls)), NOTED_ITEM12))
    assert wrong == [], wrong
    assert seen == set(ITEM12_REST) == set(ITEM12_CONTROLS)
    assert seen == set(H_DIGESTS) | set(H_DIGESTS_NO_LAYOUT), sorted(
        seen ^ (set(H_DIGESTS) | set(H_DIGESTS_NO_LAYOUT))
    )


# ── a list past one slide ─────────────────────────────────────────────────────────────────────


def _case(ident: str) -> dp.DeckCase:
    family = dp.schedule_family() if ident.startswith("schedule-") else dp.deck_cases()
    return next(dc for dc in family if dc.ident == ident)


def _k_case(which: str) -> tuple[Any, str, dt.date, list[str], str]:
    """``(session, page, data date, the names the case draws, its K-slides sentence)`` — the names
    from the DOCUMENT (the list's items, the pair's compared rows), never from a layout."""
    if which == "timeline":
        st, page, today = dx._cap(), "timeline", dx.TODAY
    elif which == "compare":
        st, page, today = dx._cap_pair(), "compare", dx.TODAY
    else:
        # LEAD NOTE (anti-weakening, ADR-0564): the schedule witness was
        # ``schedule-120-tasks-3-lanes-6-extras`` (4 slides on 2.6), which LODESTAR 2.7's item
        # 10 (no extras on a label) draws on ONE slide; re-pointed to the 300-task schedule of
        # ONE swimlane and six fields, which still pages (5 slides; 8 on 2.6), its swimlane
        # continued (the 3-swimlane one pages in 3 but continues none — this test needs one)
        dc = _case(
            "schedule-300-tasks-1-lanes-6-extras"
            if which == "schedule"
            else "c3-ssi-compare-window"
        )
        st, page, today = dp.session(dc), _page(dc), dp.today(dc)
    if page == "compare":
        cdoc = page_compare.onepager_compare_view(st)[0]
        assert cdoc is not None
        names = [r.name for r in cdoc.rows]
    else:
        view = page_timeline.onepager_view(st)[0]
        assert view is not None
        names = [i.name for i in view.items]
    return st, page, today, names, which


#: The deck's sentence, typed (``reports.onepager.slides_note``'s words) per case and K.
SENTENCE = {
    "timeline": "This list needs {k} slides so that its labels stay readable (at least 5.0 pt): "
    "every row of the list is drawn once.",
    "compare": "This comparison needs {k} slides so that its labels stay readable (at least "
    "5.0 pt): every compared row is drawn once.",
    "schedule": "This schedule needs {k} slides so that its labels stay readable (at least "
    "5.0 pt): every flagged task is drawn once.",
    # RE-PINNED BY NAME (SRC-FIX, lead ruling R-195: E-12-F4 — under a date window the sentence
    # says only the rows the window keeps are drawn; a LEAD NOTE). The old pin, kept:
    #   "ssi-window": "This comparison needs {k} slides so that its labels stay readable (at least "
    #   "5.0 pt): every compared task is drawn once.",
    "ssi-window": "This comparison needs {k} slides so that its labels stay readable (at least "
    "5.0 pt): every compared task not wholly outside the date window is drawn once.",
}
#: K per case, as the deck draws it (P1 / the q2 probe at H): typed.
K_OF = {"timeline": 3, "compare": 3, "schedule": 5, "ssi-window": 30}


def _drawn_names(state: dict[str, Any]) -> list[str]:
    return [p["name"] for lay in state["pages"] for p in lay["items"] if p["kind"] == "item"]


@pytest.mark.parametrize("which", ["timeline", "compare", "schedule", "ssi-window"])
def test_a_k_slide_list_shows_every_page_and_leaves_nothing_off(which: str) -> None:
    st, page, today, names, _ = _k_case(which)
    deck = _deck(st, page, today)
    k = K_OF[which]
    assert len(deck.pages) == k
    state = _studio_state(st, page, today)
    assert list(state)[-4:] == [*PAGES_KEYS, "regions"]
    assert len(state["pages"]) == k and state["layout"] == state["pages"][0]
    assert state["pages"] == [_page_json(page, p) for p in deck.pages]
    assert state["continued"] == [list(c) for c in deck.continued]
    assert state["more"] == [list(m) for m in deck.more]
    assert any(state["continued"]) or which == "ssi-window", state["continued"]
    # every item of the document once, over the pages — nothing left off any of them
    assert Counter(_drawn_names(state)) == Counter(names)
    assert all(lay["left_off"] == [] for lay in state["pages"])
    keys = [n["key"] for n in state["notices"]]
    assert "left-off" not in keys, keys
    text = json.dumps(state, ensure_ascii=False)
    assert "does not fit one slide" not in text and "left off the slide —" not in text
    (assumed,) = [n for n in state["notices"] if n["key"] == "assumed"]
    assert assumed["items"][0] == SENTENCE[which].format(k=k), assumed["items"][:1]
    assert all(
        lay["subtitle"].endswith(f" · slide {n} of {k}") for n, lay in enumerate(state["pages"], 1)
    ), [p["subtitle"][-20:] for p in state["pages"]]
    if which == "compare":
        # R-35 (LEAD-RULINGS-A178): each part of the swimlane split over the slides draws a
        # CHANGE SUMMARY counting its WHOLE swimlane — today's behaviour, pinned; stage E decides
        # the disclosure (no page or studio sentence says it after G4)
        parts = [
            sm["lines"]
            for n, lay in enumerate(state["pages"])
            for sm in lay["summaries"]
            if sm["lane"] in {*state["continued"][n], *state["more"][n]}
        ]
        assert len(parts) == k and all(p == parts[0] for p in parts), parts
        assert parts[0] == ["unchanged 130 · no slip"], parts[0]


def test_mutation_a_state_of_the_old_slide_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    """MUTATION: the studio handed the OLD one-page slide as a one-page deck (H's seam) — the
    same reads name it: no pages, and the slide leaves 15 rows off."""

    def old(st: Any, today: dt.date, made: dt.date | None = None) -> eng.Deck | None:
        lay = page_timeline.onepager_layout(st, today, made)
        return None if lay is None else eng.Deck((lay,), (lay.row_h, lay.label_pt), ((),), ((),))

    monkeypatch.setattr(studio, "onepager_deck", old)
    st, page, today, names, _ = _k_case("timeline")
    state = _studio_state(st, page, today, regions=False)
    assert state["pages"] is None and len(state["layout"]["left_off"]) == 15
    assert Counter(p["name"] for p in state["layout"]["items"]) != Counter(names)


# ── the headline and the HUD count the deck (ZF-09, R-27) — NUMBERS ────────────────────────────


def _hud(state: dict[str, Any]) -> dict[str, str]:
    return {h["label"]: h["value"] for h in state["hud"]}


def test_the_headline_and_the_hud_count_the_deck() -> None:
    """timeline-006: 38 swimlanes over its 2 slides (page 1 draws 20; H said 35 "on one slide");
    the 130-row list: "on 3 slides", its line "exports the 3 slides"; the SSI window (R-27's
    record): 816 swimlanes on 29 slides (H said 39)."""
    dc = _case("timeline-006-many-lanes")
    st, today = dp.session(dc), dp.today(dc)
    deck = _deck(st, "timeline", today)
    assert len(deck.pages) == 2 and len(deck.pages[0].lanes) == 20 and eng.deck_lanes(deck) == 38
    state = _studio_state(st, "timeline", today, regions=False)
    assert state["takeaway"].startswith(
        "38 swimlanes, 29 milestones and 40 activities on 2 slides — "
    ), state["takeaway"]
    assert _hud(state)["SWIMLANES"] == "38"
    cap = _studio_state(dx._cap(), "timeline", dx.TODAY, regions=False)
    assert (
        cap["takeaway"]
        == "1 swimlanes, 0 milestones and 130 activities on 3 slides — 2027 to 2027."
    )
    assert "⤓ POWERPOINT exports the 3 slides as native, editable shapes." in cap["sub"]
    t3 = _case("t3-ssi-timeline-window")
    st, today = dp.session(t3), dp.today(t3)
    ssi = _studio_state(st, "timeline", today, regions=False)
    assert ssi["takeaway"].startswith(
        "816 swimlanes, 86 milestones and 783 activities on 29 slides — "
    ), ssi["takeaway"]
    assert _hud(ssi)["SWIMLANES"] == "816"


@pytest.mark.parametrize(
    ("case", "milestones", "activities", "slides"),
    [
        ("timeline-006-many-lanes", "29", "40", 2),
        ("cap130", "0", "130", 3),
        ("t3-ssi-timeline-window", "86", "783", 29),
    ],
    ids=["two-slides", "three-slides", "a-date-window-over-29-slides"],
)
def test_the_hud_counts_milestones_and_activities_of_the_deck_it_draws(
    case: str, milestones: str, activities: str, slides: int
) -> None:
    """E-12-F2 (NUMBERS): the HUD's ACTIVITIES and MILESTONES are the counts of the rows the deck
    DRAWS — over K >= 2 slides, and under a date window (``t3``: 86 milestones and 783 activities
    on 29 slides, R-27's record; the window leaves other rows off). Before this the HUD's other
    two cells were read only at K = 1, so a count taken from the unwindowed list, or one that is
    off by a constant at K >= 2, passed every test. The expected counts are typed (the headline's
    own words in the test above), and each cell is also held against the headline's numbers read
    out of the same state."""
    if case == "cap130":
        st, today = dx._cap(), dx.TODAY
    else:
        dc = _case(case)
        st, today = dp.session(dc), dp.today(dc)
    state = _studio_state(st, "timeline", today, regions=False)
    assert len(state["pages"]) == slides
    hud = _hud(state)
    assert (hud["MILESTONES"], hud["ACTIVITIES"]) == (milestones, activities), hud
    said = re.match(r"(\d+) swimlanes, (\d+) milestones and (\d+) activities on", state["takeaway"])
    assert said is not None, state["takeaway"]
    assert (said.group(2), said.group(3)) == (hud["MILESTONES"], hud["ACTIVITIES"])


# ── logic links over the deck (R-29) — NUMBERS ────────────────────────────────────────────────


def _compare_links(links: tuple[tuple[int, int], ...]) -> LodestarState:
    st = dx._cap_pair()
    key_of = {row: key for key, _label, row in page_compare.linkable_rows(st)}
    for a, b in links:
        dx.act.edit_links(st, "compare", "add", key_of[a + 2], key_of[b + 2], "FS")
        assert not st.onepager_compare_links_is_error, (a, b)
    return st


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_links_are_drawn_and_counted_over_the_deck(page: str) -> None:
    """The 130-row list with three FS links (Row 000→128 across slides 1 and 3; 000→001 on slide
    1; 125→128 on slide 3): two are drawn, ONE on no slide — "1 of 3", never "2 of 3" (its two
    end-notes) — and the rail says "drawn" twice, "not drawn" once."""
    st = dx._cap(links=dx._LINKS) if page == "timeline" else _compare_links(dx._LINKS)
    deck = _deck(st, page, dx.TODAY)
    assert len(deck.pages) == 3
    state = _studio_state(st, page, dx.TODAY)
    assert [ln["drawn"] for ln in state["links"]] == [False, True, True]
    (notice,) = [n for n in state["notices"] if n["key"] == "links"]
    assert notice["title"] == "Logic links not drawn — 1 of 3", notice["title"]
    assert notice["items"] == eng.deck_link_notes(deck) and len(notice["items"]) == 2
    assert [re.search(r"is on slide (\d)\.$", n).group(1) for n in notice["items"]] == ["3", "1"]
    rail = state["regions"]["bar"]  # PAGE RE-HOMED (item 12): Edit ▸ Logic links. Was: ["rail"]
    assert re.findall(r'class="ls-link-state( is-off)?">(drawn|not drawn)<', rail) == [
        (" is-off", "not drawn"),
        ("", "drawn"),
        ("", "drawn"),
    ]


# ── the preview, the boot page, LAW 1 ─────────────────────────────────────────────────────────


def _live(st: Any) -> sa.Live:
    holder = LodestarState(onepager_today=None)
    for name in (
        "onepager",
        "onepager_prior",
        "onepager_current",
        "onepager_links",
        "onepager_compare_links",
        "onepager_today",
        "onepager_title",
    ):
        setattr(holder, name, getattr(st, name))
    return sa._start(holder)


def test_the_preview_answers_the_deck() -> None:
    """``/api/preview`` on the 130-row list: ``pages`` (K = 3) with ``layout`` its page 1, each
    page at the proposed data date — and the session itself untouched; a list that fits one slide:
    the three keys ``null``."""
    live = _live(dx._cap())
    try:
        before = (live.state.onepager_today, len(live.state.history.past))
        got = sa._call(live, "preview", page="timeline", today="2027-02-15")
        assert len(got["pages"]) == 3 and got["layout"] == got["pages"][0]
        assert {p["today_iso"] for p in got["pages"]} == {"2027-02-15"}
        assert got["continued"] == [[], [0], [0]] and got["more"] == [[0], [0], []]
        assert (live.state.onepager_today, len(live.state.history.past)) == before
    finally:
        sa._stop(live)
    live = sa._start()
    try:
        sa._call(live, "example", page="timeline")
        got = sa._call(live, "preview", page="timeline", today="2027-02-15")
        assert got["layout"] is not None and [got[k] for k in PAGES_KEYS] == [None, None, None]
    finally:
        sa._stop(live)


def _boot(html: str) -> dict[str, Any]:
    m = re.search(r'<script type="application/json" id=lsState>(.*?)</script>', html, re.S)
    assert m is not None
    return dict(json.loads(m.group(1)))


def test_the_boot_page_carries_no_pages() -> None:
    """The 130-row list: the page's boot block keeps ``continued`` / ``more`` and carries no
    ``pages`` (R-28: the page's weight bound); ``/api/state`` carries all three."""
    live = _live(dx._cap())
    try:
        page = request(live.port, "GET", "/onepager")
        boot = _boot(page.body.decode())
        assert "pages" not in boot and boot["continued"] == [[], [0], [0]], list(boot)[-4:]
        got = sa._state(live, "timeline")
        assert len(got["pages"]) == 3 and got["continued"] == boot["continued"]
    finally:
        sa._stop(live)


def _forms(text: str) -> set[str]:
    """``text`` as any sink could write it: raw, JSON-escaped (either way), HTML-escaped, and with
    its ``<`` as the boot block's ``\\u003c``."""
    return {
        text,
        json.dumps(text)[1:-1],
        json.dumps(text, ensure_ascii=False)[1:-1],
        html.escape(text),
        json.dumps(text)[1:-1].replace("<", "\\u003c"),
    }


@pytest.mark.parametrize(
    # LEAD NOTE (anti-weakening, ADR-0564): the witnesses were the 120-task schedule of 3
    # swimlanes and 2 fields and the 120-task pair (2 and 3 slides on 2.6), which LODESTAR 2.7's
    # item 10 (no extras on a label) draws on ONE slide each; re-pointed to cases that still page
    # with fields selected: the 120-task schedule of 8 swimlanes and 6 fields (2 slides) and the
    # 300-task pair (3)
    "ident",
    ["schedule-120-tasks-8-lanes-6-extras", "schedule-compare-300-tasks"],
)
def test_law_1_the_pages_carry_data_only(ident: str) -> None:
    """LAW 1 on every sink the pages reach — ``/api/state``, the HTML, ``/api/preview`` and a
    studio call's answer: the swimlane and the SELECTED field that hold the five marks carry them
    as JSON string values only (no ``<b>`` outside a JSON string, no element made by the data);
    the UNSELECTED field's sentinel reaches no byte; a page holds no key beyond the layout's."""
    dc = _case(ident)
    page = _page(dc)
    st = dp.session(dc)
    live = _live(st)
    try:
        today = sa.TODAY
        deck = _deck(live.state, page, today)
        assert len(deck.pages) >= 2, ident
        keys = set(_page_json(page, deck.pages[0]))
        sinks = {
            "state": request(live.port, "GET", f"/api/state?page={page}").body,
            "html": request(
                live.port, "GET", "/onepager-compare" if page == "compare" else "/onepager"
            ).body,
            "preview": request(
                live.port,
                "POST",
                "/api/preview",
                body=json.dumps({"page": page, "today": "2026-06-01"}).encode(),
                headers=[sa.JSON_CT],
            ).body,
            "call": request(
                live.port,
                "POST",
                "/api/title",
                body=json.dumps({"page": page, "title": "LAW 1"}).encode(),
                headers=[sa.JSON_CT],
            ).body,
        }
        for where, raw in sinks.items():
            text = raw.decode("utf-8")
            # (each fact computed first: a failing ``in`` over a 300 KB answer is not diffed)
            leaked = [f for f in _forms(dp.SENTINEL) if f in text]
            assert leaked == [], where
            if where == "html":
                # the boot block holds data only: no element made by the marks
                made = "<b>'s" in text
                assert not made, where
                continue
            data = json.loads(text)
            pages = data["pages"]
            assert pages and all(set(p) == keys for p in pages), where
            marks = json.dumps(pages, ensure_ascii=False).count(json.dumps(dp.MARKS)[1:-1])
            assert marks > 0, where
    finally:
        sa._stop(live)
