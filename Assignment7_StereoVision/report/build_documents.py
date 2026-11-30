"""Build the report and derivation guide PDFs from the project source files."""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = Path(__file__).resolve().parent
FIG_DIR = REPORT_DIR / "figures"
FIG_DIR.mkdir(exist_ok=True)

FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
ITALIC = "/System/Library/Fonts/Supplemental/Arial Italic.ttf"
pdfmetrics.registerFont(TTFont("Arial", FONT))
pdfmetrics.registerFont(TTFont("Arial-Bold", BOLD))
pdfmetrics.registerFont(TTFont("Arial-Italic", ITALIC))
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic", boldItalic="Arial-Bold")

INK = colors.HexColor("#1D2939")
TEAL = colors.HexColor("#087E8B")
PALE = colors.HexColor("#EAF4F5")
MUTED = colors.HexColor("#5C6770")


def inline_markup(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", r'<font name="Courier">\1</font>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<link href="\2" color="#087E8B">\1</link>', text)
    return text.replace("\n", "<br/>")


def styles():
    base = getSampleStyleSheet()
    base.add(ParagraphStyle(name="DocTitle", fontName="Arial-Bold", fontSize=25, leading=30, textColor=INK, alignment=TA_LEFT, spaceAfter=16))
    base.add(ParagraphStyle(name="SubTitle", fontName="Arial", fontSize=11, leading=16, textColor=MUTED, spaceAfter=5))
    base.add(ParagraphStyle(name="H1x", fontName="Arial-Bold", fontSize=17, leading=22, textColor=INK, spaceBefore=16, spaceAfter=8, keepWithNext=True))
    base.add(ParagraphStyle(name="H2x", fontName="Arial-Bold", fontSize=12.5, leading=15, textColor=TEAL, spaceBefore=10, spaceAfter=4, keepWithNext=True))
    base.add(ParagraphStyle(name="H3x", fontName="Arial-Bold", fontSize=10.2, leading=13, textColor=INK, spaceBefore=7, spaceAfter=3, keepWithNext=True))
    base.add(ParagraphStyle(name="Bodyx", fontName="Arial", fontSize=8.9, leading=12.5, textColor=INK, spaceAfter=5, alignment=TA_LEFT))
    base.add(ParagraphStyle(name="Bulletx", fontName="Arial", fontSize=8.9, leading=12, leftIndent=15, firstLineIndent=-9, bulletIndent=0, textColor=INK, spaceAfter=3))
    base.add(ParagraphStyle(name="CodeX", fontName="Courier", fontSize=8.0, leading=11, leftIndent=10, rightIndent=10, textColor=INK, backColor=PALE, borderPadding=7, spaceBefore=4, spaceAfter=8))
    base.add(ParagraphStyle(name="Notice", fontName="Arial-Bold", fontSize=9.3, leading=14, textColor=colors.HexColor("#875B00"), backColor=colors.HexColor("#FFF4D6"), borderPadding=8, spaceBefore=5, spaceAfter=10))
    return base


STYLES = styles()


def parse_markdown(path: Path, *, add_figures: bool = False, skip_front: bool = False):
    lines = path.read_text(encoding="utf-8").splitlines()
    story = []
    i = 0
    skipped_title = False
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith("```"):
            block = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            story.append(Paragraph("<br/>".join(html.escape(row) for row in block), STYLES["CodeX"]))
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [cell.strip() for cell in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r"[-: ]+", cell or " ") for cell in cells):
                    rows.append([Paragraph(inline_markup(cell), STYLES["Bodyx"]) for cell in cells])
                i += 1
            if rows:
                table = Table(rows, repeatRows=1, hAlign="LEFT")
                table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), PALE),
                    ("TEXTCOLOR", (0, 0), (-1, 0), INK),
                    ("FONTNAME", (0, 0), (-1, 0), "Arial-Bold"),
                    ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C7D3D7")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]))
                story.extend([table, Spacer(1, 8)])
            continue
        if line.startswith("# "):
            title = line[2:].strip()
            if skip_front and not skipped_title:
                skipped_title = True
            else:
                story.append(Paragraph(inline_markup(title), STYLES["H1x"]))
                if add_figures and title.startswith("Part 1:"):
                    story.append(Image(str(FIG_DIR / "stereo_sample.png"), width=6.8 * inch, height=2.35 * inch))
                if add_figures and title.startswith("Part 3:"):
                    story.append(Image(str(FIG_DIR / "room_envelope.png"), width=5.8 * inch, height=4.15 * inch))
            i += 1
            continue
        if line.startswith("## "):
            story.append(Paragraph(inline_markup(line[3:]), STYLES["H2x"]))
            if add_figures and line[3:].startswith("Part 1:"):
                story.append(Image(str(FIG_DIR / "stereo_sample.png"), width=6.8 * inch, height=2.45 * inch))
            if add_figures and line[3:].startswith("Part 3:"):
                story.append(Image(str(FIG_DIR / "room_envelope.png"), width=5.2 * inch, height=3.48 * inch))
            i += 1
            continue
        if line.startswith("### "):
            story.append(Paragraph(inline_markup(line[4:]), STYLES["H3x"]))
            i += 1
            continue
        if line.startswith("- "):
            story.append(Paragraph("• " + inline_markup(line[2:]), STYLES["Bulletx"]))
            i += 1
            continue
        if re.match(r"\d+\. ", line):
            story.append(Paragraph(inline_markup(line), STYLES["Bulletx"]))
            i += 1
            continue
        if line.startswith("**Required handwritten appendix:"):
            story.append(Paragraph(inline_markup(line), STYLES["Notice"]))
            i += 1
            continue
        story.append(Paragraph(inline_markup(line), STYLES["Bodyx"]))
        i += 1
    return story


