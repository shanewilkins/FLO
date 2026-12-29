"""Challenge pooling after a synthetic measurement change on fixed Friday 91 work."""

import argparse
import json
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from scripts.experiments.washnfold_control import require
from scripts.studies.measurement_scope import (
    FOLD,
    LAUNDRY,
    Compiler,
    bind,
    classifications,
    compare,
    inputs,
    refine,
    revision,
)

SCENARIOS = ("equivalent", "short_all", "short_failed")
POLICIES = ("old_baseline", "new_baseline", "pool_if_pairs_agree", "prefer_whole")


@dataclass(frozen=True)
class Reading:
    """Expose only the readings available to the analyst."""

    whole: Decimal | None
    fold: Decimal | None
    package: Decimal | None
    corrected: bool
    post_change: bool

    @property
    def parts(self):
        """Require both parts even if the known part is zero."""
        if self.fold is None or self.package is None:
            return None
        return self.fold + self.package


def simulate(index, minutes, failed, scenario):
    """Create artificial component readings, never observations about the actual split."""
    require(scenario in SCENARIOS and 1 <= index <= 39, "unknown trial")
    loss = int(scenario == "short_all" or (scenario == "short_failed" and failed))
    fold = minutes * Decimal("0.6")
    return Reading(
        minutes if index <= 15 or 26 <= index <= 35 else None,
        fold if index >= 16 else None,
        minutes - fold - loss if 16 <= index <= 35 else None,
        failed,
        index >= 16,
    )


def choose(reading, policy, agreement):
    """Return a contribution and its reason, without access to hidden controls."""
    require(policy in POLICIES, "unknown policy")
    if policy == "old_baseline":
        return (
            (reading.whole, "whole")
            if not reading.post_change
            else (None, "after change")
        )
    if policy == "new_baseline" and not reading.post_change:
        return None, "before change"
    if policy != "new_baseline" and reading.whole is not None:
        return reading.whole, "whole"
    if reading.parts is None:
        return None, "incomplete components"
    if policy == "pool_if_pairs_agree" and not agreement:
        return None, "methods unverified"
    return reading.parts, "components"


def evaluate(readings, truth):
    """Compare each policy on precisely the orders it retained."""
    paired = [
        r for r in readings.values() if r.whole is not None and r.parts is not None
    ]
    agreement = bool(paired) and all(r.whole == r.parts for r in paired)
    report = {
        "pairs": len(paired),
        "corrected_pairs": sum(r.corrected for r in paired),
        "pairs_agree": agreement,
        "policies": {},
    }
    for policy in POLICIES:
        decisions = {key: choose(r, policy, agreement) for key, r in readings.items()}
        used = {k: v for k, (v, _) in decisions.items() if v is not None}
        errors = {k: v - truth[k] for k, v in used.items() if v != truth[k]}
        total = sum(used.values())
        report["policies"][policy] = {
            "n": len(used),
            "minutes": total,
            "mean": round(total / len(used), 4) if used else None,
            "same_cases_original_mean": round(
                sum(truth[k] for k in used) / len(used), 4
            )
            if used
            else None,
            "difference_by_order": errors,
            "reasons": dict(Counter(reason for _, reason in decisions.values())),
            "cases_by_reason": {
                reason: [k for k, (_, r) in decisions.items() if r == reason]
                for reason in sorted({r for _, r in decisions.values()})
            },
        }
    return report


def trial(checkout):
    """Keep the same refined process, policy for failed work and original order identities."""
    text = LAUNDRY.read_text()
    base = Compiler(text)
    detail, scope = refine(text)
    records, answers = inputs(checkout)
    ledger = compare(records, answers, bind(base, detail, scope))
    require(
        ledger == compare(records, answers, classifications(base)), "changed baseline"
    )
    truth = {key: ledger[key][FOLD]["processing"] for key in sorted(ledger)}
    require(list(truth) == [f"WNF-{i:03}" for i in range(1, 40)], "wrong order IDs")
    cases = {}
    for scenario in SCENARIOS:
        readings = {
            k: simulate(i, t, "fold_correction" in ledger[k], scenario)
            for i, (k, t) in enumerate(truth.items(), 1)
        }
        cases[scenario] = evaluate(readings, truth)
    return {
        "model_revision": revision(detail),
        "original_minutes": sum(truth.values()),
        "original_mean": round(sum(truth.values()) / len(truth), 4),
        "scenarios": cases,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument(
        "--cases", action="store_true", help="Include order IDs grouped by reason."
    )
    args = parser.parse_args()
    result = trial(args.checkout)
    if not args.cases:
        for scenario in result["scenarios"].values():
            for row in scenario["policies"].values():
                del row["cases_by_reason"]
    print(json.dumps(result, indent=2, default=float))
