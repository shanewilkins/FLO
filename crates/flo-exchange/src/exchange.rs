//! Private, replayable exchange. The source and visit evidence are inputs.
//! Import validates all derived data by rebuilding it with the indicated edition.
use flo_compiler::{compile_revision, control_plan};
use flo_conformance::check;
use flo_core::*;
use serde_json::{Value, json};

pub const LANGUAGE: &str = "flo-yellow-belt-trial";
pub const COMPILER: &str = concat!("flo-compiler/", env!("CARGO_PKG_VERSION"));
pub const SCHEMA: &str = "flo.snapshot/2";

fn labels(values: &[Text]) -> Vec<&str> {
    values.iter().map(|t| t.value.as_str()).collect()
}
fn predicate(p: &Predicate) -> Value {
    let expected = match &p.expected {
        Expected::Boolean(b) => json!(b),
        Expected::Category(s) => json!(s),
    };
    json!({"item":p.subject.value,"property":p.property,"expected":expected,"at":p.subject.span.start})
}
fn requirement(r: &Requirement) -> Value {
    let when = match &r.when {
        None => Value::Null,
        Some(Condition::Property(p)) => predicate(p),
        Some(Condition::Start(time)) => json!({"start":{"clock":"local","at_or_before":time}}),
    };
    let test = match &r.test {
        None => Value::Null,
        Some(Test::Receipt) => json!({"selection_order":"receipt"}),
        Some(Test::Deadline(t)) => json!({"deadline":{"clock":"local","day":"same_day","by":t}}),
        Some(Test::Property {
            instant,
            predicate: p,
        }) => json!({(instant):predicate(p)}),
        Some(Test::Context { field, required }) => json!({(field):labels(required)}),
        Some(Test::Duration {
            measure,
            clock,
            maximum,
        }) => {
            json!({(measure):{"clock":clock,"maximum":{"value":maximum.value,"unit":maximum.unit}}})
        }
    };
    json!({"id":r.id.value,"origin":r.id.span.start,"name":r.name.as_ref().map(|n|&n.value),
 "description":r.description.as_ref().map(|n|&n.value),"when":when,"test":test})
}
fn criteria(c: &Criteria) -> Value {
    let mut context = json!({});
    for (k, v) in &c.context {
        context[k] = json!(labels(v))
    }
    let observations = c
        .observations
        .iter()
        .map(|o| {
            let results = o
                .results
                .iter()
                .map(|(name, q)| json!({"statistic":name.value,"value":q.value,"unit":q.unit}))
                .collect::<Vec<_>>();
            json!({
                "measure":o.measure.value,"origin":o.measure.span.start,
                "clock":o.clock,"basis":o.basis,"cohort":o.cohort,
                "observation_unit":o.unit,"observation_count":o.count,"results":results
            })
        })
        .collect::<Vec<_>>();
    json!({"context":context,"observations":observations,
        "requirements":c.requirements.iter().map(requirement).collect::<Vec<_>>()})
}

fn interface(i: &Interface) -> Value {
    let items = i.items.iter().map(|item| {
        let properties = item.properties.iter().map(|p| {
            let domain = match &p.domain {
                Domain::Boolean => json!({"domain":"boolean"}),
                Domain::Category(values) => json!({"domain":"category","values":values}),
            };
            json!({"id":p.id.value,"type":domain,"description":p.description.as_ref().map(|t|&t.value)})
        }).collect::<Vec<_>>();
        let kind=item.kind.map(|k|match k{
            Kind::Material=>"material",Kind::Information=>"information"
        });
        json!({"id":item.id.value,"name":item.name.as_ref().map(|t|&t.value),
            "properties":properties,"kind":kind,
            "collection_of":item.collection_of.as_ref().map(|t|&t.value)})
    }).collect::<Vec<_>>();
    let events = i
        .events
        .iter()
        .map(|e| json!({"id":e.id.value,"name":e.name.as_ref().map(|t|&t.value)}))
        .collect::<Vec<_>>();
    json!({"inputs":labels(&i.inputs),"outputs":labels(&i.outputs),"items":items,"events":events,
 "unit_of_analysis":i.unit.as_ref().map(|t|&t.value),"start":i.start.as_ref().map(|t|&t.value),"end":i.end.as_ref().map(|t|&t.value)})
}

