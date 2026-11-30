"""Path, size and spreadsheet safety."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from patrakit.errors import AssetError, ReportValidationError

MAX_JSON_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_BLOCKS = 500
MAX_TABLE_ROWS = 10_000
MAX_TABLE_COLUMNS = 100
MAX_TEXT_LENGTH = 100_000
MAX_IMAGE_SIZE = 20 * 1024 * 1024  # 20 MB
MAX_BULLET_ITEMS = 500

ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff", ".tif", ".svg", ".webp"}
MACRO_EXTENSIONS = {".docm", ".xlsm", ".pptm", ".dotm", ".xltm", ".potm"}

FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r", "\n")


def validate_asset_path(path: str | Path, asset_root: Path) -> Path:
    asset_root = asset_root.resolve()
    resolved = (asset_root / path).resolve()
    try:
        resolved.relative_to(asset_root)
    except ValueError:
        raise AssetError(
            f"Image path escapes asset root. Resolved to '{resolved}', "
            f"which is outside '{asset_root}'.",
            path=str(path),
        )
    if not resolved.exists():
        raise AssetError(f"Image file not found: '{resolved}'", path=str(path))
    if resolved.is_symlink():
        real = resolved.resolve()
        try:
            real.relative_to(asset_root)
        except ValueError:
            raise AssetError(
                f"Symlink target escapes asset root: '{real}'",
                path=str(path),
            )
    return resolved


def validate_image_file(path: Path) -> None:
    ext = path.suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise AssetError(f"Unsupported image type: '{ext}'", path=str(path))
    size = path.stat().st_size
    if size > MAX_IMAGE_SIZE:
        raise AssetError(
            f"Image too large: {size / 1024 / 1024:.1f} MB (max {MAX_IMAGE_SIZE / 1024 / 1024:.0f} MB)",
            path=str(path),
        )


def sanitize_string_cell(value: Any) -> str:
    s = str(value)
    if s and s[0] in FORMULA_PREFIXES:
        return "'" + s
    return s


def safe_sheet_name(name: str, existing: set[str] | None = None) -> tuple[str, bool]:
    for ch in r"[]:*?/\\":
        name = name.replace(ch, "_")
    name = name[:31]
    if not name:
        name = "Sheet"
    changed = name != name
    if existing:
        base = name
        counter = 1
        while name in existing:
            suffix = f" ({counter})"
            name = base[: 31 - len(suffix)] + suffix
            counter += 1
            changed = True
    return name, changed


def reject_macro_extension(path: str | Path) -> None:
    ext = Path(path).suffix.lower()
    if ext in MACRO_EXTENSIONS:
        raise ReportValidationError(
            f"Macro-enabled file format '{ext}' is not allowed. Use {ext.replace('m', 'x')} instead."
        )


def validate_output_extension(path: str | Path) -> str:
    ext = Path(path).suffix.lower()
    reject_macro_extension(path)
    if ext not in {".docx", ".pdf", ".pptx", ".xlsx", ".html"}:
        raise ReportValidationError(
            f"Unknown output format '{ext}'. Supported: .docx, .pdf, .pptx, .xlsx, .html"
        )
    return ext


def validate_report_limits(
    blocks_count: int,
    json_size: int | None = None,
) -> None:
    if json_size is not None and json_size > MAX_JSON_SIZE:
        raise ReportValidationError(
            f"JSON input too large: {json_size / 1024 / 1024:.1f} MB (max {MAX_JSON_SIZE / 1024 / 1024:.0f} MB)"
        )
    if blocks_count > MAX_BLOCKS:
        raise ReportValidationError(
            f"Too many blocks: {blocks_count} (max {MAX_BLOCKS})"
        )
