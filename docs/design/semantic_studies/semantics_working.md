# FLO semantics working notes

## 1. What does P followed by Q commit us to?

Discussion draft for [phase 1](semantics_completion_plan.md). [Study II](knowledge_omission_study.md) leaves unanswered questions open while allowing a construct to settle particular questions. Which questions does sequence settle?

### Three different assertions

Take P and Q to be distinct atomic uses for one order. Read the following as claims about an ordinarily completed visit to the region under discussion.

| Reading | P alone | P X Q | P P Q |
|---|---|---|---|
| Every Q has an earlier completed P | Fits vacuously | Fits | Fits |
| Some completed P precedes some Q | Fails | Fits | Fits |
| The visit realizes the sequence at the stated resolution | Fails | Depends on whether X survives abstraction | Fails if both P visits survive |

The first allows an entire completed visit with neither activity. The second allows Q P Q. The third requires us to explain how we recognize the work that counts.

### Candidate default

An expression specifies a pattern. A current-state assertion applies that pattern to every applicable visit, unless qualified. Identify the undertaking and the boundaries of the region independently of the steps whose presence is at issue. At the root, an applicable order cannot escape the test by failing to enter its first step. Within a choice, only the selected branch is required.

For one ordinary completion of P followed by Q, require one visit to each use at this resolution, with P completing before or at the start of Q. Allow delay. Apply the rule to all work retained by the account of this region. Establish what counts independently of whether the resulting history fits.

For the simple serial examples only, let π retain the occurrences in view, map them to the roles being described and preserve their order and multiplicity. The proposed completed pattern is π(h) = ⟨P,Q⟩, together with the completion-before-start constraint. This illustration assumes known role assignments and boundaries. It is insufficient for concurrency or uncertain correlations.

| Actual work in one applicable visit | Consequence |
|---|---|
| P Q | Fits if the timing constraint holds. |
| P X Q | Fits if X lies outside the view or inside an atom. Fails if X is a separate retained step. |
| P alone, ongoing | Consistent so far. No assurance of eventual completion. |
| P alone, declared ordinarily complete | Fails. |
| Q without any preceding P | Fails as soon as Q starts. |
| Neither, declared ordinarily complete | Fails. |
| P P Q | Fails for two distinct visits to this P. Two internal attempts during one P can fit. |

These are histories, not log rows. A second record may report the same occurrence. A missing record may hide real work. A cancellation after P raises a separate question about allowed exits. A claim restricted to ordinary completions cannot by itself tell us whether any order ever finishes.

### The test for the default

Take P as inspection and Q as notification. An attendant inspects, corrects a defect, reinspects and sends the message. A view of inspections and messages retains both inspections even if correction is hidden. A view of preparation and notification may contain one preparation with both checks inside. Calling both views “inspection followed by notification” would conceal a change of unit.

Should an author who knows only that notification requires prior inspection be able to say exactly that? A precedence claim can express this without committing to a visit count or promising a notification. Decide whether this weaker claim deserves its own form, and how a reader knows which occurrences a view retains. No surface syntax decision is needed yet.
