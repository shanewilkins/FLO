use flo_compiler::{compile_revision, control_plan};
use flo_conformance::trace;
const INVOICES: &str = include_str!("../../../tests/fixtures/compiler/collections/invoices.flo");
const INSPECTION: &str =
    include_str!("../../../tests/fixtures/compiler/collections/inspection.flo");
#[test]
fn missing_roster_cannot_complete() {
    for src in [INVOICES, INSPECTION] {
        let m = compile_revision("x", src, "r").unwrap();
        assert_eq!(
            control_plan(&m)["definitions"][0]["steps"][0]["mode"],
            "unknown"
        );
        assert_eq!(trace(&m, &[], 100).unwrap()["status"], "awaiting_roster");
    }
}

use flo_conformance::trace_collections;
use serde_json::{Value, json};
const ONE: &str = include_str!("../../../tests/fixtures/compiler/collections/one-pass.flo");
const TWO: &str = include_str!("../../../tests/fixtures/compiler/collections/two-pass.flo");
fn run(src: &str, inputs: Value) -> Result<Value, String> {
    let m = compile_revision("x", src, "r").unwrap();
    trace_collections(&m, &[], serde_json::from_value(inputs).unwrap(), 100)
}
fn reject(s: &str, code: &str) {
    let e = compile_revision("x", s, "r").unwrap_err();
    assert_eq!(e.code, code, "{s}");
}
#[test]
fn laundry_barriers_and_scopes() {
    let input = json!({"clean/@each[1]":[{"roster":["L1","L2"]}]});
    let one = run(ONE, input.clone()).unwrap();
    let two = run(TWO, input).unwrap();
    assert_eq!(one["events"].as_array().unwrap().len(), 1);
    assert_eq!(two["events"].as_array().unwrap().len(), 2);
    for id in ["L1", "L2"] {
        let visit = &one["events"][0]["members"][id];
        assert_eq!(visit["binding"]["load"], id);
        assert_eq!(visit["events"][1]["path"], "clean/@each[1]/dry");
        for (i, action) in ["wash", "dry"].iter().enumerate() {
            let v = &two["events"][i]["members"][id];
            assert_eq!(v["binding"]["load"], id);
            assert_eq!(
                v["events"][0]["path"],
                format!("clean/@each[{}]/{action}", i + 1)
            );
        }
    }
    let m = compile_revision("x", TWO, "v").unwrap();
    assert_eq!(
        m.boundary("v", "clean/@each[2]/dry").unwrap().inputs[0]
            .item
            .scope,
        "clean/@each[2]"
    );
    let blocked = TWO.replace("process: wash", "process: wash\n        next: blocked");
    let t = run(&blocked, json!({"clean/@each[1]":[{"roster":["L1","L2"]}]})).unwrap();
    assert_eq!(t["status"], "blocked");
    assert_eq!(t["events"].as_array().unwrap().len(), 1);
    assert!(
        run(
            TWO,
            json!({"clean/@each[1]":[{"roster":["L1","L2"]}],"clean/@each[2]":[{"roster":["L1"]}]})
        )
        .is_err()
    );
}
#[test]
fn empty_unknown_and_duplicate_rosters() {
    let path = "invoice_batch/@each[1]";
    let t = run(INVOICES, json!({path:[{"roster":[]}]})).unwrap();
    assert_eq!(t["events"][1]["path"], "invoice_batch/reconcile");
    assert_eq!(
        t["events"][0]["collections"]["invoices"],
        json!({"complete":true,"known":[]})
    );
    assert!(run(INVOICES, json!({path:[{"roster":["a","a"]}]})).is_err());
    assert!(
        run(
            INVOICES,
            json!({path:[{"roster":["a"],"members":{"b":{}}}]})
        )
        .is_err()
    );
}
#[test]
fn consolidate_by_identity_preserving_each_source() {
    let t=run(INVOICES,json!({"invoice_batch/@each[1]":[{"roster":["a","b","c"],"members":{
 "a":{"outputs":{"invoice":"X"}},"b":{"outputs":{"invoice":"X"}},"c":{"outputs":{"invoice":"Y"}}
 }}]})).unwrap();
    let stage = &t["events"][0];
    assert_eq!(stage["associations"].as_array().unwrap().len(), 3);
    assert_eq!(stage["collections"]["invoices"]["known"], json!(["X", "Y"]));
    assert!(stage.get("selection").is_none());
    assert_eq!(stage["mode"], "unknown");
    let t = run(
        INVOICES,
        json!({"invoice_batch/@each[1]":[{"roster":["a"]}]}),
    )
    .unwrap();
    assert_eq!(t["events"][0]["collections"]["invoices"]["complete"], false);
    assert_eq!(t["events"][0]["associations"][0]["produced"], true);
}
#[test]
fn conditional_collection() {
    let path = "inspect_equipment/@each[1]";
    for outcome in ["acceptable", "defective"] {
        let t = run(
            INSPECTION,
            json!({path:[{"roster":["m"],"members":{"m":{"findings":{"assess":[outcome]}}}}]}),
        )
        .unwrap();
        let stage = &t["events"][0];
        assert_eq!(stage["associations"][0]["produced"], true);
        assert_eq!(stage["associations"][1]["produced"], outcome == "defective");
        assert_eq!(
            stage["collections"]["maintenance_requests"]["complete"],
            outcome == "acceptable"
        );
    }
    let t = run(INSPECTION, json!({path:[{"roster":["m"]}]})).unwrap();
    assert_eq!(t["status"], "awaiting_finding");
    assert!(t["events"][0].get("collections").is_none());
    reject(
        &INSPECTION.replace(
            "request: maintenance_requests",
            "requests: maintenance_requests",
        ),
        "UNKNOWN_OUTPUT",
    );
}
#[test]
fn caller_names_only() {
    let s = "process: root
steps:
 - for_each: batch
   id: make
   steps: [{ref: work, bindings: {out: renamed}}]
   collect: {renamed: results}
---
process: work
outputs: [out]
steps: [{process: hidden, outputs: [private]}]";
    let t = run(s, json!({"root/make":[{"roster":["x"]}]})).unwrap();
    assert_eq!(t["events"][0]["associations"][0]["produced"], true);
    for key in ["out", "private"] {
        reject(
            &s.replace("renamed: results", &format!("{key}: results")),
            "UNKNOWN_OUTPUT",
        )
    }
}
const ORDER: &str = "process: root
steps:
 - for_each: documents
   id: reviews
   mode: sequential
   requirements: [{id: oldest_first, selection_order: receipt}]
   steps: [{process: review}]";
