"""Tests for report and block models."""

from __future__ import annotations

import json

import pytest
from pydantic import ValidationError

from patrakit.model.blocks import (
    BulletListBlock,
    ChartBlock,
    ChartSeries,
    HeadingBlock,
    ImageBlock,
    KPIItem,
    KPIRowBlock,
    TableBlock,
    TextBlock,
    BreakBlock,
)
from patrakit.model.report import ReportModel


class TestHeading:
    def test_valid(self):
        h = HeadingBlock(text="Hello", level=1)
        assert h.text == "Hello"
        assert h.level == 1

    def test_level_range(self):
        with pytest.raises(ValidationError):
            HeadingBlock(text="Bad", level=0)
        with pytest.raises(ValidationError):
            HeadingBlock(text="Bad", level=4)

    def test_default_level(self):
        h = HeadingBlock(text="Default")
        assert h.level == 1

    def test_rejects_extra_fields(self):
        with pytest.raises(ValidationError):
            HeadingBlock(text="X", level=1, unknown="field")


class TestText:
    def test_valid(self):
        t = TextBlock(text="Some text")
        assert t.text == "Some text"


class TestBulletList:
    def test_valid(self):
        bl = BulletListBlock(items=["a", "b"])
        assert len(bl.items) == 2

    def test_empty_rejected(self):
        with pytest.raises(ValidationError):
            BulletListBlock(items=[])


class TestKPIRow:
    def test_valid(self):
        kpi = KPIRowBlock(items=[KPIItem(label="Rev", value="$1M")])
        assert kpi.items[0].label == "Rev"


class TestTable:
    def test_valid(self):
        t = TableBlock(rows=[{"a": 1, "b": 2}])
        assert len(t.rows) == 1

    def test_empty_rows(self):
        t = TableBlock(rows=[])
        assert len(t.rows) == 0


class TestChart:
    def test_bar_valid(self):
        c = ChartBlock(
            chart_type="bar",
            categories=["A", "B"],
            series=[ChartSeries(name="S1", values=[10, 20])],
        )
        assert c.chart_type == "bar"

    def test_mismatched_values(self):
        with pytest.raises(ValidationError):
            ChartBlock(
                chart_type="bar",
                categories=["A", "B"],
                series=[ChartSeries(name="S1", values=[10])],
            )

    def test_pie_single_series(self):
        with pytest.raises(ValidationError):
            ChartBlock(
                chart_type="pie",
                categories=["A", "B"],
                series=[
                    ChartSeries(name="S1", values=[10, 20]),
                    ChartSeries(name="S2", values=[30, 40]),
                ],
            )

    def test_pie_negative_values(self):
        with pytest.raises(ValidationError):
            ChartBlock(
                chart_type="pie",
                categories=["A", "B"],
                series=[ChartSeries(name="S1", values=[-10, 20])],
            )

    def test_pie_zero_total(self):
        with pytest.raises(ValidationError):
            ChartBlock(
                chart_type="pie",
                categories=["A", "B"],
                series=[ChartSeries(name="S1", values=[0, 0])],
            )


class TestImage:
    def test_valid(self):
        img = ImageBlock(path="test.png")
        assert img.path == "test.png"

    def test_width_range(self):
        with pytest.raises(ValidationError):
            ImageBlock(path="test.png", width=0)
        with pytest.raises(ValidationError):
            ImageBlock(path="test.png", width=1.5)


class TestReportModel:
    def test_from_dict(self, sample_report_dict):
        model = ReportModel.model_validate(sample_report_dict)
        assert model.title == "Test Report"
        assert len(model.blocks) == 6

    def test_discriminated_union(self):
        data = {
            "schema_version": "1.0",
            "title": "Test",
            "blocks": [{"type": "heading", "text": "Hi", "level": 1}],
        }
        model = ReportModel.model_validate(data)
        assert isinstance(model.blocks[0], HeadingBlock)

    def test_unknown_block_type(self):
        data = {
            "schema_version": "1.0",
            "title": "Test",
            "blocks": [{"type": "unknown", "text": "Hi"}],
        }
        with pytest.raises(ValidationError):
            ReportModel.model_validate(data)

    def test_rejects_extra_fields(self):
        data = {
            "schema_version": "1.0",
            "title": "Test",
            "blocks": [],
            "extra": "bad",
        }
        with pytest.raises(ValidationError):
            ReportModel.model_validate(data)

    def test_roundtrip_json(self, sample_report_dict):
        model = ReportModel.model_validate(sample_report_dict)
        json_str = model.model_dump_json()
        parsed = json.loads(json_str)
        model2 = ReportModel.model_validate(parsed)
        assert model2.title == model.title
        assert len(model2.blocks) == len(model.blocks)
