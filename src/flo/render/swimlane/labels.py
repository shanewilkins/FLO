"""Label dimensions shared by swimlane layout and SVG emission."""

from textwrap import wrap

from .._text import normalize_space

NODE_FONT_PX = 12
NODE_LINE_PX = 15


def node_label_lines(label: str, kind: str) -> list[str]:
    """Keep sloped shapes on one line and wrap labels in rectangular nodes."""
    label = normalize_space(label)
    if kind in {"decision", "queue"}:
        return [label]
    return wrap(label, width=16, break_on_hyphens=False) or [""]
