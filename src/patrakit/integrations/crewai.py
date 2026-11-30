"""CrewAI tool wrapper for patrakit."""

from __future__ import annotations

from typing import Any, Type


def PatrakitTool() -> Any:
    """Create a CrewAI-compatible tool for generating reports.

    Usage:
        from patrakit.integrations.crewai import PatrakitTool

        report_writer = Agent(
            role="Report Writer",
            tools=[PatrakitTool()],
        )
    """
    try:
        from crewai.tools import BaseTool as CrewBaseTool
    except ImportError:
        raise ImportError(
            "CrewAI integration requires crewai. Install with:\n"
            "  pip install 'patrakit[crewai]'"
        )

    from pydantic import BaseModel, Field

    from patrakit.integrations import TOOL_DESCRIPTION, _run_report_tool

    class ReportInput(BaseModel):
        report_json: str = Field(
            description="JSON string of the patrakit report definition."
        )
        output_format: str = Field(
            default="pdf",
            description="Output format: pdf, docx, pptx, xlsx, or html.",
        )
        output_dir: str = Field(
            default=".",
            description="Directory to save the output file.",
        )
        theme: str = Field(
            default="modern",
            description="Theme: modern, classic, or minimal.",
        )

    class _PatrakitTool(CrewBaseTool):
        name: str = "patrakit_generate_report"
        description: str = TOOL_DESCRIPTION
        args_schema: Type[BaseModel] = ReportInput

        def _run(
            self,
            report_json: str,
            output_format: str = "pdf",
            output_dir: str = ".",
            theme: str = "modern",
        ) -> str:
            return _run_report_tool(report_json, output_format, output_dir, theme)

    return _PatrakitTool()


def PatrakitMarkdownTool() -> Any:
    """Create a CrewAI tool for Markdown-to-report conversion."""
    try:
        from crewai.tools import BaseTool as CrewBaseTool
    except ImportError:
        raise ImportError(
            "CrewAI integration requires crewai. Install with:\n"
            "  pip install 'patrakit[crewai]'"
        )

    from pydantic import BaseModel, Field

    from patrakit.integrations import _run_markdown_tool

    class MarkdownInput(BaseModel):
        markdown: str = Field(description="Markdown text to convert to a report.")
        output_format: str = Field(default="pdf", description="Output format: pdf, docx, pptx, xlsx, or html.")
        output_dir: str = Field(default=".", description="Directory to save the output file.")
        theme: str = Field(default="modern", description="Theme: modern, classic, or minimal.")

    class _PatrakitMarkdownTool(CrewBaseTool):
        name: str = "patrakit_markdown_to_report"
        description: str = "Convert Markdown text into a professional report (PDF, Word, PowerPoint, Excel, or HTML)."
        args_schema: Type[BaseModel] = MarkdownInput

        def _run(
            self,
            markdown: str,
            output_format: str = "pdf",
            output_dir: str = ".",
            theme: str = "modern",
        ) -> str:
            return _run_markdown_tool(markdown, output_format, output_dir, theme)

    return _PatrakitMarkdownTool()
