use flo_compiler::compile_revision;
use flo_exchange::{export, migration::migrate, project, restore};
use serde_json::{Value, json};
const FRIDAY: &str = include_str!("../../../tests/fixtures/compiler/measurement/friday.flo");
const LINEAR: &str = include_str!("../../../examples/yb/linear.flo");
const LOOP: &str = include_str!("../../../examples/yb/rework_loop.flo");
const TIMED: &str = include_str!("../../../tests/fixtures/compiler/exchange/timed.flo");
const ONE: &str = include_str!("../../../tests/fixtures/compiler/collections/one-pass.flo");
const TWO: &str = include_str!("../../../tests/fixtures/compiler/collections/two-pass.flo");
const RESULTS: &str = include_str!("../../../tests/fixtures/compiler/control/results.flo");
fn model(source: &str) -> flo_core::Model {
    compile_revision("input.flo", source, "v3").unwrap()
}
fn view(source: &str, kind: &str) -> Value {
    project(&model(source), kind, &[]).unwrap()
}
fn visit() -> Value {
    json!({"revision":"v3","path":"fulfil_order","run":"order","visit":"1",
 "scope":{"basis":"trial","unit":"order","period":"Friday","purpose":"audit","applies":true},
 "timeline":{"source":"log","clock":"operating","unit":"min",
 "readings":{"start":[12.1],"end":[178.4],"middle":[30],"second":[30]},
 "parts":[["start","middle"],["second","end"]],
 "calendar":{"site":"shop","zone":"America/New_York","start_date":"2026-01-02","mapping":"schedule","cutoffs":{"09:00":120,"17:00":600}}}})
}
#[test]
fn round_trip_structured_fixtures() {
    for source in [
        ONE,
        TWO,
        RESULTS,
        include_str!("../../../tests/fixtures/compiler/control/retry.flo"),
        include_str!("../../../tests/fixtures/compiler/control/parallel.flo"),
        include_str!("../../../tests/fixtures/compiler/boundaries/manufacture.flo"),
        include_str!("../../../tests/fixtures/compiler/measurement/visits.flo"),
    ] {
        let data = export(&model(source), &[]).unwrap();
        let back = restore(&serde_json::from_str(&data.to_string()).unwrap()).unwrap();
        assert_eq!(export(&back.model, &back.visits).unwrap(), data);
    }
    let data = view(RESULTS, "structure");
    let call = &data["data"]["definitions"][0]["steps"][2];
    assert_eq!(call["target"], "prepare");
    assert_eq!(call["handlers"][1]["label"], "corrected");
    assert_eq!(data["data"]["definitions"].as_array().unwrap().len(), 2);
}
#[test]
fn replay_checks_evidence_and_rejects_inconsistent_artifacts() {
    let m = model(FRIDAY);
    let data = export(&m, &[visit()]).unwrap();
    let back = restore(&data).unwrap();
    let r = project(&back.model, "measurements", &back.visits).unwrap();
    assert_eq!(r["data"], data["reports"]);
    assert_eq!(r["data"][0]["findings"][0]["finding"], "Satisfied");
    assert_eq!(
        r["data"][0]["evidence"]["timeline"]["calendar"]["cutoffs"]["17:00"],
        600
    );
    assert!(export(&m, &[visit(), visit()]).is_err());
    for key in [
        "/schema",
        "/compiler",
        "/language",
        "/revision",
        "/reports/0/findings/0/finding",
        "/structure/root",
        "/structure/definitions/0/interface/start",
    ] {
        let mut bad = data.clone();
        *bad.pointer_mut(key).unwrap() = json!("changed");
        assert!(restore(&bad).is_err(), "{key}");
    }
}
#[test]
fn distinguish_barriers_and_selection_policy() {
    let a = view(ONE, "structure");
    let b = view(TWO, "structure");
    let stages = |v: &Value| {
        v["data"]["definitions"][0]["steps"]
            .as_array()
            .unwrap()
            .len()
    };
    assert_eq!((stages(&a), stages(&b)), (1, 2));
    let sequential = ONE.replace("mode: parallel", "mode: sequential");
    let free = sequential.replace("mode: sequential", "mode: sequential\n    order: any");
    for (src, order) in [(sequential, Value::Null), (free, json!("any"))] {
        assert_eq!(
            view(&src, "structure")["data"]["definitions"][0]["steps"][0]["order"],
            order
        );
    }
    for source in [
        ONE,
        TWO,
        RESULTS,
        include_str!("../../../tests/fixtures/compiler/control/parallel.flo"),
    ] {
        let loss = view(source, "precedence");
        assert!(loss.get("data").is_none());
        assert_eq!(loss["losses"][0]["code"], "PROJECTION_LOSS");
        assert!(loss["losses"][0]["at"].is_array());
    }
}
#[test]
fn grouping_does_not_add_work() {
    let grouped =
        "process: root\nsteps: [{process: pack, steps: [{process: fold}, {process: wrap}]}]";
    let extra = grouped.replace(
        "steps: [{process: fold}",
        "steps: [{process: prepare}, {process: fold}",
    );
    let a = view(grouped, "precedence");
    assert_eq!(
        a["data"]["edges"],
        json!([["root/pack/fold", "root/pack/wrap"]])
    );
    assert_eq!(
        view(&extra, "precedence")["data"]["nodes"]
            .as_array()
            .unwrap()
            .len(),
        3
    );
}
#[test]
fn preserve_equal_intervals_with_distinct_overlap() {
    let mut a = visit();
    a["timeline"]["readings"] = json!({"start":[0],"middle":[30],"second":[30],"end":[60]});
    let mut b = a.clone();
    b["visit"] = json!("2");
    b["timeline"]["readings"]["second"] = json!([0]);
    b["timeline"]["readings"]["end"] = json!([30]);
    let data = export(&model(FRIDAY), &[a, b]).unwrap();
    assert_eq!(data["reports"][0]["coverage"], "complete");
    assert_eq!(data["reports"][1]["coverage"], "gap or overlap");
    restore(&data).unwrap();
}
#[test]
fn explicit_migration_keeps_boundaries_and_refuses_ambiguous_routes() {
    assert!(compile_revision("old", LINEAR, "v3").is_err());
    let convert = |s| migrate("old", s, "0.5", "v3", &json!({})).unwrap();
    let clean = convert(LINEAR);
    let restored = restore(&clean["snapshot"]).unwrap();
    let b = restored.model.boundary("v3", "yb_linear").unwrap();
    assert_eq!(b.start.unwrap().name, "start");
    assert_eq!(b.end.unwrap().name, "finish");
    assert_eq!(b.definition.steps.len(), 3);
    let review = convert(LOOP);
    assert!(review["snapshot"].is_null());
    assert!(
        review["review"]
            .as_array()
            .unwrap()
            .iter()
            .any(|r| r["code"] == "REVIEW_ROUTE" && r["at"].is_array())
    );
    assert!(migrate("old", LINEAR, "", "v3", &json!({})).is_err());
    assert!(
        migrate(
            "old",
            &LINEAR.replace("0.1", "0.2"),
            "0.5",
            "v3",
            &json!({})
        )
        .is_err()
    );
}
#[test]
fn migrate_profiles_without_guessing_or_rounding() {
    let contexts = json!({"service/pack.processing_time":{"clock":"operating","cohort":"Friday"},"service/pack.setup_time":{"clock":"operating","cohort":"Friday"}});
    let convert = |s: &str, c: &Value| migrate("old", s, "0.5", "v3", c).unwrap();
    let missing = convert(TIMED, &json!({}));
    assert!(missing["snapshot"].is_null());
    assert_eq!(missing["review"][0]["code"], "REQUIRE_MEASUREMENT_CONTEXT");
    let ready = convert(TIMED, &contexts);
    let profiles = &ready["profiles"];
    assert_eq!(profiles[0]["profile"]["analysis_input"], "mean");
    assert_eq!(profiles[0]["profile"]["primary"], "median");
    assert_eq!(profiles[1]["measure"], "setup_time");
    assert_eq!(profiles[1]["profile"]["results"]["mean"]["value"], 0);
    let restored = restore(&ready).unwrap();
    assert_eq!(restored.reexport().unwrap(), ready);
    let mut bad = ready.clone();
    bad["profiles"][0]["profile"]["primary"] = json!("mean");
    assert!(restore(&bad).is_err());
    let q = &restored.model.definitions[0].steps[0];
    let flo_core::Action::Inline(d) = &q.action else {
        panic!()
    };
    let obs = &d.interface.criteria.observations;
    assert_eq!(obs[0].measure.value, "processing_time");
    assert!(obs[0].results.iter().any(|(_, q)| q.value == "12.50"));
    assert_eq!(obs[1].results[0].1.micros, 0);
    let mixed = TIMED.replace(
        "    cycle_time:",
        "    processing_time: {}\n    cycle_time:",
    );
    let conflict = convert(&mixed, &contexts);
    assert_eq!(conflict["review"][0]["code"], "TIMING_DESTINATION_CONFLICT");
    assert!(conflict["snapshot"].is_null());
}

