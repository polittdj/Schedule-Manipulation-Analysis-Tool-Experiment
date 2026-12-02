"""The parts that got past the readers' old XML guard, in every form expat decodes (ADR-0548).

``reports/xlsx_read`` and ``reports/pptx_read`` refused a part whose BYTES contained
``<!DOCTYPE`` or ``<!ENTITY``. expat reads CHARACTERS: in UTF-16 each letter of the keyword sits
beside a NUL byte, so the byte test passed the part and expat declared and expanded the entity
(red first, 2026-12-02, ``main`` @ ``78685917``: both readers, every UTF-16 form below). The same
test refused a CDATA section or a comment that only SPELLED the keyword.

These builders are the oracle both readers' test modules share. Nothing here is read off the
modules under test: the forms are the codecs' own output, the declarations are typed literals.
"""

from __future__ import annotations

import codecs
import xml.etree.ElementTree as ET
from collections.abc import Callable
from typing import Any

#: What the attack's entity says. On the unfixed readers this text reached the tree.
EXPANDED = "EXPANDED BY THE ENTITY"

#: The words the old byte test looked for, spelled where they declare nothing.
SPELLED = '<!DOCTYPE x [<!ENTITY e "v">]>'

#: Encodings a part may declare that expat cannot use — one of each kind measured to escape the
#: unfixed readers raw: a name no codec has (``LookupError``), a multi-byte codec (``ValueError``)
#: and a codec that is not a text encoding at all (``LookupError``).
UNUSABLE_ENCODINGS = ("no-such-codec", "shift_jis", "base64")


def declaration(encoding: str) -> str:
    return f'<?xml version="1.0" encoding="{encoding}"?>'


def _utf16(order: str, bom: bytes, declared: bool) -> Callable[[str], bytes]:
    def encode(body: str) -> bytes:
        text = (declaration("UTF-16") if declared else "") + body
        return bom + text.encode(order)

    return encode


#: ``form -> body -> bytes``. ``body`` is a part WITHOUT an XML declaration; each form writes the
#: declaration its bytes need (or none). UTF-8 with and without a byte-order mark; UTF-16 in
#: either byte order, with a mark and without one; and UTF-16 with no mark AND no declaration,
#: which expat still recognises from the first two bytes (``<`` and a NUL).
FORMS: dict[str, Callable[[str], bytes]] = {
    "utf-8": lambda body: (declaration("UTF-8") + body).encode("utf-8"),
    "utf-8 with BOM": lambda body: codecs.BOM_UTF8 + (declaration("UTF-8") + body).encode(),
    "utf-16-le no BOM": _utf16("utf-16-le", b"", declared=True),
    "utf-16-be no BOM": _utf16("utf-16-be", b"", declared=True),
    "utf-16-le with BOM": _utf16("utf-16-le", codecs.BOM_UTF16_LE, declared=True),
    "utf-16-be with BOM": _utf16("utf-16-be", codecs.BOM_UTF16_BE, declared=True),
    "utf-16-le no BOM no declaration": _utf16("utf-16-le", b"", declared=False),
    "utf-16-be no BOM no declaration": _utf16("utf-16-be", b"", declared=False),
}


def dtd(root: str) -> str:
    """A document type that declares one internal entity, ``&e;``, whose text is EXPANDED."""
    return f'<!DOCTYPE {root} [<!ENTITY e "{EXPANDED}">]>'


def laughs_dtd(root: str) -> str:
    """The billion laughs: ``&lol9;`` is ten ``&lol8;``, ..., down to ``lol0`` = "lol" — a
    thousand million copies of the word from one reference, for any parser that expands it."""
    levels = ['<!ENTITY lol0 "lol">']
    levels += [f'<!ENTITY lol{i} "{f"&lol{i - 1};" * 10}">' for i in range(1, 10)]
    return f"<!DOCTYPE {root} [{''.join(levels)}]>"


_REAL_TREE_BUILDER = ET.TreeBuilder


class SpyBuilder:
    """Stands in for ``ET.TreeBuilder`` and records every call that would build a tree — the
    seam a test patches to see what reached the builder before a refusal. It sees only the
    builder a reader constructs itself: ``ET.fromstring`` (the parser before ADR-0548) built
    inside C, where no spy reaches, so on that code it is the refusal's NAME that goes red."""

    def __init__(self) -> None:
        self.calls: list[str] = []
        self._real = _REAL_TREE_BUILDER()

    def start(self, tag: str, attrs: dict[str, str]) -> Any:
        self.calls.append(f"start {tag}")
        return self._real.start(tag, attrs)

    def end(self, tag: str) -> Any:
        self.calls.append(f"end {tag}")
        return self._real.end(tag)

    def data(self, text: str) -> None:
        self.calls.append("data")
        self._real.data(text)

    def close(self) -> ET.Element:
        self.calls.append("close")
        return self._real.close()


def spy_on_tree_builders(built: list[SpyBuilder]) -> Callable[[], SpyBuilder]:
    """A ``TreeBuilder`` factory that appends every builder it makes to ``built``."""

    def make() -> SpyBuilder:
        spy = SpyBuilder()
        built.append(spy)
        return spy

    return make