def footer(canvas, document):
    canvas.saveState()
    width, _ = letter
    canvas.setStrokeColor(colors.HexColor("#D6E1E4"))
    canvas.line(document.leftMargin, 0.58 * inch, width - document.rightMargin, 0.58 * inch)
    canvas.setFont("Arial", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(document.leftMargin, 0.38 * inch, "CSc 8830 Computer Vision | Assignment 7")
    canvas.drawRightString(width - document.rightMargin, 0.38 * inch, f"Page {document.page}")
    canvas.restoreState()


def build_pdf(title: str, md_file: Path, output: Path, *, add_figures=False, skip_front=False):
    doc = SimpleDocTemplate(
        str(output), pagesize=letter, rightMargin=0.72 * inch, leftMargin=0.72 * inch,
        topMargin=0.7 * inch, bottomMargin=0.82 * inch, title=title,
        author="Sirichandana Bikkasani",
    )
    story = []
    story.append(Paragraph(title, STYLES["DocTitle"]))
    if "Report" in title:
        story.append(Paragraph("CSc 8830 Computer Vision | Fall 2026", STYLES["SubTitle"]))
        story.append(Paragraph("Student: Sirichandana Bikkasani", STYLES["SubTitle"]))
        story.append(Paragraph("Draft status: add the handwritten Part 2 pages before Classroom submission.", STYLES["Notice"]))
        story.append(Spacer(1, 0.2 * inch))
    else:
        story.append(Paragraph("Use this as a reference. The submitted derivation must be in your own handwriting or scanned handwriting.", STYLES["Notice"]))
        story.append(Spacer(1, 0.12 * inch))
    story.extend(parse_markdown(md_file, add_figures=add_figures, skip_front=skip_front))
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


def main():
    if not (FIG_DIR / "stereo_sample.png").exists() or not (FIG_DIR / "room_envelope.png").exists():
        raise FileNotFoundError("Run build_figures.py with the project Python before building the PDFs")
    build_pdf("Assignment 7 Report", REPORT_DIR / "Report_Content.md", REPORT_DIR / "Assignment7_Report.pdf", add_figures=True, skip_front=True)
    build_pdf("Part 2 Handwritten Derivation Guide", REPORT_DIR / "Handwritten_Derivation_Guide.md", REPORT_DIR / "Handwritten_Derivation_Guide.pdf")
    build_pdf("Part 2 Concise Handwriting Reference", REPORT_DIR / "Part2_Concise_Handwriting_Reference.md", REPORT_DIR / "Part2_Concise_Handwriting_Reference.pdf")
    print("Built report and handwritten-derivation guide PDFs")


if __name__ == "__main__":
    main()
