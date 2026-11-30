"""Template gallery — ready-to-use report definitions.

Usage:
    patrakit templates list
    patrakit templates download sales-report ./demo
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TemplateInfo:
    name: str
    script: str
    title: str
    category: str
    description: str
    formats: tuple[str, ...]
    tags: tuple[str, ...]


TEMPLATES: dict[str, TemplateInfo] = {
    "academic-performance": TemplateInfo(
        name="academic-performance",
        script="academic_performance.py",
        title="Academic Performance Report",
        category="education",
        description="Student performance report with benchmarking, trends, awareness, style analysis, and areas for improvement.",
        formats=("pdf", "docx"),
        tags=("education", "student", "grades", "benchmarking", "assessment"),
    ),
    "project-status-report": TemplateInfo(
        name="project-status-report",
        script="project_status_report.py",
        title="Weekly Project Status Report",
        category="business",
        description="Project management status report with deliverables, budget tracking, timeline milestones, issues, and upcoming tasks.",
        formats=("pdf", "docx"),
        tags=("project", "status", "weekly", "management", "timeline", "budget"),
    ),
    "financial-report": TemplateInfo(
        name="financial-report",
        script="financial_report.py",
        title="Six Years Financial Report",
        category="finance",
        description="Multi-year financial summary with profit/loss, balance sheet, financial ratios, liquidity, activity, and market ratios.",
        formats=("pdf", "xlsx"),
        tags=("finance", "annual", "ratios", "balance-sheet", "profit-loss"),
    ),
    "commercial-invoice": TemplateInfo(
        name="commercial-invoice",
        script="commercial_invoice.py",
        title="Commercial Invoice",
        category="business",
        description="Standard commercial invoice with line items, unit pricing, tax calculation, and payment terms.",
        formats=("pdf", "xlsx"),
        tags=("invoice", "billing", "commercial", "tax", "payment"),
    ),
    "sales-report": TemplateInfo(
        name="sales-report",
        script="annual_sales_report.py",
        title="Annual Sales Report",
        category="business",
        description="Annual sales performance report with quarterly breakdown, regional analysis, and top personnel rankings.",
        formats=("pdf", "pptx"),
        tags=("sales", "annual", "quarterly", "regional", "performance"),
    ),
}


def list_templates(category: str | None = None) -> list[TemplateInfo]:
    templates = list(TEMPLATES.values())
    if category:
        templates = [t for t in templates if t.category == category]
    return sorted(templates, key=lambda t: t.name)


def search_templates(query: str) -> list[TemplateInfo]:
    q = query.lower()
    results = []
    for t in TEMPLATES.values():
        searchable = f"{t.name} {t.title} {t.description} {' '.join(t.tags)}".lower()
        if q in searchable:
            results.append(t)
    return sorted(results, key=lambda t: t.name)
