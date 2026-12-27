"""Check the private syntax without making it a supported FLO input format."""

import json
from pathlib import Path

import pytest

import flo
from scripts.miniflo import Compiler

ROOT = Path(__file__).resolve().parents[2]


def test_laundry_preserves_all_operational_facts():
    expected = flo.export((ROOT / "examples/reference/book_washnfold.flo").read_text())
    assert expected.ok and expected.value
    baseline = json.loads(expected.value)
    compiler = Compiler((ROOT / "docs/design/miniflo/laundry.mini").read_text())
    actual = compiler.export()
    assert compiler.groups["prepare"]["members"] == [
        "fold_package",
        "packaging_check",
        "correction_queue",
        "fold_correction",
    ]
    assert actual.keys() == baseline.keys()
    assert actual["process"] == baseline["process"]
    for collection in ("nodes", "edges"):
        assert sorted(
            json.dumps(r, sort_keys=True) for r in actual[collection]
        ) == sorted(json.dumps(r, sort_keys=True) for r in baseline[collection])


def document(step, extra=""):
    return f"""process: trial
name: Trial
steps:
  - start: begin
  - {step}
  - end: finish
{extra}"""


def test_two_inspections_keep_separate_internal_targets():
    compiler = Compiler(
        document(
            """ref: inspect
    id: incoming
  - ref: inspect
    id: outgoing""",
            """---
process: inspect
steps:
  - process: review
  - decision: acceptable
    outcomes:
      pass: []
      retry: {target: review, rework: {}}
""",
        )
    )
    edges = compiler.export()["edges"]
    assert [(e["source"], e["target"]) for e in edges if "rework" in e] == [
        ("incoming__acceptable", "incoming__review"),
        ("outgoing__acceptable", "outgoing__review"),
    ]
    assert {
        "source": "incoming__acceptable",
        "target": "outgoing__review",
        "outcome": "pass",
    } in edges


@pytest.mark.parametrize(
    ("step", "extra", "message"),
    [
        ("ref: nonexistent", "", "unknown reference"),
        (
            "ref: loop",
            "---\nprocess: loop\nsteps: [{ref: loop}]",
            "recursive reference",
        ),
        (
            "ref: x",
            "---\nprocess: x\nsteps: []\n---\nprocess: x\nsteps: []",
            "duplicate process",
        ),
        ("process: a\n  - process: a", "", "duplicate identity"),
        (
            "process: a\n    next: hidden\n  - process: group\n    steps: [{process: entry}, {process: hidden}]",
            "",
            "outside entry",
        ),
        (
            "decision: gate\n    outcomes: {pass: [], fail: []}\n    next: finish",
            "",
            "distinct outcomes",
        ),
        (
            "ref: x\n    with: {}",
            "---\nprocess: x\nsteps: [{process: leaf}]",
            "unsupported reference",
        ),
        (
            "process: x\n    steps: [{process: leaf}]\n    cycle_time: {}",
            "",
            "unresolved group fields",
        ),
    ],
)
def test_negative_controls(step, extra, message):
    with pytest.raises(ValueError, match=message):
        Compiler(document(step, extra))


def test_riverside_extracts_without_exposing_the_loop():
    expected = flo.export(
        (ROOT / "examples/reference/riverside/ap17-intake.flo").read_text()
    )
    assert expected.ok and expected.value
    compiler = Compiler((ROOT / "docs/design/miniflo/riverside.mini").read_text())
    assert compiler.export() == json.loads(expected.value)
