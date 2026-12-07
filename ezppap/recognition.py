"""Conservative template recognition. Candidates are not approved mappings."""
import hashlib
import json
import re
import unicodedata
from io import BytesIO
from zipfile import ZipFile
from openpyxl import load_workbook
from openpyxl.cell.cell import MergedCell

ALIASES = {
    "part_number": ("part number", "part no", "part #", "customer part number"),
    "part_name": ("part name", "part description", "description"),
    "revision": ("revision", "drawing revision", "engineering revision", "rev"),
    "supplier": ("supplier name", "supplier", "organization name"),
    "supplier_code": ("supplier code", "supplier number", "vendor code"),
    "drawing_number": ("drawing number", "drawing no"),
    "submission_reason": ("reason for submission", "submission reason"),
    "submission_level": ("submission level", "ppap level"),
    "purchase_order": ("purchase order", "po number", "po no"),
}
def normalize(value):
    return re.sub(r"[^a-z0-9#]+", " ", unicodedata.normalize("NFKC", str(value)).lower()).strip()

LOOKUP = {normalize(alias): role for role, aliases in ALIASES.items() for alias in aliases}

def validate_zip(data):
    if len(data) > 30_000_000:
        raise ValueError("Workbook exceeds 30 MB.")
    with ZipFile(BytesIO(data)) as z:
        infos = z.infolist()
        if len(infos) > 5000 or sum(x.file_size for x in infos) > 150_000_000:
            raise ValueError("Workbook archive exceeds processing budget.")
        names = z.namelist()
        if len(names) != len(set(names)) or any(x.flag_bits & 1 for x in infos):
            raise ValueError("Duplicate or encrypted archive member.")
        if any(n.startswith("_xmlsignatures/") for n in names):
            raise ValueError("Digitally signed package requires qualified export adapter.")
        if "xl/workbook.xml" not in names:
            raise ValueError("Not a supported Excel OOXML workbook.")

def inspect(data):
    validate_zip(data)
    book = load_workbook(BytesIO(data), data_only=False, keep_links=False)
    layout, candidates, sheets, writable = [], [], [], {}
    try:
        if len(book.worksheets) > 150:
            raise ValueError("Too many worksheets.")
        total = 0
        for ws in book.worksheets:
            total += ws.max_row * ws.max_column
            if total > 300_000:
                raise ValueError("Worksheet grid exceeds processing budget.")
            rows, anchors, available = [], [], []
            merged = list(ws.merged_cells.ranges)
            for row in ws.iter_rows():
                for cell in row:
                    if isinstance(cell, MergedCell):
                        continue
                    if cell.value is None:
                        if not ws.protection.sheet:
                            available.append(cell.coordinate)
                        continue
                    value = str(cell.value)
                    rows.append({"cell": cell.coordinate, "value": value[:500]})
                    if cell.data_type == "f":
                        anchors.append((cell.coordinate, "formula", value))
                        continue
                    # All populated literals contribute to strict revision identity.
                    anchors.append((cell.coordinate, cell.data_type, value))
                    if ws.sheet_state != "visible" or ws.protection.sheet:
                        continue
                    role = LOOKUP.get(normalize(value))
                    if not role:
                        continue
                    endcol = cell.column
                    for m in merged:
                        if cell.coordinate in m:
                            endcol = m.max_col
                            break
                    for target, direction in ((ws.cell(cell.row, endcol + 1), "right"),
                                              (ws.cell(cell.row + 1, cell.column), "below")):
                        if isinstance(target, MergedCell) or target.value is not None:
                            continue
                        # Targets outside the inspected grid are not eligible.
                        if target.coordinate not in available and (target.row > ws.max_row or target.column > ws.max_column):
                            continue
                        candidates.append({"role": role, "sheet": ws.title, "cell": target.coordinate,
                                           "label": cell.coordinate, "direction": direction})
            writable[ws.title] = available if ws.sheet_state == "visible" else []
            layout.append({"sheet": ws.title, "state": ws.sheet_state, "protected": bool(ws.protection.sheet),
                           "merged": sorted(str(m) for m in merged), "anchors": anchors,
                           "blank": available, "styles": sorted((c.coordinate,c.style_id) for c in ws._cells.values() if c.has_style)})
            sheets.append({"name": ws.title, "state": ws.sheet_state, "cells": rows[:250]})
    finally:
        book.close()
    candidates = [c for c in candidates if c["cell"] in writable[c["sheet"]]]
    # Different labels may suggest the same target: flag rather than choose.
    counts = {}
    for c in candidates:
        key = (c["sheet"], c["cell"])
        counts[key] = counts.get(key, 0) + 1
    for c in candidates:
        c["ambiguous"] = counts[(c["sheet"], c["cell"])] > 1
    signature = hashlib.sha256(json.dumps(layout, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    return {"fingerprint": signature, "sheets": sheets, "candidates": candidates,
            "writable": writable, "sha256": hashlib.sha256(data).hexdigest()}

def validate_mapping(report, mapping):
    if not isinstance(mapping, list) or not mapping or len(mapping) > 1000:
        raise ValueError("Confirm at least one mapping, maximum 1000.")
    seen = set()
    clean = []
    for item in mapping:
        role, sheet, cell = (item[k] for k in ("role", "sheet", "cell"))
        if role not in ALIASES or cell not in report["writable"].get(sheet, []):
            raise ValueError("Mapping must identify a recognized role and an eligible blank cell.")
        if (sheet, cell) in seen:
            raise ValueError("Duplicate target: review competing mappings.")
        seen.add((sheet, cell))
        clean.append({"role": role, "sheet": sheet, "cell": cell})
    return clean
