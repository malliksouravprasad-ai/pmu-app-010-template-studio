"""Blank template generators for APP-010 Template Studio."""
import io
from typing import Tuple

# ── Excel helpers ─────────────────────────────────────────────────────────────
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

_NAVY   = "1F3864"
_WHITE  = "FFFFFF"
_LIGHT  = "D9E1F2"
_GREEN  = "C6EFCE"
_YELLOW = "FFEB9C"
_RED    = "FFC7CE"
_GREY   = "F2F2F2"

_HDR_FILL   = PatternFill("solid", fgColor=_NAVY)
_HDR_FONT   = Font(color=_WHITE, bold=True, size=10)
_TITLE_FONT = Font(size=14, bold=True, color=_NAVY)
_BOLD       = Font(bold=True)
_LIGHT_FILL = PatternFill("solid", fgColor=_LIGHT)
_THIN       = Side(style="thin", color="AAAAAA")
_BORDER     = Border(top=_THIN, bottom=_THIN, left=_THIN, right=_THIN)


def _hdr(ws, row, labels, start_col=1):
    for i, lbl in enumerate(labels):
        c = ws.cell(row=row, column=start_col + i, value=lbl)
        c.fill = _HDR_FILL; c.font = _HDR_FONT; c.border = _BORDER
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _auto_width(ws, min_w=12, max_w=40):
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        max_len = max((len(str(c.value or "")) for c in col), default=min_w)
        ws.column_dimensions[letter].width = min(max_w, max(min_w, max_len + 2))


def _buf(wb) -> io.BytesIO:
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf


# ── ATR Register ──────────────────────────────────────────────────────────────

def create_atr_template() -> Tuple[str, io.BytesIO]:
    wb = Workbook()
    del wb["Sheet"]

    # Cover
    ws0 = wb.create_sheet("Cover", 0)
    ws0.column_dimensions["A"].width = 35
    title = ws0.cell(row=2, column=1, value="ATR REGISTER")
    title.font = Font(size=22, bold=True, color=_WHITE)
    title.fill = PatternFill("solid", fgColor=_NAVY)
    title.alignment = Alignment(horizontal="center", vertical="center")
    ws0.row_dimensions[2].height = 50
    for c in range(2, 8):
        ws0.cell(row=2, column=c).fill = PatternFill("solid", fgColor=_NAVY)
    for label, placeholder, row in [
        ("Programme / Project", "[Programme Name]", 4),
        ("Meeting / Review",    "[Meeting Title & Date]", 5),
        ("Prepared by",         "[Name, Designation]", 6),
        ("Version",             "1.0", 7),
    ]:
        ws0.cell(row=row, column=1, value=label).font = _BOLD
        ws0.cell(row=row, column=2, value=placeholder).font = Font(italic=True, color="595959")
    ws0.cell(row=9, column=1,
             value="Instructions: Update the 'ATR Register' sheet. "
             "Use the Status dropdown. Add remarks in the Remarks column.").font = \
        Font(italic=True, color="595959", size=9)

    # ATR Register sheet
    ws = wb.create_sheet("ATR Register")
    ws["A1"].value = "ATR REGISTER — [Programme Name] — [Meeting/Review Title] — [Date]"
    ws["A1"].font  = Font(size=12, bold=True, color=_NAVY)
    ws.row_dimensions[1].height = 22

    headers = [
        "ATR ID", "Source / Meeting", "Action Point", "Responsible Party",
        "Due Date", "Status", "Completion Date", "Evidence / Remarks", "Updated By",
    ]
    _hdr(ws, 3, headers)
    ws.row_dimensions[3].height = 28

    # Data validation for Status column (col 6)
    dv = DataValidation(
        type="list",
        formula1='"Pending,In Progress,Completed,Overdue,N/A"',
        allow_blank=True,
        showDropDown=False,
        showErrorMessage=True,
        errorTitle="Invalid Status",
        error="Select from: Pending, In Progress, Completed, Overdue, N/A",
    )
    ws.add_data_validation(dv)
    dv.add(f"F4:F2000")

    # 3 sample rows
    samples = [
        ("ATR-001", "[Meeting Name, DD-Mon-YYYY]",
         "[Describe the action point clearly]",
         "[Name, Designation]", "DD-Mon-YYYY", "Pending", "", "", ""),
        ("ATR-002", "[Meeting Name, DD-Mon-YYYY]",
         "[Describe the action point clearly]",
         "[Name, Designation]", "DD-Mon-YYYY", "In Progress", "", "", ""),
        ("ATR-003", "[Meeting Name, DD-Mon-YYYY]",
         "[Describe the action point clearly]",
         "[Name, Designation]", "DD-Mon-YYYY", "Completed", "DD-Mon-YYYY",
         "[Evidence reference or remarks]", ""),
    ]
    status_fills = {
        "Completed": PatternFill("solid", fgColor=_GREEN),
        "In Progress": PatternFill("solid", fgColor=_YELLOW),
        "Pending": PatternFill("solid", fgColor=_GREY),
    }
    for ri, row_data in enumerate(samples, start=4):
        for ci, val in enumerate(row_data, start=1):
            cell = ws.cell(row=ri, column=ci, value=val)
            cell.border = _BORDER
            cell.font = Font(italic=True, color="595959")
            if ri % 2 == 0:
                cell.fill = _LIGHT_FILL
        status_cell = ws.cell(row=ri, column=6)
        sf = status_fills.get(row_data[5])
        if sf:
            status_cell.fill = sf

    ws.freeze_panes = "A4"
    ws.auto_filter.ref = "A3:I3"
    col_widths = [12, 25, 45, 25, 14, 14, 15, 35, 20]
    for ci, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(ci)].width = w

    # Legend
    ws_leg = wb.create_sheet("Legend")
    ws_leg["A1"].value = "Status Legend"
    ws_leg["A1"].font  = _TITLE_FONT
    legend = [("Pending","Not yet started","F2F2F2"),
              ("In Progress","Currently being worked on","FFEB9C"),
              ("Completed","Action fully completed","C6EFCE"),
              ("Overdue","Past due date, not completed","FFC7CE"),
              ("N/A","Not applicable for this entity","D9D9D9")]
    _hdr(ws_leg, 3, ["Status", "Meaning"])
    for i, (status, meaning, hex_) in enumerate(legend, start=4):
        ws_leg.cell(row=i, column=1, value=status).fill = PatternFill("solid", fgColor=hex_)
        ws_leg.cell(row=i, column=2, value=meaning)
    _auto_width(ws_leg)

    return "ATR_Register_Template.xlsx", _buf(wb)


