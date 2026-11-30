"""Command-line interface for patrakit."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from patrakit.errors import PatrakitError


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="patrakit",
        description="Describe a report once. Save it as Word, PDF, PowerPoint or Excel.",
    )
    sub = parser.add_subparsers(dest="command")

    p_render = sub.add_parser("render", help="Render a report from JSON")
    p_render.add_argument("input", help="Input JSON file")
    p_render.add_argument("-o", "--output", required=True, help="Output file path")
    p_render.add_argument("--theme", help="Theme name or YAML file path")
    p_render.add_argument("--strict-fonts", action="store_true", help="Fail on missing fonts")

    p_validate = sub.add_parser("validate", help="Validate a JSON report")
    p_validate.add_argument("input", help="Input JSON file")

    p_schema = sub.add_parser("schema", help="Export JSON Schema")
    p_schema.add_argument("-o", "--output", help="Output file path (default: stdout)")

    p_fonts = sub.add_parser("fonts", help="List available fonts")
    p_fonts.add_argument("--font-dir", action="append", dest="font_dirs", help="Additional font directory")

    p_examples = sub.add_parser("examples", help="List or copy examples")
    ex_sub = p_examples.add_subparsers(dest="examples_command")
    ex_sub.add_parser("list", help="List available examples")
    p_copy = ex_sub.add_parser("copy", help="Copy an example to a directory")
    p_copy.add_argument("name", help="Example name")
    p_copy.add_argument("dest", help="Destination directory")

    sub.add_parser("mcp-server", help="Start the MCP server for AI agent integration")

    p_templates = sub.add_parser("templates", help="List, search, or download templates")
    tpl_sub = p_templates.add_subparsers(dest="templates_command")
    p_tpl_list = tpl_sub.add_parser("list", help="List available templates")
    p_tpl_list.add_argument("--category", help="Filter by category (business, finance, education, ...)")
    p_tpl_search = tpl_sub.add_parser("search", help="Search templates by keyword")
    p_tpl_search.add_argument("query", help="Search query")
    p_tpl_download = tpl_sub.add_parser("download", help="Download a template to a directory")
    p_tpl_download.add_argument("name", help="Template name")
    p_tpl_download.add_argument("dest", nargs="?", default=".", help="Destination directory (default: current)")

    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 2

    try:
        if args.command == "render":
            return _cmd_render(args)
        elif args.command == "validate":
            return _cmd_validate(args)
        elif args.command == "schema":
            return _cmd_schema(args)
        elif args.command == "fonts":
            return _cmd_fonts(args)
        elif args.command == "examples":
            return _cmd_examples(args)
        elif args.command == "mcp-server":
            return _cmd_mcp_server(args)
        elif args.command == "templates":
            return _cmd_templates(args)
    except PatrakitError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    return 0


def _cmd_mcp_server(args: argparse.Namespace) -> int:
    from patrakit.mcp_server import run_server
    run_server()
    return 0


def _cmd_render(args: argparse.Namespace) -> int:
    from patrakit import Report, Theme

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: File not found: {input_path}", file=sys.stderr)
        return 2

    report = Report.from_file(input_path)

    kwargs: dict = {}
    if args.theme:
        theme_path = Path(args.theme)
        if theme_path.exists():
            kwargs["strict_fonts"] = args.strict_fonts
            report._theme_input = Theme.load(args.theme)
        else:
            report._theme_input = args.theme

    if args.strict_fonts:
        kwargs["strict_fonts"] = True

    result = report.save(args.output, **kwargs)
    print(result.path)
    for w in result.warnings:
        print(f"  {w.code}: {w.message}", file=sys.stderr)
    return 0


def _cmd_validate(args: argparse.Namespace) -> int:
    from patrakit import Report

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: File not found: {input_path}", file=sys.stderr)
        return 2

    try:
        Report.from_file(input_path)
        print(f"Valid: {input_path}")
        return 0
    except PatrakitError as e:
        print(f"Invalid: {e}", file=sys.stderr)
        return 2


def _cmd_schema(args: argparse.Namespace) -> int:
    from patrakit.schema import generate_schema
    import json

    schema = generate_schema()
    text = json.dumps(schema, indent=2, ensure_ascii=False) + "\n"

    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(text, encoding="utf-8")
        print(f"Schema written to {args.output}")
    else:
        print(text)
    return 0


def _cmd_fonts(args: argparse.Namespace) -> int:
    from patrakit.fonts import list_available_fonts

    fonts = list_available_fonts(args.font_dirs)
    if fonts:
        for f in fonts:
            print(f)
    else:
        print("No fonts found.")
    return 0


_EXAMPLES = {
    "saas-monthly-review": "saas_monthly_review.py",
    "invoice": "invoice.py",
    "project-status": "project_status.py",
    "analytics": "analytics_report.py",
    "ai-evaluation": "ai_evaluation_report.py",
}


def _cmd_examples(args: argparse.Namespace) -> int:
    if args.examples_command == "list":
        print("Available examples:")
        for name, script in _EXAMPLES.items():
            print(f"  {name:25s} {script}")
        return 0

    elif args.examples_command == "copy":
        name = args.name
        if name not in _EXAMPLES:
            print(f"Error: Unknown example '{name}'. Run 'patrakit examples list'.", file=sys.stderr)
            return 2

        script = _EXAMPLES[name]
        src = Path(__file__).parent / "examples" / script
        if not src.exists():
            print(f"Error: Example file not found: {src}", file=sys.stderr)
            return 1

        dest_dir = Path(args.dest)
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / script

        if dest.exists():
            print(f"Error: File already exists: {dest}", file=sys.stderr)
            return 1

        shutil.copy2(src, dest)
        print(f"Copied to {dest}")
        return 0

    else:
        print("Usage: patrakit examples list | patrakit examples copy NAME DIR", file=sys.stderr)
        return 2


def _cmd_templates(args: argparse.Namespace) -> int:
    from patrakit.templates import TEMPLATES, list_templates, search_templates

    if args.templates_command == "list":
        templates = list_templates(category=getattr(args, "category", None))
        if not templates:
            print("No templates found.")
            return 0
        print("Available templates:")
        print()
        for t in templates:
            print(f"  {t.name:30s} [{t.category}]")
            print(f"    {t.description}")
            print(f"    Formats: {', '.join(t.formats)}  |  Tags: {', '.join(t.tags)}")
            print()
        return 0

    elif args.templates_command == "search":
        results = search_templates(args.query)
        if not results:
            print(f"No templates matching '{args.query}'.")
            return 0
        print(f"Templates matching '{args.query}':")
        print()
        for t in results:
            print(f"  {t.name:30s} [{t.category}]")
            print(f"    {t.description}")
            print()
        return 0

    elif args.templates_command == "download":
        name = args.name
        if name not in TEMPLATES:
            print(f"Error: Unknown template '{name}'. Run 'patrakit templates list'.", file=sys.stderr)
            return 2

        info = TEMPLATES[name]
        src = Path(__file__).parent / "templates" / info.script
        if not src.exists():
            print(f"Error: Template file not found: {src}", file=sys.stderr)
            return 1

        dest_dir = Path(args.dest)
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / info.script

        if dest.exists():
            print(f"Error: File already exists: {dest}", file=sys.stderr)
            return 1

        shutil.copy2(src, dest)
        print(f"Downloaded {info.title} to {dest}")
        print(f"Run: python {dest}")
        return 0

    else:
        print("Usage: patrakit templates list | search QUERY | download NAME [DIR]", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
