"""Tests for value formatting."""

from __future__ import annotations

import datetime
from decimal import Decimal

import pytest

from patrakit.errors import ReportValidationError
from patrakit.formats import format_value, humanize_key, excel_number_format


class TestFormatValue:
    def test_text(self):
        assert format_value("hello", "text") == "hello"

    def test_integer(self):
        assert format_value(1250000, "integer") == "1,250,000"

    def test_integer_negative(self):
        assert format_value(-500, "integer") == "-500"

    def test_number_default(self):
        assert format_value(3.14159, "number:2") == "3.14"

    def test_percent(self):
        assert format_value(0.12, "percent:1") == "12.0%"

    def test_percent_negative(self):
        assert format_value(-0.03, "percent:1") == "-3.0%"

    def test_currency_usd(self):
        assert format_value(1250000, "currency:USD") == "$1,250,000.00"

    def test_currency_inr(self):
        result = format_value(1250000, "currency:INR")
        assert result == "₹12,50,000.00"

    def test_currency_inr_negative(self):
        result = format_value(-1250000, "currency:INR")
        assert result == "-₹12,50,000.00"

    def test_currency_decimal_half_up(self):
        result = format_value(Decimal("10.125"), "currency:USD")
        assert result == "$10.13"

    def test_date(self):
        result = format_value(datetime.date(2026, 11, 29), "date")
        assert "Nov" in result
        assert "2026" in result

    def test_none_returns_empty(self):
        assert format_value(None, "currency:USD") == ""

    def test_nan_raises(self):
        with pytest.raises(ReportValidationError):
            format_value(float("nan"), "integer")

    def test_inf_raises(self):
        with pytest.raises(ReportValidationError):
            format_value(float("inf"), "currency:USD")

    def test_invalid_spec(self):
        with pytest.raises(ValueError):
            format_value(123, "badformat")


class TestHumanizeKey:
    def test_underscore(self):
        assert humanize_key("new_accounts") == "New accounts"

    def test_hyphen(self):
        assert humanize_key("first-name") == "First name"

    def test_empty(self):
        assert humanize_key("") == ""


class TestExcelNumberFormat:
    def test_integer(self):
        assert excel_number_format("integer") == "#,##0"

    def test_percent(self):
        assert excel_number_format("percent:1") == "0.0%"

    def test_currency(self):
        result = excel_number_format("currency:USD")
        assert "$" in result

    def test_text(self):
        assert excel_number_format("text") == "@"
