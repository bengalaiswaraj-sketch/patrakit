"""Font discovery and resolution."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from patrakit.errors import FontNotFoundError, RenderWarning


def _system_font_dirs() -> list[Path]:
    dirs: list[Path] = []
    if sys.platform == "win32":
        windir = os.environ.get("WINDIR", r"C:\Windows")
        dirs.append(Path(windir) / "Fonts")
        local = os.environ.get("LOCALAPPDATA")
        if local:
            dirs.append(Path(local) / "Microsoft" / "Windows" / "Fonts")
    elif sys.platform == "darwin":
        dirs.extend([
            Path("/Library/Fonts"),
            Path("/System/Library/Fonts"),
            Path.home() / "Library" / "Fonts",
        ])
    else:
        dirs.extend([
            Path("/usr/share/fonts"),
            Path("/usr/local/share/fonts"),
            Path.home() / ".local" / "share" / "fonts",
            Path.home() / ".fonts",
        ])
    return [d for d in dirs if d.is_dir()]


def _bundled_font_dir() -> Path:
    return Path(__file__).parent / "bundled"


_FONT_EXTENSIONS = {".ttf", ".otf", ".ttc", ".woff", ".woff2"}


def discover_fonts(font_dirs: list[str] | None = None) -> dict[str, Path]:
    families: dict[str, Path] = {}
    search_dirs: list[Path] = []

    bundled = _bundled_font_dir()
    if bundled.is_dir():
        search_dirs.append(bundled)

    if font_dirs:
        search_dirs.extend(Path(d) for d in font_dirs)

    search_dirs.extend(_system_font_dirs())

    for d in search_dirs:
        if not d.is_dir():
            continue
        for font_file in d.rglob("*"):
            if font_file.suffix.lower() in _FONT_EXTENSIONS:
                try:
                    from fontTools.ttLib import TTFont
                    tt = TTFont(str(font_file), fontNumber=0)
                    name_table = tt["name"]
                    family_name = None
                    for record in name_table.names:
                        if record.nameID == 1:
                            try:
                                family_name = record.toUnicode()
                                break
                            except Exception:
                                continue
                    if family_name and family_name not in families:
                        families[family_name] = font_file
                    tt.close()
                except Exception:
                    stem = font_file.stem
                    if stem not in families:
                        families[stem] = font_file

    return families


def resolve_font(
    name: str,
    font_dirs: list[str] | None = None,
    strict: bool = False,
) -> tuple[Path | None, RenderWarning | None]:
    families = discover_fonts(font_dirs)

    if name in families:
        return families[name], None

    name_lower = name.lower()
    for family, path in families.items():
        if family.lower() == name_lower:
            return path, None

    if strict:
        raise FontNotFoundError(name, [str(d) for d in _system_font_dirs()])

    return None, RenderWarning(
        code=RenderWarning.FONT_FALLBACK,
        message=f"Font '{name}' not found, using fallback",
    )


def list_available_fonts(font_dirs: list[str] | None = None) -> list[str]:
    families = discover_fonts(font_dirs)
    return sorted(families.keys())
