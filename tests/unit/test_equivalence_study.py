"""Witnesses and negative controls for the six Study III comparisons."""

from scripts.studies.equivalence_study import (
    completion,
    freedom,
    inspections,
    report,
    schedules,
)


def test_overlap_distinguishes_equal_finish_orders():
    serial = schedules(True)
    parallel = schedules(False)
    assert len(serial) == 2
    assert len(parallel) == 6
    assert serial < parallel
    assert ("A+", "B+", "A-", "B-") in parallel - serial
    observed = report()["reviews"]
    assert observed["parallel_finishes"] == observed["serial_finishes"] == ["AB", "BA"]


def test_reuse_does_not_erase_an_occurrence():
    paths = inspections()
    assert (
        paths["required"]["definitions"]
        == paths["waived"]["definitions"]
        == ["inspect"]
    )
    assert paths["required"]["uses"] == ["incoming", "outgoing"]
    assert paths["waived"]["uses"] == ["outgoing"]


def test_participants_do_not_determine_assignments():
    observed = report()["reviews"]
    assert observed["same_team"]
    assert observed["changed_assignments"] == ["finance_check", "technical_check"]
    assert observed["divided"]["finance_check"] == ["finance"]
    assert observed["shared"]["finance_check"] == ["finance", "technical"]


def test_unknown_and_either_survive_the_same_confirmed_order():
    for confirmed in ((), ("AB",)):
        observed = freedom(confirmed)
        assert observed["either"]["possible"] == observed["unknown"]["possible"]
        assert observed["either"]["both_permitted"] == [True]
        assert observed["unknown"]["both_permitted"] == [False, True]
        assert observed["unknown"]["established"] == list(confirmed)
    both = freedom(("AB", "BA"))
    assert both["unknown"] == both["either"]


def test_completion_requires_all_maximal_paths_to_reach_the_end():
    paths = report()["completion"]
    assert paths["return"]["can_complete"] and paths["direct"]["must_complete"]
    assert not paths["return"]["must_complete"]
    assert paths["return"]["cycles"][0][0] == "review_packet"
    stuck = completion(
        [
            {"source": "referral_order", "target": x}
            for x in ("intake_scope_end", "stuck")
        ]
    )
    assert stuck["can_complete"] and not stuck["must_complete"] and not stuck["cycles"]


def test_identical_work_under_different_standards():
    assert report()["standards"]["satisfies"] == {
        "initial_check": True,
        "repeat_after_correction": False,
    }
