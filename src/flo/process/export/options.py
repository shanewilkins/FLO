"""Exporter option types for machine-readable projections."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Literal, cast, get_args

ExportFormat = Literal["json", "items", "movement", "measurements"]
EXPORT_FORMATS = get_args(ExportFormat)
ExportProfile = Literal["default"]


@dataclass(frozen=True)
class ExportOptions:
    """Configuration for exporter registry dispatch.

    The exporter layer is intentionally separate from renderers: exporter
    outputs are machine-readable contract projections.
    """

    export_format: ExportFormat = "json"
    profile: ExportProfile = "default"
    indent: int = 2

    @classmethod
    def from_mapping(cls, options: Mapping[str, Any] | None) -> ExportOptions:
        """Create normalized export options from CLI/core option mappings."""
        if not options:
            return cls()

        export_format_raw = str(options.get("export") or "json").strip().lower()
        indent_raw = options.get("json_indent", 2)

        if export_format_raw not in EXPORT_FORMATS:
            raise ValueError(
                f"unsupported export format: {export_format_raw}; expected {', '.join(EXPORT_FORMATS)}"
            )
        export_format = cast(ExportFormat, export_format_raw)
        profile: ExportProfile = "default"

        try:
            indent = int(indent_raw)
        except Exception:
            indent = 2
        indent = 2 if indent < 0 else indent

        return cls(export_format=export_format, profile=profile, indent=indent)
