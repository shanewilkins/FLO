"""Print-ready projection of authored timing evidence from canonical FLO IR."""

from __future__ import annotations

import json
from html import escape
from typing import Any

from flo.process.field_applicability import NODE_FIELDS
from flo.process.ir.models import IR
from flo.process.ir.schema_projection import ir_to_schema_dict

_STEP_FIELDS = ("cycle_time", "wait_time", "changeover_time")
_CONTEXT = (
    ("basis", "Basis"),
    ("primary", "Primary display result"),
    ("analysis_input", "Analysis input"),
    ("observation_count", "Observation count"),
    ("observation_unit", "Observation unit"),
    ("cohort", "Cohort"),
    ("aggregation_level", "Aggregation level"),
    ("observation_window", "Observation window"),
    ("evidence_ref", "Evidence reference"),
)
_STYLE = """body { font: 11pt/1.4 system-ui, sans-serif; max-width: 70rem; margin: 2rem auto; padding: 0 1rem; color: #111; }
h1, h2, caption { break-after: avoid; }
table { border-collapse: collapse; width: 100%; margin: 0 0 1rem; }
caption { text-align: left; font-weight: bold; }
th, td { border: 1px solid #777; padding: .35rem; text-align: left; vertical-align: top; overflow-wrap: anywhere; }
dl { display: grid; grid-template-columns: max-content minmax(0, 1fr); gap: .15rem .8rem; }
dt { font-weight: bold; } dd { margin: 0; overflow-wrap: anywhere; }
thead { display: table-header-group; } tr { break-inside: avoid; }
@media print { body { margin: 0; padding: 0; } }
"""


def ir_to_measurement_html(ir: IR) -> str:
    """Project all declared timing profiles and explicitly account for omissions."""
    payload = ir_to_schema_dict(ir)
    process = payload["process"]
    title = f"{process['name']} — measurement evidence"
    parts = [
        '<!doctype html><html lang="en"><head><meta charset="utf-8">',
        f"<title>{escape(title)}</title><style>{_STYLE}</style></head><body>",
        f"<h1>{escape(title)}</h1>",
        f"<p>Process ID: {_display(process['id'])} · Revision: {_display(process.get('version'))}</p>",
    ]
    measurements = [("Process", "lead_time", process.get("lead_time"))]
    measurements.extend(
        (f"Step {node['id']}", field, node.get(field))
        for node in payload["nodes"]
        for field in _STEP_FIELDS
        if field in NODE_FIELDS.get(node["kind"], ())
    )
    missing: list[tuple[str, str, str]] = []
    for owner, field, profile in measurements:
        if profile is None:
            missing.append((owner, field, "Unknown"))
        elif "ref" in profile:
            missing.append((owner, field, f"Uses {profile['ref']}"))
        else:
            parts.extend(_profile_html(owner, field, profile))
    if missing:
        parts.append(
            _table(
                "Missing measurements and shared references",
                ("Owner", "Field", "Status"),
                missing,
            )
        )
    return "\n".join((*parts, "</body></html>", ""))


def _profile_html(owner: str, field: str, profile: dict[str, Any]) -> list[str]:
    heading = f"{owner} · {field}"
    return [
        f"<h2>{escape(heading)}</h2>",
        "<dl>",
        *(
            f"<dt>{label}</dt><dd>{_display(profile.get(key))}</dd>"
            for key, label in _CONTEXT
        ),
        "</dl>",
        _table(
            f"Results for {heading}",
            ("Result", "Method", "Value", "Unit", "Parameters"),
            [
                (
                    name,
                    result["method"],
                    result["value"],
                    result["unit"],
                    result.get("parameters"),
                )
                for name, result in profile["results"].items()
            ],
        ),
    ]


def _table(caption: str, headers: tuple[str, ...], rows: list[tuple[Any, ...]]) -> str:
    head = "".join(f'<th scope="col">{escape(item)}</th>' for item in headers)
    body = "\n".join(
        "<tr>" + "".join(f"<td>{_display(value)}</td>" for value in row) + "</tr>"
        for row in rows
    )
    return f"<table><caption>{escape(caption)}</caption><thead><tr>{head}</tr></thead><tbody>\n{body}\n</tbody></table>"


def _display(value: Any) -> str:
    if value is None:
        return "Not supplied"
    if isinstance(value, str):
        return escape(value)
    return escape(
        json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)
    )
