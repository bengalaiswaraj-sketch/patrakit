"""HTML renderer — self-contained single-file output."""

from __future__ import annotations

import base64
from pathlib import Path
from typing import Any

from patrakit.charts import render_chart_to_svg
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


def render_html(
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
    parts: list[str] = []

    for i, block in enumerate(blocks):
        bid = block_ids[i] if block_ids else f"b{i + 1}"
        parts.append(_render_block(block, bid, theme, asset_root, warnings))

    body = "\n".join(parts)
    css = _build_css(theme)
    subtitle_html = f'<p class="subtitle">{_esc(subtitle)}</p>' if subtitle else ""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_esc(title)}</title>
<style>
{css}
</style>
</head>
<body>
<div class="report">
<header class="report-header">
{f'<div class="header-text">{_esc(theme.header)}</div>' if theme.header else ''}
<h1 class="report-title">{_esc(title)}</h1>
{subtitle_html}
</header>
<main class="report-body">
{body}
</main>
{f'<footer class="report-footer">{_esc(theme.footer)}</footer>' if theme.footer else ''}
</div>
</body>
</html>
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")
    return RenderResult(path=output_path, warnings=warnings)


def _esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _render_block(
    block: Block,
    bid: str,
    theme: ThemeConfig,
    asset_root: Path,
    warnings: list[RenderWarning],
) -> str:
    if isinstance(block, HeadingBlock):
        tag = f"h{min(block.level + 1, 4)}"
        return f'<{tag} id="{bid}">{_esc(block.text)}</{tag}>'

    if isinstance(block, TextBlock):
        paragraphs = block.text.split("\n\n")
        ps = "".join(f"<p>{_esc(p.strip())}</p>" for p in paragraphs if p.strip())
        return f'<div class="text-block" id="{bid}">{ps}</div>'

    if isinstance(block, BulletListBlock):
        items = "".join(f"<li>{_esc(item)}</li>" for item in block.items)
        return f'<ul id="{bid}">{items}</ul>'

    if isinstance(block, KPIRowBlock):
        cards = []
        for item in block.items:
            cards.append(
                f'<div class="kpi-card">'
                f'<div class="kpi-value">{_esc(item.value)}</div>'
                f'<div class="kpi-label">{_esc(item.label)}</div>'
                f'</div>'
            )
        return f'<div class="kpi-row" id="{bid}">{"".join(cards)}</div>'

    if isinstance(block, TableBlock):
        return _render_table(block, bid)

    if isinstance(block, ChartBlock):
        svg = render_chart_to_svg(block, theme)
        alt = f' aria-label="{_esc(block.alt_text)}"' if block.alt_text else ""
        return f'<div class="chart" id="{bid}"{alt}>{svg}</div>'

    if isinstance(block, ImageBlock):
        try:
            resolved = validate_asset_path(block.path, asset_root)
            validate_image_file(resolved)
            data = resolved.read_bytes()
            ext = resolved.suffix.lower().lstrip(".")
            if ext == "svg":
                mime = "image/svg+xml"
            elif ext in ("jpg", "jpeg"):
                mime = "image/jpeg"
            else:
                mime = f"image/{ext}"
            b64 = base64.b64encode(data).decode()
            src = f"data:{mime};base64,{b64}"
        except Exception as e:
            warnings.append(RenderWarning(code="IMAGE_ERROR", message=str(e), block_id=bid))
            src = ""

        alt = _esc(block.alt_text or "")
        width_style = f' style="max-width:{int(block.width * 100)}%"' if block.width else ""
        caption = f"<figcaption>{_esc(block.caption)}</figcaption>" if block.caption else ""
        return (
            f'<figure class="image-block" id="{bid}">'
            f'<img src="{src}" alt="{alt}"{width_style}>'
            f'{caption}</figure>'
        )

    if isinstance(block, BreakBlock):
        return f'<hr class="page-break" id="{bid}">'

    return ""


def _render_table(block: TableBlock, bid: str) -> str:
    if not block.rows:
        return f'<div id="{bid}"></div>'

    columns = block.columns
    if not columns:
        from patrakit.model.blocks import ColumnDef
        keys = list(block.rows[0].keys())
        columns = [ColumnDef(key=k, label=humanize_key(k), format="text") for k in keys]

    header_cells = "".join(f"<th>{_esc(c.label or humanize_key(c.key))}</th>" for c in columns)
    header = f"<thead><tr>{header_cells}</tr></thead>"

    body_rows = []
    for row in block.rows:
        cells = []
        for col in columns:
            raw = row.get(col.key, "")
            formatted = format_value(raw, col.format)
            cells.append(f"<td>{_esc(formatted)}</td>")
        body_rows.append(f"<tr>{''.join(cells)}</tr>")

    return f'<table id="{bid}">{header}<tbody>{"".join(body_rows)}</tbody></table>'


