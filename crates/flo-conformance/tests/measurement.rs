use flo_compiler::{compile, compile_revision};
use flo_conformance::check;
use serde_json::{Value, json};

const FRIDAY: &str = include_str!("../../../tests/fixtures/compiler/measurement/friday.flo");
const SHOP: &str = include_str!("../../../tests/fixtures/compiler/measurement/visits.flo");

fn visit(path: &str, readings: Value) -> Value {
    json!({"revision":"r1","path":path,"run":"WNF-003","visit":"v1",
 "scope":{"basis":"trial-91","unit":"WNF-003","period":"Friday","purpose":"audit","applies":true},
 "timeline":{"source":"Friday log","clock":"operating","unit":"min","readings":readings,
 "calendar":{"site":"shop","zone":"America/New_York","start_date":"2026-01-02","mapping":"Friday schedule","cutoffs":{"09:00":120,"17:00":600}}}})
}
fn report(source: &str, v: Value) -> Value {
    let model = compile_revision("source.flo", source, "r1").unwrap();
    check(&model, v).unwrap()
}
#[test]
fn friday_acceptance() {
    for (readings, awaiting, defer, status, reason) in [
        (
            json!({"start":[120],"end":[600]}),
            false,
            false,
            "Satisfied",
            None,
        ),
        (
            json!({"start":[120],"end":[601]}),
            false,
            false,
            "Violated",
            None,
        ),
        (
            json!({"start":[121],"end":[601]}),
            false,
            false,
            "Not applicable",
            None,
        ),
        (
            json!({"end":[601]}),
            false,
            false,
            "Unknown",
            Some("applicability"),
        ),
        (
            json!({"start":[120],"now":[540]}),
            true,
            false,
            "Pending",
            None,
        ),
        (
            json!({"start":[120],"now":[601]}),
            false,
            false,
            "Unknown",
            Some("outcome"),
        ),
        (
            json!({"start":[120],"end":[601]}),
            false,
            true,
            "Not evaluated",
            None,
        ),
        (
            json!({"start":[120,121],"end":[601]}),
            false,
            false,
            "Conflict",
            None,
        ),
    ] {
        let mut v = visit("fulfil_order", readings);
        v["timeline"]["awaiting_end"] = json!(awaiting);
        if defer {
            v["deferred"] = json!(["same_day_promise"])
        }
        let r = report(FRIDAY, v.clone());
        assert_eq!(r["evidence"], v);
        assert_eq!(r["findings"][0]["finding"], status);
        assert_eq!(r["findings"][0]["reason"], json!(reason));
        assert_eq!(r["findings"][1]["finding"], "Unknown");
    }
}
#[test]
fn independent_observations_and_clock_mapping() {
    let mut v = visit("fulfil_order", json!({"start":[12.1],"end":[178.4]}));
    let r = report(FRIDAY, v.clone());
    assert_eq!(r["intervals"][0]["value"], 9_978_000_000_i64);
    assert_eq!(r["findings"][0]["finding"], "Satisfied");
    assert_eq!(r["findings"][2]["reason"], "applicability");
    v["facts"] = json!({"when:fulfil_order/customer_order.service":["express"],"at_end:fulfil_order/customer_order.ready":[false]});
    v["timeline"]["calendar"] = Value::Null;
    let r = report(FRIDAY, v.clone());
    assert_eq!(r["findings"][0]["reason"], "applicability");
    assert_eq!(r["findings"][1]["finding"], "Violated");
    assert_eq!(r["findings"][2]["finding"], "Satisfied");
    v["timeline"]["clock"] = json!("elapsed");
    assert_eq!(report(FRIDAY, v)["findings"][2]["reason"], "outcome");
}
#[test]
fn exact_reference_and_external_scope() {
    let m = compile_revision("source", FRIDAY, "r1").unwrap();
    let mut v = visit("fulfil_order", json!({"start":[120],"end":[600]}));
    v["scope"] = Value::Null;
    assert_eq!(
        check(&m, v.clone()).unwrap()["findings"][0]["reason"],
        "applicability"
    );
    v["revision"] = json!("r2");
    assert!(check(&m, v).is_err());
}
#[test]
fn wait_does_not_include_setup() {
    for (readings, absent, finding) in [
        (
            json!({"queue_entry":[153],"setup_start":[173.7]}),
            false,
            "Violated",
        ),
        (
            json!({"queue_entry":[109.1],"setup_start":[129.1],"work_start":[129.6]}),
            false,
            "Satisfied",
        ),
        (
            json!({"queue_entry":[0],"work_start":[20]}),
            false,
            "Unknown",
        ),
        (
            json!({"queue_entry":[0],"work_start":[20]}),
            true,
            "Satisfied",
        ),
        (
            json!({"queue_entry":[0],"setup_start":[19]}),
            true,
            "Conflict",
        ),
    ] {
        let mut v = visit("shop/notification_queue", readings);
        if absent {
            v["timeline"]["setup_absent"] = json!(true)
        }
        assert_eq!(report(SHOP, v)["findings"][0]["finding"], finding);
    }
}
#[test]
fn retain_whole_statistics_and_check_each_visit() {
    let mut v = visit("shop/fold_package", json!({}));
    let r = report(SHOP, v.clone());
    assert_eq!(r["findings"][0]["finding"], "Unknown");
    assert_eq!(r["observations"][0]["value"], "16.2");
    assert_eq!(r["observations"][0]["cohort"], "Friday 91");
    v["timeline"]["readings"] = json!({"queue_entry":[109.1],"setup_start":[129.1],"work_start":[129.6],"work_end":[142.5]});
    let r = report(SHOP, v.clone());
    assert_eq!(r["findings"][0]["finding"], "Satisfied");
    assert_eq!(r["intervals"][2]["value"], 30_000_000);
    assert_eq!(r["intervals"][3]["value"], 774_000_000);
    v["visit"] = json!("v2");
    v["timeline"]["readings"]["work_end"] = json!([142.6]);
    assert_eq!(report(SHOP, v)["findings"][0]["finding"], "Violated");
    assert_eq!(
        report(SHOP, visit("shop/fold_package/fold", json!({})))["observations"],
        json!([])
    );
}
#[test]
fn role_declaration_is_not_evidence() {
    let mut v = visit("shop/check", json!({}));
    assert_eq!(report(SHOP, v.clone())["findings"][0]["finding"], "Unknown");
    v["facts"] = json!({"performed_by":[["attendant"]]});
    assert_eq!(report(SHOP, v)["findings"][0]["finding"], "Violated");
}
#[test]
fn bindings_do_not_mutate_shared_rules() {
    let src = r#"process: plant
inputs: [part, product]
steps:
  - ref: inspect
    id: incoming
    bindings: {item: part}
  - ref: inspect
    id: outgoing
    bindings: {item: product}
    requirements:
      - id: extra
        at_end: {product.ready: false}
---
process: inspect
inputs: [item]
items:
  - id: item
    properties: {ready: {domain: boolean}}
requirements:
  - id: ready
    at_end: {item.ready: true}
"#;
    let m = compile_revision("file", src, "r1").unwrap();
    for (path, item, count) in [
        ("plant/outgoing", "product", 2),
        ("plant/incoming", "part", 1),
    ] {
        let mut v = visit(path, json!({}));
        v["facts"] = json!({format!("at_end:plant/{item}.ready"):[true]});
        let r = check(&m, v).unwrap();
        let list = r["findings"].as_array().unwrap();
        assert_eq!(list.len(), count);
        assert_eq!(list[0]["finding"], "Satisfied");
        assert!(list[0]["references"][0]["binding"].is_array());
        if count == 2 {
            assert_eq!(list[1]["finding"], "Violated")
        }
    }
}
#[test]
fn reject_invalid_declarations() {
    assert!(compile("file", FRIDAY).is_err());
    for (a, b) in [
        ("\"09:00\"", "09:00"),
        ("17:00", "24:00"),
        ("clock: local", "clock: elapsed"),
        ("ready: true", "ready: 'true'"),
        ("service: express", "service: premium"),
        ("customer_order.ready", "x.y.z"),
        ("customer_order.ready", "customer_order.fake"),
        ("unit: min", "unit: fortnight"),
        ("value: 240", "value: -1"),
        ("ready_at_notification", "same_day_promise"),
        ("    deadline:", "    uses: [van]\n    deadline:"),
    ] {
        assert!(
            compile_revision("file", &FRIDAY.replace(a, b), "r1").is_err(),
            "{b}"
        );
    }
}

