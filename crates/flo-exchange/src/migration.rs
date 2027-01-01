//! Explicit one-way reader for the released 0.5 compiler's 0.1 source.
//! Never called by normal compilation. Unknown semantics block emission.
use crate::exchange;
use flo_compiler::{
    compile_revision,
    reader::{self, Kind, Node},
};
use serde_json::{Value, json};
use std::collections::HashSet;

fn get<'a>(n: &'a Node, key: &str) -> Option<&'a Node> {
    n.mapping()
        .ok()?
        .iter()
        .find(|(k, _)| k.key() == Some(key))
        .map(|(_, v)| v)
}
fn text(n: &Node, key: &str) -> Result<String, String> {
    get(n, key)
        .and_then(Node::key)
        .filter(|v| !v.trim().is_empty())
        .map(str::to_owned)
        .ok_or_else(|| format!("missing or invalid {key} at {:?}", n.span.start))
}
fn value(n: &Node) -> Result<Value, String> {
    Ok(match &n.kind {
        Kind::True => json!(true),
        Kind::String(s) => json!(s),
        Kind::Other(s) if s.eq_ignore_ascii_case("false") => json!(false),
        Kind::Other(s) => serde_json::from_str::<serde_json::Number>(s)
            .map(Value::Number)
            .map_err(|_| format!("unsupported scalar at {:?}", n.span.start))?,
        Kind::List(nodes) => Value::Array(nodes.iter().map(value).collect::<Result<_, _>>()?),
        Kind::Map(fields) => {
            let mut v = json!({});
            for (k, n) in fields {
                let key = k
                    .key()
                    .ok_or_else(|| format!("invalid key at {:?}", k.span.start))?;
                v[key] = value(n)?
            }
            v
        }
    })
}
#[derive(Default)]
struct Review {
    issues: Vec<Value>,
    profiles: Vec<Value>,
    used: HashSet<String>,
}
impl Review {
    fn flag(&mut self, n: &Node, code: &str, field: &str) {
        self.issues
            .push(json!({"code":code,"field":field,"at":n.span.start,"end":n.span.end}))
    }
    fn fields(&mut self, n: &Node, allowed: &[&str]) -> Result<(), String> {
        for (k, v) in n
            .mapping()
            .map_err(|_| format!("expected mapping at {:?}", n.span.start))?
        {
            let key = k.key().ok_or("non-text field")?;
            if allowed.contains(&key) {
                continue;
            }
            match key {
                "transitions" => {
                    let edges = v.list().map_err(|_| "invalid transitions")?;
                    if edges.is_empty() {
                        self.flag(k, "REVIEW_ROUTE", key);
                    }
                    for edge in edges {
                        self.flag(edge, "REVIEW_ROUTE", key)
                    }
                }
                "outcomes" | "routes" | "branch" | "steps" | "subprocess_parent" => {
                    self.flag(k, "REVIEW_ROUTE", key)
                }
                "processing_time" | "setup_time" => {
                    self.flag(k, "TIMING_DESTINATION_CONFLICT", key)
                }
                _ => self.flag(k, "UNMAPPED_FIELD", key),
            }
        }
        Ok(())
    }
    fn timing(
        &mut self,
        n: &Node,
        path: &str,
        target: &mut Value,
        contexts: &Value,
    ) -> Result<(), String> {
        for (old, new) in [
            ("cycle_time", "processing_time"),
            ("changeover_time", "setup_time"),
            ("wait_time", "wait_time"),
            ("lead_time", "lead_time"),
        ] {
            let Some(raw) = get(n, old) else { continue };
            let profile = value(raw)?;
            let key = format!("{path}.{new}");
            self.profiles.push(json!({"subject":path,"from":old,"measure":new,"at":raw.span.start,"profile":profile}));
            if profile.get("ref").is_some() {
                self.flag(raw, "REVIEW_MEASUREMENT_REFERENCE", old);
                continue;
            }
            let context = &contexts[&key];
            if !context.is_object() {
                self.flag(raw, "REQUIRE_MEASUREMENT_CONTEXT", &key);
                continue;
            }
            self.used.insert(key.clone());
            if context
                .as_object()
                .unwrap()
                .keys()
                .any(|k| !matches!(k.as_str(), "clock" | "cohort"))
            {
                return Err(format!("unexpected context field for {key}"));
            }
            let Some(results) = profile["results"].as_object() else {
                self.flag(raw, "INVALID_PROFILE", old);
                continue;
            };
            let mut quantities = json!({});
            for (id, q) in results {
                // The trial grammar uses the result key as the statistic.
                // Do not silently relabel a custom result or lose an estimator.
                if q["method"] != id.as_str()
                    || q.get("parameters").is_some()
                    || !q["value"].is_number()
                {
                    self.flag(raw, "REVIEW_STATISTIC", id);
                    continue;
                }
                let unit = match q["unit"].as_str() {
                    Some("m") => "min",
                    Some("hr") => "h",
                    Some(unit @ ("s" | "min")) => unit,
                    _ => {
                        self.flag(raw, "REVIEW_UNIT", id);
                        continue;
                    }
                };
                quantities[id] = json!({"value":q["value"],"unit":unit});
            }
            if profile.get("primary").is_none() {
                self.flag(raw, "INVALID_SELECTOR", "primary");
            }
            for selector in ["primary", "analysis_input"] {
                if let Some(selected) = profile.get(selector)
                    && !selected.as_str().is_some_and(|s| results.contains_key(s))
                {
                    self.flag(raw, "INVALID_SELECTOR", selector)
                }
            }
            if let (Some(original), Some(supplied)) = (profile.get("cohort"), context.get("cohort"))
                && original != supplied
            {
                self.flag(raw, "COHORT_CONFLICT", &key);
                continue;
            }
            let cohort = profile.get("cohort").unwrap_or(&context["cohort"]);
            if !matches!(context["clock"].as_str(), Some("operating" | "elapsed"))
                || !cohort.is_string()
                || profile["observation_count"].is_null()
                || profile["observation_unit"].is_null()
            {
                self.flag(raw, "INCOMPLETE_MEASUREMENT", &key);
                continue;
            }
            target[new] = json!({"basis":profile["basis"],"observation_count":profile["observation_count"],
 "observation_unit":profile["observation_unit"],"clock":context["clock"],"cohort":cohort,"results":quantities});
        }
        Ok(())
    }
}

