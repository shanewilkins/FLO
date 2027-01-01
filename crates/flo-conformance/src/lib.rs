//! Checks and bounded witnesses over compiled semantics. No parser dependency.
mod evidence;
mod trace;
pub use evidence::check;
use flo_core::Model;
use serde_json::{Value, json};
pub use trace::{MemberInput, StageInputs, StageVisit, trace, trace_collections, trace_run};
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

mod history;
pub use history::{CollectedOutput, History, Occurrence, check_history};
