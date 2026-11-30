"""Renderer registry."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from patrakit.errors import RenderResult

if TYPE_CHECKING:
    from patrakit.model.blocks import Block
    from patrakit.theme import ThemeConfig


def render(
    title: str,
    subtitle: str | None,
    blocks: list[Block],
    output_path: Path,
    theme: ThemeConfig,
    asset_root: Path,
    strict_fonts: bool = False,
    block_ids: list[str] | None = None,
) -> RenderResult:
    ext = output_path.suffix.lower()
    if ext == ".docx":
        from patrakit.renderers.docx import render_docx
        return render_docx(title, subtitle, blocks, output_path, theme, asset_root, strict_fonts, block_ids)
    elif ext == ".pdf":
        from patrakit.renderers.pdf import render_pdf
        return render_pdf(title, subtitle, blocks, output_path, theme, asset_root, strict_fonts, block_ids)
    elif ext == ".pptx":
        from patrakit.renderers.pptx import render_pptx
        return render_pptx(title, subtitle, blocks, output_path, theme, asset_root, strict_fonts, block_ids)
    elif ext == ".xlsx":
        from patrakit.renderers.xlsx import render_xlsx
        return render_xlsx(title, subtitle, blocks, output_path, theme, asset_root, strict_fonts, block_ids)
    elif ext == ".html":
        from patrakit.renderers.html import render_html
        return render_html(title, subtitle, blocks, output_path, theme, asset_root, strict_fonts, block_ids)
    else:
        from patrakit.errors import ReportValidationError
        raise ReportValidationError(f"Unknown format: {ext}")
