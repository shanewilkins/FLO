use flo_compiler::compile_revision;
const MANUFACTURE: &str =
    include_str!("../../../tests/fixtures/compiler/boundaries/manufacture.flo");
const PREPARE: &str = include_str!("../../../tests/fixtures/compiler/boundaries/prepare.flo");
const COLLISION: &str = include_str!("../../../tests/fixtures/compiler/boundaries/collision.flo");
#[test]
fn private_findings() {
    let m = compile_revision("example", MANUFACTURE, "v1").unwrap();
    for (key, item) in [("incoming", "component"), ("outgoing", "assembly")] {
        let path = format!("manufacture/{key}");
        let inspect = m.boundary("v1", &path).unwrap();
        assert_eq!(inspect.inputs[0].item.name, item);
        assert_eq!(inspect.outputs[0].item.name, format!("{key}_report"));
        let a = m.boundary("v1", &format!("{path}/examine")).unwrap();
        let b = m.boundary("v1", &format!("{path}/write_report")).unwrap();
        assert_eq!(a.outputs[0].item, b.inputs[0].item);
        assert_eq!(a.outputs[0].item.scope, path);
        assert_eq!(a.inputs[0].item, inspect.inputs[0].item);
        assert_eq!(b.outputs[0].item, inspect.outputs[0].item);
    }
    assert!(m.boundary("v2", "manufacture/incoming").is_none());
}
#[test]
fn regrouping() {
    let m = compile_revision("f", PREPARE, "v2").unwrap();
    let root = m.boundary("v2", "fulfil_order").unwrap();
    let receive = m.boundary("v2", "fulfil_order/receive").unwrap();
    let fold = m
        .boundary("v2", "fulfil_order/prepare/fold_package")
        .unwrap();
    assert_eq!(root.start, receive.start);
    assert_eq!(root.end, fold.end);
    assert_eq!(receive.outputs[0].item, fold.inputs[0].item);
    assert!(m.boundary("v2", "fulfil_order/fold_package").is_none());
}
#[test]
fn sharing() {
    let e = compile_revision("f", COLLISION, "r").unwrap_err();
    assert_eq!(e.code, "OUTPUT_COLLISION");
    assert_eq!(e.primary.start, [3, 10]);
    let src = COLLISION.replace(
        "compliance_report}",
        "compliance_report, compliance_report: compliance_report}",
    );
    let m = compile_revision("f", &src, "r").unwrap();
    let b = m.boundary("r", "review/inspect").unwrap();
    assert_eq!(b.outputs.len(), 2);
    assert_eq!(b.outputs[0].item, b.outputs[1].item);
}

#[test]
fn public_role_substitution_is_transitive_but_events_stay_private() {
    let src = "process: a
start: enter
steps:
 - {ref: b, bindings: {part: new_item}}
 - {ref: b, id: again}
---
process: b
start: enter
inputs: [part]
outputs: [part]
steps: [{ref: c, bindings: {object: part}}]
---
process: c
unit_of_analysis: object
inputs: [object]
outputs: [object]";
    let m = compile_revision("x", src, "v").unwrap();
    let b = m.boundary("v", "a/b").unwrap();
    let c = m.boundary("v", "a/b/c").unwrap();
    let again = m.boundary("v", "a/again").unwrap();
    assert_eq!(c.unit.as_ref().unwrap().name, "new_item");
    assert_eq!(c.inputs[0].item, b.outputs[0].item);
    assert_eq!(c.outputs[0].item, b.inputs[0].item);
    assert_eq!(again.inputs[0].item.name, "part");
    assert_ne!(b.start, again.start);
    assert_ne!(b.start, m.boundary("v", "a").unwrap().start);
    assert!(std::ptr::eq(b.definition, again.definition));
}
#[test]
fn bad_binding_and_target() {
    let s = MANUFACTURE.replace("item: component", "findings: component");
    let e = compile_revision("f", &s, "r").unwrap_err();
    assert_eq!(e.code, "UNKNOWN_BINDING");
    assert_eq!(e.related[0].start, [19, 10]);
    assert_eq!(
        compile_revision("f", &s.replace("ref: inspect", "ref: missing"), "r")
            .unwrap_err()
            .code,
        "UNKNOWN_REF"
    );
}
#[test]
fn type_conflicts() {
    let s = "process: a
items: [{id: ticket, kind: information}]
steps: [{ref: b, bindings: {item: ticket}}]
---
process: b
inputs: [item]
items: [{id: item, kind: material}]";
    let e = compile_revision("x", s, "v").unwrap_err();
    assert_eq!(e.code, "ITEM_CONFLICT");
    assert_eq!(e.primary.start[0], 3);
    assert_eq!(
        e.related.iter().map(|s| s.start[0]).collect::<Vec<_>>(),
        [2, 7]
    );
    for (decl, code) in [
        ("[{id: x, collection_of: y}]", "UNKNOWN_ITEM"),
        (
            "[{id: x, kind: material, collection_of: y}]",
            "ITEM_CONFLICT",
        ),
        ("[{id: x, kind: other}]", "FORM_INVALID"),
        ("[{id: x}, {id: x}]", "FORM_INVALID"),
        (
            "[{id: x, properties: {p: {domain: category, values: [a,a]}}}]",
            "FORM_INVALID",
        ),
        (
            "[{id: x, properties: {p: {domain: boolean, values: [a]}}}]",
            "FORM_INVALID",
        ),
    ] {
        let src = format!("process: a\nitems: {decl}");
        assert_eq!(compile_revision("x", &src, "v").unwrap_err().code, code);
    }
}
#[test]
fn revision_anchors_and_display_labels() {
    let src = PREPARE.replace("process: receive", "process: receive\n    name: Received");
    let m = compile_revision("f", &src, "v").unwrap();
    let n = compile_revision("f", PREPARE, "v").unwrap();
    let other = compile_revision("f", PREPARE, "other").unwrap();
    let path = "fulfil_order/receive";
    assert_eq!(
        m.boundary("v", path).unwrap().start,
        n.boundary("v", path).unwrap().start
    );
    assert_ne!(
        m.boundary("v", path).unwrap().start,
        other.boundary("other", path).unwrap().start
    );
    assert!(flo_compiler::compile("f", PREPARE).is_err());
    assert!(compile_revision("f", PREPARE, " ").is_err());
}

