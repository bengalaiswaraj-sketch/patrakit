"""patrakit — Describe a report once. Save it as Word, PDF, PowerPoint or Excel."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from patrakit.errors import (
    AssetError,
    FeatureNotAvailableError,
    FontNotFoundError,
    PatrakitError,
    RenderError,
    RenderResult,
    RenderWarning,
    ReportValidationError,
)
from patrakit.model.blocks import (
    Block,
    BreakBlock,
    BulletListBlock,
    ChartBlock,
    ChartSeries,
    ColumnDef,
    HeadingBlock,
    ImageBlock,
    KPIItem,
    KPIRowBlock,
    TableBlock,
    TextBlock,
)
from patrakit.model.report import ReportModel
from patrakit.builder import ReportBuilder
from patrakit.theme import Fonts, Theme

__all__ = [
    "Report",
    "Heading",
    "Text",
    "BulletList",
    "KPIRow",
    "Table",
    "Chart",
    "Image",
    "Break",
    "Theme",
    "Fonts",
    "ReportBuilder",
    "RenderResult",
    "RenderWarning",
    "PatrakitError",
    "ReportValidationError",
    "FontNotFoundError",
    "AssetError",
    "RenderError",
    "FeatureNotAvailableError",
]

__version__ = "0.2.0"


def _data_to_chart_parts(
    data: Any,
    x: str,
    y: str | list[str],
) -> tuple[list[str], list[ChartSeries]]:
    rows = _coerce_data(data)
    categories = [str(r[x]) for r in rows]
    y_names = [y] if isinstance(y, str) else y
    series = []
    for name in y_names:
        values = [r[name] for r in rows]
        series.append(ChartSeries(name=name, values=values))
    return categories, series


def _coerce_data(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return data
    try:
        import pandas as pd
        if isinstance(data, pd.DataFrame):
            return data.to_dict("records")
    except ImportError:
        pass
    raise TypeError(f"Expected list of dicts or DataFrame, got {type(data).__name__}")


class Heading:
    """A heading block."""

    def __init__(self, text: str, level: int = 1):
        self._block = HeadingBlock(text=text, level=level)

    @property
    def _model(self) -> HeadingBlock:
        return self._block


class Text:
    """A text block. A blank line starts a new paragraph."""

    def __init__(self, text: str):
        self._block = TextBlock(text=text)

    @property
    def _model(self) -> TextBlock:
        return self._block


class BulletList:
    """A bullet list block."""

    def __init__(self, items: list[str]):
        self._block = BulletListBlock(items=items)

    @property
    def _model(self) -> BulletListBlock:
        return self._block


class KPIRow:
    """A row of key performance indicators."""

    def __init__(self, mapping: dict[str, str]):
        items = [KPIItem(label=k, value=str(v)) for k, v in mapping.items()]
        self._block = KPIRowBlock(items=items)

    @property
    def _model(self) -> KPIRowBlock:
        return self._block


class Table:
    """A data table block."""

    def __init__(
        self,
        data: Any,
        columns: list[dict[str, str]] | None = None,
        formats: dict[str, str] | None = None,
    ):
        rows = _coerce_data(data)
        col_defs = None
        if columns:
            col_defs = [ColumnDef(**c) for c in columns]
        elif formats:
            keys = list(rows[0].keys()) if rows else []
            from patrakit.formats import humanize_key
            col_defs = [
                ColumnDef(key=k, label=humanize_key(k), format=formats.get(k, "text"))
                for k in keys
            ]
        self._block = TableBlock(columns=col_defs, rows=rows)

    @property
    def _model(self) -> TableBlock:
        return self._block


class Chart:
    """Chart factory with static methods for bar, line, and pie charts."""

    @staticmethod
    def bar(
        data: Any,
        x: str,
        y: str | list[str],
        title: str | None = None,
        alt_text: str | None = None,
    ) -> "_ChartWrapper":
        categories, series = _data_to_chart_parts(data, x, y)
        block = ChartBlock(
            chart_type="bar",
            categories=categories,
            series=series,
            title=title,
            alt_text=alt_text,
        )
        return _ChartWrapper(block)

    @staticmethod
    def line(
        data: Any,
        x: str,
        y: str | list[str],
        title: str | None = None,
        alt_text: str | None = None,
    ) -> "_ChartWrapper":
        categories, series = _data_to_chart_parts(data, x, y)
        block = ChartBlock(
            chart_type="line",
            categories=categories,
            series=series,
            title=title,
            alt_text=alt_text,
        )
        return _ChartWrapper(block)

    @staticmethod
    def pie(
        data: Any,
        x: str,
        y: str,
        title: str | None = None,
        alt_text: str | None = None,
    ) -> "_ChartWrapper":
        categories, series = _data_to_chart_parts(data, x, y)
        block = ChartBlock(
            chart_type="pie",
            categories=categories,
            series=series,
            title=title,
            alt_text=alt_text,
        )
        return _ChartWrapper(block)


class _ChartWrapper:
    def __init__(self, block: ChartBlock):
        self._block = block

    @property
    def _model(self) -> ChartBlock:
        return self._block


class Image:
    """An image block."""

    def __init__(
        self,
        path: str,
        alt_text: str | None = None,
        caption: str | None = None,
        width: float | None = None,
    ):
        self._block = ImageBlock(path=path, alt_text=alt_text, caption=caption, width=width)

    @property
    def _model(self) -> ImageBlock:
        return self._block


class Break:
    """A page or slide break."""

    def __init__(self):
        self._block = BreakBlock()

    @property
    def _model(self) -> BreakBlock:
        return self._block


class Report:
    """A report that can be saved to Word, PDF, PowerPoint or Excel."""

    def __init__(
        self,
        title: str,
        blocks: list[Any] | None = None,
        subtitle: str | None = None,
        theme: str | Theme = "modern",
        asset_root: str | Path | None = None,
    ):
        self._title = title
        self._subtitle = subtitle
        self._raw_blocks = blocks or []
        self._theme_input = theme
        self._asset_root = Path(asset_root) if asset_root else Path.cwd()

    @staticmethod
    def from_json(data: str | dict[str, Any], asset_root: str | Path | None = None) -> "Report":
        if isinstance(data, str):
            parsed = json.loads(data)
        else:
            parsed = data

        from patrakit.security import validate_report_limits
        json_size = len(json.dumps(parsed)) if isinstance(data, str) else len(json.dumps(parsed))
        validate_report_limits(len(parsed.get("blocks", [])), json_size)

        try:
            model = ReportModel.model_validate(parsed)
        except ValidationError as e:
            raise ReportValidationError(str(e)) from e

        report = Report.__new__(Report)
        report._title = model.title
        report._subtitle = model.subtitle
        report._raw_blocks = []
        report._asset_root = Path(asset_root) if asset_root else Path.cwd()

        from patrakit.model.report import ThemeObject
        if isinstance(model.theme, str):
            report._theme_input = model.theme
        elif isinstance(model.theme, ThemeObject):
            fonts_obj = None
            if model.theme.fonts:
                fonts_obj = Fonts(
                    family=model.theme.fonts.family,
                    heading=model.theme.fonts.heading,
                    body=model.theme.fonts.body,
                    table=model.theme.fonts.table,
                    code=model.theme.fonts.code,
                    fallback=model.theme.fonts.fallback,
                )
            report._theme_input = Theme(
                base=model.theme.base,
                fonts=fonts_obj,
                colors={k: v for k, v in {
                    "primary": model.theme.colors.primary if model.theme.colors else None,
                    "accent": model.theme.colors.accent if model.theme.colors else None,
                    "text": model.theme.colors.text if model.theme.colors else None,
                }.items() if v is not None} if model.theme.colors else None,
                logo=model.theme.logo,
                header=model.theme.header,
                footer=model.theme.footer,
            )
        else:
            report._theme_input = "modern"

        report._json_blocks = model.blocks
        return report

    @staticmethod
    def from_file(path: str | Path) -> "Report":
        path = Path(path)
        text = path.read_text(encoding="utf-8")
        if path.suffix.lower() in (".md", ".markdown"):
            return Report.from_markdown(text, asset_root=path.parent)
        return Report.from_json(text, asset_root=path.parent)

    @staticmethod
    def from_markdown(
        text: str,
        *,
        theme: str = "modern",
        asset_root: str | Path | None = None,
    ) -> "Report":
        """Parse Markdown text into a Report.

        Supports headings, paragraphs, bullet lists, tables, and images.
        """
        from patrakit.markdown_parser import parse_markdown

        parsed = parse_markdown(text)
        report_dict: dict[str, Any] = {
            "schema_version": "1.0",
            "title": parsed["title"] or "Report",
            "theme": theme,
            "blocks": parsed["blocks"],
        }
        return Report.from_json(report_dict, asset_root=asset_root)

    @staticmethod
    def from_prompt(
        prompt: str,
        *,
        provider: str | None = None,
        model: str | None = None,
        api_key: str | None = None,
        base_url: str | None = None,
        max_retries: int = 1,
        theme: str | None = None,
    ) -> "Report":
        """Generate a Report from a natural-language description using the caller's LLM.

        Requires an API key for one of: OpenAI, Anthropic, or Google.
        Set via environment variable or pass explicitly.
        """
        from patrakit.ai import report_from_prompt

        report_dict = report_from_prompt(
            prompt,
            provider=provider,
            model=model,
            api_key=api_key,
            base_url=base_url,
            max_retries=max_retries,
        )
        if theme:
            report_dict["theme"] = theme
        return Report.from_json(report_dict)

    def to_dict(self) -> dict[str, Any]:
        blocks_data = []
        for b in self._get_block_models():
            blocks_data.append(b.model_dump(mode="json"))
        return {
            "schema_version": "1.0",
            "title": self._title,
            "subtitle": self._subtitle,
            "theme": self._theme_input if isinstance(self._theme_input, str) else "modern",
            "blocks": blocks_data,
        }

    def save(
        self,
        path: str | Path,
        *,
        strict_fonts: bool = False,
        template: Any = None,
        layout: str | None = None,
        llm_config: Any = None,
        llm_profile: str | None = None,
    ) -> RenderResult:
        from patrakit.security import validate_output_extension
        path = Path(path)
        ext = validate_output_extension(path)

        if template is not None:
            raise FeatureNotAvailableError("template")
        if layout == "ai":
            raise FeatureNotAvailableError("AI layout")
        if layout is not None and layout != "ai":
            raise ReportValidationError(f"Unknown layout: '{layout}'. Only 'ai' is supported (Pro feature).")
        if llm_config is not None or llm_profile is not None:
            if layout != "ai":
                raise ReportValidationError("llm_config and llm_profile require layout='ai'")

        theme_config = self._resolve_theme()
        block_models = self._get_block_models()
        block_ids = [f"b{i + 1}" for i in range(len(block_models))]

        path.parent.mkdir(parents=True, exist_ok=True)

        from patrakit.renderers import render
        return render(
            title=self._title,
            subtitle=self._subtitle,
            blocks=block_models,
            output_path=path,
            theme=theme_config,
            asset_root=self._asset_root,
            strict_fonts=strict_fonts,
            block_ids=block_ids,
        )

    def _resolve_theme(self):
        from patrakit.theme import BUILTIN_THEMES, ThemeConfig
        if isinstance(self._theme_input, Theme):
            return self._theme_input.config
        if isinstance(self._theme_input, str):
            if self._theme_input in BUILTIN_THEMES:
                return copy.deepcopy(BUILTIN_THEMES[self._theme_input])
            raise ReportValidationError(
                f"Unknown theme '{self._theme_input}'. "
                f"Available: {', '.join(BUILTIN_THEMES)}. "
                "Or use Theme.load('path/to/theme.yaml')."
            )
        return copy.deepcopy(BUILTIN_THEMES["modern"])

    def _get_block_models(self) -> list[Block]:
        if hasattr(self, "_json_blocks"):
            return list(self._json_blocks)
        models = []
        for b in self._raw_blocks:
            if hasattr(b, "_model"):
                models.append(b._model)
            elif hasattr(b, "_block"):
                models.append(b._block)
            elif isinstance(b, (HeadingBlock, TextBlock, BulletListBlock, KPIRowBlock,
                                TableBlock, ChartBlock, ImageBlock, BreakBlock)):
                models.append(b)
            else:
                raise ReportValidationError(f"Unknown block type: {type(b).__name__}")
        return models
