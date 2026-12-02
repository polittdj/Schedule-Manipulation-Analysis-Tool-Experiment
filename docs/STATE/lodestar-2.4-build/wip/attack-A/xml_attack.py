"""Stage V attack 5: XML and size hardening of read_mspdi. Each input is timed; the message is
checked for content (a canary string placed in the document must never appear in a message)."""
from __future__ import annotations

import sys
import time

sys.path.insert(0, "/tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/1eaa49fa-a386-5323-a882-02cf8bd1bf72/scratchpad/build/V")
from mk import project, task  # noqa: E402

from schedule_forensics.reports import schedule_read as R  # noqa: E402

CANARY = "ZQXCANARY7781"
BODY = ('<Project xmlns="http://schemas.microsoft.com/project"><Name>' + CANARY + "</Name><StartDate>2026-03-02T08:00:00</StartDate>"
        "<Tasks><Task><UID>1</UID><Name>" + CANARY + " &x;</Name><Start>2026-03-02T08:00:00</Start><Finish>2026-03-02T17:00:00</Finish></Task></Tasks></Project>")
PLAIN = BODY.replace(" &x;", "")


def doc(decl_enc: str | None, dtd: str, body: str = BODY) -> str:
    d = "" if decl_enc is None else f'<?xml version="1.0" encoding="{decl_enc}"?>'
    return d + dtd + body


DTD_INTERNAL = f'<!DOCTYPE Project [<!ENTITY x "{CANARY}-expanded">]>'
DTD_BOMB = ('<!DOCTYPE Project [<!ENTITY a "aaaaaaaaaa">' + "".join(
    f'<!ENTITY {chr(98 + i)} "&{chr(97 + i)};&{chr(97 + i)};&{chr(97 + i)};&{chr(97 + i)};&{chr(97 + i)};&{chr(97 + i)};&{chr(97 + i)};&{chr(97 + i)};&{chr(97 + i)};&{chr(97 + i)};">' for i in range(9)) + '<!ENTITY x "&j;">]>')
DTD_EXTERNAL = '<!DOCTYPE Project [<!ENTITY x SYSTEM "file:///etc/passwd">]>'
DTD_PARAM = '<!DOCTYPE Project [<!ENTITY % p SYSTEM "http://127.0.0.1:9/x.dtd"> %p; <!ENTITY x "y">]>'
DTD_EMPTY = "<!DOCTYPE Project>"
DTD_SYSTEM = '<!DOCTYPE Project SYSTEM "http://127.0.0.1:9/p.dtd">'
DTD_PUBLIC = '<!DOCTYPE Project PUBLIC "-//X//Y//EN" "p.dtd">'

inputs: list[tuple[str, bytes, str]] = []  # name, bytes, expectation: 'refuse' | 'read'


def add(name: str, data: bytes, expect: str = "refuse") -> None:
    inputs.append((name, data, expect))


for dname, dtd in (("internal entity", DTD_INTERNAL), ("entity bomb 10^10", DTD_BOMB), ("external SYSTEM entity", DTD_EXTERNAL),
                   ("parameter entity", DTD_PARAM), ("empty DOCTYPE", DTD_EMPTY), ("DOCTYPE SYSTEM", DTD_SYSTEM), ("DOCTYPE PUBLIC", DTD_PUBLIC)):
    body = BODY if "entity" in dname or "bomb" in dname else PLAIN
    add(f"{dname} | UTF-8 no decl", doc(None, dtd, body).encode("utf-8"))
    add(f"{dname} | UTF-8 decl", doc("UTF-8", dtd, body).encode("utf-8"))
    add(f"{dname} | UTF-8 BOM", b"\xef\xbb\xbf" + doc("UTF-8", dtd, body).encode("utf-8"))
    add(f"{dname} | UTF-16 LE BOM", b"\xff\xfe" + doc("UTF-16", dtd, body).encode("utf-16-le"))
    add(f"{dname} | UTF-16 BE BOM", b"\xfe\xff" + doc("UTF-16", dtd, body).encode("utf-16-be"))
    add(f"{dname} | UTF-16 LE no BOM (decl)", doc("UTF-16LE", dtd, body).encode("utf-16-le"))
    add(f"{dname} | UTF-16 BE no BOM (decl)", doc("UTF-16BE", dtd, body).encode("utf-16-be"))
    add(f"{dname} | UTF-16 LE no BOM no decl", doc(None, dtd, body).encode("utf-16-le"))
    add(f"{dname} | UTF-16 BE no BOM no decl", doc(None, dtd, body).encode("utf-16-be"))
    add(f"{dname} | UTF-32 LE BOM", b"\xff\xfe\x00\x00" + doc("UTF-32", dtd, body).encode("utf-32-le"))
    add(f"{dname} | UTF-32 BE no BOM", doc("UTF-32BE", dtd, body).encode("utf-32-be"))
    add(f"{dname} | latin-1 decl", doc("ISO-8859-1", dtd, body).encode("latin-1"))
    add(f"{dname} | cp1252 decl", doc("windows-1252", dtd, body).encode("cp1252"))
    add(f"{dname} | utf-7 decl (ascii-armoured DOCTYPE)", (('<?xml version="1.0" encoding="UTF-7"?>').encode() + (dtd + body).encode("utf-7")))
    add(f"{dname} | lowercase/space variant", doc(None, dtd.replace("<!DOCTYPE Project", "<!DOCTYPE\n\tProject"), body).encode("utf-8"))
    add(f"{dname} | after comment+PI", doc(None, "<!-- c --><?pi x?>" + dtd, body).encode("utf-8"))

