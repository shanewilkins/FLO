"""Experiment II. Compare three collection spellings on a fixed, finite corpus."""

import json
from itertools import permutations, product
from pathlib import Path

import yaml

from scripts.experiments.miniflo import Compiler

CASES = (
    Path(__file__).resolve().parents[2] / "scripts/studies/data/iteration_cases.yaml"
)
CANDIDATES = ("C", "C+", "D")


def fragment(case, candidate):
    """Materialize each proposed spelling with the very same member work."""
    return [{**stage[candidate], "steps": stage["steps"]} for stage in case["stages"]]


def read_stage(candidate, entry):
    """Interpret only the experimental headers. Never infer order from file position."""
    fields = entry.copy()
    body = fields.pop("steps")
    collection = fields.pop("for_each")
    if candidate == "D":
        name = fields.pop("id")
        mode = fields.pop("mode")
    else:
        tags = {
            "parallel": "parallel",
            "sequence": "sequential",
            "unresolved": "unknown",
        }
        (tag,) = fields.keys() & tags.keys()
        name = fields.pop(tag)
        mode = tags[tag]
    if mode == "sequential":
        mode = fields.pop("order", "serial")
        if mode not in ("receipt", "any", "serial"):
            raise ValueError("specify the serial ordering rule")
    elif mode not in ("unknown", "parallel"):
        raise ValueError("unknown mode")
    if fields:
        raise ValueError(f"unexpected qualifiers: {fields}")
    return name, collection, mode, body


def extensions(candidate, mode):
    """List additions relative to the three original sketches, not implementation costs."""
    if mode == "parallel":
        return []
    if mode == "unknown":
        return ["mode: unknown" if candidate == "D" else "unresolved group"]
    return (["sequence"] if candidate == "C" else []) + [f"order: {mode}"]


def interleave(words):
    """Enumerate distinct endpoint orders preserving each member's local order."""
    if not any(words):
        yield ""
    for i, word in enumerate(words):
        if word:
            rest = (*words[:i], word[1:], *words[i + 1 :])
            for tail in interleave(rest):
                yield word[0] + tail


def policies(mode, roster, receipt):
    """Return possible shop rules, each with its own set of member interval orders."""
    parallel = set(interleave(tuple(m * 2 for m in roster)))
    fixed = {"".join(p): {"".join(m * 2 for m in p)} for p in permutations(roster)}
    serial = set.union(*fixed.values())
    return {
        "parallel": {"free": parallel},
        "any": {"choice": serial},
        "serial": {"choice": serial, **fixed},
        "receipt": {receipt: fixed[receipt]},
        "unknown": {"free": parallel, "choice": serial, **fixed},
    }[mode]


def controls():
    """Check what is lost by replacing missing information with a plausible default."""
    evidence = {}
    for mode in ("receipt", "any", "serial", "parallel", "unknown"):
        rules = policies(mode, "abc", "cba")
        result = {
            "compatible_rules": len(rules),
            "orders": len(set.union(*rules.values())),
        }
        for question, witness in (
            ("can_overlap", "ababcc"),
            ("abc_permitted", "aabbcc"),
        ):
            answers = {"yes" if witness in words else "no" for words in rules.values()}
            result[question] = answers.pop() if len(answers) == 1 else "open"
        evidence[mode] = result
    return evidence


def laundry(stages, roster):
    """Count complete orders of wash and dry starts and ends with and without a barrier."""
    # Uppercase denotes washing, lowercase drying. Each letter occurs twice.
    parts = []
    for _, _, mode, body in stages:
        if mode != "parallel":
            raise ValueError("expected parallel loads")
        words = tuple(
            "".join({"wash": m.upper(), "dry": m}[s["process"]] * 2 for s in body)
            for m in roster
        )
        parts.append(list(interleave(words)))
    return {"".join(p) for p in product(*parts)}


def compiled(stages, roster, inline):
    """Expand fixed independent members into existing branches, both inline and by use."""
    steps = [{"start": "begin"}]
    definitions = []
    for name, _, mode, body in stages:
        if mode != "parallel":
            raise ValueError("this projection requires known independent arms")
        definition = {"process": name + "_member", "steps": body}
        if not inline:
            definitions.append(definition)
        use = definition if inline else {"ref": definition["process"]}
        arms = [{"steps": [{**use, "id": name + "_" + m}]} for m in roster]
        if len(arms) == 1:
            steps.extend(arms[0]["steps"])
        else:
            steps.append(
                {"parallel": name, "branches": arms, "join": {"id": name + "_done"}}
            )
    steps.extend([{"process": "after"}, {"end": "finish"}])
    root = {"process": "trial", "name": "Trial", "steps": steps}
    compiler = Compiler(yaml.safe_dump_all([root, *definitions], sort_keys=False))
    return compiler.export(), compiler.groups, compiler.owners, compiler.arms


def observe(stages, roster):
    """Keep the scope of the schedule calculation separate from the structural check."""
    # Distinct receipt ranks c, b, a deliberately disagree with presentation a, b, c.
    _, _, mode, _ = stages[0]
    rules = policies(mode, roster, roster[::-1])
    orders = set.union(*rules.values())
    result = {
        "member_interval_orders_first_stage": len(orders),
        "compatible_rules": sorted(rules),
    }
    if mode == "parallel":
        separate = compiled(stages, roster, inline=False)
        if separate != compiled(stages, roster, inline=True):
            raise ValueError("factoring changed a boundary")
        result["inline_matches_reference"] = True
        result["work_edges"] = len(separate[0]["edges"])
    return result


def report():
    """Emit reproducible comparisons, keeping candidate source available for inspection."""
    cases = yaml.safe_load(CASES.read_text())
    findings = {}
    lines = dict.fromkeys(CANDIDATES, 0)
    laundry_orders = {}
    for key, case in cases.items():
        variants = {}
        for candidate in CANDIDATES:
            source = yaml.safe_dump(fragment(case, candidate), sort_keys=False)
            lines[candidate] += len(source.splitlines())
            stages = [read_stage(candidate, s) for s in yaml.safe_load(source)]
            if candidate == "C":
                baseline = stages
            elif stages != baseline:
                raise ValueError(f"{key}: {candidate} changes the interpretation")
            variants[candidate] = {
                "additions": extensions(candidate, stages[0][2]),
                "source": source.splitlines(),
            }
        # Equal interpretations need only one run through the common backend.
        observations = {}
        for roster in ("a", "ab", "abc"):
            observation = observe(stages, roster)
            if key in ("laundry", "synchronized"):
                schedules = laundry(stages, roster)
                observation["wash_dry_endpoint_orders"] = len(schedules)
                laundry_orders[key, roster] = schedules
            observations[len(roster)] = observation
        findings[key] = {
            "claim": case["claim"],
            "forms": variants,
            "observations": observations,
        }
    for roster in ("a", "ab", "abc"):
        a = laundry_orders["laundry", roster]
        b = laundry_orders["synchronized", roster]
        comparison = findings["synchronized"]["observations"][len(roster)]
        comparison["same_or_subset"] = b <= a
        comparison["excluded_by_barrier"] = len(a - b)
    return {"rendered_lines": lines, "policy_controls": controls(), "cases": findings}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
