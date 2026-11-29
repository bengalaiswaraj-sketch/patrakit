"""Tests for security module."""

from __future__ import annotations

from pathlib import Path

import pytest

from patrakit.errors import AssetError, ReportValidationError
from patrakit.security import (
    reject_macro_extension,
    safe_sheet_name,
    sanitize_string_cell,
    validate_asset_path,
    validate_output_extension,
)


class TestValidateAssetPath:
    def test_valid_path(self, tmp_path):
        img = tmp_path / "image.png"
        img.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100)
        result = validate_asset_path("image.png", tmp_path)
        assert result == img

    def test_path_traversal(self, tmp_path):
        with pytest.raises(AssetError):
            validate_asset_path("../../../etc/passwd", tmp_path)

    def test_nonexistent(self, tmp_path):
        with pytest.raises(AssetError):
            validate_asset_path("missing.png", tmp_path)


class TestSanitizeStringCell:
    def test_normal_string(self):
        assert sanitize_string_cell("hello") == "hello"

    def test_formula_prefix_equals(self):
        assert sanitize_string_cell("=SUM(A1)") == "'=SUM(A1)"

    def test_formula_prefix_plus(self):
        assert sanitize_string_cell("+cmd|'calc'!A0") == "'+cmd|'calc'!A0"

    def test_formula_prefix_minus(self):
        assert sanitize_string_cell("-1+1") == "'-1+1"

    def test_formula_prefix_at(self):
        assert sanitize_string_cell("@SUM(A1)") == "'@SUM(A1)"

    def test_formula_prefix_tab(self):
        assert sanitize_string_cell("\tdata") == "'\tdata"


class TestSafeSheetName:
    def test_normal_name(self):
        name, changed = safe_sheet_name("Revenue")
        assert name == "Revenue"
        assert not changed

    def test_forbidden_chars(self):
        name, _ = safe_sheet_name("Data [2024]")
        assert "[" not in name
        assert "]" not in name

    def test_long_name(self):
        name, _ = safe_sheet_name("A" * 50)
        assert len(name) <= 31

    def test_duplicate_avoidance(self):
        name, changed = safe_sheet_name("Sheet", {"Sheet"})
        assert name != "Sheet"
        assert changed


class TestRejectMacroExtension:
    def test_docm_rejected(self):
        with pytest.raises(ReportValidationError):
            reject_macro_extension("file.docm")

    def test_xlsm_rejected(self):
        with pytest.raises(ReportValidationError):
            reject_macro_extension("file.xlsm")

    def test_docx_allowed(self):
        reject_macro_extension("file.docx")


class TestValidateOutputExtension:
    def test_valid_extensions(self):
        for ext in [".docx", ".pdf", ".pptx", ".xlsx"]:
            assert validate_output_extension(f"file{ext}") == ext

    def test_invalid_extension(self):
        with pytest.raises(ReportValidationError):
            validate_output_extension("file.html")

    def test_macro_extension(self):
        with pytest.raises(ReportValidationError):
            validate_output_extension("file.xlsm")