# encodings WITHOUT a DTD: read or refused, but never a crash
add("clean UTF-8", PLAIN.encode("utf-8"), "read")
add("clean UTF-16 LE BOM", b"\xff\xfe" + doc("UTF-16", "", PLAIN).encode("utf-16-le"), "read")
add("clean UTF-16 BE no BOM decl", doc("UTF-16BE", "", PLAIN).encode("utf-16-be"), "read")
add("clean UTF-32 LE BOM", b"\xff\xfe\x00\x00" + doc("UTF-32", "", PLAIN).encode("utf-32-le"), "any")
add("clean latin-1", doc("ISO-8859-1", "", PLAIN).encode("latin-1"), "read")
add("clean cp037 (EBCDIC) decl", doc("cp037", "", PLAIN).encode("cp037"), "any")
add("unknown encoding name", doc("x-nonesuch-9", "", PLAIN).encode("utf-8"), "refuse")
add("undefined entity, no DTD", BODY.encode("utf-8"), "refuse")
add("empty", b"", "refuse")
add("whitespace only", b"   \n  ", "refuse")
add("OLE2 magic", b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 512, "refuse")
add("zip magic", b"PK\x03\x04" + b"\0" * 512, "refuse")
add("truncated document", PLAIN.encode()[: len(PLAIN) // 2], "refuse")
add("root not Project", b"<Proj><StartDate>2026-03-02T08:00:00</StartDate></Proj>", "refuse")
add("root Project in a FOREIGN namespace", b'<Project xmlns="urn:not-ms-project"><StartDate>2026-03-02T08:00:00</StartDate></Project>', "any")
add("no StartDate", b"<Project><Tasks/></Project>", "refuse")
add("task with no UID", ("<Project><StartDate>2026-03-02T08:00:00</StartDate><Tasks><Task><Name>" + CANARY + "</Name></Task></Tasks></Project>").encode(), "refuse")
add("duplicate UIDs", project([task(1, name=CANARY), task(1, name=CANARY)]).encode(), "refuse")
add("NUL bytes in text", PLAIN.replace(CANARY, CANARY + "\x00").encode(), "refuse")
# size and shape
big_attr = ('<Project xmlns="http://schemas.microsoft.com/project" junk="' + "A" * (30 * 1024 * 1024) + '"><StartDate>2026-03-02T08:00:00</StartDate></Project>').encode()
add("30 MB attribute", big_attr, "read")
big_text = ("<Project><StartDate>2026-03-02T08:00:00</StartDate><Title>" + "B" * (40 * 1024 * 1024) + "</Title></Project>").encode()
add("40 MB text node", big_text, "read")
deep_n = 200_000
add(f"{deep_n} nested elements", ("<Project><StartDate>2026-03-02T08:00:00</StartDate>" + "<a>" * deep_n + "</a>" * deep_n + "</Project>").encode(), "any")
deep_n2 = 3_000_000
add(f"{deep_n2} nested elements (21 MB)", ("<Project><StartDate>2026-03-02T08:00:00</StartDate>" + "<a>" * deep_n2 + "</a>" * deep_n2 + "</Project>").encode(), "any")
many = "<Project><StartDate>2026-03-02T08:00:00</StartDate><Tasks>" + "".join(f"<Task><UID>{i}</UID></Task>" for i in range(400_000)) + "</Tasks></Project>"
add("400,000 minimal tasks", many.encode(), "read")
head = b"<Project><StartDate>2026-03-02T08:00:00</StartDate><!--"
tail = b"--></Project>"
cap = R.MAX_SCHEDULE_BYTES
add("exactly the cap (64 MB)", head + b"c" * (cap - len(head) - len(tail)) + tail, "read")
add("cap + 1 byte", head + b"c" * (cap - len(head) - len(tail) + 1) + tail, "refuse")
add("cap + 1 byte of garbage (no parse)", b"\x00" * (cap + 1), "refuse")

bad = 0
slow = 0
for name, data, expect in inputs:
    t0 = time.perf_counter()
    try:
        sch = R.read_mspdi(data, "x.xml")
        outcome, msg = "read", f"tasks={len(sch.tasks)} name0={(sch.tasks[0].name if sch.tasks else '')[:40]!r} title={sch.title[:20]!r}"
    except R.ScheduleError as exc:
        outcome, msg = "refuse", str(exc)
    except BaseException as exc:  # noqa: BLE001
        outcome, msg = "CRASH", f"{type(exc).__name__}: {str(exc)[:100]}"
    dt_ = time.perf_counter() - t0
    flags = []
    if outcome == "CRASH" or (expect != "any" and outcome != expect):
        flags.append("UNEXPECTED")
        bad += 1
    if outcome == "refuse" and CANARY in msg:
        flags.append("CONTENT-IN-MESSAGE")
        bad += 1
    if outcome == "read" and "expanded" in msg:
        flags.append("ENTITY-EXPANDED")
        bad += 1
    if dt_ > 2.0:
        flags.append("SLOW")
        slow += 1
    if flags or "-v" in sys.argv or expect == "any" or "DOCTYPE" not in name and "entity" not in name:
        print(f"{dt_:7.3f}s {outcome:6s} [{name}] {' '.join(flags)}\n          {msg[:170]}")
dtd_cases = [i for i in inputs if "|" in i[0]]
print(f"TOTAL inputs={len(inputs)} (DTD/entity x encoding matrix: {len(dtd_cases)}) BAD={bad} SLOW={slow}")
