"""Check Study IV witnesses and controls."""

import pytest

from scripts.studies.composition_study import report


@pytest.fixture(scope="module")
def results():
    return report()


def test_ordinary_sequence_associates_but_membership_changes(results):
    s = results["sequences"]
    assert all(s["path_laws"].values())
    assert s["associate"]["operational"]
    assert not s["associate"]["groups"]
    assert not s["associate"]["owners"]


def test_empty_outcome_preserves_edge_facts(results):
    s = results["sequences"]
    assert all(s["empty"].values())
    assert not s["edge_annotation"]["operational"]


def test_identical_members_do_not_determine_immediate_parent(results):
    s = results["sequences"]
    assert s["reverse_wrappers"] == {
        "operational": True,
        "groups": True,
        "arms": True,
        "owners": False,
    }
    assert [owners["receive"] for owners in s["ownership"]] == ["pair", "order"]


def test_order_independent_but_label_sensitive(results):
    b = results["branches"]
    assert b["permutations_preserved"] == 12
    assert not b["rebind"]["operational"]


@pytest.mark.parametrize("target", ["finish", "b"])
def test_three_incoming_edges_still_allow_an_escaped_arm(results, target):
    escape = results["branches"]["escapes"][target]
    assert escape["flat_join_edges"] == 3
    assert f"a leaves its branch for {target}" in escape["diagnostic"]


def test_substitution_preserves_only_claimed_properties(results):
    s = results["substitution"]
    assert all(s["inline"].values())
    assert not s["refined"]["operational"]
    assert s["same_caller"] == [True, True]
    assert s["reachable_internal_cycle"] == [False, False, True]


def test_a_distinguishing_caller_exposes_the_swapped_result(results):
    s = results["laundry"]
    assert s["shared"]["operational"]
    assert not s["shared"]["groups"]
    assert not s["separate"]["operational"]
    assert not s["separate"]["groups"]
