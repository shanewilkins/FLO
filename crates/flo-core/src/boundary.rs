//! Resolve one requested use without enumerating the shared definition graph.
use super::{Action, Binding, Definition, Model, Segment, Span, Text, UseId, UsePath};

/// Lexical identity within a snapshot. No run or visit is implied.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ScopedName {
    pub revision: super::RevisionId,
    pub scope: String,
    pub name: String,
}
#[derive(Debug)]
pub struct Association {
    pub role: String,
    pub caller: String,
    pub item: ScopedName,
    pub binding: Option<Span>,
}
#[derive(Debug)]
pub struct Boundary<'a> {
    pub revision: super::RevisionId,
    pub path: String,
    pub declaration: String,
    pub attachment: Option<&'a super::Criteria>,
    pub definition: &'a Definition,
    pub start: Option<ScopedName>,
    pub end: Option<ScopedName>,
    pub unit: Option<ScopedName>,
    pub inputs: Vec<Association>,
    pub outputs: Vec<Association>,
}
impl Model {
    pub fn boundary(&self, revision: &str, path: &str) -> Option<Boundary<'_>> {
        let (boundary, leaf) = self.subject(revision, path)?;
        leaf.is_none().then_some(boundary)
    }
    /// A terminal queue, stage or decision has an owning process but no process boundary.
    pub fn subject(
        &self,
        revision: &str,
        path: &str,
    ) -> Option<(Boundary<'_>, Option<&super::Step>)> {
        self.resolve_path(&super::RevisionId::new(revision).ok()?, &path.parse().ok()?)
    }
    pub fn resolve_use(&self, id: &UseId) -> Option<(Boundary<'_>, Option<&super::Step>)> {
        self.resolve_path(&id.revision, &id.path)
    }
    pub fn resolve_path(
        &self,
        revision: &super::RevisionId,
        path: &UsePath,
    ) -> Option<(Boundary<'_>, Option<&super::Step>)> {
        if self.revision.as_ref() != Some(revision) {
            return None;
        }
        let mut keys = path.segments().iter().peekable();
        let root = self.definitions.first()?;
        if !matches!(keys.next()?,Segment::Key(k) if *k==root.id.value) {
            return None;
        }
        let mut current = Boundary::open(revision, root.id.value.clone(), root, None, &[], false);
        while let Some(key) = keys.next() {
            let mut steps = &current.definition.steps;
            let mut child_path = current.path.clone();
            let mut segment = key;
            let mut member_scope = None;
            let (def, bindings, inline, attachment) = loop {
                let key = segment.to_string();
                let step = steps.iter().find(|s| s.action.key().value == key)?;
                let action = &step.action;
                child_path.push('/');
                child_path.push_str(&key);
                // A use can be queried directly or through one of its caller-side handlers.
                match action {
                    Action::Inline(d) => break (d.as_ref(), &[][..], true, None),
                    Action::Use {
                        target, bindings, ..
                    } if !matches!(keys.peek(), Some(Segment::Result(_))) => {
                        break (
                            &self.definitions[target.0],
                            bindings.as_slice(),
                            false,
                            Some(step.criteria.as_ref()),
                        );
                    }
                    Action::Each { .. }
                    | Action::Decision { .. }
                    | Action::Queue { .. }
                    | Action::Parallel { .. }
                        if keys.peek().is_none() =>
                    {
                        current.attachment = None;
                        return Some((current, Some(step)));
                    }
                    _ => {}
                }
                if let Action::Each { steps: body, .. } = action {
                    member_scope = Some(child_path.clone());
                    steps = body;
                    segment = keys.next()?;
                    continue;
                }
                let branch = keys.next()?;
                steps = match (action, branch) {
                    (Action::Decision { outcomes, .. }, Segment::Case(label))
                    | (
                        Action::Use {
                            outcomes: Some(outcomes),
                            ..
                        },
                        Segment::Result(label),
                    ) => &outcomes.iter().find(|o| o.label.value == *label)?.steps,
                    (Action::Parallel { arms, .. }, Segment::Arm(n)) => {
                        arms.get(n.get() as usize - 1)?
                    }
                    _ => return None,
                };
                child_path.push('/');
                child_path.push_str(&branch.to_string());
                segment = keys.next()?;
            };
            let mut child = Boundary::open(
                revision,
                child_path,
                def,
                Some(&current),
                bindings,
                inline && member_scope.is_none(),
            );
            if inline {
                child.declaration = format!(
                    "{}{}",
                    current.declaration,
                    &child.path[current.path.len()..]
                );
            }
            child.attachment = attachment;
            if let Some(scope) = member_scope {
                for a in child.inputs.iter_mut().chain(&mut child.outputs) {
                    let name = bindings
                        .iter()
                        .find(|b| b.role.value == a.role)
                        .map_or(&a.role, |b| &b.caller.value);
                    a.item = ScopedName {
                        revision: revision.clone(),
                        scope: scope.clone(),
                        name: name.clone(),
                    };
                }
                if let Some(unit) = &def.interface.unit
                    && let Some(a) = child
                        .inputs
                        .iter()
                        .chain(&child.outputs)
                        .find(|a| a.role == unit.value)
                {
                    child.unit = Some(a.item.clone());
                }
            }
            current = child;
        }
        Some((current, None))
    }
}
impl<'a> Boundary<'a> {
    fn open(
        revision: &super::RevisionId,
        path: String,
        definition: &'a Definition,
        parent: Option<&Self>,
        bindings: &[Binding],
        inline: bool,
    ) -> Self {
        let interface = &definition.interface;
        let local = |name: &str| ScopedName {
            revision: revision.clone(),
            scope: path.clone(),
            name: name.into(),
        };
        let event = |id: &Text, outer: Option<&ScopedName>| {
            outer
                .filter(|v| inline && v.name == id.value)
                .cloned()
                .unwrap_or_else(|| local(&id.value))
        };
        let start = interface
            .start
            .as_ref()
            .map(|id| event(id, parent.and_then(|p| p.start.as_ref())));
        let end = interface
            .end
            .as_ref()
            .map(|id| event(id, parent.and_then(|p| p.end.as_ref())));
        let associate = |role: &Text| {
            let b = bindings.iter().find(|b| b.role.value == role.value);
            let name = &b.map_or(role, |b| &b.caller).value;
            let item = match parent {
                None => local(name),
                Some(p) => p
                    .inputs
                    .iter()
                    .chain(&p.outputs)
                    .find(|a| a.role == *name)
                    .map(|a| a.item.clone())
                    .unwrap_or_else(|| ScopedName {
                        revision: revision.clone(),
                        scope: p.path.clone(),
                        name: name.clone(),
                    }),
            };
            Association {
                role: role.value.clone(),
                caller: name.clone(),
                item,
                binding: b.map(|b| b.role.span),
            }
        };
        let inputs: Vec<_> = interface.inputs.iter().map(associate).collect();
        let outputs: Vec<_> = interface.outputs.iter().map(associate).collect();
        let unit = interface.unit.as_ref().map(|t| {
            inputs
                .iter()
                .chain(&outputs)
                .find(|a| a.role == t.value)
                .map(|a| a.item.clone())
                .unwrap_or_else(|| local(&t.value))
        });
        Self {
            revision: revision.clone(),
            path,
            declaration: definition.id.value.clone(),
            attachment: None,
            definition,
            start,
            end,
            unit,
            inputs,
            outputs,
        }
    }
}
