use crate::{Error, Result};
use flo_core::{Span, Text};
use saphyr_parser::{Event, Marker, Parser, ScalarStyle};
use std::collections::HashMap;

pub struct Node {
    pub quoted: bool,
    pub span: Span,
    pub kind: Kind,
}
pub enum Kind {
    String(String),
    True,
    Other(String),
    Map(Vec<(Node, Node)>),
    List(Vec<Node>),
}
impl Node {
    pub fn text(&self) -> Result<Text> {
        self.key()
            .map(|s| Text {
                value: s.into(),
                span: self.span,
            })
            .ok_or_else(|| Error::form(self.span))
    }
    pub fn key(&self) -> Option<&str> {
        if let Kind::String(s) = &self.kind {
            Some(s)
        } else {
            None
        }
    }
}
fn pos(m: Marker) -> [usize; 2] {
    [m.line(), m.col() + 1]
}

// S1 consumes only strings. Recognize other YAML core scalar classes first.
fn plain_string(s: &str) -> bool {
    if matches!(
        s,
        "" | "~"
            | "null"
            | "Null"
            | "NULL"
            | "true"
            | "True"
            | "TRUE"
            | "false"
            | "False"
            | "FALSE"
            | ".nan"
            | ".NaN"
            | ".NAN"
    ) {
        return false;
    }
    for (prefix, radix) in [("0x", 16), ("0o", 8)] {
        if let Some(x) = s.strip_prefix(prefix) {
            return x.is_empty() || !x.chars().all(|c| c.is_digit(radix));
        }
    }
    let unsigned = s.strip_prefix(['+', '-']).unwrap_or(s);
    if matches!(unsigned, ".inf" | ".Inf" | ".INF") {
        return false;
    }
    !unsigned.starts_with(|c: char| c.is_ascii_digit() || c == '.') || s.parse::<f64>().is_err()
}
enum Container {
    Map(Vec<(Node, Node)>, Option<Node>, HashMap<String, Span>),
    List(Vec<Node>),
}
pub fn read(source: &str) -> Result<Vec<Node>> {
    let mut docs = vec![];
    let mut stack: Vec<(Span, Container)> = vec![];
    let start = Span {
        start: [1, 1],
        end: [1, 1],
    };
    if source.len() > 1_000_000 {
        return Err(Error::new("INPUT_LIMIT", start));
    }
    for event in Parser::new_from_str(source) {
        let (ev, range) = event.map_err(|e| {
            let p = pos(*e.marker());
            Error::yaml(Span { start: p, end: p })
        })?;
        let mut span = Span {
            start: pos(range.start),
            end: pos(range.end),
        };
        let mut quoted = false;
        let kind = match ev {
            Event::StreamStart
            | Event::StreamEnd
            | Event::DocumentStart(_)
            | Event::DocumentEnd => continue,
            Event::MappingStart(0, None) | Event::SequenceStart(0, None) => {
                if stack.len() >= 128 {
                    return Err(Error::new("INPUT_LIMIT", span));
                }
                let c = if matches!(ev, Event::MappingStart(..)) {
                    Container::Map(vec![], None, HashMap::new())
                } else {
                    Container::List(vec![])
                };
                stack.push((span, c));
                continue;
            }
            Event::SequenceEnd | Event::MappingEnd => {
                let (open, c) = stack.pop().ok_or_else(|| Error::yaml(span))?;
                span.start = open.start;
                match c {
                    Container::List(v) => Kind::List(v),
                    Container::Map(v, None, _) => Kind::Map(v),
                    _ => return Err(Error::yaml(span)),
                }
            }
            Event::Scalar(s, style, 0, None) => {
                quoted = matches!(style, ScalarStyle::SingleQuoted | ScalarStyle::DoubleQuoted);
                if style == ScalarStyle::Plain && !plain_string(&s) {
                    if matches!(s.as_ref(), "true" | "True" | "TRUE") {
                        Kind::True
                    } else {
                        Kind::Other(s.into_owned())
                    }
                } else {
                    Kind::String(s.into_owned())
                }
            }
            _ => return Err(Error::yaml(span)),
        };
        let node = Node { quoted, span, kind };
        match stack.last_mut() {
            None => docs.push(node),
            Some((_, Container::List(v))) => v.push(node),
            Some((_, Container::Map(v, key, seen))) => {
                if let Some(k) = key.take() {
                    v.push((k, node))
                } else {
                    if let Some(k) = node.key() {
                        if k == "<<" {
                            return Err(Error::yaml(span));
                        }
                        if let Some(first) = seen.insert(k.to_owned(), span) {
                            return Err(Error::yaml(span).related(first));
                        }
                    }
                    *key = Some(node);
                }
            }
        }
    }
    if docs.is_empty() {
        return Err(Error::yaml(start));
    }
    Ok(docs)
}
