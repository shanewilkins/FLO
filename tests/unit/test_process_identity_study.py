"""Study I checks that require no sibling repository."""

from scripts.studies.process_identity_study import models, traces


def test_route_does_not_determine_inventory_assignment_or_revision():
    m = models()
    assert m["references"] == [
        ["wash_n_fold", 1, ["payment_delivery"]],
        ["wash_n_fold", 2, ["send_notification"]],
        ["riverside_current", 1, ["issue"]],
        ["riverside_proposed", 1, ["issue"]],
    ]
    assert m["riverside"]["same_route"]
    fields = m["riverside"]["changed_fields"]
    assert len(fields) == 6
    assert set().union(*fields.values()) == {"cycle_time", "wait_time"}
    assert m["equipment"]["same_route"] and not m["equipment"]["same_inventory"]
    assert m["outsourced"]["same_route"]
    assert m["outsourced"]["changed_fields"] == {"dry": ["performed_by"]}
    assert not m["reordered"]["same_route"]
    assert not m["reordered"]["added"] and not m["reordered"]["removed"]
    assert m["extra_inspection"]["added"] == ["inspect"]
    assert m["inspection_trials"] == {"complete": 2, "blind": 1, "worlds": 4}
    assert m["book_check_exits"] == ["acceptable", "correction_required"]


def test_projection_respects_work_order_and_preserves_nonload_repetition():
    def event(i, step, time):
        return (i, step, {"Work Start (elapsed min)": str(time)})

    result = traces(
        {
            "x": [
                event(1, "wash", 2),
                event(2, "dry", 10),
                event(3, "wash", 3),
                event(4, "fold_correction", 12),
                event(5, "fold", 11),
                event(6, "fold", 11),
            ]
        }
    )
    assert result["sequences"] == {"wash wash dry fold fold fold_correction": 1}
    assert result["order_projection"] == {"wash dry fold fold fold_correction": 1}
    assert result["without_correction"] == {"wash dry fold fold": 1}
