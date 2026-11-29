"""Tests for the CLI."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from patrakit.cli import main


class TestRender:
    def test_render_docx(self, sample_json_file, tmp_path):
        out = tmp_path / "output.docx"
        exit_code = main(["render", str(sample_json_file), "-o", str(out)])
        assert exit_code == 0
        assert out.exists()

    def test_render_missing_input(self, tmp_path):
        exit_code = main(["render", "nonexistent.json", "-o", str(tmp_path / "out.docx")])
        assert exit_code == 2

    def test_render_bad_extension(self, sample_json_file, tmp_path):
        out = tmp_path / "output.html"
        exit_code = main(["render", str(sample_json_file), "-o", str(out)])
        assert exit_code == 1


class TestValidate:
    def test_valid(self, sample_json_file):
        exit_code = main(["validate", str(sample_json_file)])
        assert exit_code == 0

    def test_invalid(self, tmp_path):
        bad = tmp_path / "bad.json"
        bad.write_text('{"title": "X", "blocks": [{"type": "unknown"}]}')
        exit_code = main(["validate", str(bad)])
        assert exit_code == 2

    def test_missing_file(self):
        exit_code = main(["validate", "nonexistent.json"])
        assert exit_code == 2


class TestSchema:
    def test_schema_to_stdout(self, capsys):
        exit_code = main(["schema"])
        assert exit_code == 0
        output = capsys.readouterr().out
        schema = json.loads(output)
        assert "title" in schema

    def test_schema_to_file(self, tmp_path):
        out = tmp_path / "schema.json"
        exit_code = main(["schema", "-o", str(out)])
        assert exit_code == 0
        assert out.exists()
        schema = json.loads(out.read_text())
        assert "$schema" in schema


class TestFonts:
    def test_list_fonts(self, capsys):
        exit_code = main(["fonts"])
        assert exit_code == 0


class TestExamples:
    def test_list(self, capsys):
        exit_code = main(["examples", "list"])
        assert exit_code == 0
        output = capsys.readouterr().out
        assert "invoice" in output

    def test_copy(self, tmp_path):
        exit_code = main(["examples", "copy", "invoice", str(tmp_path / "demo")])
        assert exit_code == 0
        assert (tmp_path / "demo" / "invoice.py").exists()

    def test_copy_unknown(self, tmp_path):
        exit_code = main(["examples", "copy", "nonexistent", str(tmp_path)])
        assert exit_code == 2

    def test_copy_no_overwrite(self, tmp_path):
        dest = tmp_path / "demo"
        dest.mkdir()
        (dest / "invoice.py").write_text("existing")
        exit_code = main(["examples", "copy", "invoice", str(dest)])
        assert exit_code == 1


class TestNoCommand:
    def test_no_args(self):
        exit_code = main([])
        assert exit_code == 2
