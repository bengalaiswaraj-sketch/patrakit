"""Exceptions and warnings for patrakit."""

from __future__ import annotations

from dataclasses import dataclass


class PatrakitError(Exception):
    """Base exception for all patrakit errors."""


class ReportValidationError(PatrakitError):
    """Raised when a report definition is invalid."""

    def __init__(self, message: str, block_id: str | None = None, field: str | None = None):
        parts = []
        if block_id:
            parts.append(f"block {block_id}")
        if field:
            parts.append(f"field '{field}'")
        prefix = f"[{', '.join(parts)}] " if parts else ""
        super().__init__(f"{prefix}{message}")
        self.block_id = block_id
        self.field = field


class FontNotFoundError(PatrakitError):
    """Raised when a required font cannot be found and strict_fonts is True."""

    def __init__(self, font_name: str, search_paths: list[str] | None = None):
        msg = f"Font '{font_name}' not found."
        if search_paths:
            msg += f" Searched: {', '.join(search_paths)}"
        msg += " Install the font or add its directory to font_dirs."
        super().__init__(msg)
        self.font_name = font_name


class AssetError(PatrakitError):
    """Raised when an image or asset cannot be loaded or is outside asset_root."""

    def __init__(self, message: str, path: str | None = None):
        prefix = f"[{path}] " if path else ""
        super().__init__(f"{prefix}{message}")
        self.asset_path = path


class RenderError(PatrakitError):
    """Raised when rendering fails."""


class FeatureNotAvailableError(PatrakitError):
    """Raised when a Pro-only feature is used without Pro installed."""

    def __init__(self, feature: str):
        super().__init__(
            f"'{feature}' is available in patrakit Pro. "
            "See https://github.com/bengalaiswaraj-sketch/patrakit/blob/main/docs/pro.md"
        )
        self.feature = feature


@dataclass(frozen=True)
class RenderWarning:
    """A non-fatal warning produced during rendering."""

    code: str
    message: str
    block_id: str | None = None

    FONT_FALLBACK = "FONT_FALLBACK"
    TEXT_SPLIT = "TEXT_SPLIT"
    TABLE_SPLIT = "TABLE_SPLIT"
    CONTENT_OVERFLOW = "CONTENT_OVERFLOW"
    ALT_TEXT_MISSING = "ALT_TEXT_MISSING"
    SHEET_NAME_CHANGED = "SHEET_NAME_CHANGED"
    AI_LAYOUT_FALLBACK = "AI_LAYOUT_FALLBACK"


@dataclass(frozen=True)
class RenderResult:
    """Result of a render operation."""

    path: "pathlib.Path"
    warnings: list[RenderWarning]


import pathlib  # noqa: E402 — needed for RenderResult type annotation
