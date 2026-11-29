"""Word (.docx) renderer."""

from __future__ import annotations

import io
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

from patrakit.charts import render_chart_to_png
from patrakit.errors import RenderResult, RenderWarning
from patrakit.formats import format_value, humanize_key
from patrakit.model.blocks import (
    Block,
    BreakBlock,
    BulletListBlock,
    ChartBlock,
    HeadingBlock,
    ImageBlock,
    KPIRowBlock,
    TableBlock,
    TextBlock,
)
from patrakit.security import validate_asset_path, validate_image_file
from patrakit.theme import ThemeConfig


def _hex_to_rgb(hex_color: str) -> RGBColor:
    h = hex_color.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _set_font_on_run(run, font_name: str, theme: ThemeConfig) -> None:
    run.font.name = font_name
    r = run._element
    rpr = r.find(qn("w:rPr"))
    if rpr is None:
        rpr = r.makeelement(qn("w:rPr"), {})
        r.insert(0, rpr)
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), font_name)
    rfonts.set(qn("w:hAnsi"), font_name)
    rfonts.set(qn("w:cs"), font_name)
    rfonts.set(qn("w:eastAsia"), font_name)
    for attr in [qn("w:asciiTheme"), qn("w:hAnsiTheme"), qn("w:cstheme"), qn("w:eastAsiaTheme")]:
        if attr in rfonts.attrib:
            del rfonts.attrib[attr]


def _set_cell_shading(cell, color_hex: str) -> None:
    tc = cell._element
    tcPr = tc.find(qn("w:tcPr"))
    if tcPr is None:
        tcPr = tc.makeelement(qn("w:tcPr"), {})
        tc.insert(0, tcPr)
    shading = tcPr.makeelement(qn("w:shd"), {
        qn("w:val"): "clear",
        qn("w:color"): "auto",
        qn("w:fill"): color_hex.lstrip("#"),
    })
    existing = tcPr.find(qn("w:shd"))
    if existing is not None:
        tcPr.remove(existing)
    tcPr.append(shading)


