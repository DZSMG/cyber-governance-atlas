"""Minimal .xlsx writer and reader (standard library only; openpyxl is not installed on this machine).

write_xlsx(path, sheets): sheets is a list of dicts with
    name, rows (list of lists; first row = header), widths (optional list of column widths),
    hidden (optional set of column indexes to hide; needs widths covering them),
    freeze (bool, freeze the header row), validations (optional list of (column_index, [choices])),
    wrap (optional set of column indexes to wrap).
read_xlsx(path, sheet_name) -> list of lists of strings. Handles inline strings (as written here) and the shared
strings Excel uses after the file is edited and saved.
"""
from __future__ import annotations

import re
import zipfile
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_BAD = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
MAX_CELL = 32767


def col_letter(i: int) -> str:
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def _cell(ref, v, style):
    if v is None or (isinstance(v, float) and v != v):
        return ""
    if isinstance(v, bool):
        v = "TRUE" if v else "FALSE"
    if isinstance(v, (int, float)):
        return f'<c r="{ref}" s="{style}"><v>{v}</v></c>'
    t = _BAD.sub("", str(v))[:MAX_CELL]
    return f'<c r="{ref}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{escape(t)}</t></is></c>'


def _sheet_xml(sh):
    rows, wrap = sh["rows"], sh.get("wrap", set())
    out = [f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="{NS}">']
    if sh.get("freeze", True):
        out.append('<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" '
                   'state="frozen"/></sheetView></sheetViews>')
    if sh.get("widths"):
        hidden = sh.get("hidden", set())
        hid = ' hidden="1"'
        out.append("<cols>" + "".join(f'<col min="{i + 1}" max="{i + 1}" width="{w}" customWidth="1"'
                                      f'{hid if i in hidden else ""}/>'
                                      for i, w in enumerate(sh["widths"])) + "</cols>")
    out.append("<sheetData>")
    for r, row in enumerate(rows, 1):
        cells = "".join(_cell(f"{col_letter(c)}{r}", v, 1 if r == 1 else (2 if c in wrap else 0))
                        for c, v in enumerate(row))
        out.append(f'<row r="{r}">{cells}</row>')
    out.append("</sheetData>")
    n, ncol = len(rows), max((len(r) for r in rows), default=1)
    if n > 1:
        out.append(f'<autoFilter ref="A1:{col_letter(ncol - 1)}{n}"/>')
    vals = sh.get("validations") or []
    if vals and n > 1:
        out.append(f'<dataValidations count="{len(vals)}">')
        for c, choices in vals:
            L = col_letter(c)
            out.append(f'<dataValidation type="list" allowBlank="1" showErrorMessage="1" sqref="{L}2:{L}{n}">'
                       f'<formula1>"{escape(",".join(choices))}"</formula1></dataValidation>')
        out.append("</dataValidations>")
    out.append("</worksheet>")
    return "".join(out)


STYLES = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="{NS}">'
          '<fonts count="2"><font><sz val="10"/><name val="Calibri"/></font><font><b/><sz val="10"/><name val="Calibri"/></font></fonts>'
          '<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
          '<fill><patternFill patternType="solid"><fgColor rgb="FFE8E8E8"/></patternFill></fill></fills>'
          '<borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs>'
          '<cellXfs count="3"><xf fontId="0" applyAlignment="1"><alignment vertical="top"/></xf>'
          '<xf fontId="1" fillId="2" applyFont="1" applyFill="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>'
          '<xf fontId="0" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf></cellXfs></styleSheet>')


def _filter_names(sheets):
    """Excel expects a hidden _FilterDatabase name for every sheet with an autoFilter."""
    names = []
    for i, s in enumerate(sheets):
        rows = s["rows"]
        if len(rows) > 1:
            ncol = max(len(r) for r in rows)
            names.append(f'<definedName name="_xlnm._FilterDatabase" localSheetId="{i}" hidden="1">'
                         f"'{escape(s['name'][:31])}'!$A$1:${col_letter(ncol - 1)}${len(rows)}</definedName>")
    return f"<definedNames>{''.join(names)}</definedNames>" if names else ""


def write_xlsx(path, sheets):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="xml" ContentType="application/xml"/>'
                   '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
                   '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
                   + "".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-'
                             f'officedocument.spreadsheetml.worksheet+xml"/>' for i in range(1, len(sheets) + 1))
                   + "</Types>")
        z.writestr("_rels/.rels",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
                   'officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr("xl/workbook.xml",
                   f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="{NS}" '
                   'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
                   + "".join(f'<sheet name="{escape(s["name"][:31])}" sheetId="{i}" r:id="rId{i}"/>'
                             for i, s in enumerate(sheets, 1)) + "</sheets>" + _filter_names(sheets) + "</workbook>")
        z.writestr("xl/_rels/workbook.xml.rels",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   + "".join(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                             f'relationships/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in range(1, len(sheets) + 1))
                   + f'<Relationship Id="rId{len(sheets) + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                     'relationships/styles" Target="styles.xml"/></Relationships>')
        z.writestr("xl/styles.xml", STYLES)
        for i, s in enumerate(sheets, 1):
            z.writestr(f"xl/worksheets/sheet{i}.xml", _sheet_xml(s))


def _col_index(ref):
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0):
        n = n * 26 + ord(ch) - 64
    return n - 1


def read_xlsx(path, sheet_name):
    q = lambda t: f"{{{NS}}}{t}"
    with zipfile.ZipFile(path) as z:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        rid = next(s.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
                   for s in wb.iter(q("sheet")) if s.get("name") == sheet_name)
        target = next(r.get("Target") for r in rels if r.get("Id") == rid).lstrip("/")
        target = target if target.startswith("xl/") else "xl/" + target
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(q("si")):
                shared.append("".join(t.text or "" for t in si.iter(q("t"))))
        rows = []
        for row in ET.fromstring(z.read(target)).iter(q("row")):
            vals = {}
            for c in row.iter(q("c")):
                t, v = c.get("t"), c.find(q("v"))
                if t == "inlineStr":
                    val = "".join(x.text or "" for x in c.iter(q("t")))
                elif t == "s" and v is not None:
                    val = shared[int(v.text)]
                elif t == "b" and v is not None:
                    val = "TRUE" if v.text == "1" else "FALSE"
                else:
                    val = v.text if v is not None and v.text is not None else ""
                vals[_col_index(c.get("r"))] = val
            rows.append([vals.get(i, "") for i in range(max(vals) + 1)] if vals else [])
        return rows
