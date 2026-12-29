"""Exercise the private coverage experiments without a partner checkout."""

from copy import deepcopy

import pytest

from scripts.studies.measurement_scope import (
    LAUNDRY,
    Compiler,
    alias_trial,
    bind,
    check_alias,
    classifications,
    coverage_trial,
    refine,
    revision,
    select,
    timing,
)


def test_coverage_is_specific_to_a_question():
    cases = coverage_trial()
    for name in ("whole_only", "parts_only", "choose_parts"):
        assert cases[name]["total"] == 10
    for name in ("equal", "disagree"):
        assert cases[name]["total"] is None
        assert cases[name]["reason"] == "overlapping coverage"
    assert cases["choose_whole"]["total"] == 12
    assert cases["choose_whole"]["parts"] == 10
    assert cases["separate_setup"]["total"] == 12
    assert select(10, [4, None], use="parts")["total"] is None
    assert cases["unknown"]["total"] is None
    assert cases["zero"]["total"] == cases["empty_path"]["total"] == 0
    assert cases["zero"] != cases["empty_path"]


def test_scope_is_checked_against_both_revisions_and_the_original_measurement():
    text = LAUNDRY.read_text()
    old = Compiler(text)
    detail, scope = refine(text)
    assert bind(old, detail, scope) == classifications(old)
    assert set(timing(detail).missing_timing_node_ids) == {"fold", "package"}
    assert "fold_package" not in {n["id"] for n in detail.nodes}
    for change, message in [
        ({"to": "stale"}, "stale revision"),
        ({"from": "stale"}, "stale revision"),
        ({"covers": ["package", "fold"]}, "wrong coverage"),
        ({"occurrence": "prepare"}, "wrong occurrence"),
    ]:
        with pytest.raises(ValueError, match=message):
            bind(old, detail, scope | change)
    altered = deepcopy(scope)
    altered["original"]["cycle_time"]["observation_unit"] = "load"
    with pytest.raises(ValueError, match="changed historical scope"):
        bind(old, detail, altered)


def test_wait_total_can_hide_a_wrong_occurrence():
    text = LAUNDRY.read_text()
    assert alias_trial(text) == {"once": 37.9, "twice": 75.8, "wrong": 75.8}
    model = Compiler(text)
    pin = revision(model)
    check_alias(model, pin, "notification_queue", "notify_customer")
    with pytest.raises(ValueError, match="wrong wait occurrence"):
        check_alias(model, pin, "notification_queue", "prepare")
    model.groups["notify_customer"]["members"].remove("stage_collection")
    with pytest.raises(ValueError, match="stale revision"):
        check_alias(model, pin, "notification_queue", "notify_customer")
