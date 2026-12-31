# S1 compiler cases

Adopted S1 expectations for the [Yellow Belt design](../../../../docs/language_specification.md). Run these against the rewrite’s first implementation milestone. Each YAML file is a complete stream. Positions are one-based line and column at the start of the offending scalar or collection. Paths start at the root. Occurrence predictions assume one ordinary root visit. These files are outside the released suite.

| Input | Rules | Expected observation |
|---|---|---|
| [A](a.flo) | FILE-01, ATOM-01 | Root fulfil_order, Atom, one occurrence, duration unknown. Reject under the released contract. |
| [B](b.flo) | FORM-01 | FORM_INVALID at 2:8. An empty steps list cannot encode Skip. Compare A with the wider design’s empty outcome. |
| [C](c.flo) | SEQ-01 | clean contains wash then dry. Two atomic occurrences. Wash [1,3] and dry [3,5] fit. Dry [1,3] and wash [3,5] violate order without making the source invalid. |
| [D](d.flo) | BIND-01, BIND-02 | Root fulfil_order. Both incoming and outgoing target inspect at 7:10. Distinct paths fulfil_order/incoming and fulfil_order/outgoing. Two inspection occurrences. |
| [E](e.flo) | DIAG-01 | UNKNOWN_REF at 3:10. No result. Compare the forward reference in D. |
| [Duplicate use](duplicate-use.flo) | BIND-01 | DUP_USE at 4:10, first key at 3:10. |
| [Duplicate definition](duplicate-definition.flo) | BIND-01 | DUP_DEF at 3:10, first declaration at 1:10. |
| [Cycle](cycle.flo) | BIND-01 | REF_CYCLE at 7:10, through the edge at 3:10. |
| [Duplicate key](duplicate-key.flo) | FILE-02 | YAML_INVALID at 2:1, first key at 1:1. Detect before building a dictionary. |
| [Shared body](shared-body.flo) | BIND-02 | One inspect body, four ordered atomic paths. Incoming and outgoing must retain distinct descendants. |
| [Local only](local-only.flo) | BIND-01 | UNKNOWN_REF at 4:10. A sibling inline step cannot supply the file definition. |
| [Phase order](phase-order.flo) | DIAG-01 | FORM_INVALID at 6:8 precedes lookup of the earlier missing reference. |
| [Unused cycle](unused-cycle.flo) | BIND-01 | REF_CYCLE at 5:10 even though the root never calls inspect. |
| [Ambiguous step](ambiguous.flo) | FORM-01 | FORM_INVALID at 4:5 on the second discriminant. |

As a mutation test, rename the display name of inspect in D. Its paths and targets must stay fixed. Remove the second document and the first reference must fail at 3:10. Keep negative fixtures intact when running YAML formatters.

## Comparing a compiler result

[Expected observations](expected.json) give a test projection, independent of the compiler’s internal representation. List the stream definitions in source order. Walk the root in sequence order, following references under their local keys. Record the paths of the resulting atomic uses in `atoms`. For references record the first character of the target scalar at the use and at the file-level declaration. On rejection compare the first error and its locations. All positions count from the start of the stream, including separators. This file describes small test cases only. A production compiler need not expand a shared subtree to validate it.