# ── MOM Template (Word) ───────────────────────────────────────────────────────

def create_mom_template() -> Tuple[str, io.BytesIO]:
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    def _cell_bg(cell, hex_c):
        tc = cell._tc; tcPr = tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), hex_c); tcPr.append(shd)

    navy = RGBColor(0x1F, 0x38, 0x64)
    white = RGBColor(0xFF, 0xFF, 0xFF)

    doc = Document()
    for s in doc.sections:
        s.top_margin = Cm(2.5); s.bottom_margin = Cm(2.5)
        s.left_margin = Cm(2.5); s.right_margin = Cm(2.5)

    # Title
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("[PROGRAMME / PROJECT NAME]")
    r.font.size = Pt(14); r.font.bold = True; r.font.color.rgb = navy

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = p2.add_run("MINUTES OF MEETING")
    r2.font.size = Pt(18); r2.font.bold = True; r2.font.color.rgb = navy

    doc.add_paragraph()

    # Meeting details table
    details = [("Date", "[DD Month YYYY]"), ("Time", "[HH:MM AM/PM]"),
               ("Venue", "[Location / Video Conference Link]"),
               ("Chaired by", "[Name, Designation, Organisation]"),
               ("Mode", "[Physical / Virtual / Hybrid]")]
    t_det = doc.add_table(rows=len(details), cols=2)
    t_det.style = "Table Grid"
    for ri, (label, val) in enumerate(details):
        r0 = t_det.rows[ri].cells[0]
        _cell_bg(r0, "1F3864")
        r0.paragraphs[0].add_run(label).font.bold = True
        r0.paragraphs[0].runs[0].font.color.rgb = white
        r0.paragraphs[0].runs[0].font.size = Pt(10)
        r1 = t_det.rows[ri].cells[1]
        r1.paragraphs[0].add_run(val).font.italic = True
        r1.paragraphs[0].runs[0].font.size = Pt(10)
    doc.add_paragraph()

    # Attendees
    doc.add_heading("Attendees", level=1)
    t_att = doc.add_table(rows=4, cols=4)
    t_att.style = "Table Grid"
    for ci, hdr in enumerate(["S.No.", "Name", "Designation", "Organisation"]):
        c = t_att.rows[0].cells[ci]
        _cell_bg(c, "1F3864")
        run = c.paragraphs[0].add_run(hdr)
        run.font.bold = True; run.font.color.rgb = white; run.font.size = Pt(9)
    for ri in range(1, 4):
        for ci in range(4):
            t_att.rows[ri].cells[ci].paragraphs[0].add_run(
                str(ri) if ci == 0 else "").font.size = Pt(9)
    doc.add_paragraph()

    # Agenda
    doc.add_heading("Agenda", level=1)
    t_ag = doc.add_table(rows=4, cols=2)
    t_ag.style = "Table Grid"
    for ci, hdr in enumerate(["S.No.", "Agenda Item"]):
        c = t_ag.rows[0].cells[ci]
        _cell_bg(c, "1F3864")
        run = c.paragraphs[0].add_run(hdr)
        run.font.bold = True; run.font.color.rgb = white; run.font.size = Pt(9)
    for ri in range(1, 4):
        t_ag.rows[ri].cells[0].paragraphs[0].add_run(str(ri)).font.size = Pt(9)
        t_ag.rows[ri].cells[1].paragraphs[0].add_run("[Agenda Item]").font.size = Pt(9)
    doc.add_paragraph()

    # Discussion
    doc.add_heading("Discussion and Decisions", level=1)
    for i in range(1, 4):
        p_d = doc.add_paragraph(style="List Number")
        r_d = p_d.add_run(f"[Agenda Item {i}]: [Discussion summary and decisions taken]")
        r_d.font.size = Pt(10); r_d.font.italic = True
    doc.add_paragraph()

    # Action Points
    doc.add_heading("Action Points", level=1)
    t_ap = doc.add_table(rows=4, cols=5)
    t_ap.style = "Table Grid"
    for ci, hdr in enumerate(["ATR No.", "Action Point", "Responsible Party",
                               "Due Date", "Status"]):
        c = t_ap.rows[0].cells[ci]
        _cell_bg(c, "1F3864")
        run = c.paragraphs[0].add_run(hdr)
        run.font.bold = True; run.font.color.rgb = white; run.font.size = Pt(9)
    for ri in range(1, 4):
        row_vals = [f"ATR-00{ri}", "[Action point description]",
                    "[Name, Designation]", "[DD Month YYYY]", "Pending"]
        for ci, val in enumerate(row_vals):
            t_ap.rows[ri].cells[ci].paragraphs[0].add_run(val).font.size = Pt(9)
    doc.add_paragraph()

    # Next meeting
    doc.add_heading("Next Meeting", level=1)
    p_nx = doc.add_paragraph()
    p_nx.add_run("Date / Time: ").font.bold = True
    p_nx.add_run("[Proposed date and time for next meeting]").font.italic = True

    # Signature
    doc.add_paragraph()
    p_sg = doc.add_paragraph()
    p_sg.add_run("Prepared by: ").font.bold = True
    p_sg.add_run("[Name, Designation, Date]").font.italic = True

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return "MOM_Template.docx", buf


