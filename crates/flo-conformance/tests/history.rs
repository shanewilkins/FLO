use flo_compiler::compile_revision;
use flo_conformance::{History, check, check_history, trace, trace_collections};
use flo_core::{Model, UsePath, VisitId};
use serde_json::{Value, json};
fn model(s: &str) -> Model {
    compile_revision("test", s, "r").unwrap()
}
fn run(m: &Model, stages: Value) -> Result<Value, String> {
    trace_collections(m, &[], serde_json::from_value(stages).unwrap(), 100)
}
fn history(t: &Value) -> History {
    serde_json::from_value(t["history"].clone()).unwrap()
}

#[test]
fn a_parallel_arm_never_supplies_its_sibling() {
    for (first, second, arm) in [("a", "b", 1), ("b", "a", 2)] {
        let src = format!(
            "process: p
steps:
  - parallel: split
    branches:
      - steps: [{{for_each: loads, id: {first}, steps: [{{process: read}}]}}]
      - steps: [{{for_each: loads, id: {second}, steps: [{{process: read}}]}}]
  - for_each: loads
    id: after
    steps: [{{process: log}}]"
        );
        let m = model(&src);
        let a = format!("p/split/@arm:{arm}/a");
        let b = format!("p/split/@arm:{}/b", 3 - arm);
        let mut inputs = json!({(a):[{"roster":["one","two"]}]});
        let t = run(&m, inputs.clone()).unwrap();
        assert_eq!(t["status"], "awaiting_roster");
        assert_eq!(t["events"].as_array().unwrap().len(), 1);
        inputs[&b] = json!([{"roster":["two","one"]}]);
        let t = run(&m, inputs.clone()).unwrap();
        assert_eq!(t["status"], "complete");
        assert_eq!(t["events"][2]["roster"], json!(["one", "two"]));
        inputs[&b] = json!([{"roster":["three"]}]);
        assert!(
            run(&m, inputs)
                .unwrap_err()
                .contains("inconsistent parallel rosters")
        );
    }
}

#[test]
fn passes_are_local_to_the_enclosing_visit() {
    let m = model(include_str!(
        "../../../tests/fixtures/compiler/control/retry.flo"
    ));
    let t = trace(
        &m,
        &[(
            "prepare/inspect_package/check",
            vec!["inconclusive", "defective", "acceptable"],
        )],
        100,
    )
    .unwrap();
    let mut h = history(&t);
    let checks = h
        .visits
        .iter()
        .filter(|v| v.path.to_string().ends_with("/check"))
        .collect::<Vec<_>>();
    assert_eq!(
        json!(checks.iter().map(|v| v.pass).collect::<Vec<_>>()),
        json!([1, 2, 1])
    );
    assert_eq!(checks[0].parent, checks[1].parent);
    assert_ne!(checks[0].parent, checks[2].parent);
    h.visits.reverse();
    h.validate(&m).unwrap();
    let mut invalid = h.clone();
    invalid.visits[0].parent = Some(VisitId::new("missing").unwrap());
    assert!(invalid.validate(&m).is_err());
    h.visits.push(h.visits[0].clone());
    assert!(h.validate(&m).is_err());
}

