//! Bounded witness for a set of findings. Parallel arms have independent
//! event lists, so presentation order never becomes a precedence edge.
use crate::history::{History, Recorder};
use flo_core::*;
use serde_json::{Value, json};
use std::collections::{HashMap, HashSet, VecDeque};
mod members;
pub use members::{MemberInput, StageInputs, StageVisit};

enum Flow<'a> {
    Continue,
    Return(&'a str),
    Repeat,
    Stop(&'static str),
}
impl Flow<'_> {
    fn status(&self) -> &str {
        match self {
            Self::Continue | Self::Return(_) => "complete",
            Self::Repeat => "repeat",
            Self::Stop(why) => why,
        }
    }
}
struct Witness<'a, 'h> {
    records: &'h mut Recorder,
    model: &'a Model,
    findings: HashMap<String, VecDeque<String>>,
    stages: StageInputs,
    produced: HashSet<String>,
    rosters: HashMap<String, Vec<String>>,
    remaining: usize,
}
/// Findings are consumed per qualified decision path, including repeated passes.
pub fn trace(model: &Model, findings: &[(&str, Vec<&str>)], limit: usize) -> Result<Value, String> {
    trace_collections(model, findings, StageInputs::default(), limit)
}
pub fn trace_collections(
    model: &Model,
    findings: &[(&str, Vec<&str>)],
    stages: StageInputs,
    limit: usize,
) -> Result<Value, String> {
    trace_run(model, RunId::new("witness")?, findings, stages, limit)
}
pub fn trace_run(
    model: &Model,
    run: RunId,
    findings: &[(&str, Vec<&str>)],
    stages: StageInputs,
    limit: usize,
) -> Result<Value, String> {
    let mut recorder = Recorder::new(History::new(model, run)?);
    let mut w = Witness {
        records: &mut recorder,
        stages,
        produced: HashSet::new(),
        rosters: HashMap::new(),
        model,
        findings: HashMap::new(),
        remaining: limit.min(10_000),
    };
    for (path, labels) in findings {
        if w.findings
            .insert(
                (*path).into(),
                labels.iter().map(|s| (*s).to_string()).collect(),
            )
            .is_some()
        {
            return Err(format!("duplicate finding stream: {path}"));
        }
    }
    let root = &model.definitions[0];
    let mut events = vec![];
    w.records.enter(&root.id.value, None)?;
    let flow = w.process(root, &root.id.value, &mut events, 0, &[])?;
    w.records.leave();
    recorder.history.validate(model)?;
    let result = if let Flow::Return(t) = flow {
        Some(t)
    } else {
        None
    };
    Ok(
        json!({"history":recorder.history,"revision":model.revision,"status":flow.status(),"result":result,"events":events}),
    )
}
type Run<'a> = Result<Flow<'a>, String>;
fn transfer<'a>(next: Option<&'a Transfer>, owner: &str, events: &mut Vec<Value>) -> Flow<'a> {
    let Some(t) = next else { return Flow::Continue };
    let (kind, flow) = match &t.exit {
        Exit::Repeat => ("repeat", Flow::Repeat),
        Exit::Return(label) => ("return", Flow::Return(label.value.as_str())),
        Exit::Unknown => ("unknown", Flow::Stop("unknown")),
        Exit::Blocked => ("blocked", Flow::Stop("blocked")),
    };
    let mut event = json!({"kind":kind,"path":owner,"at":t.span.start,"rework":t.rework});
    if let Flow::Return(label) = flow {
        event["result"] = json!(label)
    }
    events.push(event);
    flow
}
impl<'a> Witness<'a, '_> {
    // Only outputs exposed on completion cross a process boundary.
    fn process(
        &mut self,
        def: &'a Definition,
        path: &str,
        events: &mut Vec<Value>,
        depth: usize,
        bindings: &[Binding],
    ) -> Run<'a> {
        let caller = |t: &Text| {
            bindings
                .iter()
                .find(|b| b.role.value == t.value)
                .map_or_else(|| t.value.clone(), |b| b.caller.value.clone())
        };
        let outer = std::mem::take(&mut self.produced);
        let mut rosters = std::mem::take(&mut self.rosters);
        for input in &def.interface.inputs {
            if let Some(ids) = rosters.get(&caller(input)) {
                self.rosters.insert(input.value.clone(), ids.clone());
            }
        }
        let state = self.run_process(def, path, events, depth);
        if let Ok(Flow::Return(label)) = &state {
            self.records.active().result = Some((*label).into())
        }
        self.produced = outer;
        if matches!(state, Ok(Flow::Continue | Flow::Return(_))) {
            for output in &def.interface.outputs {
                let key = caller(output);
                if let Some(ids) = self.rosters.get(&output.value) {
                    rosters.insert(key.clone(), ids.clone());
                }
                self.produced.insert(key);
            }
        }
        self.rosters = rosters;
        state
    }
    fn run_process(
        &mut self,
        def: &'a Definition,
        path: &str,
        events: &mut Vec<Value>,
        depth: usize,
    ) -> Run<'a> {
        if depth > 64 {
            return Ok(Flow::Stop("limit"));
        }
        if def.steps.is_empty() {
            events.push(json!({"kind":"atom","visit":self.records.current(),"path":path}));
            return Ok(Flow::Continue);
        }
        let mut pass = PassId::FIRST;
        loop {
            self.records.pass(pass);
            match self.sequence(&def.steps, path, path, events, depth + 1)? {
                Flow::Repeat => {
                    pass = pass.next().ok_or("pass limit")?;
                    self.produced.clear();
                    self.rosters.retain(|name, _| {
                        def.interface
                            .inputs
                            .iter()
                            .chain(&def.interface.outputs)
                            .any(|t| t.value == *name)
                    });
                    continue;
                }
                other => return Ok(other),
            }
        }
    }
    fn route(
        &mut self,
        routes: &'a [Outcome],
        label: &str,
        owner: &str,
        path: &str,
        events: &mut Vec<Value>,
        depth: usize,
    ) -> Run<'a> {
        let route = routes
            .iter()
            .find(|o| o.label.value == label)
            .ok_or_else(|| format!("unknown outcome {label} at {path}"))?;
        if route.transfer.is_some() {
            return Ok(transfer(route.transfer.as_ref(), owner, events));
        }
        self.sequence(&route.steps, owner, path, events, depth + 1)
    }
    fn sequence(
        &mut self,
        steps: &'a [Step],
        owner: &str,
        prefix: &str,
        events: &mut Vec<Value>,
        depth: usize,
    ) -> Run<'a> {
        if depth > 64 {
            return Ok(Flow::Stop("limit"));
        }
        for s in steps {
            if self.remaining == 0 {
                return Ok(Flow::Stop("limit"));
            }
            self.remaining -= 1;
            let path = format!("{prefix}/{}", s.action.key().value);
            self.records.enter(&path, None)?;
            let flow = self.step(s, owner, &path, events, depth)?;
            self.records.leave();
            if !matches!(flow, Flow::Continue) {
                return Ok(flow);
            }
            let next = transfer(s.next.as_ref(), owner, events);
            if !matches!(next, Flow::Continue) {
                return Ok(next);
            }
        }
        Ok(Flow::Continue)
    }
    fn step(
        &mut self,
        s: &'a Step,
        owner: &str,
        path: &str,
        events: &mut Vec<Value>,
        depth: usize,
    ) -> Run<'a> {
        let flow = match &s.action {
            Action::Each { stage, steps, .. } => {
                self.members(stage, steps, owner, path, events, depth)?
            }
            Action::Inline(child) => match self.process(child, path, events, depth, &[])? {
                Flow::Stop(reason) => Flow::Stop(reason),
                _ => Flow::Continue,
            },
            Action::Use {
                target,
                outcomes,
                bindings,
                ..
            } => {
                let child = &self.model.definitions[target.0];
                let state = self.process(child, path, events, depth, bindings)?;
                match state {
                    Flow::Return(label) => {
                        if let Some(routes) = outcomes {
                            self.route(
                                routes,
                                label,
                                owner,
                                &format!("{path}/@result:{label}"),
                                events,
                                depth,
                            )?
                        } else {
                            Flow::Continue
                        }
                    }
                    flow => flow,
                }
            }
            Action::Decision { outcomes, .. } => {
                let Some(label) = self.findings.get_mut(path).and_then(VecDeque::pop_front) else {
                    return Ok(Flow::Stop("awaiting_finding"));
                };
                self.records.active().finding = Some(label.clone());
                events.push(json!({"kind":"decision","visit":self.records.current(),"path":path,"finding":label}));
                self.route(
                    outcomes,
                    &label,
                    owner,
                    &format!("{path}/@case:{label}"),
                    events,
                    depth,
                )?
            }
            Action::Queue { .. } => {
                events.push(json!({"kind":"queue","visit":self.records.current(),"path":path}));
                Flow::Continue
            }
            Action::Parallel { arms, join, .. } => {
                let mut branches = vec![];
                let mut states = vec![];
                // Inputs are a snapshot at the split. No branch can observe
                // discoveries or outputs from a sibling before the join.
                let initial_rosters = std::mem::take(&mut self.rosters);
                let initial_outputs = std::mem::take(&mut self.produced);
                let mut outputs = HashSet::new();
                let mut deltas = Vec::new();
                for (i, arm) in arms.iter().enumerate() {
                    self.rosters = initial_rosters.clone();
                    self.produced = initial_outputs.clone();
                    let arm_path = format!("{path}/@arm:{}", i + 1);
                    let mut log = vec![];
                    let state = self.sequence(arm, owner, &arm_path, &mut log, depth + 1)?;
                    let status = state.status().to_string();
                    branches.push(json!({"path":arm_path,"status":status,"events":log}));
                    states.push(status);
                    outputs.extend(self.produced.drain());
                    let mut delta = std::collections::BTreeMap::new();
                    for name in initial_rosters.keys() {
                        if !self.rosters.contains_key(name) {
                            delta.insert(name.clone(), None);
                        }
                    }
                    for (name, mut ids) in self.rosters.drain() {
                        if initial_rosters.get(&name) != Some(&ids) {
                            ids.sort();
                            delta.insert(name, Some(ids));
                        }
                    }
                    deltas.push(delta);
                }
                self.rosters = initial_rosters;
                self.produced = initial_outputs;
                events.push(json!({"kind":"parallel","visit":self.records.current(),"path":path,"arms":branches}));
                if let Some(reason) = members::STOP_REASONS
                    .into_iter()
                    .find(|r| states.iter().any(|s| s == r))
                {
                    return Ok(Flow::Stop(reason));
                }
                let mut joined = std::collections::BTreeMap::new();
                for (name, change) in deltas.into_iter().flatten() {
                    if joined
                        .get(&name)
                        .is_some_and(|previous| previous != &change)
                    {
                        return Err(format!(
                            "inconsistent parallel rosters for {name} at {path}"
                        ));
                    }
                    joined.insert(name, change);
                }
                for (name, change) in joined {
                    if let Some(ids) = change {
                        self.rosters.insert(name, ids);
                    } else {
                        self.rosters.remove(&name);
                    }
                }
                self.produced.extend(outputs);
                events.push(
                        json!({"kind":"join","visit":self.records.current(),"path":path,"id":join.as_ref().map(|t|&t.value)}),
                    );
                Flow::Continue
            }
        };
        Ok(flow)
    }
}