# ── Quarterly Report Template (Word) ─────────────────────────────────────────

def create_report_template() -> Tuple[str, io.BytesIO]:
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    navy = RGBColor(0x1F, 0x38, 0x64)
    doc = Document()
    for s in doc.sections:
        s.top_margin = Cm(2.5); s.bottom_margin = Cm(2.5)
        s.left_margin = Cm(2.5); s.right_margin = Cm(2.5)

    # Cover
    for _ in range(5): doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("[PROGRAMME NAME]")
    r.font.size = Pt(20); r.font.bold = True; r.font.color.rgb = navy

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = p2.add_run("QUARTERLY PROGRESS REPORT")
    r2.font.size = Pt(16); r2.font.bold = True; r2.font.color.rgb = navy

    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r3 = p3.add_run("Quarter: [Q1/Q2/Q3/Q4]  |  Year: [YYYY]")
    r3.font.size = Pt(12); r3.font.italic = True

    for _ in range(3): doc.add_paragraph()
    p4 = doc.add_paragraph()
    p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r4 = p4.add_run("[Organisation Name]  |  [State/Region]")
    r4.font.size = Pt(11)

    doc.add_page_break()

    # Sections
    sections = [
        ("Executive Summary",
         "[Provide a 2-3 paragraph executive summary of the quarter's key achievements, "
         "challenges, and outlook. Highlight the most critical findings for senior leadership.]"),
        ("Key Performance Indicators",
         "[Insert KPI table here showing target vs achievement for all key indicators. "
         "Include coverage %, absolute numbers, and trend vs previous quarter.]"),
        ("Programme Activities",
         "[Describe key activities carried out during the quarter, organised by component or "
         "geography. Include dates, locations, and participation numbers.]"),
        ("Financial Progress",
         "[Summarise expenditure against budget. Include a table with budget head, "
         "sanctioned amount, expenditure to date, balance, and utilisation %.]"),
        ("Challenges and Risks",
         "[List key challenges faced during the quarter and the actions taken to address them. "
         "Include any risks that may affect next quarter's targets.]"),
        ("Way Forward",
         "[Outline planned activities for the next quarter, targets to be achieved, "
         "and specific actions required to stay on track.]"),
    ]
    for title, placeholder in sections:
        doc.add_heading(title, level=1)
        p = doc.add_paragraph(placeholder)
        if p.runs:
            p.runs[0].font.italic = True; p.runs[0].font.color.rgb = RGBColor(0x59, 0x59, 0x59)
        doc.add_paragraph()

    # Annexure
    doc.add_page_break()
    doc.add_heading("Annexure A: District-wise Data", level=1)
    doc.add_paragraph("[Insert district/block-wise data table here.]").runs[0].font.italic = True

    doc.add_heading("Annexure B: Photographs", level=1)
    doc.add_paragraph("[Insert key activity photographs with captions.]").runs[0].font.italic = True

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return "Quarterly_Report_Template.docx", buf


