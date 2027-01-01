//! Resolve one requested use without enumerating the shared definition graph.
use super::{Action, Binding, Definition, Model, Span, Text};

/// Lexical identity within a snapshot. No run or visit is implied.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ScopedName {
    pub revision: String,
    pub scope: String,
    pub name: String,
}
#[derive(Debug)]
pub struct Association {
    pub role: String,
    pub item: ScopedName,
    pub binding: Option<Span>,
}
#[derive(Debug)]
pub struct Boundary<'a> {
    pub revision: String,
    pub path: String,
    pub definition: &'a Definition,
    pub start: Option<ScopedName>,
    pub end: Option<ScopedName>,
    pub unit: Option<ScopedName>,
    pub inputs: Vec<Association>,
    pub outputs: Vec<Association>,
}
impl Model {
    pub fn boundary(&self, revision: &str, path: &str) -> Option<Boundary<'_>> {
        if self.revision.as_deref() != Some(revision) {
            return None;
        }
        let mut keys = path.split('/');
        let root = self.definitions.first()?;
        if keys.next()? != root.id.value {
            return None;
        }
        let mut current = Boundary::open(revision, root.id.value.clone(), root, None, &[], false);
        while let Some(key) = keys.next() {
            let mut steps = &current.definition.steps;
            let mut child_path = current.path.clone();
            let mut segment = key;
            let mut member_scope = None;
            let (def, bindings, inline) = loop {
                let action = &steps
                    .iter()
                    .find(|s| s.action.key().value == segment)?
                    .action;
                child_path.push('/');
                child_path.push_str(segment);
                // A use can be queried directly or through one of its caller-side handlers.
                match action {
                    Action::Inline(d) => break (d.as_ref(), &[][..], true),
                    Action::Use {
                        target, bindings, ..
                    } if !keys
                        .clone()
                        .next()
                        .is_some_and(|k| k.starts_with("@result:")) =>
                    {
                        break (&self.definitions[target.0], bindings.as_slice(), false);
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
                steps = match action {
                    Action::Decision { outcomes, .. }
                    | Action::Use {
                        outcomes: Some(outcomes),
                        ..
                    } => {
                        let prefix = if matches!(action, Action::Decision { .. }) {
                            "@case:"
                        } else {
                            "@result:"
                        };
                        let label = branch.strip_prefix(prefix)?;
                        &outcomes.iter().find(|o| o.label.value == label)?.steps
                    }
                    Action::Parallel { arms, .. } => {
                        let index = branch.strip_prefix("@arm:")?.parse::<usize>().ok()?;
                        if branch != format!("@arm:{index}") {
                            return None;
                        }
                        arms.get(index.checked_sub(1)?)?
                    }
                    _ => return None,
                };
                child_path.push('/');
                child_path.push_str(branch);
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
            if let Some(scope) = member_scope {
                for a in child.inputs.iter_mut().chain(&mut child.outputs) {
                    let name = bindings
                        .iter()
                        .find(|b| b.role.value == a.role)
                        .map_or(&a.role, |b| &b.caller.value);
                    a.item = ScopedName {
                        revision: revision.into(),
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
        Some(current)
    }
}
impl<'a> Boundary<'a> {
    fn open(
        revision: &str,
        path: String,
        definition: &'a Definition,
        parent: Option<&Self>,
        bindings: &[Binding],
        inline: bool,
    ) -> Self {
        let interface = &definition.interface;
        let local = |name: &str| ScopedName {
            revision: revision.into(),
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
                        revision: revision.into(),
                        scope: p.path.clone(),
                        name: name.clone(),
                    }),
            };
            Association {
                role: role.value.clone(),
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
            revision: revision.into(),
            path,
            definition,
            start,
            end,
            unit,
            inputs,
            outputs,
        }
    }
}
