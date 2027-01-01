use super::{Action, Model, Result};
use flo_core::Span;
use serde_json::{Value, json};

/// Test-only observation contract. Never use this expanded view as the IR.
pub fn observe(result: &Result<Model>) -> Value {
    let model = match result {
        Err(e) => {
            let mut v = json!({"error":e.code,"at":e.primary.start});
            if !e.related.is_empty() {
                v["related"] = json!(e.related.iter().map(|s| s.start).collect::<Vec<_>>())
            }
            if let Some(collision) = &e.collision {
                v["target"] = json!(collision.target);
                v["outputs"] = json!(collision.outputs);
            }
            return v;
        }
        Ok(m) => m,
    };
    let defs = &model.definitions;
    let mut atoms = vec![];
    let mut refs = vec![];
    let mut stack = vec![(&defs[0], defs[0].id.value.clone(), None::<Span>)];
    let mut budget = 1_000_000usize;
    while let Some((node, path, site)) = stack.pop() {
        if let Some(site) = site {
            refs.push(json!({"path":path,"target":node.id.value,"use":site.start,"declaration":node.id.span.start}));
        }
        if node.steps.is_empty() {
            atoms.push(path);
            continue;
        }
        for step in node.steps.iter().rev() {
            if step.next.is_some() {
                return control_plan(model);
            }
            let (child, key, site) = match &step.action {
                Action::Inline(d) => (d.as_ref(), &d.id, None),
                Action::Use {
                    target,
                    key,
                    site,
                    outcomes: None,
                    ..
                } => (&defs[target.0], key, Some(site)),
                _ => return control_plan(model),
            };
            let size = path.len() + key.value.len() + 1;
            if size > budget {
                return json!({"projection_error":"path budget exceeded"});
            }
            budget -= size;
            let sub = format!("{path}/{}", key.value);
            stack.push((child, sub, site.copied()));
        }
    }
    json!({"root":defs[0].id.value,"definitions":defs.iter().map(|d|&d.id.value).collect::<Vec<_>>(),"atoms":atoms,"references":refs})
}

/// Private query projection. A stale revision or nonexistent path has no result.
pub fn boundary(model: &Model, revision: &str, path: &str) -> Option<Value> {
    let b = model.boundary(revision, path)?;
    let scoped = |n: &flo_core::ScopedName| json!({"scope":n.scope,"name":n.name});
    let roles = |associations: &[flo_core::Association]| {
        associations
            .iter()
            .map(|a| {
                json!({
                "role":a.role,"item":scoped(&a.item),"binding":a.binding.map(|s|s.start)
                })
            })
            .collect::<Vec<_>>()
    };
    Some(json!({
    "revision":revision,"path":path,"results":b.definition.results.iter().map(|t|&t.value).collect::<Vec<_>>(),"definition":b.definition.id.value,"declaration":b.definition.id.span.start,
    "start":b.start.as_ref().map(scoped),"end":b.end.as_ref().map(scoped),
    "unit_of_analysis":b.unit.as_ref().map(scoped),
    "inputs":roles(&b.inputs),"outputs":roles(&b.outputs)
    }))
}

/// Preserve all alternatives once per declaration, independently of a trace.
/// References point into the file table and never expand the called body.
pub fn control_plan(model: &Model) -> Value {
    use flo_core::{Definition, Exit, Outcome, Transfer};
    fn transfer(t: Option<&Transfer>) -> Value {
        let Some(t) = t else {
            return json!({"kind":"continue"});
        };
        let (kind, label) = match &t.exit {
            Exit::Repeat => ("repeat", None),
            Exit::Return(label) => ("return", Some(&label.value)),
            Exit::Unknown => ("unknown", None),
            Exit::Blocked => ("blocked", None),
        };
        json!({"kind":kind,"result":label,"rework":t.rework,"owner":t.owner.start,"at":t.span.start})
    }
    fn alternatives(routes: &[Outcome]) -> Vec<Value> {
        routes.iter().map(|o|json!({
 "label":o.label.value,"steps":sequence(&o.steps),"exit":transfer(o.transfer.as_ref())
 })).collect()
    }
    fn sequence(steps: &[flo_core::Step]) -> Vec<Value> {
        steps.iter().map(|s|{
 let mut v=match &s.action{
 Action::Inline(d)=>definition(d),
 Action::Use{target,site,outcomes,bindings,..}=>json!({
 "kind":"use","target":target.0,"site":site.start,
 "bindings":bindings.iter().map(|b|json!([b.role.value,b.caller.value])).collect::<Vec<_>>(),
 "handlers":outcomes.as_deref().map(alternatives)
 }),
 Action::Each{stage,steps,..}=>json!({
 "kind":"for_each","source":stage.source.value,"as":stage.member.as_ref().map(|t|&t.value),
 "mode":stage.mode.label(),"order":stage.order.map(|o|o.label()),"policy":"all",
 "steps":sequence(steps),
 "collect":stage.collect.iter().map(|b|(&b.role.value,&b.caller.value)).collect::<std::collections::BTreeMap<_,_>>(),
 "requirements":stage.receipt_checks.iter().map(|id|json!({"id":id.value,"selection_order":"receipt"})).collect::<Vec<_>>()
 }),
 Action::Decision{outcomes,inputs,..}=>json!({"kind":"decision","inputs":inputs.iter().map(|i|&i.value).collect::<Vec<_>>(),"outcomes":alternatives(outcomes)}),
 Action::Queue{..}=>json!({"kind":"queue"}),
 Action::Parallel{arms,join,..}=>json!({"kind":"parallel","arms":arms.iter().map(|a|sequence(a)).collect::<Vec<_>>(),"join":join.as_ref().map(|t|&t.value),"policy":"all"}),
 };
 v["key"]=json!(s.action.key().value);
 v["next"]=transfer(s.next.as_ref());v
 }).collect()
    }
    fn definition(d: &Definition) -> Value {
        json!({"kind":"process","id":d.id.value,"at":d.id.span.start,"results":d.results.iter().map(|r|&r.value).collect::<Vec<_>>(),"steps":sequence(&d.steps)})
    }
    json!({"revision":model.revision,"definitions":model.definitions.iter().map(definition).collect::<Vec<_>>()})
}
