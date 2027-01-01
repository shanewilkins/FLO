//! A caller supplies one occasion and its external evidence. No traversal or
//! decision here can advance a process or consume another visit's facts.

use flo_core::*;
use serde::Deserialize;
use serde_json::{Value, json};
use std::collections::BTreeMap;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct VisitEvidence {
    revision: RevisionId,
    path: String,
    run: RunId,
    visit: VisitId,
    scope: Option<Scope>,
    #[serde(default)]
    deferred: Vec<String>,
    #[serde(default)]
    facts: BTreeMap<String, Vec<Value>>,
    #[serde(default)]
    assumptions: Vec<String>,
    timeline: Option<Timeline>,
    receipt: Option<Vec<String>>,
    selection: Option<Vec<String>>,
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Scope {
    basis: String,
    unit: String,
    purpose: String,
    period: String,
    applies: Option<bool>,
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Timeline {
    clock: String,
    unit: String,
    source: String,
    readings: BTreeMap<String, Vec<serde_json::Number>>,
    parts: Option<Vec<[String; 2]>>,
    calendar: Option<Calendar>,
    setup_absent: Option<bool>,
    awaiting_end: Option<bool>,
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Calendar {
    site: String,
    zone: String,
    start_date: String,
    mapping: String,
    #[serde(default)]
    ambiguous: Vec<String>,
    cutoffs: BTreeMap<String, serde_json::Number>,
}

#[derive(Debug, PartialEq, Eq)]
enum Gap {
    Unknown,
    Conflict,
}
type Fact<T> = Result<T, Gap>;
fn unique<T: PartialEq>(values: &[T]) -> Fact<&T> {
    let first = values.first().ok_or(Gap::Unknown)?;
    if values.iter().any(|v| v != first) {
        Err(Gap::Conflict)
    } else {
        Ok(first)
    }
}
fn present(fields: &[&str]) -> bool {
    fields.iter().all(|s| !s.trim().is_empty())
}
impl Timeline {
    fn convert(&self, n: &serde_json::Number) -> Option<i64> {
        micros(&n.to_string(), &self.unit)
    }
    fn reading(&self, key: &str) -> Fact<i64> {
        let values = self
            .readings
            .get(key)
            .ok_or(Gap::Unknown)?
            .iter()
            .map(|n| self.convert(n).ok_or(Gap::Unknown))
            .collect::<Result<Vec<_>, _>>()?;
        unique(&values).copied()
    }
    fn on_time(&self, reading: i64, time: &str) -> Fact<bool> {
        let c = self.calendar.as_ref().ok_or(Gap::Unknown)?;
        if !present(&[&c.site, &c.zone, &c.start_date, &c.mapping]) {
            return Err(Gap::Unknown);
        }
        let limit = c
            .cutoffs
            .get(time)
            .and_then(|n| self.convert(n))
            .ok_or(Gap::Unknown)?;
        if reading == limit && c.ambiguous.iter().any(|s| s == time) {
            return Err(Gap::Unknown);
        }
        Ok(reading <= limit)
    }
    // An optional proposed decomposition never replaces the primary endpoints.
    fn cover(&self, parts: &[[String; 2]]) -> Fact<bool> {
        let mut cursor = self.reading("start")?;
        let end = self.reading("end")?;
        if parts.is_empty() {
            return Ok(false);
        }
        let mut ranges = parts
            .iter()
            .map(|[a, b]| Ok((self.reading(a)?, self.reading(b)?)))
            .collect::<Fact<Vec<_>>>()?;
        ranges.sort_unstable();
        for (a, b) in ranges {
            if b < a {
                return Err(Gap::Conflict);
            }
            if a != cursor {
                return Ok(false);
            }
            cursor = b;
        }
        Ok(cursor == end)
    }
    fn duration(&self, measure: &str) -> Fact<i64> {
        let (a, b) = events(measure, self.setup_absent);
        if matches!(measure, "wait_time" | "setup_time")
            && self.setup_absent == Some(true)
            && self
                .readings
                .get("setup_start")
                .is_some_and(|v| !v.is_empty())
        {
            return Err(Gap::Conflict);
        }
        let (x, y) = (self.reading(a), self.reading(b));
        if x == Err(Gap::Conflict) || y == Err(Gap::Conflict) {
            return Err(Gap::Conflict);
        }
        if measure == "lead_time" && self.awaiting_end == Some(true) && y.is_ok() {
            return Err(Gap::Conflict);
        }
        let delta = y? - x?;
        if delta < 0 {
            Err(Gap::Conflict)
        } else {
            Ok(delta)
        }
    }
}
fn events(measure: &str, absent: Option<bool>) -> (&'static str, &'static str) {
    let setup = if absent == Some(true) {
        "work_start"
    } else {
        "setup_start"
    };
    match measure {
        "wait_time" => ("queue_entry", setup),
        "setup_time" => (setup, "work_start"),
        "processing_time" => ("work_start", "work_end"),
        _ => ("start", "end"),
    }
}
struct Check<'a> {
    v: &'a VisitEvidence,
    b: &'a Boundary<'a>,
    attached: bool,
    owner: &'a UseId,
}
impl Check<'_> {
    fn resolve(&self, p: &Predicate, instant: &str) -> Value {
        let role = &p.subject.value;
        let association = self.b.inputs.iter().chain(&self.b.outputs).find(|a| {
            if self.attached {
                a.caller == *role
            } else {
                a.role == *role
            }
        });
        let (scope, item) = if let Some(a) = association {
            (&a.item.scope, &a.item.name)
        } else {
            (&self.b.path, role)
        };
        let item = ItemId::new(item.clone()).expect("compiled item");
        let key = format!("{instant}:{scope}/{item}.{}", p.property);
        json!({"key":key,"item":item,"scope":scope,"role":role,"at":p.subject.span.start,"binding":association.and_then(|a|a.binding.map(|s|s.start))})
    }
    fn property(&self, p: &Predicate, instant: &str) -> Fact<bool> {
        let reference = self.resolve(p, instant);
        let value = unique(
            self.v
                .facts
                .get(reference["key"].as_str().unwrap())
                .ok_or(Gap::Unknown)?,
        )?;
        match (&p.expected, p.domain.get()) {
            (Expected::Boolean(expected), Some(Domain::Boolean)) => {
                value.as_bool().map(|v| v == *expected).ok_or(Gap::Conflict)
            }
            (Expected::Category(expected), Some(Domain::Category(allowed))) => {
                let actual = value.as_str().ok_or(Gap::Conflict)?;
                if !allowed.iter().any(|s| s == actual) {
                    return Err(Gap::Conflict);
                }
                Ok(actual == expected)
            }
            _ => Err(Gap::Unknown),
        }
    }
    fn timeline(&self) -> Fact<&Timeline> {
        self.v.timeline.as_ref().ok_or(Gap::Unknown)
    }
    fn applies(&self, r: &Requirement) -> Fact<bool> {
        let s = self.v.scope.as_ref().ok_or(Gap::Unknown)?;
        if !present(&[&s.basis, &s.unit, &s.period, &s.purpose]) {
            return Err(Gap::Unknown);
        }
        if !s.applies.ok_or(Gap::Unknown)? {
            return Ok(false);
        }
        match &r.when {
            None => Ok(true),
            Some(Condition::Property(p)) => self.property(p, "when"),
            Some(Condition::Start(time)) => {
                let t = self.timeline()?;
                t.on_time(t.reading("start")?, time)
            }
        }
    }
    fn outcome(&self, test: &Test) -> Fact<Option<bool>> {
        Ok(Some(match test {
            Test::Receipt => {
                let a = self.v.receipt.as_ref().ok_or(Gap::Unknown)?;
                let b = self.v.selection.as_ref().ok_or(Gap::Unknown)?;
                let (mut x, mut y) = (a.clone(), b.clone());
                x.sort();
                y.sort();
                if x != y || x.windows(2).any(|w| w[0] == w[1]) {
                    return Err(Gap::Conflict);
                }
                a == b
            }
            Test::Deadline(time) => {
                let t = self.timeline()?;
                let finish = t.reading("end");
                if finish == Err(Gap::Conflict) {
                    return Err(Gap::Conflict);
                }
                let start = t.reading("start")?;

                match finish {
                    Ok(end) if end < start || t.awaiting_end == Some(true) => {
                        return Err(Gap::Conflict);
                    }
                    Ok(end) => t.on_time(end, time)?,
                    Err(_) if t.awaiting_end == Some(true) => {
                        let now = t.reading("now")?;
                        if now < start {
                            return Err(Gap::Conflict);
                        }
                        if t.on_time(now, time)? {
                            return Ok(None);
                        }
                        false
                    }
                    Err(e) => return Err(e),
                }
            }
            Test::Duration {
                measure,
                clock,
                maximum,
            } => {
                let t = self.timeline()?;
                if &t.clock != clock {
                    return Err(Gap::Unknown);
                }
                match t.duration(measure) {
                    Err(Gap::Unknown) if measure == "lead_time" && t.awaiting_end == Some(true) => {
                        let elapsed = t.reading("now")? - t.reading("start")?;
                        if elapsed < 0 {
                            return Err(Gap::Conflict);
                        }
                        if elapsed <= maximum.micros {
                            return Ok(None);
                        }
                        false
                    }
                    duration => duration? <= maximum.micros,
                }
            }
            Test::Property { instant, predicate } => self.property(predicate, instant)?,
            Test::Context { field, required } => {
                let observed = unique(self.v.facts.get(field).ok_or(Gap::Unknown)?)?
                    .as_array()
                    .ok_or(Gap::Unknown)?;
                if !observed.iter().all(Value::is_string) {
                    return Err(Gap::Unknown);
                }
                required
                    .iter()
                    .all(|id| observed.iter().any(|v| v == &id.value))
            }
        }))
    }
    fn finding(&self, r: &Requirement) -> (&'static str, Option<&'static str>) {
        let Some(test) = &r.test else {
            return ("Not evaluated", None);
        };
        if self.v.deferred.contains(&r.id.value) {
            return ("Not evaluated", None);
        }
        match self.applies(r) {
            Err(Gap::Conflict) => ("Conflict", None),
            Err(Gap::Unknown) => ("Unknown", Some("applicability")),
            Ok(false) => ("Not applicable", None),
            Ok(true) => match self.outcome(test) {
                Err(Gap::Unknown) => ("Unknown", Some("outcome")),
                Err(Gap::Conflict) => ("Conflict", None),
                Ok(None) => ("Pending", None),
                Ok(Some(true)) => ("Satisfied", None),
                Ok(Some(false)) => ("Violated", None),
            },
        }
    }
    fn report(&self, r: &Requirement) -> Value {
        let (finding, reason) = self.finding(r);
        let mut refs = vec![];
        if let Some(Condition::Property(p)) = &r.when {
            refs.push(self.resolve(p, "when"))
        }
        if let Some(Test::Property { instant, predicate }) = &r.test {
            refs.push(self.resolve(predicate, instant))
        }
        json!({
            "requirement":RequirementKey{owner:self.owner.clone(),id:RequirementId::new(r.id.value.clone()).expect("compiled requirement"),attached:self.attached},
            "id":r.id.value,"name":r.name.as_ref().map(|t|&t.value),
            "description":r.description.as_ref().map(|t|&t.value),
            "origin":r.id.span.start,"attached":self.attached,
            "references":refs,"finding":finding,"reason":reason
        })
    }
}

/// Private report envelope. All rows share the same occasion and evidence.
pub fn check(model: &Model, evidence: Value) -> Result<Value, String> {
    let v: VisitEvidence = serde_json::from_value(evidence.clone()).map_err(|e| e.to_string())?;
    let owner = UseId {
        revision: v.revision.clone(),
        path: v.path.parse()?,
    };
    let (b, leaf) = model
        .resolve_use(&owner)
        .ok_or("unresolved revision or path")?;
    let mut findings = vec![];
    let mut observations = vec![];
    let mut context = BTreeMap::new();
    let mut intervals = vec![];
    let mut coverage = None;
    let boundary = if leaf.is_none() {
        crate::boundary(model, &v.revision, &v.path)
    } else {
        None
    };
    if let Some(t) = &v.timeline {
        if !matches!(t.clock.as_str(), "elapsed" | "operating")
            || t.source.trim().is_empty()
            || micros("0", &t.unit).is_none()
            || t.readings
                .values()
                .flatten()
                .chain(t.calendar.iter().flat_map(|c| c.cutoffs.values()))
                .any(|n| t.convert(n).is_none())
        {
            return Err("invalid timeline or precision".into());
        }
        coverage = t.parts.as_ref().map(|parts| match t.cover(parts) {
            Ok(true) => "complete",
            Ok(false) => "gap or overlap",
            Err(Gap::Unknown) => "unknown",
            Err(Gap::Conflict) => "conflict",
        });
        for measure in ["lead_time", "wait_time", "setup_time", "processing_time"] {
            let (start, end) = events(measure, t.setup_absent);
            let result = t.duration(measure);
            let status = match result {
                Ok(_) => "known",
                Err(Gap::Unknown) => "unknown",
                Err(Gap::Conflict) => "conflict",
            };
            intervals.push(json!({
                "measure":measure,"events":[start,end],"clock":t.clock,
                "source":t.source,"status":status,"value":result.ok(),
                "unit":"us","statistic":"individual","cohort":v.run
            }));
        }
    }
    let primary = leaf.map_or(&b.definition.interface.criteria, |s| s.criteria.as_ref());
    let base = Check {
        v: &v,
        b: &b,
        attached: false,
        owner: &owner,
    };
    for (attached, c) in [(false, Some(primary)), (true, b.attachment)] {
        let Some(c) = c else { continue };
        let checker = Check { attached, ..base };
        findings.extend(c.requirements.iter().map(|r| checker.report(r)));
        for (field, ids) in &c.context {
            context.insert(field, ids.iter().map(|t| &t.value).collect::<Vec<_>>());
        }
        for o in &c.observations {
            for (stat, q) in &o.results {
                observations.push(json!({
                    "measure":o.measure.value,"events":events(&o.measure.value,None),
                    "origin":o.measure.span.start,"statistic":stat.value,
                    "value":q.value,"unit":q.unit,"basis":o.basis,"clock":o.clock,
                    "cohort":o.cohort,"observation_count":o.count,"observation_unit":o.unit
                }));
            }
        }
    }
    let definition = DefinitionKey {
        revision: v.revision.clone(),
        declaration: b.declaration.parse()?,
    };
    Ok(json!({
        "use":owner,"definition_key":definition,
        "file":model.file,"revision":v.revision,"path":v.path,
        "run":v.run,"visit":v.visit,"definition":b.definition.id.value,
        "boundary":boundary,"evidence":evidence,"assumptions":v.assumptions,
        "context":context,"observations":observations,"intervals":intervals,
        "coverage":coverage,"findings":findings
    }))
}