#[test]
fn ranking_is_not_file_order_and_requirements_are_independent() {
    let v =
        json!({"root/reviews":[{"roster":["b","a"],"receipt":["a","b"],"selection":["b","a"]}]});
    let t = run(ORDER, v.clone()).unwrap();
    assert_eq!(t["events"][0]["checks"][0]["finding"], "Violated");
    assert!(t["events"][0]["order"].is_null());
    let any = ORDER.replace("mode: sequential", "mode: sequential\n   order: any");
    assert_eq!(run(&any, v.clone()).unwrap()["events"][0]["order"], "any");
    let receipt = any.replace("order: any", "order: receipt");
    assert!(run(&receipt, v).is_err());
    let t = run(
        &receipt,
        json!({"root/reviews":[{"roster":["b","a"],"receipt":["a","b"]}]}),
    )
    .unwrap();
    assert_eq!(t["events"][0]["selection"], json!(["a", "b"]));
    assert_eq!(
        run(&receipt, json!({"root/reviews":[{"roster":["a","b"]}]})).unwrap()["status"],
        "awaiting_receipt"
    );
    reject(
        &any.replace("mode: sequential", "mode: parallel"),
        "ORDER_REQUIRES_SEQUENTIAL",
    );
    reject(&ORDER.replace("selection_order", "order"), "FORM_INVALID");
    reject(
        &ORDER.replace("mode: sequential", "mode: concurrent"),
        "FORM_INVALID",
    );
}
#[test]
fn member_scope_and_retries() {
    let src = "process: root
steps:
 - for_each: pieces
   id: test
   mode: parallel
   steps:
    - process: verify
      steps:
       - decision: check
         outcomes: {bad: {repeat: true}, ok: []}";
    let t=run(src,json!({"root/test":[{"roster":["x","y"],"members":{"x":{"findings":{"verify/check":["bad","ok"]}},"y":{"findings":{"verify/check":["ok"]}}}}]})).unwrap();
    let members = &t["events"][0]["members"];
    assert_eq!(members["x"]["events"].as_array().unwrap().len(), 3);
    assert_eq!(members["y"]["events"].as_array().unwrap().len(), 1);
    for tr in ["repeat: true", "return: done"] {
        reject(
            &ORDER.replace(
                "process: review",
                &format!("process: review, next: {{{tr}}}"),
            ),
            "MEMBER_ESCAPE",
        );
    }
}
#[test]
fn collection_types_and_invalid_bindings() {
    for item in ["shipments", "invoices"] {
        reject(
            &INVOICES.replace(
                "steps:\n  -",
                &format!("items: [{{id: {item}, kind: material}}]\nsteps:\n  -"),
            ),
            "ITEM_CONFLICT",
        );
    }
    reject(
        &INSPECTION.replace("item: machine", "private: machine"),
        "UNKNOWN_BINDING",
    );
    reject(
        &INSPECTION.replace("ref: inspect", "ref: missing"),
        "UNKNOWN_REF",
    );
    reject(
        &TWO.replace("for_each: loads", "for_each: loads\n    id: duplicate"),
        "DUP_USE",
    );
    assert!(flo_compiler::compile("x", TWO).is_err());
}

