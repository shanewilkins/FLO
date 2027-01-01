//! Portable identity values. DefinitionId remains a file-local table index.
use serde::{Deserialize, Serialize};
use std::{fmt, num::NonZeroU32, str::FromStr};

macro_rules! identity {
    ($($name:ident),*) => {$(
        #[derive(Clone, Debug, Hash, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
        #[serde(try_from = "String")]
        pub struct $name(String);

        impl $name {
            pub fn new(value: impl Into<String>) -> Result<Self, String> {
                Self::try_from(value.into())
            }
            pub fn as_str(&self) -> &str { &self.0 }
        }
        impl TryFrom<String> for $name {
            type Error = String;
            fn try_from(value: String) -> Result<Self, String> {
                if value.trim().is_empty() {
                    return Err(concat!("empty ", stringify!($name)).into());
                }
                Ok(Self(value))
            }
        }
        impl std::ops::Deref for $name {
            type Target = str;
            fn deref(&self) -> &str { &self.0 }
        }
        impl fmt::Display for $name {
            fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
                f.write_str(&self.0)
            }
        }
    )*}
}
identity!(RevisionId, RunId, VisitId, MemberId, ItemId, RequirementId);

#[derive(Clone, Debug, Hash, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Segment {
    Key(String),
    Each(NonZeroU32),
    Arm(NonZeroU32),
    Case(String),
    Result(String),
}
impl fmt::Display for Segment {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Key(k) => f.write_str(k),
            Self::Each(n) => write!(f, "@each[{n}]"),
            Self::Arm(n) => write!(f, "@arm:{n}"),
            Self::Case(k) => write!(f, "@case:{k}"),
            Self::Result(k) => write!(f, "@result:{k}"),
        }
    }
}
#[derive(Clone, Debug, Hash, PartialEq, Eq, Serialize, Deserialize)]
#[serde(try_from = "Vec<Segment>")]
pub struct UsePath(Vec<Segment>);
fn valid(s: &str) -> bool {
    s.starts_with(|c: char| c.is_ascii_lowercase())
        && s.bytes()
            .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'_')
}
impl TryFrom<Vec<Segment>> for UsePath {
    type Error = String;
    fn try_from(parts: Vec<Segment>) -> Result<Self, String> {
        if !matches!(parts.first(), Some(Segment::Key(_)))
            || parts.iter().any(|s| match s {
                Segment::Key(k) | Segment::Case(k) | Segment::Result(k) => !valid(k),
                _ => false,
            })
        {
            return Err("invalid use path".into());
        }
        Ok(Self(parts))
    }
}
impl FromStr for UsePath {
    type Err = String;
    fn from_str(s: &str) -> Result<Self, String> {
        let mut parts = vec![];
        for key in s.split('/') {
            let segment =
                if let Some(n) = key.strip_prefix("@each[").and_then(|s| s.strip_suffix(']')) {
                    Segment::Each(n.parse().map_err(|_| "invalid stage")?)
                } else if let Some(n) = key.strip_prefix("@arm:") {
                    Segment::Arm(n.parse().map_err(|_| "invalid arm")?)
                } else if let Some(k) = key.strip_prefix("@case:") {
                    Segment::Case(k.into())
                } else if let Some(k) = key.strip_prefix("@result:") {
                    Segment::Result(k.into())
                } else {
                    Segment::Key(key.into())
                };
            if segment.to_string() != key {
                return Err("noncanonical segment".into());
            }
            parts.push(segment);
        }
        parts.try_into()
    }
}
impl fmt::Display for UsePath {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        for (i, s) in self.0.iter().enumerate() {
            if i > 0 {
                f.write_str("/")?
            }
            write!(f, "{s}")?
        }
        Ok(())
    }
}
impl UsePath {
    pub fn segments(&self) -> &[Segment] {
        &self.0
    }
    pub fn parent(&self) -> Option<Self> {
        let mut parts = self.0.clone();
        parts.pop();
        if matches!(
            parts.last(),
            Some(Segment::Arm(_) | Segment::Case(_) | Segment::Result(_))
        ) {
            parts.pop();
        }
        (!parts.is_empty()).then_some(Self(parts))
    }
}
#[derive(Clone, Debug, Hash, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct UseId {
    pub revision: RevisionId,
    pub path: UsePath,
}

#[derive(Clone, Debug, Hash, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct DefinitionKey {
    pub revision: RevisionId,
    pub declaration: UsePath,
}

#[derive(Clone, Debug, Hash, PartialEq, Eq, Serialize, Deserialize)]
pub struct RequirementKey {
    pub owner: UseId,
    pub id: RequirementId,
    pub attached: bool,
}

#[derive(Clone, Copy, Debug, Hash, PartialEq, Eq, Serialize, Deserialize)]
pub struct PassId(NonZeroU32);
impl PassId {
    pub const FIRST: Self = Self(NonZeroU32::MIN);
    pub fn next(self) -> Option<Self> {
        self.0.checked_add(1).map(Self)
    }
}
