"""Shared test fixtures."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import pytest


@pytest.fixture
def tmp_dir(tmp_path):
    return tmp_path


@pytest.fixture
def sample_report_dict():
    return {
        "schema_version": "1.0",
        "title": "Test Report",
        "subtitle": "Test subtitle",
        "theme": "modern",
        "blocks": [
            {"type": "heading", "level": 1, "text": "Section One"},
            {"type": "text", "text": "Some text content."},
            {"type": "bullet_list", "items": ["Item one", "Item two"]},
            {
                "type": "kpi_row",
                "items": [
                    {"label": "Revenue", "value": "$1M"},
                    {"label": "Users", "value": "500"},
                ],
            },
            {
                "type": "table",
                "columns": [
                    {"key": "name", "label": "Name", "format": "text"},
                    {"key": "value", "label": "Value", "format": "integer"},
                ],
                "rows": [
                    {"name": "Alpha", "value": 100},
                    {"name": "Beta", "value": 200},
                ],
            },
            {
                "type": "chart",
                "chart_type": "bar",
                "title": "Test Chart",
                "alt_text": "A test bar chart",
                "categories": ["A", "B", "C"],
                "series": [{"name": "Values", "values": [10, 20, 30]}],
            },
        ],
    }


@pytest.fixture
def sample_json_file(tmp_path, sample_report_dict):
    path = tmp_path / "report.json"
    path.write_text(json.dumps(sample_report_dict), encoding="utf-8")
    return path
