# Study IV — What survives composition?

**0.5.3 bounded desk study, complete.** Keep the tree of process
expressions as the working choice. Preserve the immediate parent of every
use, the binding of every public result and the arms belonging to each
reunion. A replacement can fit its caller while changing which conclusions
the caller can draw about completion. State the promise before judging
the replacement.

## Candidate interpretation

For this trial, read a process expression in a context that supplies an
ordinary continuation and bindings for any named results. Each expression
describes an entry, work occurrences, the relations among them and the
ways out. Retain the tree of named uses alongside these facts. A use is
a position in the description. A case may visit it more than once.

These are descriptive rules. The continuation identifies what follows
on a given path. It supplies no scheduler, probability or elapsed time.

| Form | Interpretation in the enclosing context |
|---|---|
| Atomic work | Introduce one addressable occurrence with its kind, assignments and evidence. On ordinary completion continue to the supplied destination. A queue and a deliberate wait retain distinct kinds. |
| Start and end | Mark the scope's entry and terminal boundary. Reaching the end has no further continuation in that scope. |
| Empty work | Pass directly to the continuation, retaining the incoming outcome and relationship facts. An undescribed interior remains open. |
| Sequence P then Q | Interpret Q with the enclosing continuation. Give its entry to P as the ordinary continuation. Preserve explicit exits from P. |
| Evaluated choice | Retain the decision and its outcome labels. For each result interpret its associated body with the same enclosing continuation. One selected outcome determines the path for a visit. |
| Required parallel work | Give each arm its own entry and the same owned reunion. Require all arms of this occurrence before continuing once. Impose no order between arms. Separate constraints may limit overlap. |
| Named group | Keep its identity, immediate parent and entry. Interpret its body in that boundary. The group adds no work. A legacy parent with independent work needs separate treatment. |
| Reference | Resolve the definition at this use with distinct local identities and this caller's continuations. Preserve the link to the definition. |
| Public result | Bind the producing occurrence and any decision outcome to a result of the nearest enclosing use. Follow the caller's matching response. Naming the result adds no visit. |
| Explicit local continuation | Replace ordinary fall-through for this path with its declared local destination. Keep relationship evidence. A back edge permits another visit. It supplies no guarantee of eventual exit. |

The final rule requires references across the tree. Resolve local names
in their enclosing scope and check every crossing. A finite tree can
describe a repeating route without recursively expanding its visits.
The structured core covers construction of new combinations. It does
not promise that arbitrary pieces of an existing graph can be extracted.

## Decision table

The [trial](../../../scripts/studies/composition_study.py) compiles paired miniFLO
sources and compares four observations. Operational comparison keeps all
exported facts and multiplicities while ignoring node and edge list order.
The group comparison retains entry, named members, definition and result
bindings while ignoring member and result-source listing order. The other
two comparisons check immediate ownership and split, join, arm entry and
membership. Equality here is limited to those observations.

| Distinction | Expected answer | Observed result | Design consequence |
|---|---|---|---|
| Sequence association | Moving parentheses preserves ordinary work and labeled paths. | Both nestings of receive, decide whether to wait, send matched the independent path calculation and each other operationally. The named pair changed members and owners. | Reassociate anonymous sequences. Keep named boundaries observable. |
| Empty work | An empty path is a two-sided identity for ordinary sequence. | Both path identities held. An empty decision outcome matched an explicit edge to the continuation. Adding a release label changed the export. | Eliminate empty work only if the relationship survives. |
| Order of branches | Reordering whole alternatives is harmless when labels, bodies and arm identities travel together. | All six arm orders crossed with both outcome orders preserved all four observations. Reassigning repair to the normal outcome changed the operational model. | Ignore presentation order for these constructs. Preserve label-to-body bindings. |
| Inline substitution | The same body under the same occurrence ID should yield the same facts. | Inlining the incoming inspection inside a choice preserved all four observations, including the outgoing use. | Support a local inline form and a named reference with the same interpretation. |
| Refinement | An additional seal check can fit the existing caller. | A nested verification group changed internal work but preserved external nodes, crossing and external edges, result bindings and the outgoing inspection. | Specify the caller's observable contract. Internal measures may need new evidence. |
| Progress | Matching result names alone should leave progress open. | A retry before the seal check preserved the same caller comparison. Only this replacement added a reachable internal cycle. | If a claim depends on eventual completion, recheck that claim after substitution. |
| Swapped results | A caller can distinguish results even when the current destination is shared. | Swapping acceptable and corrected preserved the flat laundry export and changed the group index. Redirecting only corrected past the queue made the operational difference visible. | Check result producers as well as targets. One caller can conceal a difference another caller exposes. |
| Escaped arm | All required branches must stay inside their own block until reunion. | Both a jump to the end and a jump into a sibling passed flat validation with **three incoming join edges for three arms**. The structured compiler rejected both. | Validate ownership and paths to the correct reunion before flattening. |
| Reversed nesting | Reversing named containment should be detectable. | The flat export, normalized group index and arms all matched. Only immediate ownership changed. | Carry direct parentage through any exchange claiming to preserve refinement. |

