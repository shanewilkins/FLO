//! A history describes a single run. Parent links, never row order, identify
//! the enclosing visit. Pass numbers are local to the enclosing process.
use flo_core::*;
use serde::{Deserialize, Serialize};
use std::collections::{HashMap, HashSet};

#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct History {
    pub revision: RevisionId,
    pub run: RunId,
    pub visits: Vec<Occurrence>,
}
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct Occurrence {
    pub id: VisitId,
    pub path: UsePath,
    pub parent: Option<VisitId>,
    pub pass: PassId,
    pub member: Option<MemberId>,
    pub roster: Option<Vec<MemberId>>,
    pub selection: Option<Vec<MemberId>>,
    pub receipt: Option<Vec<MemberId>>,
    pub finding: Option<String>,
    pub result: Option<String>,
    #[serde(default)]
    pub outputs: Vec<CollectedOutput>,
}

#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct CollectedOutput {
    pub role: String,
    pub collection: String,
    pub produced: bool,
    pub observed: bool,
    pub identity: Option<ItemId>,
}

impl History {
    pub fn new(model: &Model, run: RunId) -> Result<Self, String> {
        Ok(Self {
            revision: model
                .revision
                .clone()
                .ok_or("history requires a revision")?,
            run,
            visits: vec![],
        })
    }
    pub fn validate(&self, model: &Model) -> Result<(), String> {
        if model.revision.as_ref() != Some(&self.revision) {
            return Err("stale history revision".into());
        }
        let mut index = HashMap::new();
        let mut slots = HashSet::new();
        let mut rosters = HashMap::new();
        for visit in &self.visits {
            if let Some(ids) = &visit.roster {
                let set: HashSet<_> = ids.iter().collect();
                if set.len() != ids.len() {
                    return Err("duplicate roster member".into());
                }
                for order in [&visit.receipt, &visit.selection].into_iter().flatten() {
                    if order.len() != set.len() || order.iter().collect::<HashSet<_>>() != set {
                        return Err("order differs from roster".into());
                    }
                }
                rosters.insert(&visit.id, set);
            } else if visit.selection.is_some() || visit.receipt.is_some() {
                return Err("order without stage roster".into());
            }
            if index.insert(&visit.id, visit).is_some() {
                return Err(format!("duplicate visit {}", visit.id));
            }
            if !slots.insert((&visit.parent, &visit.path, visit.pass, &visit.member)) {
                return Err(format!("duplicate occurrence {}", visit.id));
            }
        }
        for v in &self.visits {
            let (boundary, leaf) = model
                .resolve_path(&self.revision, &v.path)
                .ok_or_else(|| format!("unknown use {}", v.path))?;
            let parent = v
                .parent
                .as_ref()
                .map(|id| {
                    index
                        .get(id)
                        .copied()
                        .ok_or_else(|| format!("unknown enclosing visit {id}"))
                })
                .transpose()?;
            let action = leaf.map(|s| &s.action);
            if let Some(label) = &v.finding
                && !matches!(action,Some(Action::Decision{outcomes,..}) if outcomes.iter().any(|o|o.label.value==*label))
            {
                return Err(format!("invalid decision finding at {}", v.id));
            }
            if let Some(label) = &v.result
                && (leaf.is_some()
                    || !boundary
                        .definition
                        .results
                        .iter()
                        .any(|r| r.value == *label))
            {
                return Err(format!("invalid returned result at {}", v.id));
            }
            if v.roster.is_some()
                && (v.member.is_some() || !matches!(action, Some(Action::Each { .. })))
            {
                return Err("roster outside stage".into());
            }
            if !v.outputs.is_empty() && v.member.is_none() {
                return Err("collection output outside member".into());
            }
            if let Some(member) = &v.member {
                let Some(Action::Each { stage, .. }) = action else {
                    return Err("member outside a stage".into());
                };
                let p = parent.ok_or("member without enclosing stage")?;
                if p.path != v.path
                    || p.member.is_some()
                    || p.pass != v.pass
                    || rosters.get(&p.id).is_some_and(|ids| !ids.contains(member))
                {
                    return Err(format!("invalid member visit {}", v.id));
                }
                let mut roles = HashSet::new();
                for output in &v.outputs {
                    let bound = stage
                        .member
                        .as_ref()
                        .is_some_and(|alias| alias.value == output.role);
                    if !roles.insert(&output.role)
                        || !stage.collect.iter().any(|link| {
                            link.role.value == output.role && link.caller.value == output.collection
                        })
                        || output.observed && output.identity.is_none()
                        || !output.produced && output.identity.is_some()
                        || bound
                            && output
                                .identity
                                .as_ref()
                                .is_some_and(|id| id.as_str() != member.as_str())
                    {
                        return Err(format!("invalid collection output at {}", v.id));
                    }
                }
                continue;
            }
            if v.path.parent().as_ref() != parent.map(|p| &p.path) {
                return Err(format!("incorrect enclosing visit {}", v.id));
            }
            if let Some(p) = parent {
                let branch = v.path.segments().get(p.path.segments().len());
                if matches!(branch,Some(Segment::Case(label)) if p.finding.as_ref().is_some_and(|f|f!=label))
                    || matches!(branch,Some(Segment::Result(label)) if p.result.as_ref().is_some_and(|r|r!=label))
                {
                    return Err(format!("inconsistent outcome at {}", v.id));
                }
                let (_, owner) = model
                    .resolve_path(&self.revision, &p.path)
                    .ok_or("unknown owner")?;
                if matches!(owner.map(|s| &s.action), Some(Action::Each { .. }))
                    && p.member.is_none()
                {
                    return Err("missing member visit".into());
                }
                if owner.is_some() && v.pass != p.pass {
                    return Err("inconsistent enclosing pass".into());
                }
            } else if v.pass != PassId::FIRST {
                return Err("root must start at pass one".into());
            }
        }
        Ok(())
    }
}

