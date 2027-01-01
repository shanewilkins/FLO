use flo_compiler::compile_revision;
use flo_conformance::trace;
use serde_json::json;
const RETRY: &str = include_str!("../../../tests/fixtures/compiler/control/retry.flo");
const RESULTS: &str = include_str!("../../../tests/fixtures/compiler/control/results.flo");
const PAR: &str = include_str!("../../../tests/fixtures/compiler/control/parallel.flo");
#[test]
fn nested_retry() {
    let model = compile_revision("x", RETRY, "r").unwrap();
    let t = trace(
        &model,
        &[(
            "prepare/inspect_package/check",
            vec!["inconclusive", "defective", "acceptable"],
        )],
        100,
    )
    .unwrap();
    assert_eq!(t["status"], "complete");
    let events = t["events"].as_array().unwrap();
    let paths = |kind: &str| {
        events
            .iter()
            .filter(|e| e["kind"] == kind)
            .map(|e| e["path"].as_str().unwrap())
            .collect::<Vec<_>>()
    };
    assert_eq!(paths("atom"), ["prepare/fold_package"; 2]);
    assert_eq!(paths("decision"), ["prepare/inspect_package/check"; 3]);
    assert_eq!(paths("repeat"), ["prepare/inspect_package", "prepare"]);
    assert_eq!(paths("return"), ["prepare/inspect_package"; 2]);
    assert_eq!(events.iter().filter(|e| e["rework"] == true).count(), 1);
}

fn reject(s: &str, code: &str) {
    let e = compile_revision("test", s, "r").unwrap_err();
    assert_eq!(e.code, code, "{s}");
}
#[test]
fn results_are_exhaustive_only_when_handled() {
    let bare = RESULTS.replace(
        "    outcomes:\n      acceptable: []\n      corrected: []\n",
        "",
    );
    for source in [RESULTS, &bare] {
        let m = compile_revision("x", source, "r").unwrap();
        for (finding, result) in [("acceptable", "acceptable"), ("defective", "corrected")] {
            let t = trace(&m, &[("fulfil_order/prepare/check", vec![finding])], 100).unwrap();
            let events = t["events"].as_array().unwrap();
            assert_eq!(
                events.iter().find(|e| e["kind"] == "return").unwrap()["result"],
                result
            );
            assert_eq!(events.last().unwrap()["path"], "fulfil_order/notify");
            assert_eq!(events.iter().filter(|e| e["kind"] == "decision").count(), 1);
            assert_eq!(
                events
                    .iter()
                    .filter(|e| e["path"] == "fulfil_order/prepare/check/@case:defective/correct")
                    .count(),
                usize::from(finding == "defective")
            );
        }
        assert!(
            m.boundary("r", "fulfil_order/prepare/check/@case:defective/correct")
                .is_some()
        );
        let pending = trace(&m, &[("fulfil_order/prepare/check", vec!["defective"])], 5).unwrap();
        assert_eq!(pending["status"], "limit");
        assert!(
            pending["events"]
                .as_array()
                .unwrap()
                .iter()
                .all(|e| e["kind"] != "return")
        );
    }
    reject(
        &RESULTS.replace("      corrected: []\n", ""),
        "MISSING_RESULT",
    );
    reject(
        &RESULTS.replace("corrected: []", "defective: []"),
        "EXTRA_RESULT",
    );
    reject(
        &RESULTS.replace("corrected: []", "default: []"),
        "FORM_INVALID",
    );
    reject(&RESULTS.replace("corrected: []", "'*': []"), "FORM_INVALID");
    reject(
        &RESULTS.replace("corrected: []", "acceptable: []"),
        "YAML_INVALID",
    );
    let add = |s: &str| {
        s.replace(
            "      defective:",
            "      damaged: {return: damaged}\n      defective:",
        )
    };
    reject(&add(RESULTS), "MISSING_RESULT");
    assert!(compile_revision("x", &add(&bare), "r").is_ok());
}
#[test]
fn pending_and_terminal_routes_never_fall_through() {
    for state in ["unknown", "blocked"] {
        let src = RESULTS.replace(
            "corrected: []",
            &format!("corrected: [{{queue: hold, next: {state}}}]"),
        );
        let m = compile_revision("x", &src, "r").unwrap();
        let t = trace(
            &m,
            &[("fulfil_order/prepare/check", vec!["defective"])],
            100,
        )
        .unwrap();
        assert_eq!(t["status"], state);
        let events = t["events"].as_array().unwrap();
        assert_eq!(events[events.len() - 2]["kind"], "queue");
        assert!(!events.iter().any(|e| e["path"] == "fulfil_order/notify"));
    }
    let m = compile_revision("x", RETRY, "r").unwrap();
    assert_eq!(trace(&m, &[], 100).unwrap()["status"], "awaiting_finding");
    assert!(trace(&m, &[("prepare/inspect_package/check", vec!["other"])], 100).is_err());
}
#[test]
fn exits_have_one_destination() {
    for next in [
        "{repeat: false}",
        "{repeat: 'true'}",
        "{return: done, repeat: true}",
        "{}",
        "null",
        "later",
        "{goto: later}",
    ] {
        reject(
            &format!("process: root\nsteps: [{{process: a, next: {next}}}]"),
            "FORM_INVALID",
        );
    }
    let m=compile_revision("x","process: root\nsteps: [{process: a, next: {return: fixed, rework: {}}}, {process: skipped}]","r").unwrap();
    let t = trace(&m, &[], 100).unwrap();
    assert_eq!(t["result"], "fixed");
    assert_eq!(t["events"][1]["rework"], true);
    assert_eq!(t["events"].as_array().unwrap().len(), 2);
    let m = compile_revision(
        "x",
        "process: root\nsteps: [{queue: rinse, next: {repeat: true}}]",
        "r",
    )
    .unwrap();
    assert_eq!(trace(&m, &[], 3).unwrap()["status"], "limit");
}
#[test]
fn join_requires_every_arm() {
    let m = compile_revision("x", PAR, "r").unwrap();
    assert!(m.boundary("r", "clean/clean_loads/@arm:1/wash_1").is_some());
    let t = trace(&m, &[], 100).unwrap();
    let events = t["events"].as_array().unwrap();
    assert_eq!(events.len(), 3);
    assert_eq!(events[0]["arms"].as_array().unwrap().len(), 2);
    assert_eq!(
        events[1],
        json!({"kind":"join","visit":events[0]["visit"],"path":"clean/clean_loads","id":"loads_reunited"})
    );
    assert_eq!(events[2]["path"], "clean/prepare");
    for state in ["blocked", "unknown"] {
        let src = PAR.replace(
            "process: wash_1",
            &format!("process: wash_1\n            next: {state}"),
        );
        let m = compile_revision("x", &src, "r").unwrap();
        let t = trace(&m, &[], 100).unwrap();
        assert_eq!(t["status"], state);
        assert_eq!(t["events"].as_array().unwrap().len(), 1);
        assert_eq!(t["events"][0]["arms"][1]["status"], "complete");
    }
}
#[test]
fn transfers_cannot_escape_an_arm() {
    for next in ["{repeat: true}", "{return: go}"] {
        reject(
            &PAR.replace(
                "process: wash_1",
                &format!("process: wash_1\n            next: {next}"),
            ),
            "ARM_ESCAPE",
        );
    }
    let src=PAR.replace("process: wash_1","process: wash_1\n            steps: [{decision: check, outcomes: {bad: {repeat: true}, ok: {return: clean}}}]");
    let m = compile_revision("x", &src, "r").unwrap();
    let t = trace(
        &m,
        &[("clean/clean_loads/@arm:1/wash_1/check", vec!["bad", "ok"])],
        100,
    )
    .unwrap();
    assert_eq!(t["status"], "complete");
    assert_eq!(
        t["events"][0]["arms"][0]["events"][4]["path"],
        "clean/clean_loads/@arm:1/dry_1"
    );
    let src = PAR.replace(
        "process: wash_1",
        "ref: inspect\n            outcomes: {bad: {repeat: true}}",
    ) + "---\nprocess: inspect\nsteps: [{process: check, next: {return: bad}}]";
    reject(&src, "ARM_ESCAPE");
}
#[test]
fn check_nested_references_and_handler_bindings() {
    reject(
        "process: x\nsteps: [{decision: d, outcomes: {ok: [], no: [{ref: x}]}}]",
        "REF_CYCLE",
    );
    reject(
        &PAR.replace("process: dry_2", "ref: missing"),
        "UNKNOWN_REF",
    );
    reject(&PAR.replace("process: dry_2", "process: wash_2"), "DUP_USE");
    reject(
        &RESULTS.replace(
            "corrected: []",
            "corrected: [{ref: prepare, id: again, bindings: {private: leak}}]",
        ),
        "UNKNOWN_BINDING",
    );
    let src = RESULTS.replace(
        "corrected: []",
        "corrected: [{process: review, next: {return: reviewed}}]",
    );
    let m = compile_revision("x", &src, "r").unwrap();
    assert!(
        m.boundary("r", "fulfil_order/prepare/@result:corrected/review")
            .is_some()
    );
    assert_eq!(
        trace(
            &m,
            &[("fulfil_order/prepare/check", vec!["defective"])],
            100
        )
        .unwrap()["result"],
        "reviewed"
    );
    assert!(flo_compiler::compile("x", RETRY).is_err());
}

