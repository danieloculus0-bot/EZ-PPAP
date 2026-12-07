"""Patch only selected blank OOXML worksheet cells, never reserialize the entire workbook."""
from io import BytesIO
from zipfile import ZipFile
from pathlib import PurePosixPath
import posixpath
import re
from lxml import etree
from openpyxl.utils.cell import coordinate_to_tuple
from .recognition import inspect, validate_mapping

NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
def q(tag): return "{%s}%s" % (NS, tag)
def parse(data):
    return etree.fromstring(data, parser=etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False))
def sheet_paths(z):
    root = parse(z.read("xl/workbook.xml"))
    rels = parse(z.read("xl/_rels/workbook.xml.rels"))
    paths = {}
    for rel in rels:
        if rel.get("TargetMode") == "External":
            continue
        target = rel.get("Target", "")
        path = posixpath.normpath(target.lstrip("/") if target.startswith("/") else "xl/" + target)
        if path.startswith("xl/worksheets/") and path in z.namelist():
            paths[rel.get("Id")] = path
    return {s.get("name"): paths[s.get("{%s}id" % REL)] for s in root.findall(".//" + q("sheet")) if s.get("{%s}id" % REL) in paths}

def export(data, expected_hash, mapping, facts):
    report = inspect(data)
    if report["sha256"] != expected_hash:
        raise ValueError("Template changed since inspection.")
    mapping = validate_mapping(report, mapping)
    changes = {}
    for item in mapping:
        fact = facts.get(item["role"])
        if not isinstance(fact, dict) or not str(fact.get("source", "")).strip():
            continue
        value = fact.get("value")
        if not isinstance(value, str) or not value.strip():
            continue
        if len(value) > 32767 or re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", value):
            raise ValueError("Invalid cell text.")
        changes.setdefault(item["sheet"], {})[item["cell"]] = value
    if not changes:
        raise ValueError("No mapped, sourced values to export.")
    out = BytesIO()
    with ZipFile(BytesIO(data)) as src, ZipFile(out, "w") as dst:
        paths = sheet_paths(src)
        if not set(changes) <= set(paths):
            raise ValueError("Unsupported worksheet relationship.")
        patches = {paths[s]: edits for s, edits in changes.items()}
        dst.comment = src.comment
        for info in src.infolist():
            payload = src.read(info.filename)
            if info.filename in patches:
                root = parse(payload)
                sd = root.find(q("sheetData"))
                if sd is None or root.find(q("sheetProtection")) is not None:
                    raise ValueError("Unsupported or protected worksheet.")
                for address, value in patches[info.filename].items():
                    rownum, colnum = coordinate_to_tuple(address)
                    row = next((r for r in sd.findall(q("row")) if r.get("r") == str(rownum)), None)
                    if row is None:
                        row = etree.Element(q("row"), r=str(rownum))
                        later = next((r for r in sd.findall(q("row")) if int(r.get("r")) > rownum), None)
                        sd.insert(sd.index(later), row) if later is not None else sd.append(row)
                    cell = next((c for c in row.findall(q("c")) if c.get("r") == address), None)
                    if cell is None:
                        cell = etree.Element(q("c"), r=address)
                        later = next((c for c in row.findall(q("c")) if coordinate_to_tuple(c.get("r"))[1] > colnum), None)
                        row.insert(row.index(later), cell) if later is not None else row.append(cell)
                    if len(cell) or cell.get("t") not in (None, "n", "inlineStr"):
                        raise ValueError("Target is not a supported empty XML cell: " + address)
                    cell.set("t", "inlineStr")
                    text = etree.SubElement(etree.SubElement(cell, q("is")), q("t"))
                    text.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
                    text.text = value
                payload = etree.tostring(root, encoding="UTF-8", xml_declaration=True)
            dst.writestr(info, payload)
    return out.getvalue()
