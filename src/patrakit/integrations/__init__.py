"""AI framework integrations for patrakit.

Provides ready-made tool wrappers for LangChain, LlamaIndex, CrewAI,
LangGraph, and Google ADK.

Install extras:
    pip install "patrakit[langchain]"
    pip install "patrakit[crewai]"
    pip install "patrakit[llamaindex]"
    pip install "patrakit[google-adk]"
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patrakit.schema import generate_schema

TOOL_NAME = "patrakit_generate_report"
TOOL_DESCRIPTION = (
    "Generate a professional report as PDF, Word (.docx), PowerPoint (.pptx), "
    "Excel (.xlsx), or HTML from a JSON definition. The JSON must include "
    "'schema_version' (\"1.0\"), 'title', and 'blocks' (a list of content blocks). "
    "Block types: heading, text, bullet_list, kpi_row, table, chart, image, break. "
    "Returns the file path of the generated report."
)


def _run_report_tool(
    report_json: str | dict[str, Any],
    output_format: str = "pdf",
    output_dir: str = ".",
    theme: str | None = None,
) -> str:
    """Core logic shared by all integration wrappers."""
    from patrakit import Report

    if isinstance(report_json, str):
        data = json.loads(report_json)
    else:
        data = report_json

    if theme:
        data["theme"] = theme

    report = Report.from_json(data)
    title = data.get("title", "report")
    slug = _slugify(title)

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    output_path = out_dir / f"{slug}.{output_format}"

    result = report.save(str(output_path))
    warnings = ""
    if result.warnings:
        warnings = " Warnings: " + "; ".join(f"{w.code}: {w.message}" for w in result.warnings)
    return f"Report saved to: {result.path}{warnings}"


def _run_markdown_tool(
    markdown: str,
    output_format: str = "pdf",
    output_dir: str = ".",
    theme: str = "modern",
) -> str:
    """Convert Markdown to a report file."""
    from patrakit import Report
    from patrakit.markdown_parser import parse_markdown

    parsed = parse_markdown(markdown)
    report_dict = {
        "schema_version": "1.0",
        "title": parsed["title"] or "Report",
        "theme": theme,
        "blocks": parsed["blocks"],
    }

    report = Report.from_json(report_dict)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    slug = _slugify(report_dict["title"])
    output_path = out_dir / f"{slug}.{output_format}"

    result = report.save(str(output_path))
    return f"Report saved to: {result.path}"


def _slugify(text: str) -> str:
    import re
    slug = re.sub(r"[^\w\s-]", "", text.lower())
    slug = re.sub(r"[\s_]+", "_", slug).strip("_")
    return slug or "report"
