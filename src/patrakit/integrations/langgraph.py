"""LangGraph tool wrapper for patrakit.

LangGraph uses LangChain tools natively, so this module re-exports
the LangChain tools with LangGraph-specific documentation.

Usage in a LangGraph workflow:
    from patrakit.integrations.langgraph import PatrakitReportTool

    tools = [PatrakitReportTool()]
    tool_node = ToolNode(tools)
"""

from __future__ import annotations

from typing import Any


def PatrakitReportTool(**kwargs: Any) -> Any:
    """Create a LangGraph-compatible tool for generating reports.

    Returns a LangChain StructuredTool that works directly with
    LangGraph's ToolNode.

    Usage:
        from patrakit.integrations.langgraph import PatrakitReportTool
        from langgraph.prebuilt import ToolNode

        tools = [PatrakitReportTool()]
        tool_node = ToolNode(tools)
    """
    from patrakit.integrations.langchain import PatrakitReportTool as _LCTool
    return _LCTool(**kwargs)


def PatrakitMarkdownTool(**kwargs: Any) -> Any:
    """Create a LangGraph-compatible tool for Markdown-to-report conversion."""
    from patrakit.integrations.langchain import PatrakitMarkdownTool as _LCTool
    return _LCTool(**kwargs)


def get_tools() -> list[Any]:
    """Return all patrakit tools for use with LangGraph's ToolNode."""
    return [PatrakitReportTool(), PatrakitMarkdownTool()]
