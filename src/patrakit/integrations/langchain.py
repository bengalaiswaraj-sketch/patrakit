"""LangChain tool wrapper for patrakit."""

from __future__ import annotations

from typing import Any


def PatrakitReportTool(**kwargs: Any) -> Any:
    """Create a LangChain-compatible tool for generating reports.

    Usage:
        from patrakit.integrations.langchain import PatrakitReportTool
        tool = PatrakitReportTool()
        agent = initialize_agent(tools=[tool], llm=llm)
    """
    try:
        from langchain_core.tools import StructuredTool
    except ImportError:
        raise ImportError(
            "LangChain integration requires langchain-core. Install with:\n"
            "  pip install 'patrakit[langchain]'"
        )

    from pydantic import BaseModel, Field

    from patrakit.integrations import TOOL_DESCRIPTION, TOOL_NAME, _run_report_tool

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

    def _run(
        report_json: str,
        output_format: str = "pdf",
        output_dir: str = ".",
        theme: str = "modern",
    ) -> str:
        return _run_report_tool(report_json, output_format, output_dir, theme)

    return StructuredTool.from_function(
        func=_run,
        name=TOOL_NAME,
        description=TOOL_DESCRIPTION,
        args_schema=ReportInput,
        **kwargs,
    )


def PatrakitMarkdownTool(**kwargs: Any) -> Any:
    """Create a LangChain tool that converts Markdown to a report."""
    try:
        from langchain_core.tools import StructuredTool
    except ImportError:
        raise ImportError(
            "LangChain integration requires langchain-core. Install with:\n"
            "  pip install 'patrakit[langchain]'"
        )

    from pydantic import BaseModel, Field

    from patrakit.integrations import _run_markdown_tool

    class MarkdownInput(BaseModel):
        markdown: str = Field(description="Markdown text to convert to a report.")
        output_format: str = Field(default="pdf", description="Output format: pdf, docx, pptx, xlsx, or html.")
        output_dir: str = Field(default=".", description="Directory to save the output file.")
        theme: str = Field(default="modern", description="Theme: modern, classic, or minimal.")

    def _run(
        markdown: str,
        output_format: str = "pdf",
        output_dir: str = ".",
        theme: str = "modern",
    ) -> str:
        return _run_markdown_tool(markdown, output_format, output_dir, theme)

    return StructuredTool.from_function(
        func=_run,
        name="patrakit_markdown_to_report",
        description="Convert Markdown text into a professional report (PDF, Word, PowerPoint, Excel, or HTML).",
        args_schema=MarkdownInput,
        **kwargs,
    )
