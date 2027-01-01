//! Compute each definition's public constraints once, in dependency order.
//! Private names are discarded when crossing the definition boundary.
use crate::{Error, Result};
use flo_core::*;
use std::collections::{HashMap, HashSet};

#[derive(Clone, Default)]
struct Facts<'a> {
    scalar: Option<(Kind, Span)>,
    collection: Option<(Option<Kind>, Span)>,
    properties: HashMap<&'a str, &'a Property>,
}
type Scope<'a> = HashMap<&'a str, Facts<'a>>;
impl<'a> Facts<'a> {
    fn merge(&mut self, other: &Self, site: Span) -> Result<()> {
        let conflict = |a, b| Error::new("ITEM_CONFLICT", site).related(a).related(b);
        if let Some((kind, at)) = other.scalar {
            if let Some((_, first)) = self.collection {
                return Err(conflict(first, at));
            }
            if let Some((old, first)) = self.scalar
                && old != kind
            {
                return Err(conflict(first, at));
            }
            self.scalar = other.scalar;
        }
        if let Some((kind, at)) = other.collection {
            if let Some((_, first)) = self.scalar {
                return Err(conflict(first, at));
            }
            if let Some((Some(old), first)) = self.collection {
                if kind.is_some_and(|k| k != old) {
                    return Err(conflict(first, at));
                }
            } else if kind.is_some() || self.collection.is_none() {
                self.collection = other.collection
            }
        }
        let mut properties: Vec<_> = other.properties.values().copied().collect();
        properties.sort_by_key(|p| p.id.span.start);
        for prop in properties {
            if let Some(old) = self.properties.insert(&prop.id.value, prop)
                && old.domain != prop.domain
            {
                return Err(conflict(old.id.span, prop.id.span));
            }
        }
        Ok(())
    }
}
pub fn check(defs: &[Definition], order: Vec<usize>) -> Result<()> {
    let mut summaries = vec![Scope::new(); defs.len()];
    for i in order {
        summaries[i] = summarize(&defs[i], defs, &summaries, &HashMap::new())?;
    }
    Ok(())
}
type Visible<'a> = HashMap<&'a str, &'a Item>;
fn summarize<'a>(
    def: &'a Definition,
    defs: &'a [Definition],
    summaries: &[Scope<'a>],
    outer: &Visible<'a>,
) -> Result<Scope<'a>> {
    let i = &def.interface;
    let mut visible = outer.clone();
    for item in &i.items {
        visible.insert(&item.id.value, item);
    }
    let mut scope = Scope::new();
    for item in &i.items {
        let mut facts = Facts {
            scalar: item.kind.map(|k| (k, item.id.span)),
            ..Default::default()
        };
        if let Some(member) = &item.collection_of {
            let t = visible
                .get(member.value.as_str())
                .ok_or_else(|| Error::new("UNKNOWN_ITEM", member.span))?;
            facts.collection = Some((t.kind, item.id.span));
        }
        for prop in &item.properties {
            facts.properties.insert(&prop.id.value, prop);
        }
        scope.insert(&item.id.value, facts);
    }
    check_steps(&def.steps, defs, summaries, &visible, &mut scope)?;
    predicates(&i.criteria, &scope, &visible)?;
    let public: HashSet<_> = i
        .inputs
        .iter()
        .chain(&i.outputs)
        .map(|n| n.value.as_str())
        .collect();
    scope.retain(|k, _| public.contains(k));
    Ok(scope)
}

