"""Pydantic models for report blocks."""

from __future__ import annotations

from typing import Annotated, Any, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, model_validator

from patrakit.security import MAX_BULLET_ITEMS, MAX_TABLE_COLUMNS, MAX_TABLE_ROWS, MAX_TEXT_LENGTH


class HeadingBlock(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["heading"] = "heading"
    text: str = Field(..., max_length=MAX_TEXT_LENGTH)
    level: int = Field(default=1, ge=1, le=3)


class TextBlock(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["text"] = "text"
    text: str = Field(..., max_length=MAX_TEXT_LENGTH)


class BulletListBlock(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["bullet_list"] = "bullet_list"
    items: list[str] = Field(..., min_length=1, max_length=MAX_BULLET_ITEMS)


class KPIItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    label: str
    value: str


class KPIRowBlock(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["kpi_row"] = "kpi_row"
    items: list[KPIItem] = Field(..., min_length=1)


class ColumnDef(BaseModel):
    model_config = ConfigDict(extra="forbid")
    key: str
    label: str | None = None
    format: str = "text"


class TableBlock(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["table"] = "table"
    columns: list[ColumnDef] | None = None
    rows: list[dict[str, Any]] = Field(..., max_length=MAX_TABLE_ROWS)

    @model_validator(mode="after")
    def _check_limits(self) -> "TableBlock":
        if self.columns and len(self.columns) > MAX_TABLE_COLUMNS:
            raise ValueError(f"Too many columns: {len(self.columns)} (max {MAX_TABLE_COLUMNS})")
        return self


class ChartSeries(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    values: list[int | float]


class ChartBlock(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["chart"] = "chart"
    chart_type: Literal["bar", "line", "pie"]
    title: str | None = None
    alt_text: str | None = None
    categories: list[str]
    series: list[ChartSeries] = Field(..., min_length=1)

    @model_validator(mode="after")
    def _validate_chart(self) -> "ChartBlock":
        for s in self.series:
            if len(s.values) != len(self.categories):
                raise ValueError(
                    f"Series '{s.name}' has {len(s.values)} values "
                    f"but there are {len(self.categories)} categories"
                )
        if self.chart_type == "pie":
            if len(self.series) != 1:
                raise ValueError("Pie charts must have exactly one series")
            if any(v < 0 for v in self.series[0].values):
                raise ValueError("Pie charts cannot have negative values")
            if sum(self.series[0].values) <= 0:
                raise ValueError("Pie chart total must be greater than zero")
        return self


class ImageBlock(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["image"] = "image"
    path: str
    alt_text: str | None = None
    caption: str | None = None
    width: float | None = Field(default=None, gt=0, le=1)


class BreakBlock(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["break"] = "break"


Block = Annotated[
    Union[
        HeadingBlock,
        TextBlock,
        BulletListBlock,
        KPIRowBlock,
        TableBlock,
        ChartBlock,
        ImageBlock,
        BreakBlock,
    ],
    Field(discriminator="type"),
]
