"""MCP (Model Context Protocol) server for patrakit.

Exposes patrakit report generation as tools that any MCP-compatible
AI agent (Claude, Cursor, Windsurf, Cline, etc.) can call directly.

Run:  patrakit mcp-server
Or:   python -m patrakit.mcp_server
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from typing import Any


def create_server() -> Any:
    """Create and configure the MCP server with patrakit tools."""
    try:
        from mcp.server import Server
        from mcp.types import TextContent, Tool
    except ImportError:
        raise ImportError(
            "MCP support requires the mcp package. Install with:\n"
            "  pip install 'patrakit[mcp]'"
        )

    server = Server("patrakit")

    @server.list_tools()
    async def list_tools() -> list[Tool]:
        return [
            Tool(
                name="patrakit_render",
                description=(
                    "Render a patrakit report to Word (.docx), PDF (.pdf), "
                    "PowerPoint (.pptx), Excel (.xlsx), or HTML (.html). "
                    "Pass a JSON report definition and the desired output format."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "report_json": {
                            "type": "object",
                            "description": "A patrakit report JSON definition with schema_version, title, and blocks.",
                        },
                        "format": {
                            "type": "string",
                            "enum": ["pdf", "docx", "pptx", "xlsx", "html"],
                            "description": "Output file format.",
                        },
                        "output_dir": {
                            "type": "string",
                            "description": "Directory to write the output file. Defaults to current directory.",
                        },
                        "filename": {
                            "type": "string",
                            "description": "Output filename without extension. Defaults to the report title.",
                        },
                        "theme": {
                            "type": "string",
                            "description": "Theme name: modern, classic, or minimal.",
                        },
                    },
                    "required": ["report_json", "format"],
                },
            ),
            Tool(
                name="patrakit_validate",
                description="Validate a patrakit JSON report definition without rendering it.",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "report_json": {
                            "type": "object",
                            "description": "A patrakit report JSON definition to validate.",
                        },
                    },
                    "required": ["report_json"],
                },
            ),
            Tool(
                name="patrakit_list_templates",
                description=(
                    "List available patrakit report templates. "
                    "Each template is a ready-to-use report definition."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "category": {
                            "type": "string",
                            "description": "Filter by category: business, finance, education.",
                        },
                    },
                },
            ),
            Tool(
                name="patrakit_schema",
                description=(
                    "Return the JSON Schema for patrakit report definitions. "
                    "Use this to understand the expected format before creating a report."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {},
                },
            ),
            Tool(
                name="patrakit_from_markdown",
                description=(
                    "Convert Markdown text into a patrakit report and render it. "
                    "Supports headings, paragraphs, bullet lists, tables, and images."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "markdown": {
                            "type": "string",
                            "description": "Markdown text to convert into a report.",
                        },
                        "format": {
                            "type": "string",
                            "enum": ["pdf", "docx", "pptx", "xlsx", "html"],
                            "description": "Output file format.",
                        },
                        "output_dir": {
                            "type": "string",
                            "description": "Directory to write the output file.",
                        },
                        "theme": {
                            "type": "string",
                            "description": "Theme name: modern, classic, or minimal.",
                        },
                    },
                    "required": ["markdown", "format"],
                },
            ),
        ]

    @server.call_tool()
    async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
        try:
            if name == "patrakit_render":
                return _handle_render(arguments)
            elif name == "patrakit_validate":
                return _handle_validate(arguments)
            elif name == "patrakit_list_templates":
                return _handle_list_templates(arguments)
            elif name == "patrakit_schema":
                return _handle_schema(arguments)
            elif name == "patrakit_from_markdown":
                return _handle_from_markdown(arguments)
            else:
                return [TextContent(type="text", text=f"Unknown tool: {name}")]
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {e}")]

    return server


def _handle_render(args: dict[str, Any]) -> list[Any]:
    from mcp.types import TextContent
    from patrakit import Report

    report_json = args["report_json"]
    fmt = args["format"]
    output_dir = Path(args.get("output_dir", "."))
    filename = args.get("filename") or _slugify(report_json.get("title", "report"))
    theme = args.get("theme")

    if theme:
        report_json["theme"] = theme

    report = Report.from_json(report_json)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{filename}.{fmt}"

    result = report.save(str(output_path))
    warnings_text = ""
    if result.warnings:
        warnings_text = "\nWarnings:\n" + "\n".join(
            f"  - {w.code}: {w.message}" for w in result.warnings
        )

    return [TextContent(
        type="text",
        text=f"Report saved to: {result.path}{warnings_text}",
    )]


def _handle_validate(args: dict[str, Any]) -> list[Any]:
    from mcp.types import TextContent
    from patrakit import Report

    try:
        Report.from_json(args["report_json"])
        return [TextContent(type="text", text="Valid report definition.")]
    except Exception as e:
        return [TextContent(type="text", text=f"Invalid: {e}")]


def _handle_list_templates(args: dict[str, Any]) -> list[Any]:
    from mcp.types import TextContent
    from patrakit.templates import list_templates

    category = args.get("category")
    templates = list_templates(category=category)
    if not templates:
        return [TextContent(type="text", text="No templates found.")]

    lines = []
    for t in templates:
        lines.append(f"- {t.name} [{t.category}]: {t.description} (formats: {', '.join(t.formats)})")

    return [TextContent(type="text", text="Available templates:\n" + "\n".join(lines))]


def _handle_schema(args: dict[str, Any]) -> list[Any]:
    from mcp.types import TextContent
    from patrakit.schema import generate_schema

    schema = generate_schema()
    return [TextContent(type="text", text=json.dumps(schema, indent=2))]


def _handle_from_markdown(args: dict[str, Any]) -> list[Any]:
    from mcp.types import TextContent
    from patrakit import Report
    from patrakit.markdown_parser import parse_markdown

    md_text = args["markdown"]
    fmt = args["format"]
    output_dir = Path(args.get("output_dir", "."))
    theme = args.get("theme", "modern")

    parsed = parse_markdown(md_text)
    report_dict = {
        "schema_version": "1.0",
        "title": parsed["title"] or "Report",
        "theme": theme,
        "blocks": parsed["blocks"],
    }

    report = Report.from_json(report_dict)
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = _slugify(report_dict["title"])
    output_path = output_dir / f"{filename}.{fmt}"

    result = report.save(str(output_path))
    return [TextContent(
        type="text",
        text=f"Report saved to: {result.path}",
    )]


def _slugify(text: str) -> str:
    import re
    slug = re.sub(r"[^\w\s-]", "", text.lower())
    slug = re.sub(r"[\s_]+", "_", slug).strip("_")
    return slug or "report"


def run_server() -> None:
    """Run the MCP server over stdio."""
    import asyncio

    try:
        from mcp.server.stdio import stdio_server
    except ImportError:
        print(
            "MCP support requires the mcp package. Install with:\n"
            "  pip install 'patrakit[mcp]'",
            file=sys.stderr,
        )
        sys.exit(1)

    server = create_server()

    async def _run() -> None:
        async with stdio_server() as (read_stream, write_stream):
            await server.run(read_stream, write_stream, server.create_initialization_options())

    asyncio.run(_run())


if __name__ == "__main__":
    run_server()
