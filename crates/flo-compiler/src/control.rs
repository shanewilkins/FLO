//! Shape and bind structured blocks without turning them into jump edges.
use super::*;
pub(super) struct Route {
    label: Text,
    body: Vec<Syntax>,
    exit: Option<Pending>,
}
pub(super) struct Pending {
    exit: Exit,
    span: Span,
    rework: bool,
}
impl Pending {
    fn resolve(
        self,
        owner: Span,
        fence: Option<&'static str>,
        results: &mut Vec<Text>,
    ) -> Result<Transfer> {
        if let Some(code) = fence
            && matches!(self.exit, Exit::Return(_) | Exit::Repeat)
        {
            return Err(Error::new(code, self.span).related(owner));
        }
        if let Exit::Return(t) = &self.exit
            && !results.iter().any(|r| r.value == t.value)
        {
            results.push(t.clone())
        }
        Ok(Transfer {
            exit: self.exit,
            span: self.span,
            rework: self.rework,
            owner,
        })
    }
}
pub(super) fn transfer(n: &Node, direct: bool) -> Result<Pending> {
    let mut rework = false;
    let exit = match n.key() {
        Some("unknown") if !direct => Exit::Unknown,
        Some("blocked") if !direct => Exit::Blocked,
        _ => {
            let mut exit = None;
            for (k, v) in n.mapping()? {
                if k.key() == Some("rework") && v.mapping()?.is_empty() {
                    rework = true;
                    continue;
                }
                if exit.is_some() {
                    return Err(Error::form(k.span));
                }
                exit = Some(match k.key() {
                    Some("return") => Exit::Return(v.identifier()?),
                    Some("repeat") if matches!(v.kind, Kind::True) => Exit::Repeat,
                    _ => return Err(Error::form(k.span)),
                });
            }
            exit.ok_or_else(|| Error::form(n.span))?
        }
    };
    Ok(Pending {
        exit,
        span: n.span,
        rework,
    })
}
pub(super) fn routes(n: &Node, handler: bool) -> Result<Vec<Route>> {
    let mut routes = vec![];
    for (k, v) in n.mapping()? {
        let label = k.identifier()?;
        if handler && label.value == "default" {
            return Err(Error::form(k.span));
        }
        let (body, exit) = if let Kind::List(l) = &v.kind {
            (
                l.iter()
                    .map(|n| shape(n, false, true))
                    .collect::<Result<_>>()?,
                None,
            )
        } else {
            (vec![], Some(transfer(v, true)?))
        };
        routes.push(Route { label, body, exit });
    }
    if routes.is_empty() {
        return Err(Error::form(n.span));
    }
    Ok(routes)
}
pub(super) fn branches(n: &Node) -> Result<Vec<Vec<Syntax>>> {
    let mut arms = vec![];
    for arm in n.list()? {
        let fields = arm.fields(&["steps"])?;
        let steps = fields.get("steps").ok_or_else(|| Error::form(arm.span))?;
        let l = steps.list()?;
        if l.is_empty() {
            return Err(Error::form(steps.span));
        }
        arms.push(
            l.iter()
                .map(|s| shape(s, false, true))
                .collect::<Result<_>>()?,
        );
    }
    if arms.len() < 2 {
        return Err(Error::form(n.span));
    }
    Ok(arms)
}

