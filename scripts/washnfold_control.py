"""Reproduce the YB-AC1 flat control across two independent Python environments."""

import argparse
import csv
import hashlib
import json
import math
import runpy
import sys
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "7eb5b24dcce3eb65edf7ca283590c4b4a00bcca1307e1f56f459e0f8e77f9031"
PROFILE = "f04e559dad95132a192e74061862e554f9ac81648ebd7b7b067bc03cf78ede37"
WORKFLOW = "59f2780ebdb53a9d251f09fc3433e19614124c5a029af6b9889cc8aec24ab269"
TEACHING_IDS = {"stage": "stage_collection", "notify": "send_notification"}
FIELDS = {
    "arrival": "Arrival (elapsed min)",
    "readiness": "Ready and notified (elapsed min)",
    "lead_time": "Operating L/T (min)",
    "processing": "Total P/T (min)",
    "waiting": "Total W/T (min)",
    "setup": "Total S/T (min)",
    "value_add": "VA time (min)",
    "activity_records": "Activity records",
    "correction_occurrences": "Correction occurrences",
}


def require(condition, message):
    """Fail the control even under optimized Python."""
    if not condition:
        raise ValueError(message)


def checked(path, digest):
    """Read only inputs matching the frozen control."""
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == digest, f"Changed input: {path.name}")
    return data


def export_control(model, mapping):
    """Export in FLO's environment without importing the partner library."""
    import flo

    def export(path):
        result = flo.export(path.read_text(encoding="utf-8"))
        if result.value is None or not result.ok:
            raise ValueError(str(result.diagnostics))
        return json.loads(result.value)

    book = export(model / "washnfold.flo")
    teaching = export(ROOT / "examples/reference/book_washnfold.flo")
    classes = {n["id"]: n.get("value_class") for n in teaching["nodes"]}
    for node in book["nodes"]:
        if node["id"] in mapping.values():
            key = TEACHING_IDS.get(node["id"], node["id"])
            require(classes[key] == node["value_class"], f"Classification drift: {key}")
    return {"version": version("flo-lang"), "manifest": MANIFEST, "export": book}


def compare_orders(results, expected):
    """Compare keyed contributions and deadline membership before cohort totals."""
    orders = results["reconstruction"].to_polars().to_dicts()
    rows = {r["Order ID"]: r for r in orders}
    require(
        len(rows) == len(orders) == len(expected) == 39, "Order count or duplicate ID"
    )
    require(set(rows) == {r["Order ID"] for r in expected}, "Order identities differ")
    for ref in expected:
        key = ref["Order ID"]
        for field, label in FIELDS.items():
            tol = 0 if field in {"activity_records", "correction_occurrences"} else 1e-8
            require(
                math.isclose(
                    rows[key][field], float(ref[label]), abs_tol=tol, rel_tol=0
                ),
                f"{key}: {field} differs from prepared evidence",
            )
    deadline = results["promise"]
    for group, label, flag in [
        ("eligible_cases", "Promise eligible Y/N", "Y"),
        ("ineligible_cases", "Promise eligible Y/N", "N"),
        ("missed_cases", "Promise missed Y/N/NA", "Y"),
        ("on_time_cases", "Promise missed Y/N/NA", "N"),
    ]:
        ids = sorted(r["Order ID"] for r in expected if r[label] == flag)
        require(sorted(deadline.metadata[group]) == ids, f"Mismatch: {group}")
    require(not deadline.metadata["exclusions"], "Unexpected exclusions")
    va = math.fsum(r["value_add"] for r in orders)
    lead = math.fsum(r["lead_time"] for r in orders)
    pce = results["pce"].values[0]
    require(math.isclose(pce, 100 * va / lead, rel_tol=0, abs_tol=1e-8), "PCE mismatch")
    return {
        "orders": len(rows),
        "eligible": deadline.denominator,
        "misses": deadline.numerator,
        "corrections": sum(r["correction_occurrences"] for r in orders),
        "lead_minutes": round(lead, 8),
        "va_minutes": round(va, 8),
        "pce_percent": round(pce, 8),
    }