fn visible_outputs<'a>(steps: &'a [Step], defs: &'a [Definition]) -> HashSet<&'a str> {
    let mut outputs = HashSet::new();
    for step in local_steps(steps) {
        match &step.action {
            Action::Inline(d) => {
                outputs.extend(d.interface.outputs.iter().map(|t| t.value.as_str()))
            }
            Action::Use {
                target, bindings, ..
            } => {
                for output in &defs[target.0].interface.outputs {
                    outputs.insert(
                        bindings
                            .iter()
                            .find(|b| b.role.value == output.value)
                            .map_or(output.value.as_str(), |b| b.caller.value.as_str()),
                    );
                }
            }
            _ => {}
        }
    }
    outputs
}
fn check_steps<'a>(
    steps: &'a [Step],
    defs: &'a [Definition],
    summaries: &[Scope<'a>],
    visible: &Visible<'a>,
    scope: &mut Scope<'a>,
) -> Result<()> {
    for step in local_steps(steps) {
        match &step.action {
            Action::Inline(child) => {
                let inner = summarize(child, defs, summaries, visible)?;
                apply(scope, child, &inner, &[], child.id.span)?;
            }
            Action::Use {
                target,
                bindings,
                site,
                ..
            } => apply(
                scope,
                &defs[target.0],
                &summaries[target.0],
                bindings,
                *site,
            )?,
            Action::Each {
                stage, steps: body, ..
            } => {
                let src = &stage.source;
                let origin = scope.entry(&src.value).or_default();
                origin.merge(
                    &Facts {
                        collection: Some((None, src.span)),
                        ..Default::default()
                    },
                    src.span,
                )?;
                let mut member = Scope::new();
                if let Some(alias) = &stage.member {
                    let mut facts = Facts::default();
                    if let Some((Some(kind), span)) = origin.collection {
                        facts.scalar = Some((kind, span));
                    }
                    member.insert(&alias.value, facts);
                }
                check_steps(body, defs, summaries, visible, &mut member)?;
                if let Some(alias) = &stage.member
                    && let Some(facts) = member.get(alias.value.as_str())
                {
                    if let Some((_, at)) = facts.collection {
                        return Err(Error::new("ITEM_CONFLICT", alias.span).related(at));
                    }
                    if let Some((kind, at)) = facts.scalar {
                        origin.merge(
                            &Facts {
                                collection: Some((Some(kind), at)),
                                ..Default::default()
                            },
                            alias.span,
                        )?;
                    }
                }
                let outputs = visible_outputs(body, defs);
                for link in &stage.collect {
                    if !outputs.contains(link.role.value.as_str()) {
                        return Err(Error::new("UNKNOWN_OUTPUT", link.role.span));
                    }
                    let item = member.get(link.role.value.as_str());
                    if let Some((_, at)) = item.and_then(|f| f.collection) {
                        return Err(Error::new("COLLECTION_OUTPUT", link.role.span).related(at));
                    }
                    let kind = item.and_then(|f| f.scalar.map(|(kind, _)| kind));
                    scope.entry(&link.caller.value).or_default().merge(
                        &Facts {
                            collection: Some((kind, link.caller.span)),
                            ..Default::default()
                        },
                        link.caller.span,
                    )?;
                }
            }
            _ => {}
        }
    }
    for step in local_steps(steps) {
        predicates(&step.criteria, scope, visible)?
    }
    Ok(())
}
fn apply<'a>(
    scope: &mut Scope<'a>,
    child: &'a Definition,
    summary: &Scope<'a>,
    bindings: &'a [Binding],
    site: Span,
) -> Result<()> {
    let i = &child.interface;
    let mut map = HashMap::new();
    for b in bindings {
        if !i
            .inputs
            .iter()
            .chain(&i.outputs)
            .any(|t| t.value == b.role.value)
        {
            return Err(Error::new("UNKNOWN_BINDING", b.role.span).related(child.id.span));
        }
        map.insert(b.role.value.as_str(), &b.caller);
    }
    let mut groups: HashMap<&str, Vec<&Text>> = HashMap::new();
    for t in &i.outputs {
        let name = map.get(t.value.as_str()).copied().unwrap_or(t);
        groups.entry(&name.value).or_default().push(t);
    }
    for t in &i.outputs {
        if !map.contains_key(t.value.as_str()) {
            let group = &groups[t.value.as_str()];
            if group.len() > 1 {
                let mut e = Error::new("OUTPUT_COLLISION", site);
                e.collision = Some(Box::new(crate::OutputCollision {
                    target: t.value.clone(),
                    outputs: group.iter().map(|member| member.value.clone()).collect(),
                }));
                for member in group {
                    e.related.push(member.span);
                }
                return Err(e);
            }
        }
    }
    for t in i.inputs.iter().chain(&i.outputs) {
        if let Some(facts) = summary.get(t.value.as_str()) {
            let caller = map.get(t.value.as_str()).copied();
            let name = caller.unwrap_or(t);
            scope
                .entry(&name.value)
                .or_default()
                .merge(facts, caller.map_or(site, |n| n.span))?;
        }
    }
    Ok(())
}

fn predicates(criteria: &Criteria, scope: &Scope<'_>, visible: &Visible<'_>) -> Result<()> {
    for rule in &criteria.requirements {
        let condition = if let Some(Condition::Property(p)) = &rule.when {
            Some(p)
        } else {
            None
        };
        let test = if let Some(Test::Property { predicate, .. }) = &rule.test {
            Some(predicate)
        } else {
            None
        };
        for p in condition.into_iter().chain(test) {
            let name = p.subject.value.as_str();
            let prop = scope
                .get(name)
                .and_then(|f| f.properties.get(p.property.as_str()).copied())
                .or_else(|| {
                    visible
                        .get(name)
                        .and_then(|i| i.properties.iter().find(|f| f.id.value == p.property))
                })
                .ok_or_else(|| Error::new("UNKNOWN_PROPERTY", p.subject.span))?;
            p.domain.get_or_init(|| prop.domain.clone());
            match (&prop.domain, &p.expected) {
                (Domain::Boolean, Expected::Boolean(_)) => {}
                (Domain::Category(values), Expected::Category(value)) if values.contains(value) => {
                }
                _ => {
                    return Err(Error::new("PROPERTY_DOMAIN", p.subject.span).related(prop.id.span));
                }
            }
        }
    }
    Ok(())
}