#[test]
fn riverside_retries_review_without_repeating_receipt() {
    let src = include_str!("../../../tests/fixtures/compiler/control/riverside.flo");
    let m = compile_revision("x", src, "r").unwrap();
    let t = trace(
        &m,
        &[("intake/check_packet/packet_complete", vec!["no", "yes"])],
        100,
    )
    .unwrap();
    let atoms = t["events"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|e| e["kind"] == "atom")
        .map(|e| e["path"].as_str().unwrap().rsplit('/').next().unwrap())
        .collect::<Vec<_>>();
    assert_eq!(
        atoms,
        [
            "receive_order",
            "review_packet",
            "request_documents",
            "supply_documents",
            "review_packet",
            "administrative_completion"
        ]
    );
    reject(
        &src.replace("next: {repeat: true}", "next: review_packet"),
        "FORM_INVALID",
    );
    reject(
        &src.replace("ref: clarify", "ref: check_packet"),
        "REF_CYCLE",
    );
}
#[test]
fn swapped_returns_change_routing_not_findings() {
    let original = RESULTS.replace("corrected: []", "corrected: [{process: review}]");
    let swapped = original
        .replace("return: acceptable", "return: tmp")
        .replace("return: corrected", "return: acceptable")
        .replace("return: tmp", "return: corrected");
    for (src, review) in [(&original, false), (&swapped, true)] {
        let m = compile_revision("x", src, "r").unwrap();
        let t = trace(
            &m,
            &[("fulfil_order/prepare/check", vec!["acceptable"])],
            100,
        )
        .unwrap();
        let events = t["events"].as_array().unwrap();
        assert_eq!(events[3]["finding"], "acceptable");
        assert_eq!(
            events
                .iter()
                .any(|e| e["path"] == "fulfil_order/prepare/@result:corrected/review"),
            review
        );
    }
}
