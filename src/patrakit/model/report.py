"""Report model — the top-level document structure."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from patrakit.model.blocks import Block


class FontsRef(BaseModel):
    model_config = ConfigDict(extra="forbid")
    family: str | None = None
    heading: str | None = None
    body: str | None = None
    table: str | None = None
    code: str | None = None
    fallback: list[str] | None = None


class ColorsRef(BaseModel):
    model_config = ConfigDict(extra="forbid")
    primary: str | None = None
    accent: str | None = None
    text: str | None = None


class ThemeObject(BaseModel):
    model_config = ConfigDict(extra="forbid")
    base: str = "modern"
    fonts: FontsRef | None = None
    colors: ColorsRef | None = None
    logo: str | None = None
    header: str | None = None
    footer: str | None = None


ThemeRef = str | ThemeObject


class ReportModel(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal["1.0"] = "1.0"
    title: str
    subtitle: str | None = None
    theme: ThemeRef = "modern"
    blocks: list[Block] = Field(default_factory=list)