// Enrich the same structured control projection used by the private wheel.
// Never export storage indices or recursively expand calls.
fn definition(m: &Model, d: &Definition, v: &mut Value) {
    v["name"] = json!(d.name.as_ref().map(|n| &n.value));
    v["span"] = json!([d.span.start, d.span.end]);
    v["interface"] = interface(&d.interface);
    v["criteria"] = criteria(&d.interface.criteria);
    v["occurrence"] = json!(if d.steps.is_empty() { "work" } else { "group" });
    sequence(m, &d.steps, &mut v["steps"]);
}
fn sequence(m: &Model, steps: &[Step], v: &mut Value) {
    for (i, s) in steps.iter().enumerate() {
        let row = &mut v[i];
        let k = s.action.key();
        row["key_span"] = json!([k.span.start, k.span.end]);
        if !matches!(s.action, Action::Inline(_)) {
            row["criteria"] = criteria(&s.criteria)
        }
        match &s.action {
            Action::Inline(d) => definition(m, d, row),
            Action::Each { steps, .. } => sequence(m, steps, &mut row["steps"]),
            Action::Parallel { arms, name, .. } => {
                row["name"] = json!(name.as_ref().map(|n| &n.value));
                for (j, arm) in arms.iter().enumerate() {
                    sequence(m, arm, &mut row["arms"][j]);
                }
            }
            Action::Use {
                target, outcomes, ..
            } => {
                row["target"] = json!(m.definitions[target.0].id.value);
                for (j, o) in outcomes.iter().flatten().enumerate() {
                    sequence(m, &o.steps, &mut row["handlers"][j]["steps"])
                }
            }
            Action::Decision { outcomes, name, .. } => {
                row["name"] = json!(name.as_ref().map(|n| &n.value));
                for (j, o) in outcomes.iter().enumerate() {
                    sequence(m, &o.steps, &mut row["outcomes"][j]["steps"])
                }
            }
            Action::Queue { name, .. } => row["name"] = json!(name.as_ref().map(|n| &n.value)),
        }
    }
}
fn structure(m: &Model) -> Value {
    let mut plan = control_plan(m);
    plan["root"] = json!(m.definitions[0].id.value);
    for (i, d) in m.definitions.iter().enumerate() {
        definition(m, d, &mut plan["definitions"][i])
    }
    plan
}

fn reports(m: &Model, visits: &[Value]) -> Result<Vec<Value>, String> {
    let mut seen = std::collections::BTreeSet::new();
    visits
        .iter()
        .map(|v| {
            let r = check(m, v.clone())?;
            if !seen.insert(["path", "run", "visit"].map(|k| r[k].as_str().unwrap().to_owned())) {
                return Err("duplicate occasion".into());
            }
            Ok(r)
        })
        .collect()
}
pub fn export(m: &Model, visits: &[Value]) -> Result<Value, String> {
    let revision = m.revision.as_deref().ok_or("snapshot needs a revision")?;
    Ok(
        json!({"schema":SCHEMA,"language":LANGUAGE,"compiler":COMPILER,
 "file":m.file,"revision":revision,"source":m.source,"structure":structure(m),"reports":reports(m,visits)?}),
    )
}

pub struct Restored {
    pub model: Model,
    pub visits: Vec<Value>,
    pub migration: Option<Value>,
}
impl Restored {
    pub fn reexport(&self) -> Result<Value, String> {
        archive(&self.model, &self.visits, self.migration.as_ref())
    }
}

/// Preserve the migration record around the executable snapshot on re-export.
pub fn archive(
    model: &Model,
    visits: &[Value],
    migration: Option<&Value>,
) -> Result<Value, String> {
    let snapshot = export(model, visits)?;
    if let Some(record) = migration {
        let mut data = record.clone();
        data["snapshot"] = snapshot;
        Ok(data)
    } else {
        Ok(snapshot)
    }
}
pub fn restore(data: &Value) -> Result<Restored, String> {
    if data["schema"] == "flo.migration/2" {
        let legacy = &data["legacy"];
        let field = |key: &str| {
            legacy[key]
                .as_str()
                .ok_or_else(|| format!("missing legacy {key}"))
        };
        let mut replay = crate::migration::migrate(
            field("file")?,
            field("source")?,
            field("release")?,
            data["revision"].as_str().ok_or("missing revision")?,
            &data["contexts"],
        )?;
        if !replay["snapshot"].is_object() {
            return Err("migration requires review".into());
        }
        // Only evidence may be added after a successful migration.
        replay["snapshot"]["reports"] = data["snapshot"]["reports"].clone();
        if replay != *data {
            return Err("migration differs from replay".into());
        }
        let mut restored = restore_snapshot(&data["snapshot"])?;
        replay.as_object_mut().unwrap().remove("snapshot");
        restored.migration = Some(replay);
        return Ok(restored);
    }
    restore_snapshot(data)
}
fn restore_snapshot(data: &Value) -> Result<Restored, String> {
    let field = |k: &str| data[k].as_str().ok_or_else(|| format!("missing {k}"));
    for (key, expected) in [
        ("schema", SCHEMA),
        ("language", LANGUAGE),
        ("compiler", COMPILER),
    ] {
        if field(key)? != expected {
            return Err(format!("unsupported {key}"));
        }
    }
    let model = compile_revision(field("file")?, field("source")?, field("revision")?)
        .map_err(|e| format!("{} at {:?}", e.code, e.primary.start))?;
    let visits = data["reports"]
        .as_array()
        .ok_or("missing reports")?
        .iter()
        .map(|r| r["evidence"].clone())
        .collect::<Vec<_>>();
    if export(&model, &visits)? != *data {
        return Err("snapshot differs from replay".into());
    }
    Ok(Restored {
        model,
        visits,
        migration: None,
    })
}

