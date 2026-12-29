"""Keep the coverage counterexamples executable without a sibling checkout."""

from decimal import Decimal

import pytest
import yaml

from scripts.experiments.coverage_experiment import (
    LAUNDRY,
    Compiler,
    exact_cover,
    fold_case,
    interval_trial,
    notice_trial,
    projection_trial,
    selection_trial,
    wash_trial,
)


def test_every_selector_combination_on_nested_work():
    result = selection_trial()
    choices = {k: v for k, v in result.items() if len(k) == 3}
    assert len(choices) == 8
    assert {
        k: v["complete_minutes"]
        for k, v in choices.items()
        if v["complete_minutes"] is not None
    } == {"111": 20}
    assert {k: v["pure_group_minutes"] for k, v in choices.items()} == {
        "000": "incomplete",
        "001": "incomplete",
        "010": "incomplete",
        "011": 10,
        "100": 10,
        "101": "overlap",
        "110": "overlap",
        "111": "overlap",
    }
    assert result["different_whole"] == {"whole": 12, "parts": 10, "both": "overlap"}
    assert result["setup_at_whole"]["cycle"] == 10
    assert result["setup_at_whole"]["setup"] == 2
    assert result["standalone"] == {
        "supplied_elapsed": 12,
        "missing": ["fold", "package"],
    }


def test_additive_trial_rejects_mixed_units():
    case = fold_case((False, True, True))
    case.nodes[2]["cycle_time"]["observation_unit"] = "load"
    with pytest.raises(ValueError, match="outside serial trial"):
        exact_cover(case, "cycle_time")


def test_local_alias_avoids_copy_but_moves_entry():
    definition = next(
        d
        for d in yaml.safe_load_all(LAUNDRY.read_text())
        if d["process"] == "notify_customer"
    )
    result = notice_trial(definition)
    assert result["outside"] == result["inside"] == 75.8
    assert result["copies"] == 151.6
    assert result["external_entry"] != result["internal_entry"]


def test_unselecting_does_not_establish_coverage():
    cases = wash_trial(LAUNDRY.read_text())
    assert cases["original"] == cases["same_provenance"] == cases["same_level"]
    assert cases["alias"]["complete"] and not cases["alias"]["retains_order_profile"]
    assert cases["unselect_load"]["missing"] == ["wash"]
    assert cases["unselect_order"]["missing"] == ["wash_release_queue"]
    assert cases["order_filter"]["missing"] == ["dry", "wash"]


def test_durations_do_not_determine_overlapping_intervals():
    examples = interval_trial()
    a, b = examples["together"], examples["staggered"]
    assert a["load_waits"] == b["load_waits"]
    assert a["first_release"] == b["first_release"]
    assert a["any_load_waiting"] == Decimal("3.6")
    assert b["any_load_waiting"] == 6


def test_weighted_average_can_mask_wrong_subgroups():
    model = Compiler(LAUNDRY.read_text())
    ledger = {}
    for sample, wait in [("ordinary", 10), ("corrected", 1)]:
        ledger[sample] = {
            node["id"]: {
                "waiting": Decimal(wait),
                "processing": Decimal(1),
                "setup": Decimal(0),
            }
            for node in model.nodes
            if node["kind"] == "task"
            and (sample == "corrected" or node["id"] != "fold_correction")
        }
    result = projection_trial(model, ledger)
    assert result["weighted_mean_wait"] == result["actual_mean_wait"]
    for label in ledger:
        row = result[label]
        assert (
            row["cohort_matched_wait"] == row["actual_mean_wait"] != row["modeled_wait"]
        )
