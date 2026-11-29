"""PowerPoint (.pptx) renderer."""

from __future__ import annotations

import io
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt
from pptx.dml.color import RGBColor

from patrakit.errors import RenderResult, RenderWarning
from patrakit.formats import format_value, humanize_key
from patrakit.model.blocks import (
    Block,
    BreakBlock,
    BulletListBlock,
    ChartBlock,
    ColumnDef,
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


def _set_pptx_font(run, font_name: str, theme: ThemeConfig) -> None:
    run.font.name = font_name
    r = run._r
    from pptx.oxml.ns import qn
    rpr = r.find(qn("a:rPr"))
    if rpr is None:
        from lxml import etree
        rpr = etree.SubElement(r, qn("a:rPr"))
    rpr.set("lang", "en-US")
    cs = rpr.find(qn("a:cs"))
    if cs is None:
        from lxml import etree
        cs = etree.SubElement(rpr, qn("a:cs"))
    cs.set("typeface", font_name)
    ea = rpr.find(qn("a:ea"))
    if ea is None:
        from lxml import etree
        ea = etree.SubElement(rpr, qn("a:ea"))
    ea.set("typeface", font_name)


def render_pptx(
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
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    heading_font = theme.fonts.office_safe_resolve("heading")
    body_font = theme.fonts.office_safe_resolve("body")
    table_font = theme.fonts.office_safe_resolve("table")

    title_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(title_layout)
    slide.shapes.title.text = title
    for run in slide.shapes.title.text_frame.paragraphs[0].runs:
        run.font.color.rgb = _hex_to_rgb(theme.colors.primary)
        _set_pptx_font(run, heading_font, theme)
    if subtitle and slide.placeholders[1]:
        slide.placeholders[1].text = subtitle

    current_slide = None
    content_tf = None
    overview_items: list[Block] = []
    first_heading_seen = False

    def _new_content_slide(heading_text: str | None = None) -> tuple:
        nonlocal current_slide, content_tf
        layout = prs.slide_layouts[1]
        s = prs.slides.add_slide(layout)
        if heading_text:
            s.shapes.title.text = heading_text
            for run in s.shapes.title.text_frame.paragraphs[0].runs:
                run.font.color.rgb = _hex_to_rgb(theme.colors.primary)
                _set_pptx_font(run, heading_font, theme)
        body = s.placeholders[1]
        tf = body.text_frame
        tf.clear()
        current_slide = s
        content_tf = tf
        return s, tf

    segments: list[tuple[str | None, list[tuple[Block, str]]]] = []
    current_heading: str | None = None
    current_items: list[tuple[Block, str]] = []

    for i, block in enumerate(blocks):
        bid = block_ids[i] if block_ids else f"b{i + 1}"
        if isinstance(block, HeadingBlock) and block.level == 1:
            if current_items or current_heading is not None:
                segments.append((current_heading, current_items))
            current_heading = block.text
            current_items = []
            first_heading_seen = True
        elif isinstance(block, BreakBlock):
            if current_items or current_heading is not None:
                segments.append((current_heading, current_items))
            current_heading = None
            current_items = []
        else:
            current_items.append((block, bid))

    if current_items or current_heading is not None:
        segments.append((current_heading, current_items))

    if not first_heading_seen and segments:
        heading, items = segments[0]
        if heading is None:
            segments[0] = ("Overview", items)

    for heading_text, items in segments:
        slide, tf = _new_content_slide(heading_text)

        for block, bid in items:
            if isinstance(block, HeadingBlock):
                p = tf.add_paragraph()
                p.text = block.text
                p.level = block.level - 1
                p.font.bold = True
                p.font.size = Pt(16 if block.level == 2 else 14)
                p.font.color.rgb = _hex_to_rgb(theme.colors.primary)

            elif isinstance(block, TextBlock):
                for para_text in block.text.split("\n\n"):
                    p = tf.add_paragraph()
                    p.text = para_text.strip()
                    p.font.size = Pt(14)
                    p.font.color.rgb = _hex_to_rgb(theme.colors.text)

            elif isinstance(block, BulletListBlock):
                for item in block.items:
                    p = tf.add_paragraph()
                    p.text = item
                    p.level = 0
                    p.font.size = Pt(14)

            elif isinstance(block, KPIRowBlock):
                left = Inches(0.5)
                top = Inches(2.5)
                kpi_width = Inches(2.5)
                kpi_height = Inches(1.5)
                for j, kpi in enumerate(block.items):
                    x = left + j * (kpi_width + Inches(0.3))
                    shape = current_slide.shapes.add_textbox(x, top, kpi_width, kpi_height)
                    stf = shape.text_frame
                    stf.word_wrap = True
                    p_val = stf.paragraphs[0]
                    p_val.alignment = PP_ALIGN.CENTER
                    run_val = p_val.add_run()
                    run_val.text = kpi.value
                    run_val.font.size = Pt(28)
                    run_val.font.bold = True
                    run_val.font.color.rgb = _hex_to_rgb(theme.colors.primary)
                    p_label = stf.add_paragraph()
                    p_label.alignment = PP_ALIGN.CENTER
                    run_label = p_label.add_run()
                    run_label.text = kpi.label
                    run_label.font.size = Pt(12)
                    run_label.font.color.rgb = _hex_to_rgb("#666666")

            elif isinstance(block, TableBlock):
                columns = block.columns
                if not columns:
                    keys = list(block.rows[0].keys()) if block.rows else []
                    columns = [ColumnDef(key=k, label=humanize_key(k), format="text") for k in keys]

                rows_per_slide = 15
                total_rows = len(block.rows)
                for start in range(0, total_rows, rows_per_slide):
                    if start > 0:
                        slide, tf = _new_content_slide(heading_text)
                        warnings.append(RenderWarning(
                            code=RenderWarning.TABLE_SPLIT,
                            message=f"Table split across slides (rows {start + 1}-{min(start + rows_per_slide, total_rows)})",
                            block_id=bid,
                        ))
                    chunk = block.rows[start:start + rows_per_slide]
                    n_rows = len(chunk) + 1
                    n_cols = len(columns)
                    left = Inches(0.5)
                    top = Inches(2.0)
                    width = Inches(12)
                    height = Inches(0.4) * n_rows
                    tbl = current_slide.shapes.add_table(n_rows, n_cols, left, top, width, height).table
                    for j, col in enumerate(columns):
                        cell = tbl.cell(0, j)
                        cell.text = col.label or humanize_key(col.key)
                    for ri, row_data in enumerate(chunk):
                        for j, col in enumerate(columns):
                            cell = tbl.cell(ri + 1, j)
                            raw = row_data.get(col.key)
                            cell.text = format_value(raw, col.format) if raw is not None else ""

            elif isinstance(block, ChartBlock):
                chart_data = CategoryChartData()
                chart_data.categories = block.categories
                for series in block.series:
                    chart_data.add_series(series.name, series.values)

                ct = {
                    "bar": XL_CHART_TYPE.COLUMN_CLUSTERED,
                    "line": XL_CHART_TYPE.LINE_MARKERS,
                    "pie": XL_CHART_TYPE.PIE,
                }[block.chart_type]

                left = Inches(1)
                top = Inches(2.0)
                cx = Inches(10)
                cy = Inches(5)
                chart_shape = current_slide.shapes.add_chart(ct, left, top, cx, cy, chart_data)
                chart = chart_shape.chart
                if block.title:
                    chart.has_title = True
                    chart.chart_title.text_frame.paragraphs[0].text = block.title

                if not block.alt_text:
                    warnings.append(RenderWarning(
                        code=RenderWarning.ALT_TEXT_MISSING,
                        message="Chart has no alt_text",
                        block_id=bid,
                    ))

            elif isinstance(block, ImageBlock):
                img_path = validate_asset_path(block.path, asset_root)
                validate_image_file(img_path)
                width = Inches(10 * (block.width or 0.8))
                left = Inches((13.333 - width / Inches(1)) / 2)
                top = Inches(2.0)
                current_slide.shapes.add_picture(str(img_path), left, top, width=width)
                if not block.alt_text:
                    warnings.append(RenderWarning(
                        code=RenderWarning.ALT_TEXT_MISSING,
                        message="Image has no alt_text",
                        block_id=bid,
                    ))

    tmp = output_path.with_suffix(".tmp.pptx")
    try:
        prs.save(str(tmp))
        tmp.replace(output_path)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise

    return RenderResult(path=output_path, warnings=warnings)