#[test]
fn prove_coverage_without_adding_overlaps() {
    for (a, b, expected) in [
        (30, 30, "complete"),
        (30, 36, "gap or overlap"),
        (36, 30, "gap or overlap"),
    ] {
        let mut v = visit(
            "fulfil_order",
            json!({"start":[12.1],"a":[a],"b":[b],"end":[178.4]}),
        );
        v["timeline"]["parts"] = json!([["b", "end"], ["start", "a"]]);
        let r = report(FRIDAY, v);
        assert_eq!(r["coverage"], expected);
        assert_eq!(r["intervals"][0]["value"], 9_978_000_000_i64);
    }
}
#[test]
fn stage_order_and_human_review() {
    let source = "process: root
requirements: [{id: careful, description: Handle with care}]
steps:
 - for_each: documents
   id: reviews
   mode: sequential
   requirements: [{id: oldest_first, selection_order: receipt}]
   steps: [{process: review}]";
    let mut v = visit("root/reviews", json!({}));
    v["selection"] = json!(["a", "b"]);
    v["receipt"] = json!(["b", "a"]);
    assert_eq!(
        report(source, v.clone())["findings"][0]["finding"],
        "Violated"
    );
    v["scope"]["applies"] = json!(false);
    assert_eq!(
        report(source, v)["findings"][0]["finding"],
        "Not applicable"
    );
    assert_eq!(
        report(source, visit("root", json!({})))["findings"][0]["finding"],
        "Not evaluated"
    );
}

#[test]
fn operating_minutes_are_not_civil_deadlines() {
    for (run, start, end, minutes) in [
        ("WNF-016", 88, 686.3, 5983_i64),
        ("WNF-019", 100, 782.0, 6820),
    ] {
        let mut v = visit("fulfil_order", json!({"start":[start],"end":[end]}));
        v["run"] = json!(run);
        v["scope"]["unit"] = json!(run);
        let r = report(FRIDAY, v);
        assert_eq!(r["intervals"][0]["value"], minutes * 6_000_000);
        assert_eq!(r["findings"][0]["finding"], "Violated");
    }
    let mut v = visit("fulfil_order", json!({"start":[100],"end":[690]}));
    v["timeline"]["calendar"]["cutoffs"]["17:00"] = json!(690);
    v["timeline"]["calendar"]["ambiguous"] = json!(["17:00"]);
    assert_eq!(report(FRIDAY, v)["findings"][0]["reason"], "outcome");
}
