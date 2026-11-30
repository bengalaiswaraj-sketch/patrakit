"""Google ADK (Agent Development Kit) tool wrapper for patrakit."""

from __future__ import annotations

import json
from typing import Any


def PatrakitReportTool() -> Any:
    """Create a Google ADK FunctionTool for generating reports.

    Usage:
        from patrakit.integrations.google_adk import PatrakitReportTool
        from google.adk.agents import Agent

        agent = Agent(
            name="report_writer",
            tools=[PatrakitReportTool()],
        )
    """
    try:
        from google.adk.tools import FunctionTool
    except ImportError:
        raise ImportError(
            "Google ADK integration requires google-adk. Install with:\n"
            "  pip install 'patrakit[google-adk]'"
        )

    from patrakit.integrations import _run_report_tool

    def patrakit_generate_report(
        report_json: str,
        output_format: str = "pdf",
        output_dir: str = ".",
        theme: str = "modern",
    ) -> str:
        """Generate a professional report from a patrakit JSON definition.

        Args:
            report_json: JSON string of the patrakit report definition with
                schema_version, title, and blocks.
            output_format: Output format — pdf, docx, pptx, xlsx, or html.
            output_dir: Directory to save the output file.
            theme: Theme name — modern, classic, or minimal.

        Returns:
            Path to the generated report file and any warnings.
        """
        return _run_report_tool(report_json, output_format, output_dir, theme)

    return FunctionTool(patrakit_generate_report)


def PatrakitMarkdownTool() -> Any:
    """Create a Google ADK FunctionTool for Markdown-to-report conversion."""
    try:
        from google.adk.tools import FunctionTool
    except ImportError:
        raise ImportError(
            "Google ADK integration requires google-adk. Install with:\n"
            "  pip install 'patrakit[google-adk]'"
        )

    from patrakit.integrations import _run_markdown_tool

    def patrakit_markdown_to_report(
        markdown: str,
        output_format: str = "pdf",
        output_dir: str = ".",
        theme: str = "modern",
    ) -> str:
        """Convert Markdown text into a professional report.

        Args:
            markdown: Markdown text to convert into a formatted report.
            output_format: Output format — pdf, docx, pptx, xlsx, or html.
            output_dir: Directory to save the output file.
            theme: Theme name — modern, classic, or minimal.

        Returns:
            Path to the generated report file.
        """
        return _run_markdown_tool(markdown, output_format, output_dir, theme)

    return FunctionTool(patrakit_markdown_to_report)
