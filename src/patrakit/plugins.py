"""Extension points for patrakit Pro plugins."""

from __future__ import annotations

import importlib.metadata
from typing import Any, Protocol, runtime_checkable

from patrakit.errors import FeatureNotAvailableError, PatrakitError

PLUGIN_GROUP = "patrakit.plugins"


@runtime_checkable
class TemplateProvider(Protocol):
    """Interface for template providers (Pro feature)."""

    def load_template(self, path: str) -> Any: ...
    def supports_format(self, ext: str) -> bool: ...


@runtime_checkable
class LayoutPlanner(Protocol):
    """Interface for AI layout planners (Pro feature)."""

    def plan_layout(self, report_summary: dict[str, Any], config: Any) -> dict[str, Any]: ...


@runtime_checkable
class ThemePack(Protocol):
    """Interface for additional theme packs."""

    def list_themes(self) -> list[str]: ...
    def get_theme(self, name: str) -> Any: ...


def _discover_plugins() -> dict[str, Any]:
    plugins: dict[str, Any] = {}
    try:
        eps = importlib.metadata.entry_points()
        group_eps = eps.select(group=PLUGIN_GROUP) if hasattr(eps, "select") else eps.get(PLUGIN_GROUP, [])
        for ep in group_eps:
            try:
                plugins[ep.name] = ep.load()
            except Exception as e:
                import warnings
                warnings.warn(
                    f"Failed to load patrakit plugin '{ep.name}': {e}",
                    RuntimeWarning,
                    stacklevel=2,
                )
    except Exception:
        pass
    return plugins


def get_template_provider() -> TemplateProvider:
    plugins = _discover_plugins()
    for name, plugin in plugins.items():
        if isinstance(plugin, type):
            instance = plugin()
        else:
            instance = plugin
        if isinstance(instance, TemplateProvider):
            return instance
    raise FeatureNotAvailableError("template")


def get_layout_planner() -> LayoutPlanner:
    plugins = _discover_plugins()
    for name, plugin in plugins.items():
        if isinstance(plugin, type):
            instance = plugin()
        else:
            instance = plugin
        if isinstance(instance, LayoutPlanner):
            return instance
    raise FeatureNotAvailableError("AI layout")
