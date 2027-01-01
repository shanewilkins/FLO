//! Stage evidence is keyed by use path and occasion, never by row position.
use super::*;
use serde::Deserialize;
use std::collections::{BTreeMap, BTreeSet};

pub(super) const STOP_REASONS: [&str; 7] = [
    "limit",
    "blocked",
    "unknown",
    "awaiting_finding",
    "awaiting_roster",
    "awaiting_selection",
    "awaiting_receipt",
];
pub type StageInputs = BTreeMap<String, VecDeque<StageVisit>>;
#[derive(Default, Deserialize)]
#[serde(default, deny_unknown_fields)]
pub struct StageVisit {
    pub roster: Option<Vec<String>>,
    pub receipt: Option<Vec<String>>,
    pub selection: Option<Vec<String>>,
    pub members: BTreeMap<String, MemberInput>,
}
#[derive(Default, Deserialize)]
#[serde(default, deny_unknown_fields)]
pub struct MemberInput {
    pub findings: HashMap<String, VecDeque<String>>,
    pub outputs: BTreeMap<String, String>,
    pub stages: StageInputs,
}
fn permutation(roster: &[String], order: &[String]) -> bool {
    let names: BTreeSet<_> = order.iter().collect();
    names.len() == roster.len()
        && order.len() == roster.len()
        && roster.iter().all(|id| names.contains(id))
}
#[derive(Default)]
struct Collection {
    identities: BTreeSet<String>,
    unidentified: bool,
}
impl<'a> Witness<'a, '_> {
    fn roster(
        &self,
        stage: &CollectionStage,
        visit: &StageVisit,
    ) -> Result<Option<Vec<String>>, String> {
        let previous = self.rosters.get(&stage.source.value);
        let Some(roster) = visit.roster.as_ref().or(previous) else {
            return Ok(None);
        };
        if roster.iter().any(|id| id.trim().is_empty())
            || !permutation(roster, roster)
            || previous.is_some_and(|r| !permutation(r, roster))
        {
            return Err(format!(
                "invalid or inconsistent roster for {}",
                stage.source.value
            ));
        }
        for order in [&visit.receipt, &visit.selection].into_iter().flatten() {
            if !permutation(roster, order) {
                return Err("order must contain every member exactly once".into());
            }
        }
        let roster_ids: HashSet<_> = roster.iter().collect();
        if visit.members.keys().any(|id| !roster_ids.contains(id)) {
            return Err("member outside roster".into());
        }
        if stage.order == Some(Order::Receipt)
            && let (Some(r), Some(s)) = (&visit.receipt, &visit.selection)
            && r != s
        {
            return Err("selection contradicts declared receipt order".into());
        }
        Ok(Some(roster.clone()))
    }
    pub(super) fn members(
        &mut self,
        stage: &CollectionStage,
        steps: &'a [Step],
        owner: &str,
        path: &str,
        events: &mut Vec<Value>,
        depth: usize,
    ) -> Run<'a> {
        let mut visit = self
            .stages
            .get_mut(path)
            .and_then(VecDeque::pop_front)
            .unwrap_or_default();
        let mut event = json!({"kind":"for_each","visit":self.records.current(),"path":path,"source":stage.source.value,"mode":stage.mode.label(),"order":stage.order.map(Order::label)});
        let Some(roster) = self.roster(stage, &visit)? else {
            event["status"] = json!("awaiting_roster");
            events.push(event);
            return Ok(Flow::Stop("awaiting_roster"));
        };
        self.records.active().roster = Some(
            roster
                .iter()
                .cloned()
                .map(MemberId::new)
                .collect::<Result<_, _>>()?,
        );
        let identities = |order: &Vec<String>| {
            order
                .iter()
                .cloned()
                .map(MemberId::new)
                .collect::<Result<Vec<_>, _>>()
        };
        self.records.active().receipt = visit.receipt.as_ref().map(identities).transpose()?;
        event["roster"] = json!(roster);
        let size = roster.len();
        self.rosters
            .insert(stage.source.value.clone(), roster.clone());
        let selected = if stage.order == Some(Order::Receipt) {
            visit.receipt.as_ref()
        } else {
            visit.selection.as_ref()
        };
        if stage.mode == Mode::Sequential && size > 1 && selected.is_none() {
            let why = if stage.order == Some(Order::Receipt) {
                "awaiting_receipt"
            } else {
                "awaiting_selection"
            };
            event["status"] = json!(why);
            events.push(event);
            return Ok(Flow::Stop(why));
        }
        let order = selected.unwrap_or(&roster);
        if stage.mode == Mode::Sequential || selected.is_some() {
            self.records.active().selection = Some(identities(order)?);
            event["selection"] = json!(order)
        }
        let mut logs = BTreeMap::new();
        let mut associations = vec![];
        let mut collections: BTreeMap<&str, Collection> = BTreeMap::new();
        for b in &stage.collect {
            collections.entry(&b.caller.value).or_default();
        }
        let mut stops = vec![];
        for id in order {
            if self.remaining == 0 {
                stops.push("limit");
                break;
            }
            let input = visit.members.remove(id).unwrap_or_default();
            if let Some(unused) = input
                .outputs
                .keys()
                .find(|key| !stage.collect.iter().any(|b| b.role.value == **key))
            {
                return Err(format!("unrecognized collected output {id}/{unused}"));
            }
            let visit_id = self.records.enter(path, Some(MemberId::new(id.clone())?))?;
            let mut member = Witness {
                records: self.records,
                model: self.model,
                remaining: self.remaining,
                stages: input.stages,
                findings: input
                    .findings
                    .into_iter()
                    .map(|(suffix, v)| (format!("{path}/{suffix}"), v))
                    .collect(),
                produced: HashSet::new(),
                rosters: HashMap::new(),
            };
            let mut log = vec![];
            let state = member.sequence(steps, owner, path, &mut log, depth + 1)?;
            self.remaining = member.remaining;
            let mut record = json!({"visit":visit_id,"events":log,"status":state.status()});
            if let Some(alias) = &stage.member {
                record["binding"] = json!({alias.value.clone():id});
            }
            logs.insert(id, record);
            if let Flow::Stop(reason) = state {
                member.records.leave();
                stops.push(reason);
                if stage.mode == Mode::Sequential {
                    break;
                }
                continue;
            }
            for link in &stage.collect {
                let role = &link.role.value;
                let produced = member.produced.contains(role);
                let observed = input.outputs.get(role);
                if observed.is_some_and(|s| s.trim().is_empty())
                    || (!produced && observed.is_some())
                {
                    return Err(format!("inconsistent output identity for {id}/{role}"));
                }
                let bound = produced && stage.member.as_ref().is_some_and(|a| a.value == *role);
                if bound && observed.is_some_and(|value| value != id) {
                    return Err(format!("bound member identity changed for {id}/{role}"));
                }
                let identity = observed.or_else(|| bound.then_some(id));
                if produced {
                    let batch = collections.get_mut(link.caller.value.as_str()).unwrap();
                    if let Some(identity) = identity {
                        batch.identities.insert(identity.clone());
                    } else {
                        batch.unidentified = true
                    }
                }
                member
                    .records
                    .active()
                    .outputs
                    .push(crate::CollectedOutput {
                        role: role.clone(),
                        collection: link.caller.value.clone(),
                        produced,
                        observed: observed.is_some(),
                        identity: identity.cloned().map(ItemId::new).transpose()?,
                    });
                associations.push(json!({"visit":visit_id,"member":id,"output":role,"collection":link.caller.value,"produced":produced,"identity":identity,"observed":observed.is_some()}));
            }
            member.records.leave();
        }
        event["members"] = json!(logs);
        event["associations"] = json!(associations);
        if let Some(why) = STOP_REASONS.into_iter().find(|s| stops.contains(s)) {
            event["status"] = json!(why);
            events.push(event);
            return Ok(Flow::Stop(why));
        }
        let mut batches = BTreeMap::new();
        for (name, c) in collections {
            let ids: Vec<_> = c.identities.into_iter().collect();
            if !c.unidentified {
                self.rosters.insert(name.into(), ids.clone());
            } else {
                self.rosters.remove(name);
            }
            batches.insert(name, json!({"known":ids,"complete":!c.unidentified}));
        }
        event["collections"] = json!(batches);
        let finding = if size <= 1 {
            "Satisfied"
        } else {
            match (&visit.receipt, selected) {
                (Some(r), Some(s)) if r == s => "Satisfied",
                (Some(_), Some(_)) => "Violated",
                _ => "Unknown",
            }
        };
        event["checks"]=json!(stage.receipt_checks.iter().map(|r|json!({"id":r.value,"finding":finding,"receipt":visit.receipt,"selection":selected})).collect::<Vec<_>>());
        event["status"] = json!("complete");
        events.push(event);
        Ok(Flow::Continue)
    }
}
