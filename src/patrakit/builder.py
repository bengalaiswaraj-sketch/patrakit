"""ReportBuilder — incremental block-by-block report construction."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from patrakit.errors import RenderResult, ReportValidationError


class ReportBuilder:
    """Build a report incrementally, adding blocks one at a time.

    Useful for streaming workflows where blocks arrive from an LLM
    or are constructed step by step.
    """

    def __init__(
        self,
        title: str,
        subtitle: str | None = None,
        theme: str | Any = "modern",
        asset_root: str | Path | None = None,
    ):
        self._title = title
        self._subtitle = subtitle
        self._theme = theme
        self._asset_root = asset_root
        self._blocks: list[Any] = []

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        self._title = value

    @property
    def subtitle(self) -> str | None:
        return self._subtitle

    @subtitle.setter
    def subtitle(self, value: str | None) -> None:
        self._subtitle = value

    @property
    def blocks(self) -> list[Any]:
        return list(self._blocks)

    def __len__(self) -> int:
        return len(self._blocks)

    def add(self, block: Any) -> "ReportBuilder":
        self._blocks.append(block)
        return self

    def add_many(self, blocks: list[Any]) -> "ReportBuilder":
        self._blocks.extend(blocks)
        return self

    def insert(self, index: int, block: Any) -> "ReportBuilder":
        self._blocks.insert(index, block)
        return self

    def remove(self, index: int) -> "ReportBuilder":
        if 0 <= index < len(self._blocks):
            self._blocks.pop(index)
        return self

    def replace(self, index: int, block: Any) -> "ReportBuilder":
        if 0 <= index < len(self._blocks):
            self._blocks[index] = block
        return self

    def clear(self) -> "ReportBuilder":
        self._blocks.clear()
        return self

    def validate(self) -> list[str]:
        """Validate current state. Returns a list of error messages (empty if valid)."""
        errors: list[str] = []
        if not self._title:
            errors.append("Report title is required.")

        from patrakit import (
            Break, BulletList, Chart, Heading, Image, KPIRow, Report, Table, Text,
            _ChartWrapper,
        )
        from patrakit.model.blocks import (
            BreakBlock, BulletListBlock, ChartBlock, HeadingBlock,
            ImageBlock, KPIRowBlock, TableBlock, TextBlock,
        )

        valid_types = (
            Heading, Text, BulletList, KPIRow, Table, _ChartWrapper, Image, Break,
            HeadingBlock, TextBlock, BulletListBlock, KPIRowBlock,
            TableBlock, ChartBlock, ImageBlock, BreakBlock,
        )

        for i, block in enumerate(self._blocks):
            if not isinstance(block, valid_types):
                errors.append(f"Block {i}: unknown type {type(block).__name__}")

        from patrakit.security import MAX_BLOCKS
        if len(self._blocks) > MAX_BLOCKS:
            errors.append(f"Too many blocks: {len(self._blocks)} (max {MAX_BLOCKS})")

        return errors

    def build(self) -> Any:
        """Build and return a Report object."""
        errors = self.validate()
        if errors:
            raise ReportValidationError("; ".join(errors))

        from patrakit import Report
        return Report(
            title=self._title,
            subtitle=self._subtitle,
            blocks=list(self._blocks),
            theme=self._theme,
            asset_root=self._asset_root,
        )

    def save(self, path: str | Path, **kwargs: Any) -> RenderResult:
        """Build the report and save it directly."""
        report = self.build()
        return report.save(path, **kwargs)

    def to_dict(self) -> dict[str, Any]:
        """Build the report and return its dict representation."""
        report = self.build()
        return report.to_dict()
