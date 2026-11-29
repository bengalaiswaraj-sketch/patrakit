"""JSON Schema export for the report format."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patrakit.model.report import ReportModel


def generate_schema() -> dict[str, Any]:
    schema = ReportModel.model_json_schema()
    schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    schema["title"] = "patrakit report"
    schema["description"] = (
        "A report definition for patrakit. Describes content blocks that can be "
        "rendered to Word (.docx), PDF, PowerPoint (.pptx) or Excel (.xlsx)."
    )
    return schema


def write_schema(path: str | Path) -> Path:
    path = Path(path)
    schema = generate_schema()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(schema, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


_SCHEMA_PATH = Path(__file__).parent.parent.parent / "schema" / "report.schema.json"


def bundled_schema_path() -> Path:
    return _SCHEMA_PATH