#[test]
fn consolidated_output_drives_next_stage_across_a_call() {
    let s=INVOICES.replace("  - process: reconcile\n    inputs: [invoices]","  - ref: audit\n    bindings: {docs: invoices}\n---\nprocess: audit\ninputs: [docs]\nsteps: [{for_each: docs, steps: [{process: review}]}]");
    let trace = run(
        &s,
        json!({"invoice_batch/@each[1]":[{"roster":["s1","s2"],"members":{
        "s1":{"outputs":{"invoice":"shared"}},"s2":{"outputs":{"invoice":"shared"}}
        }}]}),
    )
    .unwrap();
    assert_eq!(trace["events"][1]["roster"], json!(["shared"]));
    let unknown = run(&s, json!({"invoice_batch/@each[1]":[{"roster":["s1"]}]})).unwrap();
    assert_eq!(unknown["status"], "awaiting_roster");
}
#[test]
fn declared_alias_carries_member_identity_only_when_present() {
    let s = ONE.replace("    steps:", "    collect: {load: cleaned}\n    steps:");
    let input = json!({"clean/@each[1]":[{"roster":["L1"]}]});
    let t = run(&s, input.clone()).unwrap();
    assert_eq!(
        t["events"][0]["collections"]["cleaned"]["known"],
        json!(["L1"])
    );
    let unbound = run(&s.replace("    as: load\n", ""), input).unwrap();
    assert_eq!(
        unbound["events"][0]["collections"]["cleaned"]["complete"],
        false
    );
}
#[test]
fn sequential_stop_prevents_later_visits() {
    let s = ORDER.replace("process: review", "process: review, next: unknown");
    let t = run(
        &s,
        json!({"root/reviews":[{"roster":["a","b"],"selection":["b","a"]}]}),
    )
    .unwrap();
    assert_eq!(t["status"], "unknown");
    assert!(t["events"][0]["members"].get("a").is_none());
    assert_eq!(t["events"][0]["members"]["b"]["status"], "unknown");
}
#[test]
fn member_body_validates_named_results_and_collection_types() {
    let src = "process: a
items: [{id: roster, collection_of: part},{id: part,kind: material}]
steps:
 - for_each: roster
   as: piece
   steps:
    - ref: check
      bindings: {item: piece}
      outcomes: {good: []}
---
process: check
items: [{id: item,kind: information}]
inputs: [item]
steps: [{process: test, next: {return: good}}]";
    reject(src, "ITEM_CONFLICT");
    reject(&src.replace("good: []", "other: []"), "EXTRA_RESULT");
    reject(
        &src.replace("good: []", "good: {repeat: true}"),
        "MEMBER_ESCAPE",
    );
}
