"""PDF renderer using Typst."""

from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path
from typing import Any

from patrakit.charts import render_chart_to_svg
from patrakit.errors import RenderError, RenderResult, RenderWarning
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


_TYPST_TEMPLATE = Path(__file__).parent / "typst" / "report.typ"


def _build_report_data(
    title: str,
    subtitle: str | None,
    blocks: list[Block],
    theme: ThemeConfig,
    asset_root: Path,
    block_ids: list[str] | None,
    chart_dir: Path,
    warnings: list[RenderWarning],
) -> dict[str, Any]:
    processed_blocks: list[dict[str, Any]] = []

    for i, block in enumerate(blocks):
        bid = block_ids[i] if block_ids else f"b{i + 1}"

        if isinstance(block, HeadingBlock):
            processed_blocks.append({
                "type": "heading",
                "text": block.text,
                "level": block.level,
            })

        elif isinstance(block, TextBlock):
            processed_blocks.append({
                "type": "text",
                "text": block.text,
            })

        elif isinstance(block, BulletListBlock):
            processed_blocks.append({
                "type": "bullet_list",
                "items": block.items,
            })

        elif isinstance(block, KPIRowBlock):
            processed_blocks.append({
                "type": "kpi_row",
                "items": [{"label": k.label, "value": k.value} for k in block.items],
            })

        elif isinstance(block, TableBlock):
            columns = block.columns
            if not columns:
                keys = list(block.rows[0].keys()) if block.rows else []
                from patrakit.model.blocks import ColumnDef
                columns = [ColumnDef(key=k, label=humanize_key(k), format="text") for k in keys]

            formatted_rows = []
            for row in block.rows:
                formatted_row = {}
                for col in columns:
                    raw = row.get(col.key)
                    formatted_row[col.key] = format_value(raw, col.format) if raw is not None else ""
                formatted_rows.append(formatted_row)

            processed_blocks.append({
                "type": "table",
                "columns": [{"key": c.key, "label": c.label or humanize_key(c.key)} for c in columns],
                "rows": formatted_rows,
            })

        elif isinstance(block, ChartBlock):
            if not block.alt_text:
                warnings.append(RenderWarning(
                    code=RenderWarning.ALT_TEXT_MISSING,
                    message="Chart has no alt_text",
                    block_id=bid,
                ))
            svg_path = chart_dir / f"chart_{bid}.svg"
            svg_content = render_chart_to_svg(block, theme)
            svg_path.write_text(svg_content, encoding="utf-8")
            processed_blocks.append({
                "type": "chart",
                "svg_path": str(svg_path),
                "title": block.title,
                "alt_text": block.alt_text,
            })

        elif isinstance(block, ImageBlock):
            img_path = validate_asset_path(block.path, asset_root)
            validate_image_file(img_path)
            if not block.alt_text:
                warnings.append(RenderWarning(
                    code=RenderWarning.ALT_TEXT_MISSING,
                    message="Image has no alt_text",
                    block_id=bid,
                ))
            processed_blocks.append({
                "type": "image",
                "path": str(img_path),
                "alt_text": block.alt_text,
                "caption": block.caption,
                "width": block.width,
            })

        elif isinstance(block, BreakBlock):
            processed_blocks.append({"type": "break"})

    return {
        "title": title,
        "subtitle": subtitle,
        "theme": {
            "primary": theme.colors.primary,
            "accent": theme.colors.accent,
            "text": theme.colors.text,
            "background": theme.colors.background,
            "table_header": theme.colors.table_header,
            "table_header_text": theme.colors.table_header_text,
            "table_stripe": theme.colors.table_stripe,
        },
        "header": theme.header,
        "footer": theme.footer,
        "blocks": processed_blocks,
    }


def render_pdf(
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

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        chart_dir = tmp / "charts"
        chart_dir.mkdir()

        report_data = _build_report_data(
            title, subtitle, blocks, theme, asset_root, block_ids, chart_dir, warnings
        )

        template_src = _TYPST_TEMPLATE
        if not template_src.exists():
            raise RenderError(f"Typst template not found: {template_src}")

        typst_dir = tmp / "typst"
        typst_dir.mkdir()
        template_dest = typst_dir / "report.typ"
        shutil.copy2(template_src, template_dest)

        for block_data in report_data["blocks"]:
            if block_data["type"] == "chart":
                svg_src = Path(block_data["svg_path"])
                svg_dest = typst_dir / svg_src.name
                shutil.copy2(svg_src, svg_dest)
                block_data["svg_path"] = svg_src.name
            elif block_data["type"] == "image":
                img_src = Path(block_data["path"])
                img_dest = typst_dir / img_src.name
                shutil.copy2(img_src, img_dest)
                block_data["path"] = img_src.name

        if theme.logo:
            logo_src = Path(theme.logo)
            if logo_src.exists():
                logo_dest = typst_dir / logo_src.name
                shutil.copy2(logo_src, logo_dest)
                report_data["logo"] = logo_src.name

        json_data = json.dumps(report_data, ensure_ascii=False)
        data_json_path = typst_dir / "data.json"
        data_json_path.write_text(json_data, encoding="utf-8")

        try:
            import typst as typst_mod
            pdf_bytes = typst_mod.compile(
                str(template_dest),
                root=str(typst_dir),
            )
        except Exception as e:
            raise RenderError(f"Typst compilation failed: {e}") from e

        tmp_out = output_path.with_suffix(".tmp.pdf")
        try:
            tmp_out.write_bytes(pdf_bytes)
            tmp_out.replace(output_path)
        except Exception:
            tmp_out.unlink(missing_ok=True)
            raise

    return RenderResult(path=output_path, warnings=warnings)