fn refusal(path: &str, span: Span, why: &str) -> Value {
    json!({"code":"PROJECTION_LOSS","path":path,"at":span.start,"reason":why})
}
/// Emit a linear precedence graph only if the whole reachable body is linear.
/// Limit path materialization independently of the number of shared definitions.
fn precedence(m: &Model) -> Result<Value, Value> {
    let root = &m.definitions[0];
    let mut pending = vec![(Some(root), root.id.value.clone())];
    let mut budget = 1_000_000usize;
    let mut nodes = vec![];
    let mut edges = vec![];
    let mut previous = None;
    while let Some((definition, path)) = pending.pop() {
        if let Some(d) = definition
            && !d.steps.is_empty()
        {
            for s in d.steps.iter().rev() {
                let k = s.action.key();
                budget = budget
                    .checked_sub(path.len() + 1 + k.value.len())
                    .ok_or_else(|| refusal(&path, k.span, "expanded path budget exceeded"))?;
                let child = format!("{path}/{}", k.value);
                if let Some(next) = &s.next {
                    return Err(refusal(&child, next.span, "explicit transfer"));
                }
                let target = match &s.action {
                    Action::Inline(inner) => Some(inner.as_ref()),
                    Action::Use {
                        target,
                        outcomes: None,
                        ..
                    } if m.definitions[target.0].results.is_empty() => {
                        Some(&m.definitions[target.0])
                    }
                    Action::Queue { .. } => None,
                    Action::Use { .. } => {
                        return Err(refusal(&child, k.span, "named results and handlers"));
                    }
                    Action::Each { .. } => {
                        return Err(refusal(
                            &child,
                            k.span,
                            "member scope, selection policy and completion barrier",
                        ));
                    }
                    Action::Decision { .. } => {
                        return Err(refusal(&child, k.span, "alternative outcomes"));
                    }
                    Action::Parallel { .. } => {
                        return Err(refusal(&child, k.span, "independent arms and join"));
                    }
                };
                pending.push((target, child));
            }
        } else {
            if let Some(from) = previous {
                edges.push(json!([from, path]))
            }
            nodes.push(json!({"path":path,"kind":if definition.is_some(){"work"}else{"queue"},"definition":definition.map(|d|&d.id.value)}));
            previous = Some(path);
        }
    }
    Ok(json!({"nodes":nodes,"edges":edges}))
}

pub fn project(m: &Model, view: &str, visits: &[Value]) -> Result<Value, String> {
    let revision = m.revision.as_ref().ok_or("view needs a revision")?;
    let mut result = json!({"schema":"flo.view/2","language":LANGUAGE,"compiler":COMPILER,
 "revision":revision,"file":m.file,"view":view,"losses":[]});
    if view != "measurements" && !visits.is_empty() {
        return Err("only measurements accepts visit evidence".into());
    }
    let (preserves, omits, data) = match view {
        "structure" => (
            "declarations, bindings, control, requirements and observation profiles",
            "visit evidence",
            Ok(structure(m)),
        ),
        "precedence" => (
            "linear work and queue paths and precedence",
            "group boundaries, item bindings, criteria and evidence",
            precedence(m),
        ),
        "measurements" => (
            "visit identities, clocks, evidence, findings and observed intervals",
            "control flow and unqueried uses",
            Ok(json!(reports(m, visits)?)),
        ),
        _ => return Err("unknown view".into()),
    };
    result["preserves"] = json!(preserves);
    result["omits"] = json!(omits);
    match data {
        Ok(v) => result["data"] = v,
        Err(loss) => result["losses"] = json!([loss]),
    }
    Ok(result)
}
