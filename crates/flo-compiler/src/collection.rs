//! Private collection syntax. A stage has one lexical body, independent of roster size.
use super::*;
pub(super) fn stage(n: &Node) -> Result<Syntax> {
    let fields = n.fields(&[
        "for_each",
        "as",
        "id",
        "mode",
        "order",
        "steps",
        "requirements",
        "collect",
    ])?;
    let source = fields["for_each"].identifier()?;
    let key = fields
        .get("id")
        .map(|x| x.identifier())
        .transpose()?
        .unwrap_or_else(|| Text {
            value: String::new(),
            span: source.span,
        });
    let member = fields.get("as").map(|x| x.identifier()).transpose()?;
    let mode = match fields.get("mode") {
        None => Mode::Unknown,
        Some(m) => match m.key() {
            Some("unknown") => Mode::Unknown,
            Some("parallel") => Mode::Parallel,
            Some("sequential") => Mode::Sequential,
            _ => return Err(Error::form(m.span)),
        },
    };
    let order = match fields.get("order") {
        None => None,
        Some(o) if mode != Mode::Sequential => {
            return Err(Error::new("ORDER_REQUIRES_SEQUENTIAL", o.span));
        }
        Some(o) => Some(match o.key() {
            Some("receipt") => Order::Receipt,
            Some("any") => Order::Any,
            _ => return Err(Error::form(o.span)),
        }),
    };
    let collect = fields
        .get("collect")
        .map(|n| interface::bindings(n))
        .transpose()?
        .unwrap_or_default();
    let mut receipt_checks = vec![];
    if let Some(r) = fields.get("requirements") {
        let mut seen = HashMap::new();
        for req in r.list()? {
            let f = req.fields(&["id", "selection_order"])?;
            let id = f
                .get("id")
                .ok_or_else(|| Error::form(req.span))?
                .identifier()?;
            if let Some(first) = seen.insert(id.value.clone(), id.span) {
                return Err(Error::form(id.span).related(first));
            }
            let test = f
                .get("selection_order")
                .ok_or_else(|| Error::form(req.span))?;
            if test.key() != Some("receipt") {
                return Err(Error::form(test.span));
            }
            receipt_checks.push(id)
        }
    }
    let body = fields.get("steps").ok_or_else(|| Error::form(n.span))?;
    let steps = body
        .list()?
        .iter()
        .map(|child| shape(child, false, true))
        .collect::<Result<Vec<_>>>()?;
    if steps.is_empty() {
        return Err(Error::form(body.span));
    }
    let mut interface = Box::<Interface>::default();
    interface.criteria.requirements = receipt_checks
        .iter()
        .map(|id| Requirement {
            id: id.clone(),
            name: None,
            description: None,
            when: None,
            test: Some(Test::Receipt),
        })
        .collect();
    Ok(Syntax {
        tag: "for_each",
        key,
        steps,
        span: n.span,
        stage: Some(Box::new(CollectionStage {
            source,
            member,
            mode,
            order,
            collect,
            receipt_checks,
        })),
        reference: None,
        name: None,
        bindings: vec![],
        interface,
        routes: None,
        next: None,
        arms: vec![],
        join: None,
    })
}
