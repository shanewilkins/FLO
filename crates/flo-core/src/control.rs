//! Control blocks belong to the enclosing procedure, including call handlers.
use super::{Binding, Definition, DefinitionId, Span, Text};

#[derive(Debug)]
pub struct Step {
    pub criteria: Box<super::Criteria>,
    pub action: Action,
    pub next: Option<Transfer>,
}
#[derive(Debug)]
pub enum Action {
    Each {
        key: Text,
        stage: Box<CollectionStage>,
        steps: Vec<Step>,
    },
    Inline(Box<Definition>),
    Use {
        key: Text,
        target: DefinitionId,
        site: Span,
        bindings: Vec<Binding>,
        outcomes: Option<Vec<Outcome>>,
    },
    Decision {
        inputs: Vec<Text>,
        key: Text,
        name: Option<Text>,
        outcomes: Vec<Outcome>,
    },
    Queue {
        key: Text,
        name: Option<Text>,
    },
    Parallel {
        key: Text,
        name: Option<Text>,
        arms: Vec<Vec<Step>>,
        join: Option<Text>,
    },
}
#[derive(Debug)]
pub struct Outcome {
    pub label: Text,
    pub steps: Vec<Step>,
    pub transfer: Option<Transfer>,
}
#[derive(Debug)]
pub enum Exit {
    Return(Text),
    Repeat,
    Unknown,
    Blocked,
}
#[derive(Debug)]
pub struct Transfer {
    pub exit: Exit,
    pub span: Span,
    pub rework: bool,
    /// Declaration of the process owning this site. Calls instantiate it at a use.
    pub owner: Span,
}
impl Action {
    pub fn key(&self) -> &Text {
        match self {
            Self::Inline(d) => &d.id,
            Self::Use { key, .. }
            | Self::Each { key, .. }
            | Self::Decision { key, .. }
            | Self::Parallel { key, .. }
            | Self::Queue { key, .. } => key,
        }
    }
}
/// Visit steps in this lexical body, including branches but excluding nested definitions.
pub fn local_steps(steps: &[Step]) -> Vec<&Step> {
    fn walk<'a>(steps: &'a [Step], out: &mut Vec<&'a Step>) {
        for s in steps {
            out.push(s);
            match &s.action {
                Action::Decision { outcomes, .. }
                | Action::Use {
                    outcomes: Some(outcomes),
                    ..
                } => {
                    for o in outcomes {
                        walk(&o.steps, out)
                    }
                }
                Action::Parallel { arms, .. } => {
                    for arm in arms {
                        walk(arm, out)
                    }
                }
                _ => {}
            }
        }
    }
    let mut out = vec![];
    walk(steps, &mut out);
    out
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Mode {
    Unknown,
    Parallel,
    Sequential,
}
impl Mode {
    pub fn label(self) -> &'static str {
        match self {
            Self::Unknown => "unknown",
            Self::Parallel => "parallel",
            Self::Sequential => "sequential",
        }
    }
}
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Order {
    Receipt,
    Any,
}
impl Order {
    pub fn label(self) -> &'static str {
        match self {
            Self::Receipt => "receipt",
            Self::Any => "any",
        }
    }
}
#[derive(Debug)]
pub struct CollectionStage {
    pub source: Text,
    pub member: Option<Text>,
    pub mode: Mode,
    pub order: Option<Order>,
    pub collect: Vec<Binding>,
    pub receipt_checks: Vec<Text>,
}
