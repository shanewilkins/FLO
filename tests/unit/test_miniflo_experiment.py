"""Check the private syntax without making it a supported FLO input format."""

import json
from pathlib import Path

import pytest
import yaml

import flo
from scripts.experiments.miniflo import Compiler

ROOT = Path(__file__).resolve().parents[2]


def test_laundry_preserves_all_operational_facts():
    expected = flo.export((ROOT / "examples/reference/book_washnfold.flo").read_text())
    assert expected.ok and expected.value
    baseline = json.loads(expected.value)
    compiler = Compiler((ROOT / "scripts/experiments/miniflo/laundry.mini").read_text())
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
    compiler = Compiler(
        (ROOT / "scripts/experiments/miniflo/riverside.mini").read_text()
    )
    assert compiler.export() == json.loads(expected.value)


def test_nested_inspection_changes_one_response_only():
    text = (ROOT / "scripts/experiments/miniflo/inspection.mini").read_text()
    model = Compiler(text)
    before = model.export()
    assert model.groups["incoming"]["members"] == [
        "incoming__verify",
        "incoming__condition",
    ]
    assert model.groups["outgoing"]["returns"]["damaged"]["target"] == "repack"
    assert {
        "source": "incoming__condition",
        "outcome": "damaged",
        "target": "repair",
    } in before["edges"]
    assert {
        "source": "incoming__condition",
        "outcome": "acceptable",
        "target": "store",
    } in before["edges"]
    # Insert an additional response at the first use. The definition is untouched.
    changed = Compiler(
        text.replace(
            "- process: repair",
            "- process: check_parts\n              - process: repair",
        )
    )
    after = changed.export()
    assert changed.defs == model.defs
    assert changed.groups["outgoing"] == model.groups["outgoing"]
    assert [edge for edge in before["edges"] if edge not in after["edges"]] == [
        {"source": "incoming__condition", "outcome": "damaged", "target": "repair"}
    ]
    assert [edge for edge in after["edges"] if edge not in before["edges"]] == [
        {
            "source": "incoming__condition",
            "outcome": "damaged",
            "target": "check_parts",
        },
        {"source": "check_parts", "target": "repair"},
    ]


def test_public_results_are_not_recoverable_from_destinations():
    text = (ROOT / "scripts/experiments/miniflo/laundry.mini").read_text()
    model = Compiler(text)
    results = model.groups["prepare"]["returns"]
    assert results == {
        "acceptable": {
            "sources": [{"source": "packaging_check", "outcome": "acceptable"}],
            "target": "notification_queue",
        },
        "corrected": {
            "sources": [{"source": "correct"}],
            "target": "notification_queue",
        },
    }
    swapped = Compiler(
        text.replace("return: acceptable", "return: temp")
        .replace("return: corrected", "return: acceptable")
        .replace("return: temp", "return: corrected")
    )
    assert model.export() == swapped.export()
    assert model.groups != swapped.groups
    redirected = Compiler(text.replace("corrected: []", "corrected: notify_customer"))
    before = model.export()["edges"]
    after = redirected.export()["edges"]
    changes = [(a, b) for a, b in zip(before, after, strict=True) if a != b]
    assert len(changes) == 1
    old, new = changes[0]
    assert old["source"] == "fold_correction" and old["target"] == "notification_queue"
    assert new == old | {"target": "stage_collection"}


@pytest.mark.parametrize(
    ("step", "message"),
    [
        ("ref: inspect", "missing binding for done"),
        (
            "ref: inspect\n    outcomes: {done: [], missing: []}",
            "unknown outcome bindings",
        ),
        (
            "ref: inspect\n    outcomes: {done: [], done: finish}",
            "duplicate 'done' on lines",
        ),
        (
            "ref: inspect\n    outcomes: {done: []}\n    next: finish",
            "competing continuations",
        ),
        (
            "process: check\n    steps: [{process: inside, next: finish}]",
            "crosses a boundary",
        ),
        (
            "process: prior\n    next: inside\n  - process: check\n    steps: [{process: inside}]",
            "crosses a boundary",
        ),
        ("process: invalid\n    next: {return: done}", "return outside"),
        (
            "process: invalid\n    next: {return: done, target: finish}",
            "competing destinations",
        ),
    ],
)
def test_boundary_diagnostics(step, message):
    with pytest.raises(ValueError, match=message):
        Compiler(
            document(
                step,
                "---\nprocess: inspect\nsteps: [{process: review, next: {return: done}}]",
            )
        )


def test_public_names_preserve_distinct_paths_from_the_same_decision():
    text = document(
        "ref: check\n    outcomes: {ready: [], corrected: []}",
        """---
process: check
steps:
  - decision: condition
    outcomes:
      first: {return: ready}
      second: {return: corrected}
""",
    )
    first = Compiler(text)
    second = Compiler(
        text.replace("return: ready", "return: temp")
        .replace("return: corrected", "return: ready")
        .replace("return: temp", "return: corrected")
    )
    assert first.export() == second.export()
    assert first.groups != second.groups


@pytest.mark.parametrize("target", ["finish", "b"])
def test_three_way_split_can_hide_an_escaped_arm_in_a_flat_graph(target):
    text = document("""parallel: split
    branches:
      - steps: [{process: a}]
      - steps: [{process: b}]
      - steps: [{process: c}]
    join: {id: join}""")
    control = Compiler(text)
    control.export()
    # Two incoming edges remain. Degree checks cannot verify the block promise.
    next(e for e in control.edges if e["source"] == "a")["target"] = target
    assert {"source": "a", "target": target} in control.export()["edges"]
    with pytest.raises(ValueError, match="leaves its branch"):
        Compiler(text.replace("process: a", f"process: a, next: {target}"))


def test_branch_needs_a_possible_path_back_even_with_a_loop():
    with pytest.raises(ValueError, match="no path to join"):
        Compiler(
            document("""parallel: split
    branches:
      - steps: [{process: a, next: a}]
      - steps: [{process: b}]
    join: {id: join}""")
        )


def test_inline_inspection_nested_in_choice_preserves_identity():
    text = (ROOT / "scripts/experiments/miniflo/inspection.mini").read_text()
    root, definition = yaml.safe_load_all(text)
    step = root["steps"][1]["outcomes"]["required"][0]
    step.pop("ref")
    step.update(definition)
    inline = Compiler(yaml.safe_dump_all([root, definition], sort_keys=False))
    separate = Compiler(text)
    assert inline.export() == separate.export()
    assert inline.groups == separate.groups


def test_single_continuation_belongs_to_caller():
    model = Compiler(
        document(
            """decision: route
    outcomes: {check: check, skip: spare}
  - ref: check
    next: finish
  - process: spare""",
            "---\nprocess: check\nsteps: [{process: review}]",
        )
    )
    assert {"source": "review", "target": "finish"} in model.export()["edges"]