def _build_css(theme: ThemeConfig) -> str:
    c = theme.colors
    f = theme.fonts
    heading_font = f.resolve("heading")
    body_font = f.resolve("body")

    return f"""
:root {{
    --primary: {c.primary};
    --accent: {c.accent};
    --text: {c.text};
    --bg: {c.background};
    --table-header: {c.table_header};
    --table-header-text: {c.table_header_text};
    --table-stripe: {c.table_stripe};
}}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{
    font-family: '{body_font}', system-ui, -apple-system, sans-serif;
    color: var(--text);
    background: var(--bg);
    line-height: 1.6;
    padding: 0;
}}
.report {{
    max-width: 900px;
    margin: 0 auto;
    padding: 40px 24px;
}}
.report-header {{
    border-bottom: 3px solid var(--primary);
    padding-bottom: 24px;
    margin-bottom: 32px;
}}
.header-text {{
    font-size: 0.85em;
    color: var(--primary);
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 8px;
}}
.report-title {{
    font-family: '{heading_font}', system-ui, sans-serif;
    font-size: 2em;
    color: var(--primary);
    margin: 0;
}}
.subtitle {{
    font-size: 1.1em;
    color: #666;
    margin-top: 4px;
}}
h2, h3, h4 {{
    font-family: '{heading_font}', system-ui, sans-serif;
    color: var(--primary);
    margin-top: 28px;
    margin-bottom: 12px;
}}
h2 {{ font-size: 1.5em; }}
h3 {{ font-size: 1.25em; }}
h4 {{ font-size: 1.1em; }}
.text-block p {{
    margin-bottom: 12px;
}}
ul {{
    margin: 12px 0 12px 24px;
}}
ul li {{
    margin-bottom: 6px;
}}
.kpi-row {{
    display: flex;
    gap: 16px;
    flex-wrap: wrap;
    margin: 20px 0;
}}
.kpi-card {{
    flex: 1;
    min-width: 140px;
    background: var(--primary);
    color: #fff;
    padding: 20px;
    border-radius: 8px;
    text-align: center;
}}
.kpi-value {{
    font-size: 1.6em;
    font-weight: 700;
    line-height: 1.2;
}}
.kpi-label {{
    font-size: 0.85em;
    opacity: 0.9;
    margin-top: 4px;
}}
table {{
    width: 100%;
    border-collapse: collapse;
    margin: 16px 0;
    font-size: 0.95em;
}}
thead th {{
    background: var(--table-header);
    color: var(--table-header-text);
    padding: 10px 12px;
    text-align: left;
    font-weight: 600;
}}
tbody td {{
    padding: 8px 12px;
    border-bottom: 1px solid #e0e0e0;
}}
tbody tr:nth-child(even) {{
    background: var(--table-stripe);
}}
.chart {{
    margin: 20px 0;
    text-align: center;
}}
.chart svg {{
    max-width: 100%;
    height: auto;
}}
.image-block {{
    margin: 20px 0;
    text-align: center;
}}
.image-block img {{
    max-width: 100%;
    height: auto;
    border-radius: 4px;
}}
.image-block figcaption {{
    font-size: 0.85em;
    color: #666;
    margin-top: 8px;
}}
.page-break {{
    border: none;
    border-top: 2px dashed #ccc;
    margin: 32px 0;
}}
.report-footer {{
    margin-top: 40px;
    padding-top: 16px;
    border-top: 1px solid #ddd;
    font-size: 0.85em;
    color: #666;
    text-align: center;
}}
@media print {{
    .page-break {{ page-break-after: always; border: none; }}
    body {{ padding: 0; }}
    .report {{ max-width: none; padding: 0; }}
}}
@media (max-width: 600px) {{
    .report {{ padding: 20px 16px; }}
    .kpi-row {{ flex-direction: column; }}
    .kpi-card {{ min-width: auto; }}
    table {{ font-size: 0.85em; }}
    thead th, tbody td {{ padding: 6px 8px; }}
}}
"""
