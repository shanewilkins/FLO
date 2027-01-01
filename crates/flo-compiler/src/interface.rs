use crate::{
    Error, Result,
    reader::{Kind, Node},
};
use flo_core::{Binding, Domain, Event, Interface, Item, Kind as ItemKind, Property, Text};
use std::collections::HashMap;

impl Node {
    pub fn identifier(&self) -> Result<Text> {
        let t = self.text()?;
        if !t.value.starts_with(|c: char| c.is_ascii_lowercase())
            || !t
                .value
                .bytes()
                .all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == b'_')
        {
            return Err(Error::form(t.span));
        }
        Ok(t)
    }
    pub fn label(&self) -> Result<Text> {
        let t = self.text()?;
        if t.value.trim().is_empty() {
            return Err(Error::form(t.span));
        }
        Ok(t)
    }
    pub fn list(&self) -> Result<&[Node]> {
        match &self.kind {
            Kind::List(l) => Ok(l),
            _ => Err(Error::form(self.span)),
        }
    }
    pub fn fields(&self, allowed: &[&str]) -> Result<HashMap<&str, &Node>> {
        let mut fields = HashMap::new();
        for (k, v) in self.mapping()? {
            let key = k
                .key()
                .filter(|key| allowed.contains(key))
                .ok_or_else(|| Error::form(k.span))?;
            fields.insert(key, v);
        }
        Ok(fields)
    }
    pub fn mapping(&self) -> Result<&[(Node, Node)]> {
        match &self.kind {
            Kind::Map(m) => Ok(m),
            _ => Err(Error::form(self.span)),
        }
    }
    pub fn names(&self, ids: bool) -> Result<Vec<Text>> {
        let mut seen = HashMap::new();
        let mut names = vec![];
        for n in self.list()? {
            let t = if ids { n.identifier()? } else { n.text()? };
            if let Some(first) = seen.insert(t.value.clone(), t.span) {
                return Err(Error::form(t.span).related(first));
            }
            names.push(t)
        }
        Ok(names)
    }
}
pub fn bindings(n: &Node) -> Result<Vec<Binding>> {
    n.mapping()?
        .iter()
        .map(|(k, v)| {
            Ok(Binding {
                role: k.identifier()?,
                caller: v.identifier()?,
            })
        })
        .collect()
}
fn properties(n: &Node) -> Result<Vec<Property>> {
    n.mapping()?
        .iter()
        .map(|(k, v)| {
            let id = k.identifier()?;
            let f = v.fields(&["domain", "values", "description"])?;
            let d = f.get("domain").ok_or_else(|| Error::form(v.span))?;
            let domain = match d.key() {
                Some("boolean") if !f.contains_key("values") => Domain::Boolean,
                Some("category") => {
                    let vals = f.get("values").ok_or_else(|| Error::form(v.span))?;
                    let names = vals.names(false)?;
                    if names.is_empty() {
                        return Err(Error::form(vals.span));
                    }
                    Domain::Category(names.into_iter().map(|n| n.value).collect())
                }
                _ => return Err(Error::form(d.span)),
            };
            Ok(Property {
                id,
                domain,
                description: f.get("description").map(|n| n.label()).transpose()?,
            })
        })
        .collect()
}
pub fn field(i: &mut Interface, key: &Node, v: &Node) -> Result<()> {
    match key.key() {
        Some("inputs") => i.inputs = v.names(true)?,
        Some("outputs") => i.outputs = v.names(true)?,
        Some("unit_of_analysis") => i.unit = Some(v.identifier()?),
        Some("start") => i.start = Some(v.identifier()?),
        Some("end") => i.end = Some(v.identifier()?),
        Some(what @ ("items" | "events")) => {
            let mut seen = HashMap::new();
            for n in v.list()? {
                let f = n.fields(if what == "items" {
                    &["id", "name", "kind", "collection_of", "properties"]
                } else {
                    &["id", "name"]
                })?;
                let id = f
                    .get("id")
                    .ok_or_else(|| Error::form(n.span))?
                    .identifier()?;
                if let Some(first) = seen.insert(id.value.clone(), id.span) {
                    return Err(Error::form(id.span).related(first));
                }
                let name = f.get("name").map(|n| n.label()).transpose()?;
                if what == "events" {
                    i.events.push(Event { id, name });
                    continue;
                }
                let collection_of = f.get("collection_of").map(|n| n.identifier()).transpose()?;
                let kind = match f.get("kind") {
                    None => None,
                    Some(k) if collection_of.is_some() => {
                        return Err(Error::new("ITEM_CONFLICT", k.span)
                            .related(collection_of.unwrap().span));
                    }
                    Some(k) => Some(match k.key() {
                        Some("material") => ItemKind::Material,
                        Some("information") => ItemKind::Information,
                        _ => return Err(Error::form(k.span)),
                    }),
                };
                i.items.push(Item {
                    id,
                    name,
                    kind,
                    collection_of,
                    properties: f
                        .get("properties")
                        .map(|n| properties(n))
                        .transpose()?
                        .unwrap_or_default(),
                })
            }
        }
        _ => return Err(Error::form(key.span)),
    }
    Ok(())
}