def render_docx(
    title: str,
    subtitle: str | None,
    blocks: list[Block],
    output_path: Path,
    theme: ThemeConfig,
    asset_root: Path,
    strict_fonts: bool = False,
    block_ids: list[str] | None = None,
) -> RenderResult:
    warnings: list[RenderWarning] = []
    doc = Document()

    heading_font = theme.fonts.office_safe_resolve("heading")
    body_font = theme.fonts.office_safe_resolve("body")
    table_font = theme.fonts.office_safe_resolve("table")

    style = doc.styles["Normal"]
    font = style.font
    font.name = body_font
    font.size = Pt(11)
    font.color.rgb = _hex_to_rgb(theme.colors.text)

    if theme.header or theme.footer:
        section = doc.sections[0]
        if theme.header:
            header = section.header
            header.is_linked_to_previous = False
            p = header.paragraphs[0]
            p.text = theme.header
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            run = p.runs[0] if p.runs else p.add_run(theme.header)
            run.font.size = Pt(9)
            run.font.color.rgb = _hex_to_rgb("#888888")
        if theme.footer:
            footer = section.footer
            footer.is_linked_to_previous = False
            p = footer.paragraphs[0]
            p.text = theme.footer
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.runs[0] if p.runs else p.add_run(theme.footer)
            run.font.size = Pt(8)
            run.font.color.rgb = _hex_to_rgb("#888888")

    if theme.logo:
        try:
            logo_path = validate_asset_path(theme.logo, asset_root)
            validate_image_file(logo_path)
            doc.add_picture(str(logo_path), width=Inches(1.5))
            last_para = doc.paragraphs[-1]
            last_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        except Exception:
            pass

    p_title = doc.add_heading(title, level=0)
    for run in p_title.runs:
        _set_font_on_run(run, heading_font, theme)
        run.font.color.rgb = _hex_to_rgb(theme.colors.primary)

    if subtitle:
        p_sub = doc.add_paragraph(subtitle)
        p_sub.style = doc.styles["Normal"]
        run = p_sub.runs[0]
        run.font.size = Pt(13)
        run.font.color.rgb = _hex_to_rgb("#666666")

    for i, block in enumerate(blocks):
        bid = block_ids[i] if block_ids else f"b{i + 1}"

        if isinstance(block, HeadingBlock):
            p = doc.add_heading(block.text, level=block.level)
            for run in p.runs:
                _set_font_on_run(run, heading_font, theme)
                run.font.color.rgb = _hex_to_rgb(theme.colors.primary)

        elif isinstance(block, TextBlock):
            for para_text in block.text.split("\n\n"):
                p = doc.add_paragraph(para_text.strip())
                for run in p.runs:
                    _set_font_on_run(run, body_font, theme)

        elif isinstance(block, BulletListBlock):
            for item in block.items:
                p = doc.add_paragraph(item, style="List Bullet")
                for run in p.runs:
                    _set_font_on_run(run, body_font, theme)

        elif isinstance(block, KPIRowBlock):
            table = doc.add_table(rows=1, cols=len(block.items))
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            row = table.rows[0]
            for j, kpi in enumerate(block.items):
                cell = row.cells[j]
                p_val = cell.paragraphs[0]
                p_val.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run_val = p_val.add_run(kpi.value)
                run_val.font.size = Pt(20)
                run_val.font.bold = True
                run_val.font.color.rgb = _hex_to_rgb(theme.colors.primary)
                _set_font_on_run(run_val, heading_font, theme)
                p_label = cell.add_paragraph()
                p_label.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run_label = p_label.add_run(kpi.label)
                run_label.font.size = Pt(9)
                run_label.font.color.rgb = _hex_to_rgb("#666666")
                _set_font_on_run(run_label, body_font, theme)
                _set_cell_shading(cell, "#F5F5F5")

        elif isinstance(block, TableBlock):
            columns = block.columns
            if not columns:
                if block.rows:
                    keys = list(block.rows[0].keys())
                else:
                    keys = []
                columns = [
                    type("ColumnDef", (), {"key": k, "label": humanize_key(k), "format": "text"})()
                    for k in keys
                ]

            if len(block.rows) > 50:
                warnings.append(RenderWarning(
                    code=RenderWarning.CONTENT_OVERFLOW,
                    message=f"Table has {len(block.rows)} rows, which may not display well in Word",
                    block_id=bid,
                ))

            table = doc.add_table(rows=1, cols=len(columns))
            table.style = "Table Grid"
            header_row = table.rows[0]
            header_row.repeat = True
            for j, col in enumerate(columns):
                cell = header_row.cells[j]
                cell.text = col.label or humanize_key(col.key)
                _set_cell_shading(cell, theme.colors.table_header)
                for run in cell.paragraphs[0].runs:
                    run.font.bold = True
                    run.font.color.rgb = _hex_to_rgb(theme.colors.table_header_text)
                    run.font.size = Pt(10)
                    _set_font_on_run(run, table_font, theme)

            for row_data in block.rows:
                row = table.add_row()
                for j, col in enumerate(columns):
                    cell = row.cells[j]
                    raw_val = row_data.get(col.key)
                    formatted = format_value(raw_val, col.format) if raw_val is not None else ""
                    cell.text = formatted
                    for run in cell.paragraphs[0].runs:
                        run.font.size = Pt(10)
                        _set_font_on_run(run, table_font, theme)

        elif isinstance(block, ChartBlock):
            if not block.alt_text:
                warnings.append(RenderWarning(
                    code=RenderWarning.ALT_TEXT_MISSING,
                    message="Chart has no alt_text",
                    block_id=bid,
                ))
            png_data = render_chart_to_png(block, theme)
            stream = io.BytesIO(png_data)
            doc.add_picture(stream, width=Inches(5.5))
            last_para = doc.paragraphs[-1]
            last_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

        elif isinstance(block, ImageBlock):
            img_path = validate_asset_path(block.path, asset_root)
            validate_image_file(img_path)
            if not block.alt_text:
                warnings.append(RenderWarning(
                    code=RenderWarning.ALT_TEXT_MISSING,
                    message="Image has no alt_text",
                    block_id=bid,
                ))
            width = Inches(5.5 * (block.width or 1.0))
            doc.add_picture(str(img_path), width=width)
            last_para = doc.paragraphs[-1]
            last_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if block.caption:
                p_cap = doc.add_paragraph(block.caption)
                p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in p_cap.runs:
                    run.font.size = Pt(9)
                    run.font.italic = True
                    run.font.color.rgb = _hex_to_rgb("#666666")

        elif isinstance(block, BreakBlock):
            doc.add_page_break()

    tmp = output_path.with_suffix(".tmp.docx")
    try:
        doc.save(str(tmp))
        tmp.replace(output_path)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise

    return RenderResult(path=output_path, warnings=warnings)