def analyze(root, model, manifest, mapping, candidate):
    """Run the pinned partner example and probe the actual producer independently."""
    example = root / "examples/white_belt"
    workflow = example / "flo_measure.py"
    checked(workflow, WORKFLOW)
    api = runpy.run_path(str(workflow))
    profile = json.loads(checked(example / "simulation_sources.json", PROFILE))[
        "profiles"
    ][0]
    obs = manifest["observations"]
    log = api["load_numeric_event_log"](
        example / "event_log.csv",
        contract=api["NumericLogContract"].from_dict(profile["contract"]),
        expected_sha256=obs["artifacts_sha256"]["event_log.csv"],
    )
    require(log.frame.height == obs["rows"], "Event count mismatch")
    summary = checked(
        example / "order_summary.csv", obs["artifacts_sha256"]["order_summary.csv"]
    )
    expected = list(csv.DictReader(summary.decode().splitlines()))
    pinned = json.loads((model / "process-export.json").read_bytes())
    require(
        candidate["manifest"] == MANIFEST and candidate["export"] == pinned,
        "Producer differs from the governed flat control",
    )
    projection = api["ProcessProjection"]

    def project(payload, producer, bindings):
        return projection.from_flo_export(
            payload,
            source=obs["dataset_id"],
            model_revision=manifest["source"]["revision"],
            step_mapping=bindings,
            flo_version=producer,
        )

    baseline = manifest["producer"]["version"]
    frozen = project(pinned, baseline, mapping)
    require(
        frozen.digest == manifest["bridge"]["projection_sha256"], "Projection drift"
    )
    restored = projection.from_json(frozen.to_json())
    require(restored.digest == frozen.digest, "Projection round trip failed")
    metrics = compare_orders(api["_measure"](log, restored)[0], expected)
    try:
        project(pinned, baseline, mapping | {"Wash": "missing"})
    except api["ValidationError"] as error:
        require("unknown step" in str(error), str(error))
    else:
        raise ValueError("Stale mapping accepted")
    try:
        current = project(candidate["export"], candidate["version"], mapping)
    except api["ValidationError"] as error:
        require("Unsupported process schema or FLO version" in str(error), str(error))
        status = "unsupported producer"
    else:
        require(
            compare_orders(api["_measure"](log, current)[0], expected) == metrics,
            "Producer results differ",
        )
        status = "verified"
    return {
        "baseline": baseline,
        "projection": frozen.digest,
        "lss4py": version("lss4py"),
        "producer": candidate["version"],
        "producer_status": status,
        "flat_json_equal": True,
        "mapping": mapping,
        "teaching_id_changes": TEACHING_IDS,
        "stale_mapping_rejected": True,
        "metrics": metrics,
        "events": obs["rows"],
        "book_revision": manifest["source"]["revision"],
    }


def main():
    """Pipe --export from FLO Python into --verify with the lss4py checkout Python."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--export", action="store_true")
    mode.add_argument("--verify", action="store_true")
    parser.add_argument("--require-compatible", action="store_true")
    args = parser.parse_args()
    root = args.checkout.resolve()
    model = root / "tests/fixtures/ecosystem/book-model"
    manifest = json.loads(checked(model / "manifest.json", MANIFEST))
    for name, digest in manifest["artifacts_sha256"].items():
        checked(model / name, digest)
    mapping = json.loads((model / "activity-mapping.json").read_bytes())
    if args.export:
        result = export_control(model, mapping)
    else:
        result = analyze(root, model, manifest, mapping, json.load(sys.stdin))
    print(json.dumps(result, sort_keys=True, indent=2))
    if args.require_compatible and result.get("producer_status") != "verified":
        raise SystemExit("Candidate producer not verified")


if __name__ == "__main__":
    main()
