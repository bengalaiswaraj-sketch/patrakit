"""Theme model, loader, and built-in themes."""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from patrakit.errors import ReportValidationError


@dataclass
class ThemeColors:
    primary: str = "#1F4E79"
    accent: str = "#C55A11"
    text: str = "#1F2328"
    background: str = "#FFFFFF"
    table_header: str = "#1F4E79"
    table_header_text: str = "#FFFFFF"
    table_stripe: str = "#F2F2F2"


@dataclass
class FontSpec:
    family: str | None = None
    heading: str | None = None
    body: str | None = None
    table: str | None = None
    code: str | None = None
    fallback: list[str] = field(default_factory=list)
    font_dirs: list[str] = field(default_factory=list)

    def resolve(self, role: str) -> str:
        specific = getattr(self, role, None)
        if specific:
            return specific
        if self.family:
            return self.family
        return "Arial"

    def office_safe_resolve(self, role: str) -> str:
        specific = getattr(self, role, None)
        if specific:
            return specific
        if self.family:
            return self.family
        return _OFFICE_SAFE_DEFAULTS.get(role, "Arial")


_OFFICE_SAFE_DEFAULTS = {
    "heading": "Calibri",
    "body": "Calibri",
    "table": "Calibri",
    "code": "Consolas",
}


@dataclass
class ThemeConfig:
    name: str = "modern"
    colors: ThemeColors = field(default_factory=ThemeColors)
    fonts: FontSpec = field(default_factory=FontSpec)
    logo: str | None = None
    header: str | None = None
    footer: str | None = None
    _base_dir: Path | None = field(default=None, repr=False)


BUILTIN_THEMES: dict[str, ThemeConfig] = {
    "modern": ThemeConfig(
        name="modern",
        colors=ThemeColors(
            primary="#1F4E79",
            accent="#C55A11",
            text="#1F2328",
        ),
    ),
    "classic": ThemeConfig(
        name="classic",
        colors=ThemeColors(
            primary="#2E4057",
            accent="#8B0000",
            text="#333333",
            table_header="#2E4057",
        ),
    ),
    "minimal": ThemeConfig(
        name="minimal",
        colors=ThemeColors(
            primary="#444444",
            accent="#666666",
            text="#222222",
            table_header="#444444",
            table_stripe="#F8F8F8",
        ),
    ),
}


class Theme:
    """User-facing theme configuration."""

    def __init__(
        self,
        base: str = "modern",
        fonts: "Fonts | None" = None,
        colors: dict[str, str] | None = None,
        logo: str | None = None,
        header: str | None = None,
        footer: str | None = None,
    ):
        if base not in BUILTIN_THEMES:
            raise ReportValidationError(f"Unknown theme '{base}'. Available: {', '.join(BUILTIN_THEMES)}")
        self._config = copy.deepcopy(BUILTIN_THEMES[base])
        self._config.name = base

        if fonts is not None:
            self._config.fonts = fonts._spec
        if colors:
            for k, v in colors.items():
                if hasattr(self._config.colors, k):
                    setattr(self._config.colors, k, v)
        if logo is not None:
            self._config.logo = logo
        if header is not None:
            self._config.header = header
        if footer is not None:
            self._config.footer = footer

    @staticmethod
    def load(path: str | Path) -> "Theme":
        path = Path(path)
        with open(path) as f:
            data = yaml.safe_load(f)
        if not isinstance(data, dict):
            raise ReportValidationError(f"Theme file must be a YAML mapping: {path}")

        base = data.get("base", "modern")
        fonts_data = data.get("fonts")
        colors_data = data.get("colors")

        fonts_obj = None
        if fonts_data:
            font_dirs = fonts_data.get("font_dirs", [])
            resolved_dirs = [str((path.parent / d).resolve()) for d in font_dirs]
            fonts_obj = Fonts(
                family=fonts_data.get("family"),
                heading=fonts_data.get("heading"),
                body=fonts_data.get("body"),
                table=fonts_data.get("table"),
                code=fonts_data.get("code"),
                fallback=fonts_data.get("fallback"),
                font_dirs=resolved_dirs,
            )

        theme = Theme(
            base=base,
            fonts=fonts_obj,
            colors=colors_data,
            logo=data.get("logo"),
            header=data.get("header"),
            footer=data.get("footer"),
        )
        theme._config._base_dir = path.parent
        if theme._config.logo:
            theme._config.logo = str((path.parent / theme._config.logo).resolve())
        return theme

    @property
    def config(self) -> ThemeConfig:
        return self._config


class Fonts:
    """Font configuration for a theme or report."""

    def __init__(
        self,
        family: str | None = None,
        heading: str | None = None,
        body: str | None = None,
        table: str | None = None,
        code: str | None = None,
        fallback: list[str] | None = None,
        font_dirs: list[str] | None = None,
    ):
        self._spec = FontSpec(
            family=family,
            heading=heading,
            body=body,
            table=table,
            code=code,
            fallback=fallback or [],
            font_dirs=font_dirs or [],
        )

    @staticmethod
    def office_safe() -> "Fonts":
        return Fonts(
            heading="Calibri",
            body="Calibri",
            table="Calibri",
            code="Consolas",
        )

    @property
    def spec(self) -> FontSpec:
        return self._spec
