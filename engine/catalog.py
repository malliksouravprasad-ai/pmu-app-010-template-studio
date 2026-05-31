"""Catalog generator and ZIP packager for APP-010."""
import io
import json
import zipfile
from pathlib import Path
from typing import List

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

from .template_model import TYPE_ICONS

_HDR_FILL = PatternFill("solid", fgColor="1F3864")
_HDR_FONT = Font(color="FFFFFF", bold=True, size=10)
_LIGHT    = PatternFill("solid", fgColor="D9E1F2")
_BOLD     = Font(bold=True)

_TYPE_FILLS = {
    "excel":  "C6EFCE",
    "word":   "BDD7EE",
    "ppt":    "FFEB9C",
    "form":   "D9D9D9",
    "survey": "FFE0CC",
    "other":  "F2F2F2",
}


def _hdr(ws, row, labels):
    for i, lbl in enumerate(labels):
        c = ws.cell(row=row, column=i + 1, value=lbl)
        c.fill = _HDR_FILL; c.font = _HDR_FONT
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _auto_width(ws, min_w=12, max_w=50):
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        max_len = max((len(str(c.value or "")) for c in col), default=min_w)
        ws.column_dimensions[letter].width = min(max_w, max(min_w, max_len + 2))


def generate_catalog(templates: List[dict]) -> tuple:
    """Generate a formatted catalog.xlsx from the template list. Returns (buf,)."""
    wb = Workbook()
    del wb["Sheet"]

    # Summary sheet
    ws0 = wb.create_sheet("Catalog", 0)
    ws0["A1"].value = "PMU Template Library Catalog"
    ws0["A1"].font  = Font(size=16, bold=True, color="1F3864")
    ws0.row_dimensions[1].height = 32
    ws0.cell(row=2, column=1,
             value=f"Total templates: {len(templates)}  "
             f"|  Generated: {pd.Timestamp.now().strftime('%d %b %Y %H:%M')}").font = \
        Font(italic=True, color="595959")

    if not templates:
        ws0.cell(row=4, column=1,
                 value="No templates registered yet. Use the Register or Create pages.").font = \
            Font(italic=True, color="595959")
    else:
        headers = ["#", "Name", "Type", "App / Owner", "Description",
                   "Tags", "Registered", "File Exists?"]
        _hdr(ws0, 4, headers)
        ws0.row_dimensions[4].height = 24

        for ri, t in enumerate(templates, start=5):
            path_exists = Path(t.get("path", "")).exists()
            type_ = t.get("type", "other")
            fill_hex = _TYPE_FILLS.get(type_, "F2F2F2")
            sf = PatternFill("solid", fgColor=fill_hex)

            ws0.cell(row=ri, column=1, value=ri - 4)
            ws0.cell(row=ri, column=2, value=t.get("name", "")).font = _BOLD
            ws0.cell(row=ri, column=3,
                     value=f"{TYPE_ICONS.get(type_, '')} {type_}").fill = sf
            ws0.cell(row=ri, column=4, value=t.get("app_id", ""))
            ws0.cell(row=ri, column=5, value=t.get("description", ""))
            ws0.cell(row=ri, column=6, value=", ".join(t.get("tags", [])))
            ws0.cell(row=ri, column=7, value=t.get("registered", ""))
            exists_cell = ws0.cell(row=ri, column=8,
                                   value="Yes" if path_exists else "File missing")
            if not path_exists:
                exists_cell.fill = PatternFill("solid", fgColor="FFC7CE")
                exists_cell.font = Font(color="9C0006")
            else:
                exists_cell.fill = PatternFill("solid", fgColor="C6EFCE")

            if ri % 2 == 0:
                for ci in [1, 4, 5, 6, 7]:
                    ws0.cell(row=ri, column=ci).fill = _LIGHT

    ws0.freeze_panes = "A5"
    _auto_width(ws0)

    # Type summary sheet
    ws1 = wb.create_sheet("By Type")
    ws1["A1"].value = "Templates by Type"
    ws1["A1"].font  = Font(size=13, bold=True, color="1F3864")
    type_counts: dict = {}
    for t in templates:
        tp = t.get("type", "other")
        type_counts[tp] = type_counts.get(tp, 0) + 1
    _hdr(ws1, 3, ["Type", "Count"])
    for ri, (tp, count) in enumerate(sorted(type_counts.items()), start=4):
        ws1.cell(row=ri, column=1,
                 value=f"{TYPE_ICONS.get(tp, '')} {tp}").fill = \
            PatternFill("solid", fgColor=_TYPE_FILLS.get(tp, "F2F2F2"))
        ws1.cell(row=ri, column=2, value=count)
    _auto_width(ws1)

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf


def create_zip_package(selected_templates: List[dict]) -> tuple:
    """Package selected templates into a ZIP. Returns (filename, buf)."""
    buf = io.BytesIO()
    present = [t for t in selected_templates if Path(t.get("path", "")).exists()]
    missing = [t for t in selected_templates if not Path(t.get("path", "")).exists()]

    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for t in present:
            p = Path(t["path"])
            zf.write(p, f"templates/{p.name}")

        # Catalog JSON
        zf.writestr("template_catalog.json",
                    json.dumps(selected_templates, indent=2, ensure_ascii=False))

        # Catalog CSV
        if selected_templates:
            df = pd.DataFrame(selected_templates)
            zf.writestr("template_catalog.csv", df.to_csv(index=False))

        # README
        readme = (
            "PMU Template Package\n"
            "====================\n\n"
            f"Templates included: {len(present)}\n"
            f"Templates missing (not included): {len(missing)}\n\n"
            "Files:\n"
        )
        for t in present:
            readme += f"  - templates/{Path(t['path']).name}  ({t.get('type','')})\n"
        if missing:
            readme += "\nMissing templates (file not found):\n"
            for t in missing:
                readme += f"  - {t.get('name','')} [{t.get('path','')}]\n"
        zf.writestr("README.txt", readme)

    buf.seek(0)
    return "PMU_Template_Package.zip", buf
