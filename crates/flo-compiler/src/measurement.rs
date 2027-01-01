use crate::{
    Error, Result,
    reader::{Kind, Node},
};
use flo_core::*;
use std::collections::HashMap;

impl Node {
    fn required(&self, key: &str) -> Result<&Node> {
        self.mapping()?
            .iter()
            .find(|(k, _)| k.key() == Some(key))
            .map(|(_, v)| v)
            .ok_or_else(|| Error::form(self.span))
    }
    fn clock(&self) -> Result<String> {
        let c = self.required("clock")?;
        match c.key() {
            Some(s @ ("operating" | "elapsed")) => Ok(s.into()),
            _ => Err(Error::new("CLOCK", c.span)),
        }
    }
    fn civil(&self, deadline: bool) -> Result<String> {
        let field = if deadline { "by" } else { "at_or_before" };
        self.fields(if deadline {
            &["by", "day", "clock"]
        } else {
            &["at_or_before", "clock"]
        })?;
        let n = self.required(field)?;
        let s = n.key().unwrap_or("");
        if self.required("clock")?.key() != Some("local")
            || deadline && self.required("day")?.key() != Some("same_day")
            || !n.quoted
            || s.len() != 5
            || !s.is_ascii()
            || s.as_bytes()[2] != b':'
            || !s
                .bytes()
                .enumerate()
                .all(|(i, b)| i == 2 || b.is_ascii_digit())
            || &s[..2] > "23"
            || &s[3..] > "59"
        {
            return Err(Error::new("CLOCK", n.span));
        }
        Ok(s.into())
    }
    fn numeric(&self) -> Result<&str> {
        match &self.kind {
            Kind::Other(s) => Ok(s),
            _ => Err(Error::form(self.span)),
        }
    }
    fn quantity(&self) -> Result<Quantity> {
        self.fields(&["value", "unit"])?;
        let value = self.required("value")?.numeric()?;
        let unit = self.required("unit")?.text()?.value;
        let micros = micros(value, &unit).ok_or_else(|| Error::new("QUANTITY", self.span))?;
        Ok(Quantity {
            value: value.into(),
            unit,
            micros,
        })
    }
    fn people_or_place(&self, field: &str) -> Result<Vec<Text>> {
        if field == "location" && self.key().is_some() {
            Ok(vec![self.identifier()?])
        } else {
            self.names(true)
        }
    }
    fn predicate(&self) -> Result<Predicate> {
        let [(k, v)] = self.mapping()? else {
            return Err(Error::form(self.span));
        };
        let (item, property) = k
            .key()
            .and_then(|s| s.split_once('.'))
            .ok_or_else(|| Error::new("PROPERTY_PATH", k.span))?;
        if property.contains('.') || property.is_empty() || item.is_empty() {
            return Err(Error::new("PROPERTY_PATH", k.span));
        }
        let expected = match &v.kind {
            Kind::True => Expected::Boolean(true),
            Kind::Other(s) if s.eq_ignore_ascii_case("false") => Expected::Boolean(false),
            Kind::String(s) => Expected::Category(s.clone()),
            _ => return Err(Error::new("PROPERTY_VALUE", v.span)),
        };
        Ok(Predicate {
            domain: Default::default(),
            subject: Text {
                value: item.into(),
                span: k.span,
            },
            property: property.into(),
            expected,
        })
    }
    fn rule(&self) -> Result<Requirement> {
        let id = self.required("id")?.identifier()?;
        let mut r = Requirement {
            id,
            name: None,
            description: None,
            when: None,
            test: None,
        };
        for (k, v) in self.mapping()? {
            let field = k.key().ok_or_else(|| Error::form(k.span))?;
            let test = match field {
                "id" => continue,
                "name" => {
                    r.name = Some(v.label()?);
                    continue;
                }
                "description" => {
                    r.description = Some(v.label()?);
                    continue;
                }
                "when" => {
                    r.when = Some(match v.mapping()? {
                        [(key, t)] if key.key() == Some("start") => {
                            Condition::Start(t.civil(false)?)
                        }
                        _ => Condition::Property(v.predicate()?),
                    });
                    continue;
                }
                "deadline" => Test::Deadline(v.civil(true)?),
                "at_start" | "at_end" => Test::Property {
                    instant: field.into(),
                    predicate: v.predicate()?,
                },
                "lead_time" | "processing_time" | "wait_time" => {
                    v.fields(&["clock", "maximum"])?;
                    Test::Duration {
                        measure: field.into(),
                        clock: v.clock()?,
                        maximum: v.required("maximum")?.quantity()?,
                    }
                }
                "performed_by" | "uses" | "location" => Test::Context {
                    field: field.into(),
                    required: v.people_or_place(field)?,
                },
                _ => return Err(Error::form(k.span)),
            };
            if r.test.replace(test).is_some() {
                return Err(Error::new("MULTIPLE_TESTS", k.span));
            }
        }
        if r.test.is_none() && r.description.is_none() && r.name.is_none() {
            return Err(Error::form(self.span));
        }
        Ok(r)
    }
}

pub(super) fn field(c: &mut Criteria, k: &Node, v: &Node) -> Result<()> {
    let measure = k.text()?;
    match measure.value.as_str() {
        "requirements" => {
            let mut seen = HashMap::new();
            for n in v.list()? {
                let r = n.rule()?;
                if let Some(first) = seen.insert(r.id.value.clone(), r.id.span) {
                    return Err(Error::new("DUP_REQUIREMENT", r.id.span).related(first));
                }
                c.requirements.push(r)
            }
        }
        "performed_by" | "uses" | "location" => c
            .context
            .push((measure.value.clone(), v.people_or_place(&measure.value)?)),
        _ => {
            v.fields(&[
                "basis",
                "clock",
                "observation_count",
                "observation_unit",
                "cohort",
                "results",
            ])?;
            let count = v
                .required("observation_count")?
                .numeric()?
                .parse::<usize>()
                .ok()
                .filter(|n| *n > 0)
                .ok_or_else(|| Error::form(v.span))?;
            let results = v
                .required("results")?
                .mapping()?
                .iter()
                .map(|(k, v)| Ok((k.identifier()?, v.quantity()?)))
                .collect::<Result<Vec<_>>>()?;
            if results.is_empty() {
                return Err(Error::form(v.span));
            }
            c.observations.push(Observation {
                measure,
                basis: v.required("basis")?.identifier()?.value,
                clock: v.clock()?,
                count,
                unit: v.required("observation_unit")?.identifier()?.value,
                cohort: v.required("cohort")?.label()?.value,
                results,
            });
        }
    }
    Ok(())
}