# ── Survey Data Form (Excel) ──────────────────────────────────────────────────

def create_survey_template() -> Tuple[str, io.BytesIO]:
    wb = Workbook()
    del wb["Sheet"]

    # Metadata sheet
    ws_meta = wb.create_sheet("Survey Metadata", 0)
    ws_meta["A1"].value = "SURVEY / DATA COLLECTION FORM"
    ws_meta["A1"].font  = Font(size=14, bold=True, color=_NAVY)
    meta_fields = [
        ("Survey Title",    "[Title of the survey or data collection exercise]"),
        ("Programme",       "[Programme/Project Name]"),
        ("Round / Phase",   "[e.g., Baseline, Midline, Round 1]"),
        ("Reference Period", "[Month/Quarter and Year]"),
        ("Geography",       "[State / District / Block]"),
        ("Enumerator",      "[Name of data collector]"),
        ("Supervisor",      "[Name of supervisor]"),
        ("Date of Survey",  "[DD/MM/YYYY]"),
    ]
    for i, (label, val) in enumerate(meta_fields, start=3):
        ws_meta.cell(row=i, column=1, value=label).font = _BOLD
        ws_meta.cell(row=i, column=2, value=val).font = Font(italic=True, color="595959")
    ws_meta.column_dimensions["A"].width = 22
    ws_meta.column_dimensions["B"].width = 55

    # Response sheet
    ws_resp = wb.create_sheet("Response Data")
    ws_resp["A1"].value = "DATA COLLECTION — RESPONSE SHEET"
    ws_resp["A1"].font  = Font(size=12, bold=True, color=_NAVY)
    ws_resp.cell(row=2, column=1,
                 value="Instructions: One row per respondent/entity. Do not modify headers.").font = \
        Font(italic=True, color="595959", size=9)

    sample_headers = [
        "S.No.", "District", "Block", "School / Village",
        "Respondent Name", "Respondent Type",
        "Q1: [Question Text]", "Q2: [Question Text]", "Q3: [Question Text]",
        "Q4: [Question Text]", "Q5: [Question Text]",
        "Remarks", "Date of Entry",
    ]
    _hdr(ws_resp, 4, sample_headers)
    ws_resp.row_dimensions[4].height = 32
    for ci, w in enumerate([6,16,14,22,24,18,28,28,28,28,28,25,14], start=1):
        ws_resp.column_dimensions[get_column_letter(ci)].width = w
    ws_resp.freeze_panes = "A5"
    ws_resp.auto_filter.ref = "A4:M4"
    # 5 blank rows with S.No.
    for ri in range(5, 10):
        ws_resp.cell(row=ri, column=1, value=ri - 4)
        if ri % 2 == 0:
            for ci in range(1, len(sample_headers) + 1):
                ws_resp.cell(row=ri, column=ci).fill = _LIGHT_FILL

    # Data dictionary
    ws_dict = wb.create_sheet("Data Dictionary")
    ws_dict["A1"].value = "Data Dictionary"
    ws_dict["A1"].font  = _TITLE_FONT
    _hdr(ws_dict, 3, ["Column Name", "Question / Description", "Data Type",
                       "Valid Values / Range", "Required?"])
    for i, hdr in enumerate(sample_headers, start=4):
        ws_dict.cell(row=i, column=1, value=hdr).font = _BOLD
        if i % 2 == 0:
            for c in range(1, 6):
                ws_dict.cell(row=i, column=c).fill = _LIGHT_FILL
    _auto_width(ws_dict)

    return "Survey_Data_Form.xlsx", _buf(wb)