#[test]
fn review_ambiguous_measurement_mappings() {
    let contexts = json!({"service/pack.processing_time":{"clock":"operating","cohort":"Friday"},"service/pack.setup_time":{"clock":"operating","cohort":"Friday"}});
    for (before, after, code) in [
        (
            "      primary: median",
            "      cohort: Monday\n      primary: median",
            "COHORT_CONFLICT",
        ),
        ("method: median", "method: mean", "REVIEW_STATISTIC"),
        (
            "analysis_input: mean",
            "analysis_input: missing",
            "INVALID_SELECTOR",
        ),
    ] {
        let r = migrate("old", &TIMED.replace(before, after), "0.5", "r1", &contexts).unwrap();
        assert_eq!(r["review"][0]["code"], code);
        assert!(r["snapshot"].is_null());
        assert!(restore(&r).is_err());
    }
    let old = TIMED.replace(
        "    cycle_time:",
        "    wait_time: {ref: other.wait_time}\n    cycle_time:",
    );
    let r = migrate("old", &old, "0.5", "r1", &contexts).unwrap();
    assert_eq!(r["review"][0]["code"], "REVIEW_MEASUREMENT_REFERENCE");
    assert_eq!(r["profiles"][2]["profile"]["ref"], "other.wait_time");
}

#[test]
fn histories_round_trip_without_source_or_evidence() {
    let m = model(ONE);
    let t = flo_conformance::trace_collections(
        &m,
        &[],
        serde_json::from_value(json!({"clean/@each[1]":[{"roster":["L1"]}]})).unwrap(),
        100,
    )
    .unwrap();
    let h: flo_conformance::History = serde_json::from_value(t["history"].clone()).unwrap();
    let mut artifact = flo_exchange::export_history(&m, &h).unwrap();
    assert!(artifact.get("source").is_none());
    assert_eq!(flo_exchange::restore_history(&m, &artifact).unwrap(), h);
    artifact["history"]["revision"] = json!("old");
    assert!(flo_exchange::restore_history(&m, &artifact).is_err());
}
