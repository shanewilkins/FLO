"""Study II controls without the sibling book checkout."""

from dataclasses import replace
from decimal import Decimal as D

import pytest

from scripts.studies.knowledge_omission_study import claims, histories, trial, verdicts

WASH = (("L1", D("25.1"), D("55.1")), ("L2", D("26.3"), D("56.3")))
DRY = (("L1", D("57"), D("108.5")), ("L2", D("57.6"), D("109.1")))
ENTRY = D("109.1")


def test_distinguish_order_membership_reunion_and_rule():
    stages = trial(WASH, DRY, ENTRY)
    assert stages["dry"]["wash_before_dry"] == "unknown"
    assert stages["intervals"]["wash_before_dry"] == "yes"
    assert stages["intervals"]["same_loads"] == "unknown"
    assert stages["load_ids"]["matched_and_ready"] == "unknown"
    assert stages["fold_entry"]["matched_and_ready"] == "yes"
    assert stages["fold_entry"]["batched"] == "unknown"
    assert stages["batch_report"]["requires_all"] == "unknown"
    assert stages["reunion_rule"]["requires_all"] == "yes"


def test_correction_check_and_authorization():
    stages = trial(WASH, DRY, ENTRY)
    assert stages["reunion_rule"]["inspected"] == "unknown"
    assert stages["check_witness"]["failed"] == "unknown"
    assert stages["result"]["failed"] == "yes"
    assert stages["empty_register"] == stages["recheck_required"]
    assert stages["empty_register"]["rechecked"] == "unknown"
    assert stages["complete_recheck_register_empty"]["rechecked"] == "no"
    assert stages["complete_recheck_register_empty"]["breach"] == "unknown"
    assert stages["waiver"]["breach"] == "no"
    assert stages["no_waiver"]["breach"] == "yes"


def test_identical_counts_cannot_establish_reunion():
    cases = histories(WASH, DRY, ENTRY)
    c = next(
        c for c in cases if c.wash == WASH and c.dry == DRY and c.fold_entry == ENTRY
    )
    assert claims(c)["matched_and_ready"]
    other = replace(c, dry=(DRY[0], ("L3", *DRY[1][1:])))
    assert claims(other)["all_dry_by_entry"]
    assert not claims(other)["matched_and_ready"]
    assert not claims(replace(c, fold_entry=D("108.5")))["matched_and_ready"]
    with pytest.raises(ValueError, match="conflicting"):
        verdicts(
            [
                c
                for c in cases
                if c.inspection == "failed" and not claims(c)["inspected"]
            ]
        )
