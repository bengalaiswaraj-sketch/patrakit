"""LlamaIndex tool wrapper for patrakit."""

from __future__ import annotations

from typing import Any


def PatrakitReportTool(**kwargs: Any) -> Any:
    """Create a LlamaIndex FunctionTool for generating reports.

    Usage:
        from patrakit.integrations.llamaindex import PatrakitReportTool
        from llama_index.core.agent import ReActAgent

        tool = PatrakitReportTool()
        agent = ReActAgent.from_tools([tool], llm=llm)
    """
    try:
        from llama_index.core.tools import FunctionTool
    except ImportError:
        raise ImportError(
            "LlamaIndex integration requires llama-index-core. Install with:\n"
            "  pip install 'patrakit[llamaindex]'"
        )

    from patrakit.integrations import TOOL_DESCRIPTION, TOOL_NAME, _run_report_tool

    def generate_report(
        report_json: str,
        output_format: str = "pdf",
        output_dir: str = ".",
        theme: str = "modern",
    ) -> str:
        """Generate a professional report from a patrakit JSON definition.

        Args:
            report_json: JSON string of the patrakit report definition.
            output_format: Output format — pdf, docx, pptx, xlsx, or html.
            output_dir: Directory to save the output file.
            theme: Theme name — modern, classic, or minimal.

        Returns:
            Path to the generated report file.
        """
        return _run_report_tool(report_json, output_format, output_dir, theme)

    return FunctionTool.from_defaults(
        fn=generate_report,
        name=TOOL_NAME,
        description=TOOL_DESCRIPTION,
        **kwargs,
    )


def PatrakitMarkdownTool(**kwargs: Any) -> Any:
    """Create a LlamaIndex FunctionTool for Markdown-to-report conversion."""
    try:
        from llama_index.core.tools import FunctionTool
    except ImportError:
        raise ImportError(
            "LlamaIndex integration requires llama-index-core. Install with:\n"
            "  pip install 'patrakit[llamaindex]'"
        )

    from patrakit.integrations import _run_markdown_tool

    def markdown_to_report(
        markdown: str,
        output_format: str = "pdf",
        output_dir: str = ".",
        theme: str = "modern",
    ) -> str:
        """Convert Markdown text into a professional report.

        Args:
            markdown: Markdown text to convert.
            output_format: Output format — pdf, docx, pptx, xlsx, or html.
            output_dir: Directory to save the output file.
            theme: Theme name — modern, classic, or minimal.

        Returns:
            Path to the generated report file.
        """
        return _run_markdown_tool(markdown, output_format, output_dir, theme)

    return FunctionTool.from_defaults(
        fn=markdown_to_report,
        name="patrakit_markdown_to_report",
        description="Convert Markdown text into a professional report (PDF, Word, PowerPoint, Excel, or HTML).",
        **kwargs,
    )
