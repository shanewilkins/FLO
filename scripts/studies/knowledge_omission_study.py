"""Study II. Filter a finite set of possible histories as information arrives."""

import json
import sys
from dataclasses import dataclass
from decimal import Decimal
from itertools import product
from pathlib import Path

from scripts.studies.measurement_scope import inputs


@dataclass(frozen=True)
class Case:
    """Keep occurrence, reported practice and authority independently variable."""

    wash: tuple
    dry: tuple
    fold_entry: Decimal
    batch: bool
    requires_all: bool
    inspection: str
    recheck: str
    required: bool
    waiver: bool


def read_order(rows):
    """Read load intervals and the fold boundary without assuming a reunion rule."""

    def intervals(step):
        return tuple(
            sorted(
                (
                    a["Load ID"],
                    Decimal(a["Work Start (elapsed min)"]),
                    Decimal(a["Work End (elapsed min)"]),
                )
                for _, s, a in rows
                if s == step
            )
        )

    (entry,) = (
        Decimal(a["Queue Entry (elapsed min)"])
        for _, s, a in rows
        if s == "fold_package"
    )
    return intervals("wash"), intervals("dry"), entry


def histories(wash, dry, entry):
    """Perturb a two-load case, keeping correction visible in every alternative."""
    first, second = dry
    # Alternate histories include an earlier dry, a substituted load and early entry.
    alternatives = (
        (),
        dry,
        ((first[0], Decimal(0), Decimal(1)), second),
        (first, ("L3", *second[1:])),
    )
    return [
        Case(*args)
        for args in product(
            ((), wash),
            alternatives,
            (entry, first[2]),
            (False, True),
            (False, True),
            ("absent", "passed", "failed"),
            ("absent", "unrecorded", "recorded"),
            (False, True),
            (False, True),
        )
        if args[0] or not args[3]
    ]


def claims(c):
    """Ask about the visible case, the asserted rule and the scoped verdict."""
    same = bool(c.wash) and {x[0] for x in c.wash} == {x[0] for x in c.dry}
    timely = bool(c.dry) and all(x[2] <= c.fold_entry for x in c.dry)
    return {
        "washed": bool(c.wash),
        "dried": bool(c.dry),
        "wash_before_dry": bool(c.wash and c.dry)
        and max(x[2] for x in c.wash) <= min(x[1] for x in c.dry),
        "batched": c.batch,
        "same_loads": same,
        "all_dry_by_entry": timely,
        "matched_and_ready": same and timely,
        "requires_all": c.requires_all,
        "inspected": c.inspection != "absent",
        "failed": c.inspection == "failed",
        "rechecked": c.recheck != "absent",
        "required": c.required,
        "waived": c.waiver,
        "breach": c.required and c.recheck == "absent" and not c.waiver,
    }


def verdicts(cases):
    """Report disagreement as unknown and reject incompatible evidence."""
    if not cases:
        raise ValueError("conflicting evidence within the trial")
    rows = [claims(c) for c in cases]
    return {
        k: (
            "unknown"
            if len({r[k] for r in rows}) > 1
            else "yes"
            if rows[0][k]
            else "no"
        )
        for k in rows[0]
    }


def trial(wash, dry, entry):
    """Reveal a fixed case, then fork only the authority record."""
    cases = histories(wash, dry, entry)

    def times(rows):
        return sorted(x[1:] for x in rows)

    stages = [
        ("correction_only", lambda c: True),
        ("wash", lambda c: bool(c.wash)),
        ("dry", lambda c: bool(c.dry)),
        (
            "intervals",
            lambda c: times(c.wash) == times(wash) and times(c.dry) == times(dry),
        ),
        ("load_ids", lambda c: c.wash == wash and c.dry == dry),
        ("fold_entry", lambda c: c.fold_entry == entry),
        ("batch_report", lambda c: c.batch),
        ("reunion_rule", lambda c: c.requires_all),
        ("check_witness", lambda c: c.inspection != "absent"),
        ("result", lambda c: c.inspection == "failed"),
        ("recheck_required", lambda c: c.required),
        ("empty_register", lambda c: c.recheck != "recorded"),
        ("complete_recheck_register_empty", lambda c: c.recheck != "unrecorded"),
    ]
    output = {}
    for name, match in stages:
        cases = list(filter(match, cases))
        output[name] = verdicts(cases)
    for name, authorized in (("waiver", True), ("no_waiver", False)):
        output[name] = verdicts([c for c in cases if c.waiver == authorized])
    return output


def report(records):
    """Summarize the pinned cohort and save only changes from unknown."""
    orders = {k: read_order(v) for k, v in records.items()}
    wash, dry, entry = orders["WNF-003"]
    stages = trial(wash, dry, entry)
    controls = {}
    for c in histories(wash, dry, entry):
        if (
            c.wash == wash
            and len(c.dry) == 2
            and c.requires_all
            and claims(c)["wash_before_dry"]
        ):
            label = "matched" if c.dry == dry else "substituted"
            label += "_on_time" if c.fold_entry == entry else "_early"
            controls[label] = claims(c)["matched_and_ready"]
    previous = {}
    changes = {}
    for name, row in stages.items():
        if name == "no_waiver":
            previous = stages["complete_recheck_register_empty"]
        changes[name] = {
            k: v for k, v in row.items() if previous.get(k, "unknown") != v
        }
        previous = row
    return {
        "orders": len(orders),
        "entry_at_last_dry": sum(
            max(x[2] for x in d) == e for _, d, e in orders.values()
        ),
        "WNF-003": {
            "wash": wash,
            "dry": dry,
            "fold_entry": entry,
            "mapped_steps": [s for _, s, _ in records["WNF-003"]],
        },
        "reunion_controls": controls,
        "claims": list(previous),
        "changes": changes,
    }


if __name__ == "__main__":
    records, _ = inputs(Path(sys.argv[1]))
    print(json.dumps(report(records), indent=2, default=str))
