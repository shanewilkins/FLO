//! Private compiler model. References share definitions without expanding uses.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Span {
    pub start: [usize; 2],
    pub end: [usize; 2],
}
#[derive(Debug, Clone)]
pub struct Text {
    pub value: String,
    pub span: Span,
}
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct DefinitionId(pub usize);
#[derive(Debug)]
pub struct Model {
    pub source: String,
    pub file: String,
    pub revision: Option<RevisionId>,
    pub definitions: Vec<Definition>,
}
#[derive(Debug)]
pub struct Definition {
    pub results: Vec<Text>,
    pub interface: Box<Interface>,
    pub id: Text,
    pub name: Option<Text>,
    pub span: Span,
    pub steps: Vec<Step>,
}
mod measurement;
pub use measurement::*;
mod control;
pub use control::*;

mod boundary;
pub use boundary::*;

#[derive(Debug, Default)]
pub struct Interface {
    pub criteria: Criteria,
    pub inputs: Vec<Text>,
    pub outputs: Vec<Text>,
    pub unit: Option<Text>,
    pub start: Option<Text>,
    pub end: Option<Text>,
    pub items: Vec<Item>,
    pub events: Vec<Event>,
}
#[derive(Debug)]
pub struct Event {
    pub id: Text,
    pub name: Option<Text>,
}
#[derive(Debug)]
pub struct Binding {
    pub role: Text,
    pub caller: Text,
}
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Kind {
    Material,
    Information,
}
#[derive(Debug)]
pub struct Item {
    pub id: Text,
    pub name: Option<Text>,
    pub kind: Option<Kind>,
    pub collection_of: Option<Text>,
    pub properties: Vec<Property>,
}
#[derive(Debug, PartialEq, Eq, Clone)]
pub enum Domain {
    Boolean,
    Category(Vec<String>),
}
#[derive(Debug)]
pub struct Property {
    pub id: Text,
    pub domain: Domain,
    pub description: Option<Text>,
}

mod identity;
pub use identity::*;
