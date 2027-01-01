"""Run with an isolated interpreter after installing the private S1 wheel."""

import json
import resource
import statistics
import time
from pathlib import Path

from flo_s1_trial import compile, compile_revision, observe


def check_boundaries(folder: Path):
    """Exercise the private snapshot API through the installed native module."""
    model = compile_revision((folder / "manufacture.flo").read_text(), "factory", "r1")
    for use, item in [("incoming", "component"), ("outgoing", "assembly")]:
        path = f"manufacture/{use}"
        boundary = json.loads(model.boundary_json("r1", path))
        if boundary["inputs"][0]["item"]["name"] != item:
            raise AssertionError(path)
        examine = json.loads(model.boundary_json("r1", f"{path}/examine"))
        if examine["outputs"][0]["item"]["scope"] != path:
            raise AssertionError("private findings escaped")
    if model.boundary_json("r2", "manufacture") is not None:
        raise AssertionError("stale revision")
    model = compile_revision((folder / "prepare.flo").read_text(), "laundry", "r2")
    fold = json.loads(model.boundary_json("r2", "fulfil_order/prepare/fold_package"))
    if fold["end"]["scope"] != "fulfil_order":
        raise AssertionError("lost shared boundary")
    bad = compile_revision((folder / "collision.flo").read_text(), "collision", "r1")
    diagnostic = json.loads(bad.observation())
    if (
        diagnostic["error"] != "OUTPUT_COLLISION"
        or diagnostic["target"] != "compliance_report"
        or diagnostic["outputs"] != ["quality_report", "compliance_report"]
    ):
        raise AssertionError(diagnostic)
    print("Boundary, identity and binding checks passed")


def check_control(folder: Path):
    """Check lexical targets, retained results and the all-arm join."""
    retry = compile_revision((folder / "retry.flo").read_text(), "retry", "r")
    definitions = json.loads(retry.control_json())["definitions"]
    outer = definitions[0]["steps"][1]["handlers"][1]["exit"]
    inner = definitions[1]["steps"][0]["outcomes"][0]["exit"]
    if outer["owner"] != definitions[0]["at"] or inner["owner"] != definitions[1]["at"]:
        raise AssertionError("repeat target")
    findings = {
        "prepare/inspect_package/check": ["inconclusive", "defective", "acceptable"]
    }
    events = json.loads(retry.trace_json(findings))["events"]
    kinds = [e["kind"] for e in events]
    if kinds.count("decision") != 3 or kinds.count("atom") != 2:
        raise AssertionError(events)
    result = compile_revision((folder / "results.flo").read_text(), "results", "r")
    trace = json.loads(result.trace_json({"fulfil_order/prepare/check": ["defective"]}))
    if trace["events"][-2]["result"] != "corrected":
        raise AssertionError(trace)
    parallel = compile_revision((folder / "parallel.flo").read_text(), "parallel", "r")
    trace = json.loads(parallel.trace_json({}))
    if [e["kind"] for e in trace["events"]] != ["parallel", "join", "atom"]:
        raise AssertionError(trace)
    print("Structured control checks passed")


def check_collections(folder: Path):
    """Check stage snapshots, conditional outputs and identity across the binding."""

    def build(name):
        return compile_revision((folder / name).read_text(), name, "r")

    for name, count in [("one-pass.flo", 1), ("two-pass.flo", 2)]:
        result = build(name)
        stages = {"clean/@each[1]": [{"roster": ["L1", "L2"]}]}
        t = json.loads(result.trace_json({}, stages=json.dumps(stages)))
        if len(t["events"]) != count or t["status"] != "complete":
            raise AssertionError(t)
    batch = build("invoices.flo")
    if json.loads(batch.trace_json({}))["status"] != "awaiting_roster":
        raise AssertionError("missing roster")
    shipments = {s: {"outputs": {"invoice": "I1"}} for s in ("S1", "S2")}
    stages = {
        "invoice_batch/@each[1]": [{"roster": list(shipments), "members": shipments}]
    }
    t = json.loads(batch.trace_json({}, stages=json.dumps(stages)))
    event = t["events"][0]
    if len(event["associations"]) != 2 or event["collections"]["invoices"]["known"] != [
        "I1"
    ]:
        raise AssertionError(event)
    equipment = build("inspection.flo")
    machines = {"M1": {"findings": {"assess": ["acceptable"]}}}
    stages = {
        "inspect_equipment/@each[1]": [{"roster": list(machines), "members": machines}]
    }
    t = json.loads(equipment.trace_json({}, stages=json.dumps(stages)))
    if t["events"][0]["collections"]["maintenance_requests"] != {
        "known": [],
        "complete": True,
    }:
        raise AssertionError(t)
    print("Collection checks passed")


def main():
    """Compare every fixture and report timings for two representative inputs."""
    fixtures = Path(__file__).resolve().parents[2] / "tests/fixtures/compiler/s1"
    check_collections(fixtures.parent / "collections")
    check_control(fixtures.parent / "control")
    check_boundaries(fixtures.parent / "boundaries")
    cases = json.loads((fixtures / "expected.json").read_text())
    for file, expected in cases.items():
        source = (fixtures / file).read_text()
        result = compile(source, file)
        if result.file != file:
            raise AssertionError(file)
        if json.loads(result.observation()) != expected:
            raise AssertionError(file)
        if "error" in expected and list(result.error_span[0]) != expected["at"]:
            raise AssertionError(file)
    example = (fixtures / "d.flo").read_text()
    if observe(example.replace("Inspect the order", "Other"), "d") != cases["d.flo"]:
        raise AssertionError("display rename changed identity")
    missing = compile(example.split("---")[0], "d")
    if json.loads(missing.observation()) != cases["e.flo"]:
        raise AssertionError("missing definition")
    print(f"{len(cases)} cases and both mutations passed")
    for file in ["a.flo", "shared-body.flo"]:
        source = (fixtures / file).read_text()
        samples = []
        for _ in range(11):
            start = time.perf_counter_ns()
            for _ in range(1000):
                compile(source, file)
            samples.append((time.perf_counter_ns() - start) / 1_000_000)
        print(file, "median microseconds per compile", statistics.median(samples))
    print("process ru_maxrss", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__ == "__main__":
    main()
