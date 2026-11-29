"""Tests for all four renderers."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from patrakit import Report


@pytest.fixture
def simple_report():
    from patrakit import Heading, Text, BulletList, KPIRow, Table, Chart
    return Report(
        title="Test Report",
        subtitle="Test subtitle",
        blocks=[
            Heading("Section One"),
            Text("Some text content.\n\nSecond paragraph."),
            BulletList(["Item one", "Item two", "Item three"]),
            KPIRow({"Revenue": "$1M", "Users": "500"}),
            Table(
                [{"name": "Alpha", "value": 100}, {"name": "Beta", "value": 200}],
                formats={"value": "integer"},
            ),
            Chart.bar(
                [{"cat": "A", "val": 10}, {"cat": "B", "val": 20}],
                x="cat",
                y="val",
                title="Test Chart",
                alt_text="A test chart",
            ),
        ],
    )


class TestDocxRenderer:
    def test_renders_docx(self, simple_report, tmp_path):
        out = tmp_path / "test.docx"
        result = simple_report.save(str(out))
        assert result.path == out
        assert out.exists()
        assert out.stat().st_size > 0

    def test_docx_structure(self, simple_report, tmp_path):
        from docx import Document
        out = tmp_path / "test.docx"
        simple_report.save(str(out))
        doc = Document(str(out))
        texts = [p.text for p in doc.paragraphs]
        assert any("Test Report" in t for t in texts)
        assert any("Section One" in t for t in texts)
        assert any("Some text content." in t for t in texts)


class TestPdfRenderer:
    def test_renders_pdf(self, simple_report, tmp_path):
        out = tmp_path / "test.pdf"
        result = simple_report.save(str(out))
        assert result.path == out
        assert out.exists()
        assert out.stat().st_size > 0

    def test_pdf_has_text(self, simple_report, tmp_path):
        try:
            from pypdf import PdfReader
        except ImportError:
            pytest.skip("pypdf not installed")
        out = tmp_path / "test.pdf"
        simple_report.save(str(out))
        reader = PdfReader(str(out))
        assert len(reader.pages) >= 1
        text = reader.pages[0].extract_text()
        assert "Test Report" in text


class TestPptxRenderer:
    def test_renders_pptx(self, simple_report, tmp_path):
        out = tmp_path / "test.pptx"
        result = simple_report.save(str(out))
        assert result.path == out
        assert out.exists()
        assert out.stat().st_size > 0

    def test_pptx_has_slides(self, simple_report, tmp_path):
        from pptx import Presentation
        out = tmp_path / "test.pptx"
        simple_report.save(str(out))
        prs = Presentation(str(out))
        assert len(prs.slides) >= 2


class TestXlsxRenderer:
    def test_renders_xlsx(self, simple_report, tmp_path):
        out = tmp_path / "test.xlsx"
        result = simple_report.save(str(out))
        assert result.path == out
        assert out.exists()
        assert out.stat().st_size > 0

    def test_xlsx_has_sheets(self, simple_report, tmp_path):
        from openpyxl import load_workbook
        out = tmp_path / "test.xlsx"
        simple_report.save(str(out))
        wb = load_workbook(str(out))
        assert "Summary" in wb.sheetnames
        assert len(wb.sheetnames) >= 2


class TestJsonInput:
    def test_from_json_dict(self, sample_report_dict, tmp_path):
        report = Report.from_json(sample_report_dict)
        out = tmp_path / "from_dict.docx"
        result = report.save(str(out))
        assert out.exists()

    def test_from_json_string(self, sample_report_dict, tmp_path):
        json_str = json.dumps(sample_report_dict)
        report = Report.from_json(json_str)
        out = tmp_path / "from_str.docx"
        result = report.save(str(out))
        assert out.exists()

    def test_from_file(self, sample_json_file, tmp_path):
        report = Report.from_file(sample_json_file)
        out = tmp_path / "from_file.pdf"
        result = report.save(str(out))
        assert out.exists()


class TestAllFormats:
    @pytest.mark.parametrize("ext", ["docx", "pdf", "pptx", "xlsx"])
    def test_all_formats_produce_output(self, simple_report, tmp_path, ext):
        out = tmp_path / f"test.{ext}"
        result = simple_report.save(str(out))
        assert out.exists()
        assert out.stat().st_size > 100


class TestFeatureNotAvailable:
    def test_template_raises(self, simple_report, tmp_path):
        from patrakit.errors import FeatureNotAvailableError
        with pytest.raises(FeatureNotAvailableError):
            simple_report.save(str(tmp_path / "test.pdf"), template="some_template")

    def test_ai_layout_raises(self, simple_report, tmp_path):
        from patrakit.errors import FeatureNotAvailableError
        with pytest.raises(FeatureNotAvailableError):
            simple_report.save(str(tmp_path / "test.pdf"), layout="ai")

    def test_llm_without_ai_raises(self, simple_report, tmp_path):
        from patrakit.errors import ReportValidationError
        with pytest.raises(ReportValidationError):
            simple_report.save(str(tmp_path / "test.pdf"), llm_config="config.yaml")