pub fn migrate(
    file: &str,
    source: &str,
    release: &str,
    revision: &str,
    contexts: &Value,
) -> Result<Value, String> {
    if release != "0.5" {
        return Err("explicit legacy release 0.5 required".into());
    }
    if revision.trim().is_empty() {
        return Err("target revision required".into());
    }
    let docs = reader::read(source).map_err(|e| format!("{} at {:?}", e.code, e.primary.start))?;
    let [root] = docs.as_slice() else {
        return Err("expected one released document".into());
    };
    if text(root, "spec_version")? != "0.1" {
        return Err("unsupported legacy spec_version".into());
    }
    let mut review = Review::default();
    review.fields(root, &["spec_version", "process", "steps"])?;
    let p = get(root, "process").ok_or("missing process")?;
    review.fields(p, &["id", "name", "version", "lead_time"])?;
    let id = text(p, "id")?;
    let mut output = json!({"process":id,"name":text(p,"name")?});
    review.timing(p, &id, &mut output, contexts)?;
    let steps = get(root, "steps")
        .and_then(|s| s.list().ok())
        .ok_or("missing steps")?;
    let mut body = vec![];
    let mut events = vec![];
    let mut ids = HashSet::new();
    for (index, step) in steps.iter().enumerate() {
        let key = text(step, "id")?;
        if !ids.insert(key.clone()) {
            review.flag(step, "DUPLICATE_ID", &key)
        }
        let kind = text(step, "kind")?;
        let name = get(step, "name").map(|_| text(step, "name")).transpose()?;
        match kind.as_str() {
            "start" if index == 0 => output["start"] = json!(key),
            "end" if index + 1 == steps.len() => output["end"] = json!(key),
            "task" | "queue" => {
                review.fields(
                    step,
                    &[
                        "id",
                        "name",
                        "kind",
                        "performed_by",
                        "uses",
                        "location",
                        "cycle_time",
                        "wait_time",
                        "changeover_time",
                    ],
                )?;
                let mut child = json!({});
                child[if kind == "task" { "process" } else { "queue" }] = json!(key);
                if let Some(label) = name {
                    child["name"] = json!(label)
                }
                for field in ["performed_by", "uses", "location"] {
                    if let Some(v) = get(step, field) {
                        child[field] = value(v)?
                    }
                }
                if kind == "queue"
                    && (get(step, "cycle_time").is_some() || get(step, "changeover_time").is_some())
                {
                    review.flag(step, "INVALID_QUEUE_PROFILE", &key)
                }
                review.timing(step, &format!("{id}/{key}"), &mut child, contexts)?;
                body.push(child);
                continue;
            }
            _ => {
                review.flag(step, "REVIEW_STEP", &kind);
                review.fields(step, &["kind", "name", "id"])?;
                continue;
            }
        }
        review.fields(step, &["id", "name", "kind"])?;
        let mut event = json!({"id":key});
        if let Some(label) = name {
            event["name"] = json!(label)
        }
        events.push(event);
    }
    if events.len() != 2 || body.is_empty() {
        review.flag(root, "REVIEW_BOUNDARIES", "steps")
    }
    for key in contexts
        .as_object()
        .ok_or("expected context object")?
        .keys()
    {
        if !review.used.contains(key) {
            return Err(format!("unused measurement context {key}"));
        }
    }
    output["events"] = json!(events);
    output["steps"] = json!(body);
    let mut snapshot = Value::Null;
    if review.issues.is_empty() {
        // JSON flow syntax is also YAML. Recheck using only the new grammar.
        let generated = serde_json::to_string_pretty(&output).map_err(|e| e.to_string())?;
        match compile_revision(file, &generated, revision) {
            Ok(model) => snapshot = exchange::export(&model, &[])?,
            Err(e) => review.issues.push(json!({
                "code":"TARGET_REJECTED","diagnostic":e.code,"generated_at":e.primary.start
            })),
        }
    }
    Ok(
        json!({"schema":"flo.migration/2","language":exchange::LANGUAGE,"compiler":exchange::COMPILER,
 "legacy":{"release":release,"spec_version":"0.1","file":file,"source":source,"version":get(p,"version").map(value).transpose()?},
 "revision":revision,"contexts":contexts,"profiles":review.profiles,"review":review.issues,"snapshot":snapshot}),
    )
}