pub(super) fn bind(node: Syntax, index: &Index, edges: &mut Vec<Edge>) -> Result<Definition> {
    let mut results = vec![];
    let steps = Body {
        index,
        edges,
        owner: node.key.span,
        results: &mut results,
    }
    .sequence(node.steps, None)?;
    Ok(Definition {
        interface: node.interface,
        id: node.key,
        name: node.name,
        span: node.span,
        steps,
        results,
    })
}
struct Body<'a> {
    index: &'a Index,
    edges: &'a mut Vec<Edge>,
    owner: Span,
    results: &'a mut Vec<Text>,
}
impl Body<'_> {
    fn outcomes(&mut self, routes: Vec<Route>, arm: Option<&'static str>) -> Result<Vec<Outcome>> {
        routes
            .into_iter()
            .map(|r| {
                Ok(Outcome {
                    label: r.label,
                    steps: self.sequence(r.body, arm)?,
                    transfer: r
                        .exit
                        .map(|t| t.resolve(self.owner, arm, self.results))
                        .transpose()?,
                })
            })
            .collect()
    }
    fn sequence(&mut self, nodes: Vec<Syntax>, arm: Option<&'static str>) -> Result<Vec<Step>> {
        let mut seen = HashMap::new();
        let mut steps = vec![];
        let mut ordinal = 0;
        for mut n in nodes {
            if n.tag == "for_each" {
                ordinal += 1;
                if n.key.value.is_empty() {
                    n.key.value = format!("@each[{ordinal}]");
                }
            }
            if let Some(first) = seen.insert(n.key.value.clone(), n.key.span) {
                return Err(Error::new("DUP_USE", n.key.span).related(first));
            }
            let next = n.next.take();
            let criteria = if n.tag == "process" {
                Box::default()
            } else {
                Box::new(std::mem::take(&mut n.interface.criteria))
            };
            let action = match n.tag {
                "process" => Action::Inline(Box::new(bind(n, self.index, self.edges)?)),
                "ref" => {
                    let t = n.reference.unwrap();
                    let &(target, _) = self
                        .index
                        .get(&t.value)
                        .ok_or_else(|| Error::new("UNKNOWN_REF", t.span))?;
                    self.edges.push((target, t.span));
                    let outcomes = n.routes.map(|r| self.outcomes(r, arm)).transpose()?;
                    Action::Use {
                        key: n.key,
                        target,
                        site: t.span,
                        bindings: n.bindings,
                        outcomes,
                    }
                }
                "for_each" => Action::Each {
                    key: n.key,
                    stage: n.stage.unwrap(),
                    steps: self.sequence(n.steps, Some("MEMBER_ESCAPE"))?,
                },
                "decision" => Action::Decision {
                    inputs: n.interface.inputs,
                    key: n.key,
                    name: n.name,
                    outcomes: self.outcomes(n.routes.unwrap(), arm)?,
                },
                "parallel" => Action::Parallel {
                    key: n.key,
                    name: n.name,
                    arms: n
                        .arms
                        .into_iter()
                        .map(|a| self.sequence(a, Some("ARM_ESCAPE")))
                        .collect::<Result<_>>()?,
                    join: n.join,
                },
                "queue" => Action::Queue {
                    key: n.key,
                    name: n.name,
                },
                _ => unreachable!(),
            };
            let next = next
                .map(|t| t.resolve(self.owner, arm, self.results))
                .transpose()?;
            steps.push(Step {
                criteria,
                action,
                next,
            })
        }
        Ok(steps)
    }
}
pub(super) fn check(d: &Definition, defs: &[Definition]) -> Result<()> {
    check_steps(&d.steps, defs)
}
fn check_steps(steps: &[Step], defs: &[Definition]) -> Result<()> {
    for step in local_steps(steps) {
        match &step.action {
            Action::Inline(child) => check(child, defs)?,
            Action::Each { steps, .. } => check_steps(steps, defs)?,
            Action::Use {
                target,
                outcomes: Some(handlers),
                site,
                ..
            } => {
                let results = &defs[target.0].results;
                for h in handlers {
                    if !results.iter().any(|t| t.value == h.label.value) {
                        return Err(Error::new("EXTRA_RESULT", h.label.span)
                            .related(defs[target.0].id.span));
                    }
                }
                if let Some(t) = results
                    .iter()
                    .find(|t| !handlers.iter().any(|h| h.label.value == t.value))
                {
                    return Err(Error::new("MISSING_RESULT", *site).related(t.span));
                }
            }
            _ => {}
        }
    }
    Ok(())
}
