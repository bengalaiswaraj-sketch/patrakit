"""Parse Markdown into patrakit blocks."""

from __future__ import annotations

import re
from typing import Any


def parse_markdown(text: str) -> dict[str, Any]:
    """Parse Markdown text and return a list of patrakit block dicts.

    Supports: headings (# to ###), paragraphs, bullet lists (- or *),
    tables (pipe-delimited), and images (![alt](path)).
    """
    lines = text.split("\n")
    blocks: list[dict[str, Any]] = []
    title: str | None = None
    i = 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        heading_match = re.match(r"^(#{1,3})\s+(.+)$", stripped)
        if heading_match:
            level = len(heading_match.group(1))
            text_content = heading_match.group(2).strip()
            if level == 1 and title is None:
                title = text_content
            else:
                blocks.append({"type": "heading", "text": text_content, "level": level})
            i += 1
            continue

        if stripped.startswith(("- ", "* ", "+ ")):
            items = []
            while i < len(lines):
                sl = lines[i].strip()
                if sl.startswith(("- ", "* ", "+ ")):
                    items.append(sl[2:].strip())
                    i += 1
                elif sl == "":
                    i += 1
                    break
                else:
                    break
            blocks.append({"type": "bullet_list", "items": items})
            continue

        table_match = re.match(r"^\|(.+)\|$", stripped)
        if table_match:
            header_line = stripped
            header_cells = [c.strip() for c in header_line.strip("|").split("|")]

            if i + 1 < len(lines) and re.match(r"^\|[\s\-:|]+\|$", lines[i + 1].strip()):
                i += 2
                rows = []
                while i < len(lines):
                    row_stripped = lines[i].strip()
                    if re.match(r"^\|(.+)\|$", row_stripped):
                        row_cells = [c.strip() for c in row_stripped.strip("|").split("|")]
                        row_dict = {}
                        for ci, header in enumerate(header_cells):
                            key = _header_to_key(header)
                            row_dict[key] = row_cells[ci] if ci < len(row_cells) else ""
                        rows.append(row_dict)
                        i += 1
                    else:
                        break

                columns = []
                for header in header_cells:
                    key = _header_to_key(header)
                    columns.append({"key": key, "label": header, "format": "text"})

                blocks.append({"type": "table", "columns": columns, "rows": rows})
                continue

            i += 1
            continue

        img_match = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if img_match:
            alt_text = img_match.group(1)
            path = img_match.group(2)
            block: dict[str, Any] = {"type": "image", "path": path}
            if alt_text:
                block["alt_text"] = alt_text
            blocks.append(block)
            i += 1
            continue

        if stripped == "---" or stripped == "***" or stripped == "___":
            blocks.append({"type": "break"})
            i += 1
            continue

        para_lines = []
        while i < len(lines):
            sl = lines[i].strip()
            if sl == "":
                i += 1
                break
            if sl.startswith("#") or sl.startswith(("- ", "* ", "+ ")) or re.match(r"^\|(.+)\|$", sl):
                break
            if re.match(r"^!\[", sl):
                break
            if sl in ("---", "***", "___"):
                break
            para_lines.append(sl)
            i += 1

        if para_lines:
            blocks.append({"type": "text", "text": " ".join(para_lines)})

    return {"title": title, "blocks": blocks}


def _header_to_key(header: str) -> str:
    key = header.lower().strip()
    key = re.sub(r"[^a-z0-9]+", "_", key)
    key = key.strip("_")
    return key or "col"