## Three consequences for the rewrite

### A list of members loses hierarchy

Consider two ways of naming exactly one activity.

```text
order(pair(receive))
pair(order(receive))
```

In each description both groups enter at receive and contain exactly
the same leaf. A map showing only the leaves, or a comparison using the
two sets of descendants, cannot tell which group to open first. The
prototype already records the missing fact in its internal ownership
map. Preserve it when projecting or exchanging the resolved description.
The author already supplied it by nesting the expressions.

### Matching the caller is a limited claim

The [inspection fixture](../miniflo/inspection.mini) uses one definition at
receipt and again at shipment. The first replacement expands verification
to verify and check the seal. The second allows a return to verify before
the seal check. Both still expose acceptable and damaged with the same
producers and responses. Under Study III's assumption that every offered
outcome may recur indefinitely, the retry permits an infinite path.

This separates three useful judgments. Inlining can preserve the whole
description under the tested observations. Refinement can preserve a
particular external interface. A stronger promise such as guaranteed
completion needs its own argument. The caller comparison holds entry
and exit step IDs fixed here. It does not establish a general rule for
renaming, changed responsibility, timing or measurement coverage.

### Counting arrows can give exactly the expected answer for the wrong reason

Arm C either goes straight to the join or first visits repair. It therefore
supplies two possible incoming edges for one required arm. When A escapes,
B supplies one and C supplies two. Counting three arrows appears to
confirm all three branches. Following their origins reveals the missing
arm. Even structural validation only establishes a route back from each
member. It cannot prove eventual arrival or identify the loads in an
observed order.

## Proof obligations and limits

1. For the ordinary fragment, show that composing continuations yields
   the same labeled paths under reassociation and empty work. The trial
   uses concatenation of finite labeled paths and the singleton set
   containing the empty path. It checks one acyclic example independently
   against both compiler outputs. Concatenation alone cannot express
   overlap, ownership or divergence.
2. Show that resolving uses preserves scope, prevents capture of private
   names and binds each public exit to the intended response, including
   nested forwarding. Establish the conditions under which a compatible
   replacement preserves the observations promised by every allowed caller.
3. Show that permuting whole arms preserves the required participants
   and partial order. Prove that the projection retains the correct
   reunion for each activation. The experiment compares static structure
   and leaves overlapping visits and variable load counts open.
4. For loops specify which progress assumptions justify completion claims.
   For each supported projection check that every projected behavior has
   a source explanation and every promised source behavior survives.
   Include result bindings, parentage and evidence in that check wherever
   the projection promises them.

No general soundness or completeness proof was attempted. The tests use
the existing experimental compiler and public export. They do not add
production syntax or establish that another formalism would fare worse.

**Conclusion.** This closes the four desk studies. The
[synthesis](semantic_studies.md) distinguishes an available exit from
guaranteed termination and collects the questions for the white paper.

**Practitioner feedback.** None collected.

## Reproduction

From FLO with the repository environment active, run

```sh
python -m scripts.studies.composition_study | cmp - docs/design/semantic_studies/composition_study.json
python -m pytest -q -n0 tests/unit/test_composition_study.py
```

The [saved comparisons](composition_study.json) record equality by
observation. A false comparison can be the expected result of a negative
control. The [tests](../../../tests/unit/test_composition_study.py) specify
those expectations. No sibling checkout is required.
