"""Independent expectations for the eight bounded collection examples."""

import json
from math import factorial

import pytest
import yaml

from scripts.studies.iteration_study import (
    CANDIDATES,
    CASES,
    compiled,
    fragment,
    laundry,
    policies,
    read_stage,
    report,
)


@pytest.fixture(scope="module")
def findings():
    return report()


def test_saved_evidence(findings):
    saved = CASES.with_name("iteration_study.json")
    assert saved.read_text() == json.dumps(findings, indent=2) + "\n"


def stages(key, candidate):
    case = yaml.safe_load(CASES.read_text())[key]
    return [read_stage(candidate, entry) for entry in fragment(case, candidate)]


@pytest.mark.parametrize("n", [1, 2, 3])
def test_load_barrier(findings, n):
    cases = findings["cases"]
    a = cases["laundry"]["observations"][n]
    b = cases["synchronized"]["observations"][n]
    assert a["wash_dry_endpoint_orders"] == factorial(4 * n) // 24**n
    assert b["wash_dry_endpoint_orders"] == (factorial(2 * n) // 2**n) ** 2
    assert b["same_or_subset"]
    assert (b["excluded_by_barrier"] > 0) == (n > 1)


@pytest.mark.parametrize("candidate", CANDIDATES)
def test_early_dry_and_wrong_load(candidate):
    a = laundry(stages("laundry", candidate), "ab")
    b = laundry(stages("synchronized", candidate), "ab")
    assert "AAaaBBbb" in a - b
    assert "AABBbbaa" in a & b
    assert "AABBaacc" not in a | b


@pytest.mark.parametrize("candidate", CANDIDATES)
def test_invoice_and_document_rules(candidate):
    invoices = stages("invoices", candidate)[0][2]
    docs = stages("documents", candidate)[0][2]
    for roster in ("abc", "acb", "cba"):
        assert policies(invoices, roster, "cba") == {"cba": {"ccbbaa"}}
        assert policies(docs, roster, "cba") == {
            "choice": {"aabbcc", "aaccbb", "bbaacc", "bbccaa", "ccaabb", "ccbbaa"}
        }


@pytest.mark.parametrize("candidate", CANDIDATES)
def test_leaving_order_open(candidate):
    review = stages("documents", candidate)
    assert review[0][2] == "any"
    header = fragment(yaml.safe_load(CASES.read_text())["documents"], candidate)[0]
    del header["order"]
    assert read_stage(candidate, header)[2] == "serial"
    equipment = stages("equipment", candidate)[0][2]
    assert equipment == "unknown"
    unknown = policies(equipment, "abc", "cba")
    free = policies("parallel", "abc", "cba")
    assert set.union(*unknown.values()) == set.union(*free.values())
    assert "aabbcc" not in unknown["cba"]
    assert "ababcc" in unknown["free"] - unknown["choice"]


def test_unknown_is_not_permission(findings):
    c = findings["policy_controls"]
    assert c["serial"]["orders"] == c["any"]["orders"] == 6
    assert c["serial"]["abc_permitted"] == "open"
    assert c["any"]["abc_permitted"] == "yes"
    assert c["unknown"]["orders"] == c["parallel"]["orders"] == 90
    assert c["unknown"]["can_overlap"] == "open"
    assert c["parallel"]["can_overlap"] == "yes"


def edge_set(case):
    graph = compiled(stages(case, "C"), "abc", inline=False)[0]
    return {(e["source"], e.get("outcome"), e["target"]) for e in graph["edges"]}


def test_collect_all_responses():
    edges = edge_set("departments")
    assert {s for s, _, t in edges if t == "consult_done"} == {
        f"consult_{i}__obtain_response" for i in "abc"
    }
    assert {s for s, _, t in edges if t == "after"} == {"consult_done"}


def test_item_local_choice_and_retry():
    choice, retry = edge_set("damage"), edge_set("quality")
    for i in "abc":
        check, repair = f"assess_{i}__inspect", f"assess_{i}__repair"
        assert {
            (check, "sound", "assess_done"),
            (check, "damaged", repair),
            (repair, None, "assess_done"),
        } <= choice
        decision, test = f"verify_{i}__result", f"verify_{i}__test"
        assert {
            (decision, "pass", "verify_done"),
            (decision, "fail", test),
            (test, None, decision),
        } <= retry