// The bounded witness produces local IDs. Imported histories supply their own.
pub(super) struct Recorder {
    pub history: History,
    stack: Vec<(usize, PassId)>,
}
impl Recorder {
    pub fn new(history: History) -> Self {
        Self {
            history,
            stack: vec![],
        }
    }
    pub fn enter(&mut self, path: &str, member: Option<MemberId>) -> Result<VisitId, String> {
        let id = VisitId::new(format!("v{}", self.history.visits.len() + 1))?;
        let pass = self.stack.last().map_or(PassId::FIRST, |p| p.1);
        self.history.visits.push(Occurrence {
            id: id.clone(),
            path: path.parse()?,
            parent: self
                .stack
                .last()
                .map(|p| self.history.visits[p.0].id.clone()),
            pass,
            member,
            roster: None,
            selection: None,
            receipt: None,
            finding: None,
            result: None,
            outputs: vec![],
        });
        self.stack.push((self.history.visits.len() - 1, pass));
        Ok(id)
    }
    pub fn leave(&mut self) {
        self.stack.pop().expect("balanced visits");
    }
    pub fn pass(&mut self, pass: PassId) {
        self.stack.last_mut().expect("process visit").1 = pass
    }
    pub fn current(&self) -> &VisitId {
        &self.history.visits[self.stack.last().expect("active visit").0].id
    }
    pub fn active(&mut self) -> &mut Occurrence {
        &mut self.history.visits[self.stack.last().expect("active visit").0]
    }
}

/// Attach records by visit ID within a validated run. Evidence cannot rename
/// the visit, change the enclosing member or silently override its revision.
pub fn check_history(
    model: &Model,
    history: &History,
    evidence: &[serde_json::Value],
) -> Result<Vec<serde_json::Value>, String> {
    use serde_json::json;
    history.validate(model)?;
    let visits: HashMap<_, _> = history.visits.iter().map(|v| (v.id.as_str(), v)).collect();
    let mut checked = HashSet::new();
    evidence
        .iter()
        .map(|record| {
            let key = record["visit"].as_str().ok_or("missing visit ID")?;
            let v = visits
                .get(key)
                .ok_or_else(|| format!("unknown visit {key}"))?;
            if !checked.insert(key) {
                return Err(format!("duplicate evidence for visit {key}"));
            }
            if v.member.is_some() {
                return Err("attach evidence to a member's work or its stage".into());
            }
            let mut input = record.clone();
            for (field, expected) in [
                ("revision", json!(history.revision)),
                ("run", json!(history.run)),
                ("path", json!(v.path.to_string())),
            ] {
                if input.get(field).is_some_and(|actual| actual != &expected) {
                    return Err(format!("mismatched {field} for visit {key}"));
                }
                input[field] = expected;
            }
            for (field, known) in [("receipt", &v.receipt), ("selection", &v.selection)] {
                if let Some(ids) = known {
                    let expected = json!(ids);
                    if input.get(field).is_some_and(|value| value != &expected) {
                        return Err(format!("mismatched {field} for visit {key}"));
                    }
                    input[field] = expected;
                }
                if let (Some(roster), Some(provided)) = (&v.roster, input.get(field)) {
                    let ids: Vec<MemberId> =
                        serde_json::from_value(provided.clone()).map_err(|e| e.to_string())?;
                    if ids.len() != roster.len()
                        || ids.iter().collect::<HashSet<_>>()
                            != roster.iter().collect::<HashSet<_>>()
                    {
                        return Err(format!("invalid {field} for visit {key}"));
                    }
                }
            }
            let mut report = crate::check(model, input)?;
            report["occurrence"] = json!(v);
            Ok(report)
        })
        .collect()
}
