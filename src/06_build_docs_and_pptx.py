"""Build formal Word documents (SRS & Final Report) and 11-slide PowerPoint deck
from verified repository artifacts and reports/kpis.json.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Sequence, Tuple

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor as DocxRGB
import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches as PptInches, Pt as PptPt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = PROJECT_ROOT / "docs"
PRES_DIR = PROJECT_ROOT / "presentation"
REPORTS_DIR = PROJECT_ROOT / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"

GITHUB_URL = "https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker"
DEPLOY_URL = "https://devansh0tyagi-codes.github.io/Personal_Expense_Tracker/"
STUDENT_HEADER = "Devansh Tyagi | Roll No: 2500320100441 | B.Tech 2nd Year — CSE-15 (ABES Engineering College)"

# Palette
NAVY = RGBColor(15, 23, 42)
SLATE = RGBColor(71, 85, 105)
EMERALD = RGBColor(21, 128, 61)
CRIMSON = RGBColor(220, 38, 38)
AMBER = RGBColor(217, 119, 6)
BLUE = RGBColor(37, 99, 235)
WHITE = RGBColor(255, 255, 255)
BG_SLATE = RGBColor(248, 250, 252)
BORDER_GRAY = RGBColor(203, 213, 225)
LIGHT_GREEN = RGBColor(220, 252, 231)
LIGHT_RED = RGBColor(254, 226, 226)
LIGHT_AMBER = RGBColor(254, 243, 199)


def _shade_docx_cell(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _add_styled_table(doc: Document, headers: Sequence[str], rows: Sequence[Sequence[str]], col_widths=None) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for idx, h in enumerate(headers):
        cell = table.rows[0].cells[idx]
        _shade_docx_cell(cell, "0F172A")
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        run = p.add_run(str(h))
        run.bold = True
        run.font.size = Pt(9.5)
        run.font.color.rgb = DocxRGB(255, 255, 255)
        if col_widths:
            cell.width = Inches(col_widths[idx])

    for r_i, row_vals in enumerate(rows, start=1):
        bg = "F8FAFC" if r_i % 2 == 0 else "FFFFFF"
        for c_i, val in enumerate(row_vals):
            cell = table.rows[r_i].cells[c_i]
            _shade_docx_cell(cell, bg)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(str(val))
            run.font.size = Pt(9.0)
            run.font.color.rgb = DocxRGB(30, 41, 59)
            if c_i == 0:
                run.bold = True
            if col_widths:
                cell.width = Inches(col_widths[c_i])
    doc.add_paragraph()


def _add_docx_heading(doc: Document, text: str, level: int = 1) -> None:
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = DocxRGB(15, 23, 42) if level <= 1 else DocxRGB(21, 128, 61)
        run.font.name = "Calibri"


def build_srs_docx(kpis: dict) -> Path:
    """Create separate formal Word SRS file including explicit GitHub Repository link."""
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)

    # Cover Header
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = title_p.add_run("SOFTWARE REQUIREMENTS SPECIFICATION (SRS)\n")
    r1.bold = True
    r1.font.size = Pt(18)
    r1.font.color.rgb = DocxRGB(15, 23, 42)
    r2 = title_p.add_run("Personal Expense Tracker and Budget Dashboard (HCL Tech Project No. 9)")
    r2.bold = True
    r2.font.size = Pt(13)
    r2.font.color.rgb = DocxRGB(21, 128, 61)

    _add_styled_table(
        doc,
        ["Document Attribute", "Details"],
        [
            ["Project Title", "Personal Expense Tracker and Budget Dashboard (Project No. 9)"],
            ["Domain", "Banking and Finance / Data Analytics"],
            ["Prepared By", "Devansh Tyagi (Roll No: 2500320100441 | B.Tech 2nd Year — CSE-15 | ABES Engineering College)"],
            ["Email", "devansh.25b01011314@abes.ac.in"],
            ["GitHub Repository Link", GITHUB_URL],
            ["Live Deployed Dashboard", DEPLOY_URL],
            ["Evaluation Baseline", f"{kpis['period']} | {kpis['total_transactions']} Verified Facts | Cap: INR {kpis['monthly_budget_limit']:,.2f}/mo"],
            ["Document Version", "1.0 — HCL Tech Final Submission Release"],
        ],
        col_widths=[2.2, 4.7],
    )

    _add_docx_heading(doc, "1. Introduction", level=1)
    doc.add_paragraph(
        "This Software Requirements Specification (SRS) documents all functional requirements (FR1–FR14), "
        "non-functional quality attributes (NFR1–NFR8), Star-Schema data governance, Excel Project-9 edge-case tests, "
        "and acceptance criteria for the Personal Expense Tracker and Budget Dashboard."
    )
    p_git = doc.add_paragraph()
    rg1 = p_git.add_run("Official GitHub Repository: ")
    rg1.bold = True
    rg2 = p_git.add_run(GITHUB_URL + "\n")
    rg2.bold = True
    rg2.font.color.rgb = DocxRGB(37, 99, 235)
    rg3 = p_git.add_run("Live Deployed Dashboard (GitHub Pages): ")
    rg3.bold = True
    rg4 = p_git.add_run(DEPLOY_URL)
    rg4.bold = True
    rg4.font.color.rgb = DocxRGB(21, 128, 61)
    doc.add_paragraph(f"Clone Command: git clone {GITHUB_URL}.git")

    _add_docx_heading(doc, "1.1 Scope (In-Scope & Out-of-Scope)", level=2)
    doc.add_paragraph(
        "In-Scope: Deterministic raw data generation (SEED=2026), audited zero-silent-drop Pandas ETL with quarantine file, "
        "5-table SQLite Star Schema and 7 analytical queries, Oracle SQL DDL/Load/Views/Queries & PL/SQL check_monthly_budget, "
        "KPI export + Tukey IQR + Pearson r + 4 PNG charts, executed Jupyter Notebook (notebooks/Analysis.ipynb), "
        "Streamlit dashboard, Excel SUMIFS dashboard, Power BI DAX & 3-page layout specs, PPTX slides, and automated QA."
    )
    doc.add_paragraph(
        "Out-of-Scope: Live Open-Banking/UPI OAuth integrations, multi-user cloud login databases, and predictive ML forecasting."
    )

    _add_docx_heading(doc, "2. Overall Description", level=1)
    _add_styled_table(
        doc,
        ["User Class", "Role & Interactions", "Primary Artifacts"],
        [
            ["Budgeting End User", "Filters monthly cashflows, inspects category spend & budget status alerts", "app/streamlit_app.py, excel/*.xlsx"],
            ["Data Analyst", "Runs seeded ETL, audits data_quality_log.csv & quarantine, runs SQL & IPYNB", "src/*.py, notebooks/Analysis.ipynb, oracle/"],
            ["Technical Evaluator", "Verifies P1-P20, SRS GitHub link, Star Schema, PL/SQL, PPTX & QA logs", "docs/02_SRS*, presentation/*.pptx, reports/test_results.csv"],
        ],
        col_widths=[1.6, 3.0, 2.3],
    )

    _add_docx_heading(doc, "2.1 Assumptions & Constraints", level=2)
    doc.add_paragraph(
        "1. Monetary values are denominated in INR over Jul 2026 – Dec 2026 against a monthly budget cap of INR 38,000.00 (INR 2,28,000.00 total).\n"
        "2. Zero silent row drops: malformed negative/zero/missing/bad-date entries (TX-9901..TX-9904) are isolated in quarantined_transactions.csv; valid cashback refunds (TX-2033, TX-2051) classify under Income / Other Income.\n"
        "3. SQLite runs locally in Python while Oracle SQL/PL-SQL scripts in oracle/ include SET DEFINE OFF; to protect '&' literals ('Housing & Rent', 'Food & Dining'). Power BI Desktop is not installed locally, so powerbi/ provides verified CSVs, DAX measures, theme.json, and step-by-step instructions."
    )

    _add_docx_heading(doc, "3. Functional Requirements (FR1 – FR14)", level=1)
    fr_rows = [
        ["FR1", "src/01_generate_data.py shall reproducibly generate 4 raw CSVs in data/raw/ using SEED=2026 with planted defects.", "High"],
        ["FR2", "src/02_clean_data.py shall strip currency noise, standardize text casing, impute blank categories, and deduplicate IDs.", "High"],
        ["FR3", "Zero-silent-drop governance: invalid rows (TX-9901..TX-9904) saved to quarantined_transactions.csv + data_quality_log.csv.", "High"],
        ["FR4", "ETL shall build 184-day dim_date (with is_weekend & is_month_end), dim_category, dim_account, dim_budget, and fact_transactions.", "High"],
        ["FR5", "sql/schema.sql shall define the 5-table SQLite Star Schema with PK/FK/CHECK constraints, view, and Oracle difference notes.", "High"],
        ["FR6", "src/03_load_sql.py shall load data/expense_tracker.db, run 7 SQL queries (JOIN, GROUP BY, CASE, LAG, OVER), and export CSVs.", "High"],
        ["FR7", "oracle/*.sql shall implement Oracle DDL, 67 synced inserts, views, queries, SET DEFINE OFF;, and PL/SQL check_monthly_budget.", "High"],
        ["FR8", "src/04_analysis_charts.py shall output reports/kpis.json (Tukey IQR + Pearson r), 4 PNG charts, and docs/er_star_schema.png.", "High"],
        ["FR9", "notebooks/Analysis.ipynb shall place Markdown explanations before every Code cell and execute cleanly with outputs & insights.", "High"],
        ["FR10", "app/streamlit_app.py shall expose 4 sidebar filters, 4 KPI tiles, 3 filter-reactive charts, and a data-source caption.", "High"],
        ["FR11", "docs/Data_Dictionary.xlsx & excel/Personal_Expense_Tracker_Dashboard.xlsx shall deliver live SUMIFS formulas & Excel charts.", "Medium"],
        ["FR12", "powerbi/ shall deliver clean CSVs, 8 DAX measures (dax_measures.dax), theme.json, and 3-page + drill-through build guide.", "High"],
        ["FR13", "presentation/Personal_Expense_Tracker_Presentation.pptx shall present architecture, charts, SQL/PL-SQL, QA, and GitHub link.", "High"],
        ["FR14", "tests/test_pipeline.py shall verify keys, nulls, ranges, Python==SQL parity, FKs, Col-F edge cases, Oracle & Streamlit -> test_results.csv.", "High"],
    ]
    _add_styled_table(doc, ["ID", "Functional Requirement", "Priority"], fr_rows, col_widths=[0.6, 5.5, 0.8])

    _add_docx_heading(doc, "4. Non-Functional Requirements (NFR1 – NFR8)", level=1)
    nfr_rows = [
        ["NFR1", "Consistency", "0.00 INR variance across Python, SQLite, Excel, and Streamlit.", "Verified by TC-04 (3,44,400 / 2,28,350 / 1,16,050)."],
        ["NFR2", "Auditability", "Zero silent row drops during cleaning.", "67 clean + 2 dup + 4 quarantined = 73 raw rows (TC-06)."],
        ["NFR3", "Referential Safety", "100% of fact rows map to valid dimension PKs.", "SQLite FK checks + TC-05 pass across 4 dims."],
        ["NFR4", "Reproducibility", "Repeated execution generates identical tables and KPIs.", "Fixed SEED=2026 & unittest verification."],
        ["NFR5", "Performance", "End-to-end pipeline, plotting, and QA run rapidly offline.", "Full ETL + SQL + 8/8 tests complete in < 10s."],
        ["NFR6", "SQL Hygiene", "Oracle scripts prevent '&' substitution prompts.", "SET DEFINE OFF; verified across all 6 Oracle SQL files (TC-07)."],
        ["NFR7", "Usability", "High-contrast charts, clean Excel formatting, clear dashboards.", "Visual inspection of PNGs, Excel & PPTX slides."],
        ["NFR8", "Traceability", "All HCL rules, Excel Cols E-H & P1-P20 deliverables linked to GitHub.", "Audited in FINAL_SUBMISSION_CHECKLIST.md."],
    ]
    _add_styled_table(doc, ["ID", "Attribute", "Requirement", "Verification Method"], nfr_rows, col_widths=[0.6, 1.3, 2.5, 2.5])

    _add_docx_heading(doc, "5. Data Requirements & Star-Schema Architecture", level=1)
    doc.add_picture(str(DOCS_DIR / "er_star_schema.png"), width=Inches(6.6))
    doc.add_paragraph(
        "Complete field definitions and constraints are maintained in docs/Data_Dictionary.xlsx (39 documented columns across 7 tables/logs)."
    )

    _add_docx_heading(doc, "6. Measurable Acceptance Criteria & GitHub Sign-Off", level=1)
    doc.add_paragraph(
        f"1. Cross-Tool Source Match: Total Income = INR {kpis['total_income']:,.2f}, Total Expenses = INR {kpis['total_expenses']:,.2f}, "
        f"Net Savings = INR {kpis['net_savings']:,.2f} ({kpis['savings_rate_pct']:.2f}%).\n"
        "2. Budget Breach Flagging: Breached months ['2026-08', '2026-10', '2026-12'] flagged EXCEEDED by both SQLite Q2 and Oracle check_monthly_budget.\n"
        "3. Edge Cases & QA: 8/8 checks PASS in reports/test_results.csv (uncategorised TX-AUTO-0001/TX-2047, refund TX-2033, negative TX-9901, 6 month-end boundary dates).\n"
        f"4. GitHub Repository Link: {GITHUB_URL}"
    )

    out_path = DOCS_DIR / "02_SRS_Personal_Expense_Tracker.docx"
    doc.save(out_path)
    return out_path


def build_report_docx(kpis: dict) -> Path:
    """Create formal Final Project Report Word document covering all P17 sections."""
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(10.5)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p.add_run("FINAL PROJECT REPORT\n")
    r1.bold = True
    r1.font.size = Pt(18)
    r1.font.color.rgb = DocxRGB(15, 23, 42)
    r2 = p.add_run("Personal Expense Tracker and Budget Dashboard (HCL Tech Project No. 9)\n")
    r2.bold = True
    r2.font.size = Pt(13)
    r2.font.color.rgb = DocxRGB(21, 128, 61)
    r3 = p.add_run(f"{STUDENT_HEADER}\nGitHub: {GITHUB_URL} | Live App: {DEPLOY_URL}")
    r3.font.size = Pt(9.5)
    r3.font.color.rgb = DocxRGB(71, 85, 105)

    _add_docx_heading(doc, "1. Abstract", level=1)
    doc.add_paragraph(
        f"Personal Expense Tracker and Budget Dashboard is a Star-Schema financial analytics system built across Python, SQLite, Oracle SQL/PL-SQL, "
        f"Jupyter Notebook, Streamlit, Excel, and Power BI specifications. Processing {kpis['period']} ({kpis['total_transactions']} verified transactions "
        f"from 73 raw rows), the system reconciles identically to INR {kpis['total_income']:,.2f} Income, INR {kpis['total_expenses']:,.2f} Expenses, "
        f"and INR {kpis['net_savings']:,.2f} Net Savings ({kpis['savings_rate_pct']:.2f}%), passing 8/8 automated verification tests."
    )

    _add_docx_heading(doc, "2. Problem", level=1)
    doc.add_paragraph(
        "Unstructured personal spreadsheets frequently suffer from currency formatting noise, inconsistent casing, uncategorised rows, duplicate records, "
        "and negative or invalid calendar entries. Without automated budget threshold alerts and cross-tool reconciliation, discretionary spending surges "
        "cause budget overruns that remain hidden until savings decline."
    )

    _add_docx_heading(doc, "3. Data and Cleaning", level=1)
    dq = pd.read_csv(CLEAN_DIR / "data_quality_log.csv")
    dq_rows = [[str(r["issue"]), str(r["rule_applied"]), str(int(r["rows_affected"]))] for _, r in dq.iterrows()]
    _add_styled_table(doc, ["Data-Quality Issue", "Rule Applied", "Rows Affected"], dq_rows, col_widths=[2.1, 3.9, 0.9])

    _add_docx_heading(doc, "4. Design & Implementation", level=1)
    doc.add_paragraph(
        "The system implements a 5-table Star Schema (fact_transactions connected 1:* to dim_date, dim_category, dim_account, and dim_budget) "
        "in SQLite (sql/schema.sql) and Oracle (oracle/01_schema.sql..05_plsql_budget_check.sql). Seven SQL queries use JOIN, GROUP BY, CASE, LAG(), "
        "and SUM() OVER () window functions. Interactive layers include notebooks/Analysis.ipynb, app/streamlit_app.py, and excel/Personal_Expense_Tracker_Dashboard.xlsx."
    )
    doc.add_picture(str(DOCS_DIR / "er_star_schema.png"), width=Inches(6.5))

    _add_docx_heading(doc, "5. Results", level=1)
    m_rows = [
        [
            m["month_name"],
            f"{m['monthly_income']:,.2f}",
            f"{m['monthly_expenses']:,.2f}",
            f"{m['monthly_savings']:,.2f}",
            f"{m['budget_variance']:+,.2f}",
            f"{m['utilization_pct']:.2f}%",
            m["budget_status"],
        ]
        for m in kpis["monthly_summary"]
    ]
    _add_styled_table(
        doc,
        ["Month", "Income (INR)", "Expenses (INR)", "Savings (INR)", "Variance", "Util %", "Status"],
        m_rows,
        col_widths=[0.85, 1.0, 1.05, 1.0, 0.95, 0.75, 1.3],
    )
    doc.add_picture(str(CHARTS_DIR / "01_monthly_income_expense_trend.png"), width=Inches(6.2))
    doc.add_picture(str(CHARTS_DIR / "03_by_category.png"), width=Inches(6.4))

    _add_docx_heading(doc, "6. Insights and Recommendations", level=1)
    doc.add_paragraph(
        f"• Shopping Surge Co-Movement: Monthly Shopping spend correlates strongly with total monthly expenses (Pearson r = {kpis['correlations']['shopping_vs_monthly_expense_r']:.4f}; "
        f"Discretionary aggregate r = {kpis['correlations']['discretionary_vs_monthly_expense_r']:.4f}). Breached months Aug (INR 42,700), Oct (INR 41,700), and Dec (INR 43,700) "
        f"all exhibited elevated Shopping outlays vs. Sep (INR 29,800, 46.01% savings rate).\n"
        f"• Tukey 1.5× IQR Outliers: Upper fence INR {kpis['tukey_iqr']['upper_fence']:,.2f} flags the 6 monthly Housing & Rent transactions (INR 13,500.00 each); retained as legitimate fixed obligations (35.47% of expenses).\n"
        "• Recommendations: Apply a INR 4,000/month sub-cap on Shopping, monitor Credit Card ticket sizes (INR 65,500 across 15 entries), and schedule mid-month PL/SQL budget checks."
    )
    doc.add_picture(str(CHARTS_DIR / "04_problem_budget_breaches.png"), width=Inches(6.4))

    _add_docx_heading(doc, "7. Testing, Limitations, Conclusion & References", level=1)
    qa = pd.read_csv(REPORTS_DIR / "test_results.csv")
    qa_rows = [[r["test_id"], r["test_case"], r["status"], r["details"]] for _, r in qa.iterrows()]
    _add_styled_table(doc, ["ID", "Test Case", "Status", "Verification Detail"], qa_rows, col_widths=[0.6, 2.5, 0.7, 3.1])
    doc.add_paragraph(
        "Limitations: Evaluated on a seeded 6-month synthetic dataset (SEED=2026); Oracle SQL and Power BI guides are validated via static inspection and SQLite parity since local Oracle/Power BI Desktop servers are absent.\n"
        f"Conclusion & Reference: Complete repository, notebooks, SQL scripts, and test outputs are published at {GITHUB_URL}."
    )

    out_path = DOCS_DIR / "03_Report_Personal_Expense_Tracker.docx"
    doc.save(out_path)
    return out_path


def _add_slide_header(slide, title: str, subtitle: str, page_num: int) -> None:
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, PptInches(0), PptInches(0), PptInches(13.333), PptInches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = EMERALD
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(PptInches(0.55), PptInches(0.25), PptInches(11.4), PptInches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = title
    p1.font.size = PptPt(24)
    p1.font.bold = True
    p1.font.color.rgb = NAVY
    p2 = tf.add_paragraph()
    p2.text = subtitle
    p2.font.size = PptPt(11.5)
    p2.font.color.rgb = SLATE

    # Footer
    ft = slide.shapes.add_textbox(PptInches(0.55), PptInches(7.1), PptInches(10.5), PptInches(0.3))
    fp = ft.text_frame.paragraphs[0]
    fp.text = f"Project No. 9 | Devansh Tyagi (Roll No: 2500320100441, CSE-15) | {DEPLOY_URL}"
    fp.font.size = PptPt(8.5)
    fp.font.color.rgb = SLATE

    pg = slide.shapes.add_textbox(PptInches(12.0), PptInches(7.1), PptInches(0.8), PptInches(0.3))
    pp = pg.text_frame.paragraphs[0]
    pp.alignment = PP_ALIGN.RIGHT
    pp.text = f"{page_num} / 11"
    pp.font.size = PptPt(9)
    pp.font.bold = True
    pp.font.color.rgb = NAVY


def _add_card(slide, left, top, width, height, title, body_lines, accent=NAVY, bg=BG_SLATE) -> None:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, PptInches(left), PptInches(top), PptInches(width), PptInches(height))
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = bg
    card.line.color.rgb = BORDER_GRAY
    card.line.width = PptPt(1)

    hdr_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, PptInches(left + 0.04), PptInches(top), PptInches(width - 0.08), PptInches(0.08))
    hdr_bar.fill.solid()
    hdr_bar.fill.fore_color.rgb = accent
    hdr_bar.line.fill.background()

    tb = slide.shapes.add_textbox(PptInches(left + 0.22), PptInches(top + 0.18), PptInches(width - 0.44), PptInches(height - 0.28))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.size = PptPt(14)
    p0.font.bold = True
    p0.font.color.rgb = accent
    p0.space_after = PptPt(8)
    for line in body_lines:
        p = tf.add_paragraph()
        p.text = line
        p.font.size = PptPt(11.5)
        p.font.color.rgb = NAVY
        p.space_after = PptPt(6)


def _add_kpi_tile(slide, left, top, width, height, label, value, subtext, accent=EMERALD) -> None:
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, PptInches(left), PptInches(top), PptInches(width), PptInches(height))
    box.adjustments[0] = 0.06
    box.fill.solid()
    box.fill.fore_color.rgb = WHITE
    box.line.color.rgb = accent
    box.line.width = PptPt(1.5)

    tb = slide.shapes.add_textbox(PptInches(left + 0.15), PptInches(top + 0.12), PptInches(width - 0.3), PptInches(height - 0.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = label
    p1.font.size = PptPt(10)
    p1.font.bold = True
    p1.font.color.rgb = SLATE
    p2 = tf.add_paragraph()
    p2.text = value
    p2.font.size = PptPt(21)
    p2.font.bold = True
    p2.font.color.rgb = accent
    p2.space_before = PptPt(4)
    p3 = tf.add_paragraph()
    p3.text = subtext
    p3.font.size = PptPt(9.5)
    p3.font.color.rgb = NAVY
    p3.space_before = PptPt(3)


def build_presentation_pptx(kpis: dict) -> Path:
    """Create a polished 11-slide widescreen PowerPoint deck for HCL Tech submission."""
    PRES_DIR.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    prs.slide_width = PptInches(13.333)
    prs.slide_height = PptInches(7.5)
    blank = prs.slide_layouts[6]

    # --- Slide 1: Cover Slide ---
    s1 = prs.slides.add_slide(blank)
    bg = s1.background.fill
    bg.solid()
    bg.fore_color.rgb = NAVY
    accent = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, PptInches(0), PptInches(0), PptInches(0.28), PptInches(7.5))
    accent.fill.solid()
    accent.fill.fore_color.rgb = EMERALD
    accent.line.fill.background()

    tb = s1.shapes.add_textbox(PptInches(0.9), PptInches(1.4), PptInches(11.5), PptInches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = "HCL TECH DATA ANALYTICS SUBMISSION  |  PROJECT NO. 9"
    p0.font.size = PptPt(13)
    p0.font.bold = True
    p0.font.color.rgb = RGBColor(74, 222, 128)
    p1 = tf.add_paragraph()
    p1.text = "Personal Expense Tracker &\nBudget Dashboard"
    p1.font.size = PptPt(40)
    p1.font.bold = True
    p1.font.color.rgb = WHITE
    p1.space_before = PptPt(14)
    p2 = tf.add_paragraph()
    p2.text = "End-to-End Star-Schema Analytics across Python, SQLite, Oracle SQL/PL-SQL, Jupyter, Streamlit, Excel & Power BI"
    p2.font.size = PptPt(16)
    p2.font.color.rgb = RGBColor(203, 213, 225)
    p2.space_before = PptPt(14)
    p3 = tf.add_paragraph()
    p3.text = f"Prepared by: Devansh Tyagi  |  Roll No: 2500320100441  |  B.Tech 2nd Year (CSE-15, ABES Engineering College)\nGitHub: {GITHUB_URL}\nLive App: {DEPLOY_URL}"
    p3.font.size = PptPt(13)
    p3.font.color.rgb = RGBColor(148, 163, 184)
    p3.space_before = PptPt(28)

    # --- Slide 2: Problem Statement & 4 Objectives ---
    s2 = prs.slides.add_slide(blank)
    _add_slide_header(s2, "Problem Statement & Core Objectives (P1–P2)", "Banking and Finance Domain — Resolving Spreadsheet Noise & Undetected Budget Breaches", 2)
    _add_card(
        s2, 0.55, 1.35, 5.9, 5.4, "Business Problem Statement",
        [
            "1. Unstructured expense sheets accumulate currency noise (₹, INR), inconsistent text casing, blank categories, duplicates, and negative refund errors.",
            "2. Missing proactive threshold warnings allow discretionary surges to breach monthly budget targets unnoticed.",
            "3. This project synchronizes a 5-table Star Schema across Python ETL, SQLite/Oracle PL-SQL, Excel, Streamlit, and Power BI over one verified ledger.",
        ],
        accent=CRIMSON,
    )
    _add_card(
        s2, 6.8, 1.35, 5.95, 5.4, "4 Measurable Project Objectives",
        [
            "• 100% Data Hygiene & Zero Silent Drops: Clean 73 raw rows -> 67 verified facts; quarantine 4 invalid rows & log all 10 rules.",
            "• Zero-Variance Reconciliation: Match INR 3,44,400 Income, INR 2,28,350 Expenses & INR 1,16,050 Savings identically across Python, SQL & Excel.",
            "• Automated PL/SQL Breach Detection: Flag months breaching INR 38,000/month cap (Aug, Oct, Dec 2026) via SQL & check_monthly_budget.",
            "• End-to-End Automated QA: Pass 8/8 pipeline tests covering Col-F edge cases (uncategorised, refunds, month-end boundaries).",
        ],
        accent=EMERALD,
    )

    # --- Slide 3: System Architecture & Star Schema ---
    s3 = prs.slides.add_slide(blank)
    _add_slide_header(s3, "Star-Schema Data Model & Oracle PL/SQL Architecture (P7)", "5-Table Star Schema (fact_transactions + 4 Dimensions) Synchronized with Oracle 19c/21c Scripts", 3)
    s3.shapes.add_picture(str(DOCS_DIR / "er_star_schema.png"), PptInches(1.55), PptInches(1.20), width=PptInches(10.2))

    # --- Slide 4: Data Quality & Zero-Silent-Drop ETL ---
    s4 = prs.slides.add_slide(blank)
    _add_slide_header(s4, "Audited Data Cleaning & Zero-Silent-Drop Governance (P4–P6)", "Deterministic SEED=2026 Ingestion -> Audited Transformations -> Quarantine Isolation", 4)
    _add_kpi_tile(s4, 0.55, 1.35, 2.8, 1.35, "RAW INPUT ROWS", "73 Rows", "4 CSV tables in data/raw/", NAVY)
    _add_kpi_tile(s4, 3.65, 1.35, 2.8, 1.35, "CLEANED FACTS", "67 Rows", "13 Income + 54 Expense", EMERALD)
    _add_kpi_tile(s4, 6.75, 1.35, 2.8, 1.35, "DUPLICATES REMOVED", "2 Rows", "TX-2005 & TX-2037", AMBER)
    _add_kpi_tile(s4, 9.85, 1.35, 2.9, 1.35, "QUARANTINED (LOGGED)", "4 Rows", "Zero silent drops!", CRIMSON)

    _add_card(
        s4, 0.55, 2.95, 6.0, 3.75, "Key Fixes Logged in data_quality_log.csv",
        [
            "• Currency & Space Noise (3 rows): Stripped '₹', 'INR', commas from amount.",
            "• Casing & Whitespace (4 fixes): Normalized 'food & dining' & 'EXPENSE'.",
            "• Uncategorised Imputation (3 rows): 'Apollo Pharmacy' -> Healthcare, 'Broadband' -> Utilities & Bills, 'Refund' -> Other Income.",
            "• Missing ID Auto-Assignment (1 row): Assigned TX-AUTO-0001 cleanly.",
        ],
        accent=BLUE,
    )
    _add_card(
        s4, 6.8, 2.95, 5.95, 3.75, "Quarantined Invalid Records (quarantined_transactions.csv)",
        [
            "• TX-9901 (-850.00): Malformed negative refund reversal quarantined.",
            "• TX-9902 (0.00): Zero-amount placeholder entry quarantined.",
            "• TX-9903 (N/A): Non-numeric missing amount receipt quarantined.",
            "• TX-9904 (2026-09-31): Invalid calendar date quarantined.",
            "Reconciliation Check: 67 + 2 + 4 = 73 (100% row accountability).",
        ],
        accent=CRIMSON,
    )

    # --- Slide 5: Verified Financial KPIs Overview ---
    s5 = prs.slides.add_slide(blank)
    _add_slide_header(s5, "Verified 6-Month Executive KPIs (Jul 2026 – Dec 2026)", "0.00 INR Discrepancy Across Python, SQLite, Jupyter, Excel & Streamlit", 5)
    _add_kpi_tile(s5, 0.55, 1.45, 2.9, 1.55, "TOTAL INCOME", "INR 3,44,400", "13 Inflows (incl. 5k Cashback)", EMERALD)
    _add_kpi_tile(s5, 3.68, 1.45, 2.9, 1.55, "TOTAL EXPENSES", "INR 2,28,350", "54 Expenses across 8 Categories", BLUE)
    _add_kpi_tile(s5, 6.81, 1.45, 2.9, 1.55, "NET SAVINGS", "INR 1,16,050", "33.70% Savings Rate (Peak: Sep 46%)", EMERALD)
    _add_kpi_tile(s5, 9.94, 1.45, 2.8, 1.55, "BREACHED MONTHS", "3 of 6 Months", "Aug, Oct & Dec (> INR 38,000)", CRIMSON)

    _add_card(
        s5, 0.55, 3.3, 12.2, 3.4, "Monthly Budget Compliance Summary (INR 38,000.00 Monthly Ceiling)",
        [
            "• Jul 2026: Income 56,500 | Expense 35,800 | Variance +2,200 | Utilization 94.21% -> NEAR LIMIT",
            "• Aug 2026: Income 52,800 | Expense 42,700 | Variance -4,700 | Utilization 112.37% -> EXCEEDED",
            "• Sep 2026: Income 55,200 | Expense 29,800 | Variance +8,200 | Utilization 78.42% -> WITHIN BUDGET (Best Savings: 46.01%)",
            "• Oct 2026: Income 61,200 | Expense 41,700 | Variance -3,700 | Utilization 109.74% -> EXCEEDED",
            "• Nov 2026: Income 53,800 | Expense 34,650 | Variance +3,350 | Utilization 91.18% -> NEAR LIMIT",
            "• Dec 2026: Income 64,900 | Expense 43,700 | Variance -5,700 | Utilization 115.00% -> EXCEEDED",
        ],
        accent=NAVY,
    )

    # --- Slide 6: Chart 1 - Monthly Trend ---
    s6 = prs.slides.add_slide(blank)
    _add_slide_header(s6, "Monthly Income vs. Expenses Trend (P9)", "Three Months Exceeded the INR 38,000 Ceiling; Sep 2026 Achieved Best Compliance (78.42%)", 6)
    s6.shapes.add_picture(str(CHARTS_DIR / "01_monthly_income_expense_trend.png"), PptInches(1.60), PptInches(1.22), width=PptInches(10.1))

    # --- Slide 7: Chart 3 - Category Composition ---
    s7 = prs.slides.add_slide(blank)
    _add_slide_header(s7, "Category Expense Breakdown & Pie Distribution (P9 / Col G)", "Housing & Rent (35.47%) and Food & Dining (16.97%) Represent Over Half of All Expenses", 7)
    s7.shapes.add_picture(str(CHARTS_DIR / "03_by_category.png"), PptInches(0.55), PptInches(1.35), width=PptInches(12.2))

    # --- Slide 8: Chart 2 & Chart 4 - Payment Channels & Breach Drivers ---
    s8 = prs.slides.add_slide(blank)
    _add_slide_header(s8, "Payment Channel Mix & Budget Breach Diagnostics (P9)", "Credit Card High-Ticket Outflows & Shopping Surges (r = 0.930) Drive Monthly Breaches", 8)
    s8.shapes.add_picture(str(CHARTS_DIR / "02_by_payment_channel.png"), PptInches(0.45), PptInches(1.5), width=PptInches(5.95))
    s8.shapes.add_picture(str(CHARTS_DIR / "04_problem_budget_breaches.png"), PptInches(6.55), PptInches(1.5), width=PptInches(6.35))

    # --- Slide 9: SQLite Window Queries & Oracle PL/SQL ---
    s9 = prs.slides.add_slide(blank)
    _add_slide_header(s9, "Oracle SQL, Views & PL/SQL Budget Check (Excel Cols D & H)", "Enterprise DDL, Views (V_MONTHLY_BUDGET_SUMMARY), Window LAG() & PL/SQL Alerts", 9)
    _add_card(
        s9, 0.55, 1.35, 6.0, 5.4, "Oracle & SQLite Engineering Controls",
        [
            "• SET DEFINE OFF; across all 6 Oracle scripts prevents '&' substitution prompts on 'Housing & Rent' & 'Food & Dining'.",
            "• Views: V_MONTHLY_BUDGET_SUMMARY & V_CATEGORY_EXPENSE_SHARE encapsulate NVL() & percentage share calculations.",
            "• 7 Analytical Queries (sql/queries.sql & oracle/04_queries.sql): Use JOIN, GROUP BY, CASE, LAG() MoM changes & SUM() OVER ().",
            "• All 67 FACT_TRANSACTIONS rows synced directly by src/03_load_sql.py.",
        ],
        accent=NAVY,
    )
    _add_card(
        s9, 6.8, 1.35, 5.95, 5.4, "PL/SQL check_monthly_budget(p_month) Output Logic",
        [
            "IF v_total_expenses > v_budget_limit THEN",
            "   DBMS_OUTPUT -> ALERT [EXCEEDED]: Over budget!  (Aug -4.7k, Oct -3.7k, Dec -5.7k)",
            "ELSIF v_utilization >= 80 THEN",
            "   DBMS_OUTPUT -> CAUTION [NEAR LIMIT]            (Jul 94.2%, Nov 91.2%)",
            "ELSE",
            "   DBMS_OUTPUT -> OK [WITHIN BUDGET]              (Sep 78.4%, +8.2k headroom)",
            "END IF;",
        ],
        accent=EMERALD,
    )

    # --- Slide 10: Dashboards & Automated QA Results ---
    s10 = prs.slides.add_slide(blank)
    _add_slide_header(s10, "Multi-Tool Dashboards & Automated QA Verification (P11–P15)", "100% Pass Rate (8/8 Checks) in tests/test_pipeline.py -> reports/test_results.csv", 10)
    _add_card(
        s10, 0.55, 1.35, 5.4, 5.4, "Delivered Interactive & BI Layers",
        [
            "• Jupyter Notebook (P10): notebooks/Analysis.ipynb executed end-to-end with Markdown before every Code cell.",
            "• Streamlit App (P11): app/streamlit_app.py with 4 filters, 4 KPI tiles, 3 reactive charts.",
            "• Excel Workbook (P14): Personal_Expense_Tracker_Dashboard.xlsx using live SUMIFS & charts.",
            "• Power BI Specs (P12-P13): Verified CSVs, 8 DAX measures, theme.json & 3-page drill-through guide.",
        ],
        accent=BLUE,
    )
    _add_card(
        s10, 6.2, 1.35, 6.55, 5.4, "Automated Verification Matrix (8/8 PASS)",
        [
            "• TC-01 [PASS]: 0 duplicate keys across fact & 4 dimension tables.",
            "• TC-02 [PASS]: 0 null values in required columns.",
            "• TC-03 [PASS]: All amounts > 0 & dates inside Jul–Dec 2026.",
            "• TC-04 [PASS]: Python KPIs == SQLite Q1/Q2 & view (0.00 variance).",
            "• TC-05 [PASS]: 100% FK integrity across all 4 dimensions.",
            "• TC-06 [PASS]: Col-F edge cases & zero silent drops (67+2+4=73).",
            "• TC-07 [PASS]: Oracle SET DEFINE OFF & 67 inserts verified.",
            "• TC-08 [PASS]: Streamlit filter math & AppTest clean.",
        ],
        accent=EMERALD,
    )

    # --- Slide 11: Recommendations & GitHub Submission ---
    s11 = prs.slides.add_slide(blank)
    bg11 = s11.background.fill
    bg11.solid()
    bg11.fore_color.rgb = NAVY
    accent11 = s11.shapes.add_shape(MSO_SHAPE.RECTANGLE, PptInches(0), PptInches(0), PptInches(0.28), PptInches(7.5))
    accent11.fill.solid()
    accent11.fill.fore_color.rgb = EMERALD
    accent11.line.fill.background()

    tb11 = s11.shapes.add_textbox(PptInches(0.85), PptInches(0.9), PptInches(11.6), PptInches(5.8))
    tf11 = tb11.text_frame
    tf11.word_wrap = True
    h = tf11.paragraphs[0]
    h.text = "Key Insights, Actionable Recommendations & Submission Links"
    h.font.size = PptPt(26)
    h.font.bold = True
    h.font.color.rgb = WHITE
    h.space_after = PptPt(16)

    bullets = [
        "1. Control Shopping Spikes (r = 0.930): Capping Shopping at INR 4,000/month prevents all 3 monthly breaches (Aug, Oct, Dec) and boosts cumulative savings by INR 14,100.",
        "2. Retain Fixed Rent Outliers: Tukey 1.5× IQR (fence INR 11,150) flags 6 Housing & Rent rows (INR 13,500) that represent genuine core housing commitments (35.47%).",
        "3. Mid-Month PL/SQL Alerting: Running check_monthly_budget on the 20th detects NEAR LIMIT (>=80%) early to prevent month-end impulse spending.",
        f"4. GitHub Repository (Linked in SRS): {GITHUB_URL}",
        f"5. Live Deployed Web App (GitHub Pages): {DEPLOY_URL}",
        "6. Key Deliverables: notebooks/Analysis.ipynb | docs/Personal_Expense_Tracker_Master_Report.pdf | oracle/ | excel/",
    ]
    for b in bullets:
        bp = tf11.add_paragraph()
        bp.text = b
        bp.font.size = PptPt(14)
        bp.font.color.rgb = RGBColor(226, 232, 240)
        bp.space_after = PptPt(12)

    out_pptx = PRES_DIR / "Personal_Expense_Tracker_Presentation.pptx"
    prs.save(out_pptx)
    return out_pptx


if __name__ == "__main__":
    kpis_data = json.loads((REPORTS_DIR / "kpis.json").read_text(encoding="utf-8"))
    srs_docx = build_srs_docx(kpis_data)
    rep_docx = build_report_docx(kpis_data)
    pptx_file = build_presentation_pptx(kpis_data)
    print(f"Generated:\n - {srs_docx}\n - {rep_docx}\n - {pptx_file}")
