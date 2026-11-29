"""Chart rendering with matplotlib."""

from __future__ import annotations

import io
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from patrakit.model.blocks import ChartBlock
from patrakit.theme import ThemeConfig

if TYPE_CHECKING:
    pass


def _apply_theme(fig: Figure, ax: plt.Axes, theme: ThemeConfig) -> None:
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.tick_params(colors=theme.colors.text)
    ax.xaxis.label.set_color(theme.colors.text)
    ax.yaxis.label.set_color(theme.colors.text)
    for spine in ax.spines.values():
        spine.set_color("#CCCCCC")


def render_chart_to_png(block: ChartBlock, theme: ThemeConfig, dpi: int = 200) -> bytes:
    fig, ax = plt.subplots(figsize=(6, 4))
    _apply_theme(fig, ax, theme)
    _draw_chart(ax, block, theme)
    if block.title:
        ax.set_title(block.title, color=theme.colors.text, fontsize=12, fontweight="bold")
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def render_chart_to_svg(block: ChartBlock, theme: ThemeConfig) -> str:
    old_fonttype = matplotlib.rcParams.get("svg.fonttype")
    try:
        matplotlib.rcParams["svg.fonttype"] = "path"
        fig, ax = plt.subplots(figsize=(6, 4))
        _apply_theme(fig, ax, theme)
        _draw_chart(ax, block, theme)
        if block.title:
            ax.set_title(block.title, color=theme.colors.text, fontsize=12, fontweight="bold")
        fig.tight_layout()
        buf = io.StringIO()
        fig.savefig(buf, format="svg", bbox_inches="tight", facecolor="white")
        plt.close(fig)
        return buf.getvalue()
    finally:
        if old_fonttype is not None:
            matplotlib.rcParams["svg.fonttype"] = old_fonttype


def save_chart_png(block: ChartBlock, theme: ThemeConfig, path: Path, dpi: int = 200) -> Path:
    data = render_chart_to_png(block, theme, dpi)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def save_chart_svg(block: ChartBlock, theme: ThemeConfig, path: Path) -> Path:
    svg = render_chart_to_svg(block, theme)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")
    return path


def _draw_chart(ax: plt.Axes, block: ChartBlock, theme: ThemeConfig) -> None:
    if block.chart_type == "bar":
        _draw_bar(ax, block, theme)
    elif block.chart_type == "line":
        _draw_line(ax, block, theme)
    elif block.chart_type == "pie":
        _draw_pie(ax, block, theme)


def _get_colors(theme: ThemeConfig, count: int) -> list[str]:
    base_colors = [
        theme.colors.primary,
        theme.colors.accent,
        "#4CAF50",
        "#9C27B0",
        "#FF9800",
        "#00BCD4",
        "#795548",
        "#607D8B",
    ]
    colors = []
    for i in range(count):
        colors.append(base_colors[i % len(base_colors)])
    return colors


def _draw_bar(ax: plt.Axes, block: ChartBlock, theme: ThemeConfig) -> None:
    import numpy as np

    x = np.arange(len(block.categories))
    n_series = len(block.series)
    width = 0.8 / n_series
    colors = _get_colors(theme, n_series)

    for i, series in enumerate(block.series):
        offset = (i - n_series / 2 + 0.5) * width
        bars = ax.bar(x + offset, series.values, width, label=series.name, color=colors[i])

    ax.set_xticks(x)
    ax.set_xticklabels(block.categories, rotation=45 if len(block.categories) > 6 else 0, ha="right" if len(block.categories) > 6 else "center")
    if n_series > 1:
        ax.legend()


def _draw_line(ax: plt.Axes, block: ChartBlock, theme: ThemeConfig) -> None:
    colors = _get_colors(theme, len(block.series))
    for i, series in enumerate(block.series):
        ax.plot(block.categories, series.values, marker="o", label=series.name, color=colors[i], linewidth=2)
    if len(block.series) > 1:
        ax.legend()
    if len(block.categories) > 6:
        ax.tick_params(axis="x", rotation=45)


def _draw_pie(ax: plt.Axes, block: ChartBlock, theme: ThemeConfig) -> None:
    series = block.series[0]
    colors = _get_colors(theme, len(block.categories))
    ax.pie(
        series.values,
        labels=block.categories,
        colors=colors,
        autopct="%1.1f%%",
        startangle=90,
    )
    ax.set_aspect("equal")
