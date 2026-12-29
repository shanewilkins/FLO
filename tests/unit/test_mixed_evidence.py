"""Check measurement changes and the limits of matching paired readings."""

from decimal import Decimal

from scripts.studies.mixed_evidence import Reading, choose, evaluate, simulate


def experiment(scenario):
    truth = {k: Decimal(10) for k in range(1, 40)}
    readings = {k: simulate(k, t, k == 23, scenario) for k, t in truth.items()}
    return evaluate(readings, truth)


def test_equivalent_parts_can_restore_only_complete_cases():
    policies = experiment("equivalent")["policies"]
    assert policies["old_baseline"]["n"] == 15
    assert policies["new_baseline"]["n"] == 20
    pooled = policies["pool_if_pairs_agree"]
    assert pooled["minutes"] == 350
    assert pooled["cases_by_reason"]["incomplete components"] == [36, 37, 38, 39]
    assert pooled["difference_by_order"] == {}


def test_observed_disagreement_blocks_pooling_but_restarting_does_not_fix_bias():
    report = experiment("short_all")
    assert not report["pairs_agree"]
    policies = report["policies"]
    assert policies["pool_if_pairs_agree"]["n"] == 25
    assert policies["prefer_whole"]["minutes"] == 340
    assert policies["new_baseline"]["mean"] == 9
    assert policies["new_baseline"]["same_cases_original_mean"] == 10


def test_perfect_agreement_in_one_stratum_can_hide_a_different_method():
    report = experiment("short_failed")
    assert report["pairs_agree"] and report["pairs"] == 10
    assert report["corrected_pairs"] == 0
    assert report["policies"]["pool_if_pairs_agree"]["difference_by_order"] == {23: -1}


def test_missing_does_not_identify_period_or_supply_a_zero():
    assert choose(
        Reading(None, None, Decimal(3), False, True), "new_baseline", True
    ) == (None, "incomplete components")
    assert choose(
        Reading(None, Decimal(0), Decimal(3), False, True), "new_baseline", True
    ) == (3, "components")
