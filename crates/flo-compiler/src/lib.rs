//! Private compiler trial. Only the small fixture projection expands use paths.
mod collection;
mod control;
mod measurement;
use control::bind;
mod interface;
mod items;
mod projection;
pub mod reader;
use flo_core::*;
pub use projection::{control_plan, observe};
use reader::{Kind, Node};
use std::collections::HashMap;

#[derive(Debug)]
pub struct OutputCollision {
    pub target: String,
    pub outputs: Vec<String>,
}
#[derive(Debug)]
pub struct Error {
    pub file: String,
    pub code: &'static str,
    pub primary: Span,
    pub collision: Option<Box<OutputCollision>>,
    pub related: Vec<Span>,
}
type Result<T> = std::result::Result<T, Error>;
impl Error {
    fn new(code: &'static str, primary: Span) -> Self {
        Self {
            file: String::new(),
            code,
            primary,
            collision: None,
            related: vec![],
        }
    }
    fn form(s: Span) -> Self {
        Self::new("FORM_INVALID", s)
    }
    fn yaml(s: Span) -> Self {
        Self::new("YAML_INVALID", s)
    }
    fn related(mut self, s: Span) -> Self {
        self.related.push(s);
        self
    }
}
struct Syntax {
    stage: Option<Box<CollectionStage>>,
    tag: &'static str,
    next: Option<control::Pending>,
    routes: Option<Vec<control::Route>>,
    arms: Vec<Vec<Syntax>>,
    join: Option<Text>,
    interface: Box<Interface>,
    bindings: Vec<Binding>,
    key: Text,
    span: Span,
    name: Option<Text>,
    reference: Option<Text>,
    steps: Vec<Syntax>,
}
fn shape(n: &Node, top: bool, extended: bool) -> Result<Syntax> {
    let Kind::Map(fields) = &n.kind else {
        return Err(Error::form(n.span));
    };
    let mut interface = Box::<Interface>::default();
    let mut bindings = vec![];
    let mut disc = None;
    for (k, _) in fields {
        let tag = match k.key() {
            Some("process") => "process",
            Some("ref") => "ref",
            Some("for_each") if extended => "for_each",
            Some("parallel") if extended => "parallel",
            Some("decision") if extended => "decision",
            Some("queue") if extended => "queue",
            _ => continue,
        };
        if disc.replace(tag).is_some() || top && tag != "process" {
            return Err(Error::form(k.span));
        }
    }
    let tag = disc.ok_or_else(|| Error::form(n.span))?;
    if tag == "for_each" {
        return collection::stage(n);
    }
    let (mut id, mut name, mut target, mut steps) = (None, None, None, vec![]);
    let (mut next, mut routes, mut arms, mut join) = (None, None, vec![], None);
    for (k, v) in fields {
        match (tag, k.key()) {
            (_, Some(field)) if field == tag || (tag == "ref" && field == "id") => {
                let t = v.identifier()?;
                if k.key() == Some("ref") {
                    target = Some(t)
                } else {
                    id = Some(t)
                }
            }
            ("process" | "queue" | "parallel" | "decision", Some("name")) => {
                let t = v.text()?;
                if t.value.trim().is_empty() {
                    return Err(Error::form(v.span));
                }
                name = Some(t)
            }
            ("process", Some("steps")) => {
                let Kind::List(children) = &v.kind else {
                    return Err(Error::form(v.span));
                };
                if children.is_empty() {
                    return Err(Error::form(v.span));
                }
                for child in children {
                    steps.push(shape(child, false, extended)?)
                }
            }
            ("ref", Some("bindings")) if extended => bindings = interface::bindings(v)?,
            ("decision" | "ref", Some("outcomes")) if extended => {
                routes = Some(control::routes(v, tag == "ref")?)
            }
            ("parallel", Some("branches")) => arms = control::branches(v)?,
            ("parallel", Some("join")) => {
                join = Some(
                    v.fields(&["id"])?
                        .get("id")
                        .ok_or_else(|| Error::form(v.span))?
                        .identifier()?,
                )
            }
            (_, Some("next")) if extended && !top => next = Some(control::transfer(v, false)?),
            ("decision", Some("inputs")) => interface::field(&mut interface, k, v)?,
            (
                "process" | "ref" | "decision" | "queue",
                Some(
                    "requirements" | "performed_by" | "location" | "uses" | "processing_time"
                    | "setup_time" | "lead_time" | "wait_time",
                ),
            ) if extended => measurement::field(&mut interface.criteria, k, v)?,
            ("process", _) if extended => interface::field(&mut interface, k, v)?,
            _ => return Err(Error::form(k.span)),
        }
    }
    if tag == "parallel" && arms.is_empty() || tag == "decision" && routes.is_none() {
        return Err(Error::form(n.span));
    }
    if routes.is_some()
        && let Some((k, _)) = fields.iter().find(|(k, _)| k.key() == Some("next"))
    {
        return Err(Error::form(k.span));
    }
    Ok(Syntax {
        stage: None,
        tag,
        next,
        routes,
        arms,
        join,
        interface,
        bindings,
        key: id
            .or_else(|| target.clone())
            .expect("validated discriminant"),
        name,
        reference: target,
        steps,
        span: n.span,
    })
}
type Index = HashMap<String, (DefinitionId, Span)>;
type Edge = (DefinitionId, Span);
// Iterative DFS keeps deep reference chains off the native call stack.
fn cycles(graph: &[Vec<Edge>]) -> Result<Vec<usize>> {
    let mut order = Vec::new();
    let mut done = vec![false; graph.len()];
    let mut active = vec![None; graph.len()];
    for root in 0..graph.len() {
        if done[root] {
            continue;
        }
        let mut stack = vec![(root, graph[root].iter())];
        let mut path: Vec<Span> = vec![];
        active[root] = Some(0);
        while let Some((id, children)) = stack.last_mut() {
            if let Some(&(DefinitionId(next), site)) = children.next() {
                if let Some(start) = active[next] {
                    let mut error = Error::new("REF_CYCLE", site);
                    error.related = path[start..].to_vec();
                    return Err(error);
                }
                if !done[next] {
                    path.push(site);
                    active[next] = Some(path.len());
                    stack.push((next, graph[next].iter()))
                }
            } else {
                order.push(*id);
                done[*id] = true;
                active[*id] = None;
                stack.pop();
                path.pop();
            }
        }
    }
    Ok(order)
}
pub fn compile(file: &str, source: &str) -> Result<Model> {
    build(file, source, None)
}
/// The caller identifies the snapshot. Display names and paths cannot identify revisions.
pub fn compile_revision(file: &str, source: &str, revision: &str) -> Result<Model> {
    if revision.trim().is_empty() {
        let mut e = Error::new(
            "MISSING_REVISION",
            Span {
                start: [1, 1],
                end: [1, 1],
            },
        );
        e.file = file.into();
        return Err(e);
    }
    build(file, source, Some(revision))
}
fn build(file: &str, source: &str, revision: Option<&str>) -> Result<Model> {
    resolve(source, revision.is_some())
        .map(|definitions| Model {
            source: source.into(),
            file: file.into(),
            revision: revision.map(|s| RevisionId::new(s).expect("validated revision")),
            definitions,
        })
        .map_err(|mut e| {
            e.file = file.into();
            e
        })
}
fn resolve(source: &str, extended: bool) -> Result<Vec<Definition>> {
    let syntax = reader::read(source)?
        .iter()
        .map(|doc| shape(doc, true, extended))
        .collect::<Result<Vec<_>>>()?;
    let mut index = Index::new();
    for (i, n) in syntax.iter().enumerate() {
        if let Some((_, first)) = index.insert(n.key.value.clone(), (DefinitionId(i), n.key.span)) {
            return Err(Error::new("DUP_DEF", n.key.span).related(first));
        }
    }
    let mut graph = vec![vec![]; syntax.len()];
    let defs: Vec<Definition> = syntax
        .into_iter()
        .zip(&mut graph)
        .map(|(n, e)| bind(n, &index, e))
        .collect::<Result<_>>()?;
    let order = cycles(&graph)?;
    if extended {
        for d in &defs {
            control::check(d, &defs)?;
        }
        items::check(&defs, order)?;
    }
    Ok(defs)
}

#[cfg(target_arch = "wasm32")]
mod browser;