# ── KPI Dashboard Template (Excel) ───────────────────────────────────────────

def create_dashboard_template() -> Tuple[str, io.BytesIO]:
    wb = Workbook()
    del wb["Sheet"]

    ws = wb.create_sheet("Dashboard", 0)
    ws["A1"].value = "[PROGRAMME NAME] — KPI DASHBOARD"
    ws["A1"].font  = Font(size=16, bold=True, color=_WHITE)
    ws["A1"].fill  = PatternFill("solid", fgColor=_NAVY)
    ws["A1"].alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 40
    for c in range(2, 14):
        ws.cell(row=1, column=c).fill = PatternFill("solid", fgColor=_NAVY)

    ws.cell(row=2, column=1,
            value="[Quarter/Month]  |  [State/Region]  |  Generated: [Date]").font = \
        Font(italic=True, color="595959")

    # KPI Card areas (3 cols × 3 rows each, 4 per row)
    kpi_titles = ["KPI 1: [Name]", "KPI 2: [Name]", "KPI 3: [Name]", "KPI 4: [Name]"]
    kpi_colors = [_NAVY, "375623", "7B2C2C", "2D6A7A"]
    for i, (title, color) in enumerate(zip(kpi_titles, kpi_colors)):
        col_start = i * 3 + 1
        fill = PatternFill("solid", fgColor=color)
        wfont = Font(color=_WHITE, bold=True)
        for dr in range(4, 7):
            for dc in range(col_start, col_start + 3):
                ws.cell(row=dr, column=dc).fill = fill
        ws.cell(row=4, column=col_start, value=title).font = \
            Font(color=_WHITE, bold=True, size=9)
        ws.cell(row=5, column=col_start, value="[Value]").font = \
            Font(color=_WHITE, bold=True, size=20)
        ws.cell(row=6, column=col_start, value="Target: [Target]  Change: [+/-X%]").font = \
            Font(color=_WHITE, size=8)

    ws.row_dimensions[4].height = 20
    ws.row_dimensions[5].height = 40
    ws.row_dimensions[6].height = 18

    for c in range(1, 13):
        ws.column_dimensions[get_column_letter(c)].width = 14

    # Chart placeholder label
    ws.cell(row=8, column=1, value="CHARTS — INSERT CHARTS FROM DATA SHEET BELOW").font = \
        Font(bold=True, color=_NAVY, size=11)
    for c in range(1, 13):
        ws.cell(row=8, column=c).fill = PatternFill("solid", fgColor=_LIGHT)

    ws.cell(row=9, column=1,
            value="[Insert Chart 1 here — District-wise Attendance / Enrolment]").font = \
        Font(italic=True, color="595959")
    ws.cell(row=20, column=1,
            value="[Insert Chart 2 here — Trend / Comparison]").font = \
        Font(italic=True, color="595959")

    # Data sheet
    ws_data = wb.create_sheet("Data Entry")
    ws_data["A1"].value = "DATA ENTRY SHEET"
    ws_data["A1"].font  = _TITLE_FONT
    ws_data.cell(row=2, column=1,
                 value="Enter data here. KPIs on Dashboard sheet reference this data.").font = \
        Font(italic=True, color="595959", size=9)

    data_headers = ["District / Block", "KPI 1 Actual", "KPI 1 Target",
                    "KPI 2 Actual", "KPI 2 Target",
                    "KPI 3 Actual", "KPI 3 Target",
                    "KPI 4 Actual", "KPI 4 Target"]
    _hdr(ws_data, 4, data_headers)
    ws_data.row_dimensions[4].height = 24
    for ri in range(5, 12):
        ws_data.cell(row=ri, column=1,
                     value=f"[Entity {ri-4}]").font = Font(italic=True, color="595959")
        if ri % 2 == 0:
            for ci in range(1, len(data_headers) + 1):
                ws_data.cell(row=ri, column=ci).fill = _LIGHT_FILL
    ws_data.freeze_panes = "A5"
    _auto_width(ws_data)

    return "KPI_Dashboard_Template.xlsx", _buf(wb)


