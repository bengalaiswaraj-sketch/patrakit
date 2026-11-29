"""Excel (.xlsx) renderer."""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

from patrakit.errors import RenderResult, RenderWarning
from patrakit.formats import excel_number_format, format_value, humanize_key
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
from patrakit.security import safe_sheet_name, sanitize_string_cell
from patrakit.theme import ThemeConfig


def _hex_to_fill(hex_color: str) -> PatternFill:
    return PatternFill(start_color=hex_color.lstrip("#"), end_color=hex_color.lstrip("#"), fill_type="solid")


def _hex_to_font(hex_color: str, name: str = "Calibri", bold: bool = False, size: int = 11) -> Font:
    return Font(name=name, color=hex_color.lstrip("#"), bold=bold, size=size)


def render_xlsx(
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
    wb = Workbook()
    ws_summary = wb.active
    ws_summary.title = "Summary"
    used_names: set[str] = {"Summary"}

    table_font = theme.fonts.office_safe_resolve("table")
    heading_font = theme.fonts.office_safe_resolve("heading")
    body_font = theme.fonts.office_safe_resolve("body")

    header_fill = _hex_to_fill(theme.colors.table_header)
    header_font = _hex_to_font(theme.colors.table_header_text, name=table_font, bold=True, size=11)
    stripe_fill = _hex_to_fill(theme.colors.table_stripe)

    row_num = 1
    ws_summary.cell(row=row_num, column=1, value=title).font = Font(
        name=heading_font, size=18, bold=True, color=theme.colors.primary.lstrip("#")
    )
    ws_summary.merge_cells(start_row=row_num, start_column=1, end_row=row_num, end_column=4)
    row_num += 1

    if subtitle:
        ws_summary.cell(row=row_num, column=1, value=subtitle).font = Font(
            name=body_font, size=13, color="666666"
        )
        row_num += 1

    row_num += 1

    table_counter = 0
    chart_counter = 0

    for i, block in enumerate(blocks):
        bid = block_ids[i] if block_ids else f"b{i + 1}"

        if isinstance(block, HeadingBlock):
            cell = ws_summary.cell(row=row_num, column=1, value=block.text)
            sizes = {1: 16, 2: 13, 3: 11}
            cell.font = Font(
                name=heading_font, size=sizes.get(block.level, 11),
                bold=True, color=theme.colors.primary.lstrip("#")
            )
            row_num += 2

        elif isinstance(block, TextBlock):
            for para in block.text.split("\n\n"):
                cell = ws_summary.cell(row=row_num, column=1, value=sanitize_string_cell(para.strip()))
                cell.font = Font(name=body_font, size=11)
                cell.alignment = Alignment(wrap_text=True)
                ws_summary.merge_cells(start_row=row_num, start_column=1, end_row=row_num, end_column=4)
                row_num += 1
            row_num += 1

        elif isinstance(block, BulletListBlock):
            for item in block.items:
                cell = ws_summary.cell(row=row_num, column=1, value=f"• {sanitize_string_cell(item)}")
                cell.font = Font(name=body_font, size=11)
                row_num += 1
            row_num += 1

        elif isinstance(block, KPIRowBlock):
            for j, kpi in enumerate(block.items):
                col = j + 1
                val_cell = ws_summary.cell(row=row_num, column=col, value=sanitize_string_cell(kpi.value))
                val_cell.font = Font(name=heading_font, size=16, bold=True, color=theme.colors.primary.lstrip("#"))
                val_cell.alignment = Alignment(horizontal="center")
                label_cell = ws_summary.cell(row=row_num + 1, column=col, value=sanitize_string_cell(kpi.label))
                label_cell.font = Font(name=body_font, size=9, color="666666")
                label_cell.alignment = Alignment(horizontal="center")
            row_num += 3

        elif isinstance(block, TableBlock):
            table_counter += 1
            columns = block.columns
            if not columns:
                keys = list(block.rows[0].keys()) if block.rows else []
                columns = [ColumnDef(key=k, label=humanize_key(k), format="text") for k in keys]

            raw_name = columns[0].label or f"Table {table_counter}" if columns else f"Table {table_counter}"
            sheet_name, changed = safe_sheet_name(raw_name, used_names)
            if changed:
                warnings.append(RenderWarning(
                    code=RenderWarning.SHEET_NAME_CHANGED,
                    message=f"Sheet name changed to '{sheet_name}'",
                    block_id=bid,
                ))
            used_names.add(sheet_name)
            ws = wb.create_sheet(title=sheet_name)

            for j, col in enumerate(columns):
                cell = ws.cell(row=1, column=j + 1, value=sanitize_string_cell(col.label or humanize_key(col.key)))
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal="center")

            for ri, row_data in enumerate(block.rows):
                for j, col in enumerate(columns):
                    raw = row_data.get(col.key)
                    cell = ws.cell(row=ri + 2, column=j + 1)

                    if raw is None:
                        cell.value = ""
                    elif col.format == "text" or col.format.startswith("text"):
                        cell.value = sanitize_string_cell(str(raw))
                    else:
                        try:
                            if isinstance(raw, str):
                                cell.value = sanitize_string_cell(raw)
                            else:
                                cell.value = raw
                                nf = excel_number_format(col.format)
                                if nf:
                                    cell.number_format = nf
                        except (ValueError, TypeError):
                            cell.value = sanitize_string_cell(str(raw))

                    cell.font = Font(name=table_font, size=10)
                    if ri % 2 == 1:
                        cell.fill = stripe_fill

            for j in range(len(columns)):
                col_letter = get_column_letter(j + 1)
                max_width = max(
                    len(str(ws.cell(row=r, column=j + 1).value or ""))
                    for r in range(1, min(len(block.rows) + 2, 100))
                )
                ws.column_dimensions[col_letter].width = min(max(max_width + 2, 10), 50)

            ws.freeze_panes = "A2"
            ws.print_title_rows = "1:1"

        elif isinstance(block, ChartBlock):
            chart_counter += 1
            raw_name = block.title or f"Chart {chart_counter}"
            sheet_name, changed = safe_sheet_name(raw_name, used_names)
            if changed:
                warnings.append(RenderWarning(
                    code=RenderWarning.SHEET_NAME_CHANGED,
                    message=f"Sheet name changed to '{sheet_name}'",
                    block_id=bid,
                ))
            used_names.add(sheet_name)
            ws = wb.create_sheet(title=sheet_name)

            ws.cell(row=1, column=1, value=sanitize_string_cell("Category")).font = header_font
            ws.cell(row=1, column=1).fill = header_fill
            for si, series in enumerate(block.series):
                ws.cell(row=1, column=si + 2, value=sanitize_string_cell(series.name)).font = header_font
                ws.cell(row=1, column=si + 2).fill = header_fill

            for ci, cat in enumerate(block.categories):
                ws.cell(row=ci + 2, column=1, value=sanitize_string_cell(cat))
                for si, series in enumerate(block.series):
                    ws.cell(row=ci + 2, column=si + 2, value=series.values[ci])

            n_cats = len(block.categories)
            n_series = len(block.series)

            if block.chart_type == "bar":
                chart = BarChart()
            elif block.chart_type == "line":
                chart = LineChart()
            elif block.chart_type == "pie":
                chart = PieChart()
            else:
                chart = BarChart()

            if block.title:
                chart.title = block.title
            chart.style = 10

            cats = Reference(ws, min_col=1, min_row=2, max_row=n_cats + 1)
            for si in range(n_series):
                data = Reference(ws, min_col=si + 2, min_row=1, max_row=n_cats + 1)
                chart.add_data(data, titles_from_data=True)
            chart.set_categories(cats)
            chart.width = 20
            chart.height = 12

            ws.add_chart(chart, "A" + str(n_cats + 4))

            if not block.alt_text:
                warnings.append(RenderWarning(
                    code=RenderWarning.ALT_TEXT_MISSING,
                    message="Chart has no alt_text",
                    block_id=bid,
                ))

        elif isinstance(block, ImageBlock):
            if not block.alt_text:
                warnings.append(RenderWarning(
                    code=RenderWarning.ALT_TEXT_MISSING,
                    message="Image has no alt_text",
                    block_id=bid,
                ))

        elif isinstance(block, BreakBlock):
            pass

    for j in range(1, 5):
        col_letter = get_column_letter(j)
        ws_summary.column_dimensions[col_letter].width = 30

    tmp = output_path.with_suffix(".tmp.xlsx")
    try:
        wb.save(str(tmp))
        tmp.replace(output_path)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise

    return RenderResult(path=output_path, warnings=warnings)
