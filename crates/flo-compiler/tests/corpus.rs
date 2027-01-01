use flo_compiler::{compile, observe};
use serde_json::Value;
#[test]
fn corpus() {
    let dir =
        std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../tests/fixtures/compiler/s1");
    let cases: Value =
        serde_json::from_str(&std::fs::read_to_string(dir.join("expected.json")).unwrap()).unwrap();
    for (file, expected) in cases.as_object().unwrap() {
        let source = std::fs::read_to_string(dir.join(file)).unwrap();
        assert_eq!(&observe(&compile(file, &source)), expected, "{file}");
    }
}

#[test]
fn reader_and_shapes() {
    for id in ["on", "off", "process", "yes", "'true'", "\"null\""] {
        let m = compile("x", &format!("process: {id}\r\nname: café ☕\r\n")).unwrap();
        let d = &m.definitions[0];
        assert_eq!(d.name.as_ref().unwrap().span.end, [2, 13]);
        assert_eq!(d.id.span.start, [1, 10]);
        assert_eq!(d.id.span.end, [1, 10 + id.len()]);
    }
    for s in [
        "process: true",
        "process: null",
        "process: 3",
        "process: a\nsteps: [{}]",
        "process: a\nname: 0x12",
        "process: a\n---\n",
        "process: A",
        "process: a\nother: b",
    ] {
        assert_eq!(compile("x", s).unwrap_err().code, "FORM_INVALID", "{s}");
    }
    for s in [
        "process: &p a",
        "process: *p",
        "process: !!str a",
        "<<: a",
        "process: [",
        "process: a\n---\nprocess: b\nprocess: c",
    ] {
        assert_eq!(compile("x", s).unwrap_err().code, "YAML_INVALID", "{s}");
    }
    let e = compile("x", "process: a\r\nsteps: [{ref: missing}]").unwrap_err();
    assert_eq!(
        (e.file.as_str(), e.primary.start, e.primary.end),
        ("x", [2, 15], [2, 22])
    );
}
#[test]
fn traversal_and_cycles() {
    let s = "process: a\nsteps: [{ref: b}, {ref: c}]\n---\nprocess: b\nsteps: [{ref: c}]\n---\nprocess: c";
    let obs = observe(&compile("x", s));
    assert_eq!(obs["references"][1]["path"], "a/b/c");
    let e = compile("x", &format!("{s}\nsteps: [{{ref: b}}]")).unwrap_err();
    assert_eq!(e.related.len(), 1);
    assert_eq!(e.related[0].start, [5, 15]);
    let e = compile(
        "x",
        "process: a\nsteps: [{process: b}, {ref: missing, id: b}]",
    )
    .unwrap_err();
    assert_eq!(e.code, "DUP_USE");
}
#[test]
fn sharing_and_limits() {
    let src = (0..40)
        .map(|i| {
            format!(
                "process: p{i}\nsteps: [{{ref: p{}, id: a}}, {{ref: p{}, id: b}}]\n---\n",
                i + 1,
                i + 1
            )
        })
        .collect::<String>()
        + "process: p40";
    let result = compile("x", &src);
    assert_eq!(result.as_ref().unwrap().definitions.len(), 41);
    assert!(observe(&result).get("projection_error").is_some());
    for src in [" ".repeat(1_000_001), "[".repeat(130) + &"]".repeat(130)] {
        assert_eq!(compile("x", &src).unwrap_err().code, "INPUT_LIMIT");
    }
}
