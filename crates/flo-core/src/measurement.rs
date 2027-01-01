//! Declarations stay with their lexical owner, independent of run evidence.
use super::Text;

#[derive(Default, Debug)]
pub struct Criteria {
    pub requirements: Vec<Requirement>,
    pub observations: Vec<Observation>,
    pub context: Vec<(String, Vec<Text>)>,
}
#[derive(Debug)]
pub struct Requirement {
    pub id: Text,
    pub name: Option<Text>,
    pub description: Option<Text>,
    pub when: Option<Condition>,
    pub test: Option<Test>,
}
#[derive(Debug)]
pub enum Condition {
    Start(String),
    Property(Predicate),
}
#[derive(Debug)]
pub struct Predicate {
    /// Resolved once during item binding, including properties inherited through calls.
    pub domain: std::sync::OnceLock<super::Domain>,
    pub subject: Text,
    pub property: String,
    pub expected: Expected,
}
#[derive(Debug)]
pub enum Expected {
    Boolean(bool),
    Category(String),
}
#[derive(Debug)]
pub enum Test {
    Receipt,
    Deadline(String),
    Property {
        instant: String,
        predicate: Predicate,
    },
    Duration {
        measure: String,
        clock: String,
        maximum: Quantity,
    },
    Context {
        field: String,
        required: Vec<Text>,
    },
}
#[derive(Debug)]
pub struct Quantity {
    pub value: String,
    pub unit: String,
    pub micros: i64,
}
#[derive(Debug)]
pub struct Observation {
    pub measure: Text,
    pub basis: String,
    pub clock: String,
    pub count: usize,
    pub unit: String,
    pub cohort: String,
    pub results: Vec<(Text, Quantity)>,
}
// Fixed point at the input boundary. Never round across an inclusive limit.
pub fn micros(value: &str, unit: &str) -> Option<i64> {
    let scale: i64 = match unit {
        "s" => 1,
        "min" => 60,
        "h" => 3600,
        _ => return None,
    };
    let (a, b) = value.split_once('.').unwrap_or((value, ""));
    if a.is_empty() || b.len() > 6 || !a.bytes().chain(b.bytes()).all(|x| x.is_ascii_digit()) {
        return None;
    }
    let fraction = format!("{b:0<6}").parse::<i64>().ok()?;
    a.parse::<i64>()
        .ok()?
        .checked_mul(1_000_000)?
        .checked_add(fraction)?
        .checked_mul(scale)
}
