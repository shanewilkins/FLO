# Workflow patterns in FLO

Working appendix to the [Yellow Belt specification](../language_specification.md). The comparison uses the pattern IDs and context conditions in Russell, ter Hofstede, van der Aalst and Mulyar, [Workflow Control-Flow Patterns: A Revised View](https://pure.tue.nl/ws/files/2456784/710796038377571.pdf). Consult the individual definitions before assigning full coverage. The questions below concern what an author can **describe**. FLO supplies no engine that fires transitions.

## First five comparisons

WCP1 has a complete [S1 encoding](../../tests/fixtures/compiler/s1/c.flo). An ordinary completed visit has one wash followed by one dry. A dryer starting before washing finishes contradicts SEQ-01. The [released linear example](../../examples/reference/linear.flo) illustrates the corresponding sequence of graph nodes.

Use this complete candidate file for WCP2 and WCP3. Both branches concern the same order.

~~~yaml
process: prepare_order
steps:
  - process: receive
  - parallel: preparations
    branches:
      - steps:
          - process: print_ticket
      - steps:
          - process: fetch_bag
    join: {id: prepared}
  - process: pack
~~~

For WCP2, either task may start first after receipt. Both are required. A history with only printing followed by packing fails. For WCP3, packing can start once both tasks finish. A second completion of packing attributable to the other branch fails. PAR-01 describes the pair directly in this structured context. It says nothing about arbitrary incoming edges from outside the block.

For WCP4 and WCP5, use mutually exclusive findings.

~~~yaml
process: release
steps:
  - decision: inspect
    outcomes:
      accepted:
        - process: seal
      defective:
        - process: repair
  - process: record_result
~~~

One inspection selects exactly one path (WCP4). A visit that takes both fails CHOICE-01. The common continuation follows whichever arm completed (WCP5). It need not wait for the unselected arm. This encoding derives the merge from the enclosing sequence. If two arms can both arrive, the precondition has changed.

| ID | Released comparison | Proposed descriptive reading |
|---|---|---|
| 1 | Direct adjacency | Direct in S1 |
| 2, 3 | Unresolved pending graph history criteria | Direct together for fixed structured arms |
| 4 | Decision outcomes exist, behavioral comparison pending | Direct given one finding |
| 5 | Unresolved pending arrival assumptions | Derived from exclusive choice and sequence |

## Cases that expose limits

- **WCP9.** Start packing on the first completion while the other work continues, then reset only after all arrivals. PAR-01 waits for all. Choice removes a required arm. Neither captures this discriminator.
- **WCP14.** Sorting provides a finite roster before cleaning starts. [C1](../white_paper.md#c1) gives a collection body. Set parallel mode for independent visits and require all members before preparation. Investigate WCP15 separately if sorting can add members during cleaning.
- **WCP20.** An order cancelled during washing is different from a normally completed order with a result labelled cancelled. The candidate algebra has no general interruption rule. Preserve this as a gap.

## Comparison inventory

The following ranges cover the remaining review work in the cited edition. For each ID, record the activation condition, outcomes, release rule, smallest encoding, a permitted and a forbidden history, and any external assumptions. Rate each dialect separately as direct, derived, partial, unsupported or unresolved. Until reviewed, unlisted judgments remain unresolved.

| IDs | Question to test |
|---|---|
| 6–8, 37–38 | Which paths were selected and which arrivals can still occur? |
| 10–11, 21–22, 43 | How can work recur, and when does the whole case end? |
| 12–15, 26–27, 34–36 | When is membership known, and can a subset release the next activity? |
| 16–18, 39–40 | What determines the next enabled activity and what overlap is permitted? |
| 19–20, 25 | Which pending or active work can be withdrawn? |
| 23–24 | Does an external signal persist until the recipient can use it? |
| 28–33 | What happens to later arrivals after a threshold is reached? |
| 41–42 | How does the number of active threads change? |

No coverage percentage follows from these examples. Data, resource and exception patterns need separate source inventories.
