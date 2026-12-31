import json, sys, re, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


def update(source, verified=(), destination=None):
    with zipfile.ZipFile(source) as z:
        book = ET.fromstring(z.read("xl/workbook.xml"))
        sheet = next(s for s in book.findall(".//{*}sheet") if s.get("name") == "Tracker")
        rid = next(v for k, v in sheet.attrib.items() if k.endswith("}id"))
        rel = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        target = next(r.get("Target") for r in rel if r.get("Id") == rid)
        name = target.lstrip("/") if target.startswith("/") else "xl/" + target
        xml = z.read(name).decode("utf8")
        strings = (
            ["".join(x.itertext()) for x in ET.fromstring(z.read("xl/sharedStrings.xml"))]
            if "xl/sharedStrings.xml" in z.namelist()
            else []
        )

        def value(c):
            if c is None:
                return ""
            raw = c.findtext("{*}v", "")
            if c.get("t") == "s":
                return strings[int(raw)]
            if c.get("t") == "inlineStr":
                return "".join(c.find("{*}is").itertext())
            return raw

        pending = []
        rows = ET.fromstring(xml).findall(".//{*}sheetData/{*}row")
        for row in rows:
            n = int(row.get("r"))
            cells = {c.get("r"): c for c in row.findall("{*}c")}
            date, url, flag = [value(cells.get(k + str(n))).strip() for k in "ABC"]
            if n == 1:
                if [date, url, flag] != ["Date", "PDF link", "Processed"]:
                    raise ValueError("Header mismatch")
                continue
            if not url or flag.upper() in ("1", "TRUE"):
                continue
            ref = "C" + str(n)
            if flag.upper() not in ("", "FALSE", "0") or (
                ref in cells and cells[ref].find("{*}f") is not None
            ):
                print("Review flag", ref, file=sys.stderr)
                continue
            pending.append([n, date, url])
            if destination is None or url not in verified:
                continue
            if ref in cells:
                pattern = r'<c\b(?=[^>]*\br="' + ref + r'")([^>]*?)(?:/>|>.*?</c>)'

                def replace(m):
                    attrs = re.sub(r'\s+t="[^"]*"', "", m[1])
                    return "<c" + attrs + ' t="b"><v>1</v></c>'

                xml, count = re.subn(pattern, replace, xml, flags=re.S)
            else:
                pattern = r'(<c\b(?=[^>]*\br="B' + str(n) + r'")[^>]*>.*?</c>)'
                xml, count = re.subn(
                    pattern,
                    lambda m: m[0] + '<c r="' + ref + '" t="b"><v>1</v></c>',
                    xml,
                    flags=re.S,
                )
            if count != 1:
                raise ValueError("Use targeted workbook edit for " + ref)
        if not rows or rows[0].get("r") != "1":
            raise ValueError("Missing headers")
        if destination:
            with zipfile.ZipFile(destination, "x") as out:
                for item in z.infolist():
                    out.writestr(item, xml.encode() if item.filename == name else z.read(item))
        return pending


if __name__ == "__main__":
    if len(sys.argv) == 2:
        print(json.dumps(update(sys.argv[1])))
    elif len(sys.argv) == 4:
        urls = json.loads(Path(sys.argv[2]).read_text())
        if not isinstance(urls, list) or not all(isinstance(x, str) for x in urls):
            raise ValueError("Expected URL list")
        update(sys.argv[1], urls, sys.argv[3])
        print(json.dumps(update(sys.argv[3])))
    else:
        raise SystemExit("tracker.py latest.xlsx [verified.json updated.xlsx]")