#[test]
fn member_occurrences_are_not_interchangeable() {
    let m = model(include_str!(
        "../../../tests/fixtures/compiler/collections/one-pass.flo"
    ));
    let t = run(&m, json!({"clean/@each[1]":[{"roster":["one","two"]}]})).unwrap();
    let mut h = history(&t);
    let washes = h
        .visits
        .iter()
        .filter(|v| v.path.to_string().ends_with("/wash"))
        .collect::<Vec<_>>();
    assert_eq!(washes.len(), 2);
    assert_eq!(washes[0].path, washes[1].path);
    assert_ne!(washes[0].parent, washes[1].parent);
    let records = vec![json!({"visit":washes[0].id}), json!({"visit":washes[1].id})];
    let reports = check_history(&m, &h, &records).unwrap();
    assert_ne!(
        reports[0]["occurrence"]["parent"],
        reports[1]["occurrence"]["parent"]
    );
    let mut wrong = records[0].clone();
    for (field, value) in [
        ("run", "other"),
        ("revision", "old"),
        ("path", "clean"),
        ("visit", "missing"),
    ] {
        wrong[field] = json!(value);
        assert!(check_history(&m, &h, &[wrong.clone()]).is_err());
        wrong = records[0].clone();
    }
    let member = h.visits.iter().position(|v| v.member.is_some()).unwrap();
    h.visits[member].member = None;
    assert!(h.validate(&m).is_err());
}
#[test]
fn path_segments_are_structured_and_canonical() {
    let p = "p/@each[1]/decide/@case:ok/work"
        .parse::<UsePath>()
        .unwrap();
    assert_eq!(json!(p)[1], json!({"each":1}));
    assert_eq!(p.parent().unwrap().to_string(), "p/@each[1]/decide");
    for bad in ["p/@each[01]", "p/@arm:0", "p//a", "@each[1]", "p/@case:"] {
        assert!(bad.parse::<UsePath>().is_err(), "{bad}");
    }
}
#[test]
fn category_outside_the_domain_is_conflicting_evidence() {
    let m = model(include_str!(
        "../../../tests/fixtures/compiler/measurement/friday.flo"
    ));
    let result = check(
        &m,
        json!({"revision":"r","run":"order","visit":"first","path":"fulfil_order",
 "scope":{"basis":"test","period":"Friday","unit":"order","purpose":"audit","applies":true},
 "facts":{"when:fulfil_order/customer_order.service":["bogus"]}}),
    )
    .unwrap();
    assert_eq!(result["findings"][2]["finding"], "Conflict");
    assert_eq!(result["findings"][2]["requirement"]["owner"], result["use"]);
}
#[test]
fn different_uses_share_the_same_definition_key() {
    let m = model(include_str!(
        "../../../tests/fixtures/compiler/boundaries/manufacture.flo"
    ));
    let t = trace(&m, &[], 100).unwrap();
    let h = history(&t);
    let records = h
        .visits
        .iter()
        .filter(|v| v.path.to_string().ends_with("/examine"))
        .map(|v| json!({"visit":v.id}))
        .collect::<Vec<_>>();
    let results = check_history(&m, &h, &records).unwrap();
    assert_eq!(results.len(), 2);
    assert_ne!(results[0]["use"], results[1]["use"]);
    assert_eq!(results[0]["definition_key"], results[1]["definition_key"]);
    assert_eq!(
        results[0]["definition_key"]["declaration"],
        json!([{"key":"inspect"},{"key":"examine"}])
    );
}
#[test]
fn retain_producing_visit_when_members_share_an_item() {
    let m = model(include_str!(
        "../../../tests/fixtures/compiler/collections/invoices.flo"
    ));
    let t=run(&m,json!({"invoice_batch/@each[1]":[{"roster":["A","B"],"members":{"A":{"outputs":{"invoice":"I"}},"B":{"outputs":{"invoice":"I"}}}}]})).unwrap();
    let mut h = history(&t);
    let outputs = h
        .visits
        .iter()
        .filter(|v| !v.outputs.is_empty())
        .collect::<Vec<_>>();
    assert_eq!(outputs.len(), 2);
    assert_ne!(outputs[0].id, outputs[1].id);
    assert_eq!(
        outputs[0].outputs[0].identity,
        outputs[1].outputs[0].identity
    );
    h.visits
        .iter_mut()
        .find(|v| !v.outputs.is_empty())
        .unwrap()
        .outputs[0]
        .produced = false;
    assert!(h.validate(&m).is_err());
}
#[test]
fn stage_evidence_must_match_the_selected_visit() {
    let m = model(
        "process: root
steps:
 - for_each: docs
   id: review
   mode: sequential
   requirements: [{id: oldest, selection_order: receipt}]
   steps: [{process: read}]",
    );
    let t = run(
        &m,
        json!({"root/review":[{"roster":["A","B"],"receipt":["B","A"],"selection":["A","B"]}]}),
    )
    .unwrap();
    let h = history(&t);
    let mut record = json!({"visit":t["events"][0]["visit"],"scope":{"unit":"batch","purpose":"audit","period":"Friday","basis":"trial","applies":true}});
    let r = check_history(&m, &h, &[record.clone()]).unwrap();
    assert_eq!(r[0]["findings"][0]["finding"], "Violated");
    record["selection"] = json!(["B", "A"]);
    assert!(check_history(&m, &h, &[record]).is_err());
}