#[test]
fn regrouping_keeps_correspondence_external() {
    let flat = PREPARE
        .split("  - process: prepare")
        .next()
        .unwrap()
        .to_owned()
        + "  - process: fold_package\n    inputs: [loads]\n    outputs: [package]\n    end: ready\n";
    let before = compile_revision("laundry", &flat, "original").unwrap();
    let after = compile_revision("laundry", PREPARE, "detail").unwrap();
    let old = "fulfil_order/fold_package";
    let new = "fulfil_order/prepare/fold_package";
    let old_boundary = before.boundary("original", old).unwrap();
    let new_boundary = after.boundary("detail", new).unwrap();
    assert_ne!(old_boundary.inputs[0].item, new_boundary.inputs[0].item);
    assert!(after.boundary("original", old).is_none());
    assert!(after.boundary("detail", old).is_none());
    assert_eq!(
        old_boundary.inputs[0].item.name,
        new_boundary.inputs[0].item.name
    );
    assert_eq!(
        old_boundary.outputs[0].item.name,
        new_boundary.outputs[0].item.name
    );
    for source in [flat.as_str(), PREPARE] {
        let atoms = flo_compiler::observe(&compile_revision("laundry", source, "v"));
        assert_eq!(atoms["atoms"].as_array().unwrap().len(), 2);
    }
}
#[test]
fn unknown_supplier_and_same_name_defaults() {
    let src = "process: root\nsteps: [{ref: wash}, {ref: wash, id: repeat}]\n---\nprocess: wash\ninputs: [load]\noutputs: [load]";
    let m = compile_revision("x", src, "r").unwrap();
    let a = m.boundary("r", "root/wash").unwrap();
    let b = m.boundary("r", "root/repeat").unwrap();
    assert_eq!(a.inputs[0].item, a.outputs[0].item);
    assert_eq!(a.outputs[0].item, b.inputs[0].item);
    assert!(a.inputs[0].binding.is_none());
}
#[test]
fn nested_kind_conflict_and_unused_private_binding() {
    let src = "process: root
items: [{id: ticket, kind: information}]
steps: [{ref: wrap, bindings: {x: ticket}}]
---
process: wrap
inputs: [x]
steps: [{ref: work, bindings: {y: x}}]
---
process: work
inputs: [y]
items: [{id: y, kind: material}]";
    let e = compile_revision("x", src, "r").unwrap_err();
    assert_eq!(e.code, "ITEM_CONFLICT");
    assert_eq!(e.primary.start[0], 3);
    let src = format!(
        "process: unused_root\n---\n{}",
        MANUFACTURE.replace("item: assembly", "findings: assembly")
    );
    assert_eq!(
        compile_revision("x", &src, "v").unwrap_err().code,
        "UNKNOWN_BINDING"
    );
}