# ── KPI Scorecard Template (Excel) ────────────────────────────────────────────

def create_scorecard_template() -> Tuple[str, io.BytesIO]:
    wb = Workbook()
    del wb["Sheet"]

    ws = wb.create_sheet("Scorecard", 0)
    ws["A1"].value = "[PROGRAMME] — KPI SCORECARD — [Quarter/Year]"
    ws["A1"].font  = Font(size=14, bold=True, color=_WHITE)
    ws["A1"].fill  = PatternFill("solid", fgColor=_NAVY)
    ws.row_dimensions[1].height = 32
    for c in range(2, 15):
        ws.cell(row=1, column=c).fill = PatternFill("solid", fgColor=_NAVY)

    ws.cell(row=2, column=1,
            value="Rating: 🟢 Green = ≥90% of target | 🟡 Yellow = 75-90% | 🔴 Red = <75%").font = \
        Font(italic=True, size=9, color="595959")

    headers = [
        "District / Block",
        "KPI 1: [Name]", "Target", "Achievement", "Achievement %", "Rating",
        "KPI 2: [Name]", "Target", "Achievement", "Achievement %", "Rating",
        "KPI 3: [Name]", "Target", "Achievement", "Achievement %", "Rating",
        "Composite Score",
    ]
    _hdr(ws, 4, headers)
    ws.row_dimensions[4].height = 30

    sample_entities = [f"[Entity {i}]" for i in range(1, 9)]
    for ri, entity in enumerate(sample_entities, start=5):
        ws.cell(row=ri, column=1, value=entity).font = Font(italic=True, color="595959")
        # Rating columns (cols 6, 11, 16) get dropdown validation
        if ri % 2 == 0:
            for ci in range(1, len(headers) + 1):
                ws.cell(row=ri, column=ci).fill = _LIGHT_FILL

    # Data validation for rating columns
    dv = DataValidation(type="list", formula1='"Green,Yellow,Red"',
                        allow_blank=True, showDropDown=False)
    ws.add_data_validation(dv)
    for col in [6, 11, 16]:
        dv.add(f"{get_column_letter(col)}5:{get_column_letter(col)}200")

    ws.freeze_panes = "B5"
    ws.auto_filter.ref = "A4:Q4"

    col_widths = [22] + [18, 10, 12, 12, 10] * 3 + [16]
    for ci, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(ci)].width = w

    # Legend
    ws_leg = wb.create_sheet("Legend")
    ws_leg["A1"].value = "Scorecard Legend"
    ws_leg["A1"].font  = _TITLE_FONT
    legend = [("Green",  "≥ 90% of target — On Track",      _GREEN),
              ("Yellow", "75–90% of target — Needs Attention", _YELLOW),
              ("Red",    "< 75% of target — Critical",         _RED)]
    _hdr(ws_leg, 3, ["Rating", "Meaning", "Threshold"])
    for i, (rating, meaning, color) in enumerate(legend, start=4):
        ws_leg.cell(row=i, column=1, value=rating).fill = PatternFill("solid", fgColor=color)
        ws_leg.cell(row=i, column=2, value=meaning)
        ws_leg.cell(row=i, column=3, value={"Green": "≥ 90%", "Yellow": "75–90%", "Red": "< 75%"}[rating])
    _auto_width(ws_leg)

    return "KPI_Scorecard_Template.xlsx", _buf(wb)


# ── Dispatcher ────────────────────────────────────────────────────────────────

CREATORS = {
    "atr":       create_atr_template,
    "mom":       create_mom_template,
    "report":    create_report_template,
    "survey":    create_survey_template,
    "dashboard": create_dashboard_template,
    "scorecard": create_scorecard_template,
}


def create_template(key: str) -> Tuple[str, io.BytesIO]:
    fn = CREATORS.get(key)
    if not fn:
        raise ValueError(f"Unknown template key: {key}")
    return fn()
