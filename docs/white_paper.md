# FLO — A language for describing organizational processes

Shane M. Wilkins · Yellow Belt design draft 0.1 · Based on the 28 December 2026 manuscript

## Executive summary

A laundry can shorten its reported turnaround by sending customers a message while their clothes still need folding. To discover what changed, we have to distinguish the work, the promise the shop made and the event its software recorded.

FLO is a language for writing down those distinctions. A team can begin with one line for the whole undertaking, open one part of it for investigation and use the resulting description to draw a map or interpret records. The central design question is what a reader can still count on when the level of detail changes. A wash and a dry belong to a load. The promise belongs to an order.

We develop the language through two questions. Can we account for every bag that went into the laundry? Could sending messages more often have saved six missed deadlines on a simulated Friday? The first question shows why counts alone can mislead. The second gives us a useful conclusion even with an incomplete account of the shop.

This paper describes the proposed Yellow Belt language. The [FLO Language Specification](language_specification.md) identifies a smaller first compiler trial, S1. Only examples explicitly marked S1 use that subset throughout. To try the released language, use the [current laundry example](../examples/reference/book_washnfold.flo) and [user manual](user_guide.md#flo-reference-guide).

## Wash n’ Fold

Suppose a laundry promises to notify customers when their orders are ready.
At Wash n’ Fold the shop measures turnaround from drop-off to notification.
One day it starts sending notifications as soon as the clothes come out of the dryer. Reported turnaround improves, and customers who arrive promptly get to watch someone fold their clothes.

Imagine asking a customer how long the job took. We might hear when the customer dropped off the clothes, got the message, arrived to collect the order or finally walked out with it. A time reported to the nearest minute is little help until we know which interval it measures.

FLO is part of the Modern Process Improvement project. We want the people who do the work to be able to correct our account of it. We also want an analyst to be able to reproduce a disputed calculation. Those aims meet when an attendant can point to a step on the map and explain exactly why the time attributed to it belongs somewhere else.

An attendant receives an order, issues a ticket, and sorts and tags the clothes.
An order may fill several loads.
The loads wait for release, go through washing and drying, and come back together for folding and packaging.
An attendant checks the package and puts right any defects they find.
Packages that pass the check and those that have been corrected enter the same notification queue.
Staff stage the order for collection and the shop sends the customer a readiness message.

We will follow an order from drop-off to notification.
Collection and payment lie outside the boundary we have chosen.
The shop handles orders, the machines handle loads, and the customer receives one promise about the whole order.
Keeping track of those three facts will take us a long way.

Our observations come from *Friday 91*, the name of the simulated day selected for this case.
The shop handled 39 orders that day.
We will follow one of them, WNF-003, to see what we can learn from the records and what we would still need to ask an attendant.
The conversations and proposed changes are illustrative.
The simulation lets us check our reasoning against known records.
Whether the same account fits a working laundry is a question for the people investigating that shop.

For Friday we have two files. The activity log records work on orders and individual loads. The order summary reports one row per order. Both use operating minutes from 7 a.m., pausing while the shop is closed. The [records and event mapping](white_paper.md#friday-records) give the exact columns.

| Event for WNF-003 | Operating minute |
|---|---:|
| Customer enters the drop-off queue | 12.1 |
| Shop finishes sending the message | 178.4 |

The interval is 166.3 operating minutes. The order summary calls the second reading “Ready and notified”. We know what it establishes because we can trace it back to the end of the notification activity. To establish readiness independently we would need another observation.

## What a description owes its readers

### Elicitation of tacit knowledge

Writing a description should help practitioners discover what they have taken for granted.
An attendant tells us that washing comes before drying.
We ask whether the first load of an order can go into the dryer while the second is still in the washer.
What seemed obvious about a load turns out to be an open question about an order.

Where the answer matters, FLO should prompt us to make the relationship explicit.
A useful diagnostic should identify the work in question and suggest what to ask the people who do it.
If nobody knows the answer, we should be able to keep what we have learned and see which conclusions must wait for further investigation.

### One account at several resolutions

On the manager’s map, cleaning might occupy one box. On the attendant’s map, two loads go to different washers and dryers. An analyst following the same order needs to know how those two maps correspond.

Three commitments guide the design.

1. **Keep the subject identifiable.** Opening cleaning reveals two loads. Neither the customer count nor the number of promises doubles.
2. **Keep the claim visible.** “Staff inspect each package” describes practice. “Staff must inspect each package” supplies a standard against which practice can be judged. A skipped inspection can be important evidence about this very process.
3. **Keep track of what is unknown.** Leaving the release policy unspecified permits us to investigate it. Assigning staff discretion would settle a question we have yet to ask.

A map and an analysis can omit different details. Each should preserve the distinctions on which its conclusions depend. The [design rationale](white_paper.md) develops the criteria behind these choices.

## The Semantics of FLO

### A description, a history and a judgment

A description gives us expressions for work. A history concerns the particular occasions on which people or machines did that work, the objects involved and the order of events. A record is evidence about a history. Two records may describe one inspection, and an inspection can go unrecorded.

Before asking whether a history conforms, fix the reference and its scope. Which order are we following? Which version of the procedure applied? Was this an express order? A customer whose order missed the deadline still placed an order. If we used timely completion to identify the process, we would discard the very failures we wanted to study.

Suppose South approves a new inspection procedure on Friday for use from Monday. North begins a trial of the same revision on Wednesday. The FLO file can describe the inspection once. To judge a particular order we also need the site’s adoption or trial record. The approval date alone cannot tell us which procedure applied.

We can also ask whether two histories count as the same variant. Two orders may follow the same route through receipt, cleaning and notification. If one needed a correction, a comparison that retains inspection outcomes can separate them. A report of the number of variants needs to tell us which differences it ignored.

### Building a process out of processes

Treat an expression as a tree. A leaf can describe a whole activity whose details we have chosen to leave alone. Each enclosing expression tells us how to combine its parts. The following rules concern ordinary completion. They do not guarantee that the work will finish.

| Expression | What a completed visit entails |
|---|---|
| Atom | One occurrence at the chosen resolution. We have assigned no duration. |
| Empty path | No work on this path. |
| Sequence $P;Q$ | Complete $P$ before beginning $Q$. There can be a gap. |
| Choice | Take one labelled alternative. Preserve the finding even if the paths rejoin. |
| Parallel composition | Complete every required arm. Continue once after they have all finished. |
| Repetition | Make another pass through the specified body when the relevant outcome calls for it. |
| Collection iteration | Visit the body for each member under the stated ordering policy. |

Consider a package that fails inspection. Correction takes time. Only when that work finishes can the procedure report that the package has been corrected. If the shop checks it again, the first failed inspection remains part of the history. If staff have no authority to release it, the order may get stuck. A well-formed description can expose that problem.

Compare two findings about a damaged package in the supervisor’s queue. “We haven’t learned who can release it” leaves the continuation **unknown**. “Nobody has authority to release it” describes a **blocked** route under the current rules. Both belong on a map. Drawing an arrow from the queue to notification would give the first team an answer it lacks and hide the second team’s problem.

A **definition** describes a procedure, a **use** locates it in a larger account, and a **visit** is one occasion at a use. One inspection procedure used at receipt and shipment gives two uses. One incoming inspection and two outgoing inspections give three visits. The distinction lets us change the wording of the shared procedure in one place while asking where the extra inspection took place.

### Two meanings of “wash, then dry”

Let $W_i$ and $D_i$ denote washing and drying load $i$. Write $P \parallel Q$ when both parts must finish and the expression imposes no order between them. For an order with two loads the attendant’s words admit two readings.

$$
A = (W_1;D_1) \parallel (W_2;D_2)
$$

$$
B = (W_1 \parallel W_2);(D_1 \parallel D_2)
$$

In A each load can go to drying after its own wash. In B the last wash must finish before the first drying starts. Both arrangements require both loads to finish drying before the order proceeds. Parallel composition permits overlap. A shortage of dryers might still force the loads to take turns.

Suppose the washes finish at minutes 55 and 60. The first load begins drying at 57 and the second at 62. This history fits A and contradicts B. Move the first drying start to 61 and the history fits both. With a single load we could never distinguish these arrangements by their ordering.

For WNF-003 the washes ended at 55.1 and 56.3. Drying began at 57.0 and 57.6. The later wash ended before either drying began. The records therefore leave the shop’s rule open. We now know what to ask an attendant. If a dryer were free at 55.1, could the first load go in?

### Opening a box without changing the question

Suppose we replace cleaning with A. To compare the two views we identify the same incoming loads, the same order, the start and finish of cleaning and the result available to preparation. The detailed account explains the work inside the interval. We cannot charge that interval a second time just because the map also names the group.

A different shop might require an attendant to gather the bags and wheel a cart to the bench. Collapsing that work into a join would erase a real activity. The join says when all the branches have finished. The trip to the bench takes an attendant and some time.

This distinction matters for measurement. Two dryers running together for ten minutes contribute twenty machine-minutes. Over that period the customer waits ten minutes. To recover elapsed time by addition we need intervals on a common clock that cover the period exactly once. Missing intervals and overlaps both matter. The safest calculation for our customer still uses the readings at drop-off and notification.

### What the evidence warrants

Imagine all histories consistent with the observations and with explicit assumptions about how those observations were made. If at least one history fits and they all agree on a claim, we have an answer under those assumptions. If some support the claim and others contradict it, the matter remains open. If none fits, investigate the records and assumptions before passing judgment.

For example, a procedure may require every bag to be scanned. Assuming that staff always followed that procedure would make a missing scan decisive. It would also rule out a missed scan before the investigation began. A team studying compliance needs independent grounds for trusting coverage.

## The Syntax of FLO

### Beginning with one line

This is a complete S1 file.

```yaml
process: fulfil_order
```

One visit counts as one occurrence of fulfilment. We can leave the internal work unspecified and still give a colleague a name for the undertaking. Once the attendant has described the main steps, we can replace that file with another complete S1 file.

```yaml
process: fulfil_order
name: Fulfil an order
steps:
  - process: receive
  - process: clean
  - process: prepare
  - process: notify
```

Read the list in order. The four children account for the work at this resolution. The containing process provides the boundary within which to count them. Changing the display name leaves the identifier alone.

The wider proposal lets us add these fields at the root.

```yaml
unit_of_analysis: customer_order
start: drop_off
end: message_sent
```

Here `customer_order` names the subject we follow through a visit. The two events identify the boundaries used in our calculation. Neither event needs a step with the same name. We still need to say which readings in each data source identify those events.

### Giving an inspection a result

Suppose we ask what preparation involves. The attendant says, “We fold and package the clothes, then we check the package. If there’s something wrong we put it right.” Replace the entry for preparation with this fragment.

```yaml
- process: prepare
  name: Prepare the order for collection
  steps:
    - process: fold_package
    - decision: check
      name: Check the package
      outcomes:
        acceptable: []
        defective:
          - process: correct
```

The decision records one check and one finding. The empty list on the acceptable branch adds no work. The defective branch adds one occurrence of correction. Both routes continue to notification. Neither route includes another check.

What if the manager needs to count corrected orders? We can give preparation a result and let the surrounding process decide how to respond. Here is a complete file in the wider proposal.

```yaml
process: fulfil_order
name: Fulfil an order
unit_of_analysis: customer_order
start: drop_off
end: message_sent
steps:
  - process: receive
    start: drop_off
  - process: clean
  - ref: prepare
    outcomes:
      acceptable: []
      corrected: []
  - process: notify
    end: message_sent
---
process: prepare
name: Prepare the order for collection
steps:
  - process: fold_package
  - decision: check
    name: Check the package
    outcomes:
      acceptable: {return: acceptable}
      defective:
        - process: correct
          next: {return: corrected}
```

The first YAML document identifies the process being investigated. The second supplies a definition. The reference in the first document can use that definition even though it appears later. A result crosses the boundary at `return`. The two empty lists at the use let notification follow either result. If corrected orders later require a supervisor’s review, the manager can add it to the `corrected` branch without changing the inspection procedure.

If either result always leads directly to notification, we can shorten the whole reference entry to `- ref: prepare`. The two results remain distinguishable. The shorter form says every ordinary result takes the same route, including any added later. Once we write an `outcomes` mapping, we must account for every public result. Adding a third result then prompts a correction at each incomplete mapping.

Now suppose staff check every correction. Repeating preparation would fold the clothes again. Instead, enclose the check and correction in their own process and repeat that smaller body. The [repetition example](language_specification.md#returning-to-work) shows precisely where to put the boundary.

### Which report belongs to which inspection?

Imagine the shop begins inspecting bags at receipt and again before release. The inspection procedure takes a bag and produces a report. The following fragment uses that procedure twice on the same bag. Other work between the inspections is omitted here.

```yaml
- ref: inspect
  id: incoming
  bindings:
    item: bag
    report: intake_report
- ref: inspect
  id: outgoing
  bindings:
    item: bag
    report: release_report
```

The procedure calls its input `item` and its output `report`. At both uses, the caller supplies the same `bag`. The two reports have different names in the caller. This gives the team a way to ask whether damage recorded at release was already present at intake.

Remove the two lines that rename `report` and both uses refer to the caller’s `report` by default. We could still count two inspections. We would have lost the distinction between their reports in this account. Conversely, a private worksheet inside the procedure cannot be renamed by a caller until the procedure exposes it. The [full binding example](language_specification.md#using-the-same-procedure-on-different-items) shows how to check that boundary.

One inspection might instead produce a single certificate that serves as both a quality report and a compliance report. At that use we can explicitly bind both outputs to `certificate`. We retain two roles for one document. If only one binding is written and the other defaults to the same name, the compiler flags the collision. Conversely, two names alone cannot tell us whether the attendant issued two documents.

### Working in parallel

For the two loads of WNF-003, arrangement $A$ gives each load its own sequence.

```yaml
- process: clean
  steps:
    - parallel: clean_loads
      branches:
        - steps:
            - process: wash_1
            - process: dry_1
        - steps:
            - process: wash_2
            - process: dry_2
      join: {id: loads_reunited}
```

Read down either branch to follow a load.
Writing the first branch above the second gives it no priority.
The `join` marks the point where both branches of this `parallel` have finished and the order can proceed to preparation once.
Its identifier, `loads_reunited`, gives us a name for that point on the map.
If an attendant has to wheel two carts to the folding bench, we still have to describe that work separately.
To repeat work on one branch, put the work that can repeat inside a `process` on that branch.
A `repeat` that would restart `clean` from inside an unfinished branch is invalid.
We have used `1` and `2` in the names to help the reader follow the loads.
Those names alone cannot establish which garments a machine handled.

### When the number of loads varies

Writing two branches into the file commits us to two loads. The shop can describe its practice once for orders of different sizes by taking the collection established at sorting as input. This fragment expresses A using the proposed collection syntax.

```yaml
- process: clean
  inputs: [loads]
  outputs: [loads]
  steps:
    - for_each: loads
      as: load
      mode: parallel
      steps:
        - process: wash
          inputs: [load]
          outputs: [load]
        - process: dry
          inputs: [load]
          outputs: [load]
```

Each body visit binds `load` to its own member. Washing and drying within that visit concern the same load. For B, put washing in one iteration over `loads` and drying in a second iteration over the same collection. Finishing the first pass establishes the order-wide boundary.

Omit `mode` and the relationship between visits remains unknown. A sequential mode says staff finish one member before taking another. It still leaves a question about who chooses the next member. A reviewer required to follow an undisclosed priority rule and a reviewer free to choose might produce the same observed sequence. Their authority differs. The [collection study](research/formal_semantics.md#collection-syntax-experiment-ii--what-does-each-tell-us) compares ways to express that difference. In the [selected design](language_specification.md), write `mode: sequential` alone when priority is unknown. Add `order: any` to say the reviewer can choose freely or `order: receipt` to specify receipt order.

The same distinction between visits and objects matters at the output. Suppose each load inspection produces a report, and an attendant writes one consolidated report covering two loads. We have two links from inspections to a report and one distinct document. A [collection of outputs](language_specification.md#collecting-the-outputs-of-individual-visits) must retain both links if we are to answer which loads the report covered.

### Writing down a promise

Which customers count? What has to happen by five? Add the following requirement to the fulfilment process with the named start and end events.

```yaml
requirements:
  - id: same_day_promise
    name: Same-day service
    description: Customers who come in by nine get a message by five.
    when:
      start:
        clock: local
        at_or_before: "09:00"
    deadline:
      clock: local
      day: same_day
      by: "17:00"
```

The start cutoff includes a customer arriving exactly at nine. The deadline includes a message completed at five. An order arriving at 9:01 falls outside this particular promise. It contributes neither a success nor a failure. A missing arrival reading can leave us unable to tell whether the test applies.

The shop might also require the package to be ready when the message goes out. That calls for a second test on the state of the order at the end of the visit. The [full requirement example](language_specification.md#describing-a-requirement) shows both tests. A timestamp alone cannot settle the second one.

## Two investigations

### Could we account for every bag?

Suppose a customer calls about a missing bag.
The attendant has a ticket for two loads and the shop has two records of drying.
What would we need to know to tell the customer that both bags made it as far as the folding bench?

Ask the attendant to point to the earliest place we could have given each load an identity.
It is at `sort_and_tag`, where the loads are made up.
Suppose we label each bag there and keep a list against the ticket.
We make two assumptions for this inquiry.
Each bag corresponds to one load, and staff put its garments back in that same bag after drying.
The list records the grouping the attendant made.
Losing the list would change what we could establish about the order, even if every bag reached the bench.

The team could begin collecting the following evidence tomorrow.
The sorting list names the loads to follow. A receipt check at the bench would be an additional observation to arrange with the attendant.

| Evidence for one order | What it would establish |
|---|---|
| Sorting list with L1 and L2 | Which bags to look for |
| Two dryer records, both for L1 | Drying is recorded for L1. We still need to account for L2. |
| Dryer records for L1 and L2 | Drying is recorded for both loads. Delivery to the bench remains an open question. |
| Receipt of L1 and L2 recorded at the bench | Both bags reached the bench, assuming the labels stayed with the bags and staff checked them on receipt |

If we want to locate the loss, we can compare the sorting list with the bags received at successive handoffs.
Starting our list with the first recorded wash would exclude a bag lost on the way to the washer.
If the customer is missing a shirt from a bag that arrived, we need finer evidence still.
Following a bag cannot establish which garments went into it.

The [complete description](white_paper.md#c1) connects sorting, cleaning and preparation. It tells the team where to start collecting evidence. It cannot supply yesterday’s missing receipt.

### Would more frequent messages have saved Friday’s late orders?

The shop stages packages in batches. A manager proposes sending individual messages. To estimate how much this could help, start with a generous assumption. What if we could eliminate every minute from entry to the folding queue through notification, leaving the earlier work unchanged?

The same-day promise applies to customers who join the drop-off queue by 9 a.m. and calls for notification by 5 p.m.
Everyone who qualifies has the same deadline, however early they arrived.

In the order summary, select rows with `Arrival` at or before minute 120.
Among those, count a miss when `Ready and notified` exceeds minute 600.
These cutoffs use the Friday clock. The field gives us the stop event for the promise, leaving readiness for collection a separate question.

Of 39 orders, 18 fell outside the promise.
Of the 21 that qualified, 15 met the deadline and six missed it.
We can learn something about all six by tracing the orders back through preparation.
For these orders, read `Queue Entry` on the *Fold and package* and *Stage for collection* rows of the activity log.
The latter marks entry to `notification_queue`, where packages wait for the next batch before staging.
All readings are in operating minutes.

| Order | Entered folding queue | Entered notification queue | Notification complete |
|---|---:|---:|---:|
| WNF-016 | 625.5 | 637.5 | 686.3 |
| WNF-017 | 625.0 | 640.8 | 685.7 |
| WNF-018 | 630.1 | 650.0 | 688.8 |
| WNF-019 | 717.9 | 732.5 | 782.0 |
| WNF-020 | 716.5 | 736.7 | 781.5 |
| WNF-021 | 723.6 | 761.1 | 786.7 |

Take WNF-016.
It waited 45 minutes between entering the notification queue at 637.5 and the start of staging at 682.5.
That looks like a promising place to intervene.
Yet by the time the order entered the folding queue it was already 25.5 minutes late.

The earliest folding queue entry in the table is minute 625.0.
With the earlier work unchanged, even instantaneous folding, packaging, staging and notification would have saved **none of the six promises**.
More frequent messages might still shorten customer waits.
If the objective is to meet the deadline, the next question is what kept these orders from reaching folding sooner.

That conclusion depends on the boundary of the proposed change.
If the same attendants both stage packages and release loads for washing, a new batching policy might also change when they are available upstream.
We would need evidence about those assignments to estimate that effect.

See the [worked calculation](white_paper.md#c2) and [reproduction instructions](../scripts/experiments/washnfold/washnfold_control.md). The remaining cases examine load synchronization, value-added time, travel and the evidence that washing accomplished its purpose.

## What the compiler should preserve

A compiler can check the shape of a file, resolve a reference and identify where a use appears in a sequence. It can preserve the distinction between a missing rule and an explicit choice. The shop supplies the facts about who actually chose, and the analyst explains how the records bear on those facts.

The [first compiler cases](../tests/fixtures/compiler/s1/README.md) begin with a narrow question. Can we open a process, use one definition twice and still point to the right place in the source when a reference fails? Before relying on a more general representation, we should also be able to distinguish A from B and to recover the customer’s original interval after expanding the work.

The [FLO Language Specification](language_specification.md) gives the detailed rules and identifies what remains open. The proposed language leaves scheduling, cross-file linking, statistical acceptance rules and automatic proofs of completion outside its scope. The [semantic studies](research/formal_semantics.md#flo-semantics--findings-from-studies-iiv) test interpretations on controlled examples. They leave us with the practical question of how readily people doing the work can read and correct such a description.

## Conclusion

At the beginning of this paper a laundry improved its reported turnaround by sending messages while customers’ clothes still needed folding.
Imagine an attendant pointing that out at the morning meeting.
What would it take to put the matter right?

The team could keep the existing measure of time to notification and add a second one ending when the order is ready for collection.
With both intervals measured from drop-off, we could see how often the message went out early and by how much.
To find out how long a customer actually waited at the counter we would have to ask when they arrived and when they received their clothes.
Each of those questions gives us a reason to add something specific to our account of the work.

That is how we expect a FLO description to grow.
We can begin with a customer’s request and a promise, follow a disputed handoff down to a single load and return to the order to judge whether the promise was kept.
Throughout, a colleague should be able to trace a conclusion back to the words on the page, the records we used and the assumptions we made.

At the morning meeting, the attendant can now ask for two readings on the same order. When did the shop send the message? When could the customer take the clothes home? If the first time improves while the second stays put, the team has learned exactly what its intervention changed.

## Design criteria

Ethics enters into the definition of improvement itself.
We have to ask who benefits from a change, who bears its costs, and who had a voice in the decision.
The shop can make its numbers look better by shifting the wait to its customers.
It could also meet the deadline by expecting employees to work through unpaid breaks.
To us, neither of those counts as success.


**For a given account of a process, aim for one obvious way to state each
fact, one canonical interpretation and many faithful, reproducible views.**
Two people may legitimately study different boundaries, revisions or levels
of detail. Ending at notification and ending at pickup answer different
questions. FLO should make that difference easy to discover and compare.

Aim for one recommended source form for each modeling intent. If two forms
remain useful, explain what job each does and give a rule for comparing
them. A formatter can standardize spelling. Only a process owner can confirm
that the account describes the work accurately.


### One description, many views

A map may omit details that matter to an analyst.
Each view should say what it preserves and where to recover the underlying evidence.

### How to test equivalence

Choose an observable claim and a shared boundary before comparing two descriptions.
Check both a case that should agree and a change that should invalidate the claim.

### Three kinds of economy

Count concepts, spelling and effort separately.
A shorter file may leave its reader with more rules to remember.

### How to test the authoring experience

Ask a practitioner to predict the next action, correct a mistaken handoff and explain the effect of the change.
Compare those predictions with the resolved account.

### Testing refinement

Trace one order through several loads, compare the expanded and grouped accounts, then repeat the comparison in a second setting.
Check the customer’s clock and the scope of each measurement throughout.

## Worked investigations

Extracted from Shane M. Wilkins’s Yellow Belt white paper, version 0.0. Read the examples under the [candidate language design](language_specification.md). The bag inquiry is hypothetical. Friday records are simulated. The bakery is a separate example. Calculations and evidence assumptions belong to the analyst.

### Friday records

An attendant receives an order, issues a ticket, and sorts and tags the clothes.
An order may fill several loads.
The loads wait for release, go through washing and drying, and come back together for folding and packaging.
An attendant checks the package and puts right any defects they find.
Packages that pass the check and those that have been corrected enter the same notification queue.
Staff stage the order for collection and the shop sends the customer a readiness message.

We will follow an order from drop-off to notification.
Collection and payment lie outside the boundary we have chosen.
The shop handles orders, the machines handle loads, and the customer receives one promise about the whole order.
Keeping track of those three facts will take us a long way.

Our observations come from *Friday 91*, the name of the simulated day selected for this case.
The shop handled 39 orders that day.
We will follow one of them, WNF-003, to see what we can learn from the records and what we would still need to ask an attendant.
The conversations and proposed changes are illustrative.
The simulation lets us check our reasoning against known records.
Whether the same account fits a working laundry is a question for the people investigating that shop.

**Reading Friday’s records.** The [activity log](https://github.com/shanewilkins/lss4py/blob/4cc592c6c80b2d15ca7de45627494385e5b3239c/tests/fixtures/reference/washnfold-friday91/event_log.csv) contains 330 records.
The [order summary](https://github.com/shanewilkins/lss4py/blob/4cc592c6c80b2d15ca7de45627494385e5b3239c/tests/fixtures/reference/washnfold-friday91/order_summary.csv) gives one row per order.
Both come from version 1.0.0 of the `washnfold-friday91` case in LSS4PY.
Use `Order ID` to link the two files.
Within an order, `Load ID` tells us which load a wash or dry concerns.
The time columns below are identified by their names without the suffix `(elapsed min)`.

The [case conventions](https://github.com/shanewilkins/lss4py/blob/4cc592c6c80b2d15ca7de45627494385e5b3239c/tests/fixtures/reference/washnfold-friday91/conventions.json) put all times on one operating clock.
Minute zero is 7 a.m. on Friday.
The case puts 9 a.m. at minute 120 and 5 p.m. at minute 600.
The clock stops at the 6:30 p.m. close, minute 690, and resumes when the shop next opens.
The records already exclude closed hours.

For each order we measure *operating lead time* from entry to the drop-off queue through completion of the readiness message.
Here is how to find the same two events in either file.

| Event | Activity log | Order summary | WNF-003 (operating min) |
|---|---|---|---:|
| Customer joins the drop-off queue (`drop_off`) | `Queue Entry` on *Drop-off and ticket* | `Arrival` | 12.1 |
| Shop finishes sending the message (`message_sent`) | `Work End` on *Send readiness notification* | `Ready and notified` | 178.4 |

The last column gives us $178.4-12.1=166.3$ operating minutes for one order.
Despite its name, `Ready and notified` tells us when the shop finished sending a message.
We need other evidence to establish whether the customer could have collected the package then.

### C1

#### Could we account for every bag?

Suppose a customer calls about a missing bag.
The attendant has a ticket for two loads and the shop has two records of drying.
What would we need to know to tell the customer that both bags made it as far as the folding bench?

Here is one file the team could take to the bench.
We have opened receipt and cleaning, kept preparation and notification as black boxes and added the boundaries of the customer’s wait for a message.
The team still needs to establish whether drying one load must wait for the last wash.

```yaml
process: fulfil_order
unit_of_analysis: customer_order
start: drop_off
end: message_sent
inputs: [garments, service_request]
outputs: [package, readiness_message]
items:
  - {id: ticket, name: Order ticket, kind: information}
  - {id: loads, name: Sorted loads, collection_of: laundry_load}
  - {id: laundry_load, name: Laundry load, kind: material}
steps:
  - process: receive
    inputs: [garments, service_request]
    outputs: [ticket, loads]
    steps:
      - process: issue_ticket
        inputs: [service_request]
        outputs: [ticket]
      - process: sort_and_tag
        inputs: [garments, ticket]
        outputs: [loads]
  - process: clean
    inputs: [loads]
    outputs: [loads]
    steps:
      - for_each: loads
        as: load
        steps:
          - process: wash
            inputs: [load]
            outputs: [load]
          - process: dry
            inputs: [load]
            outputs: [load]
  - process: prepare
    inputs: [loads, ticket]
    outputs: [package]
  - process: notify
    inputs: [package, ticket]
    outputs: [readiness_message]
```

Ask the attendant to point to the earliest place we could have given each load an identity.
It is at `sort_and_tag`, where the loads are made up.
Suppose we label each bag there and keep a list against the ticket.
We make two assumptions for this inquiry.
Each bag corresponds to one load, and staff put its garments back in that same bag after drying.
The list records the grouping the attendant made.
Losing the list would change what we could establish about the order, even if every bag reached the bench.

The team could begin collecting the following evidence tomorrow.
The sorting list names the loads to follow. A receipt check at the bench would be an additional observation to arrange with the attendant.

| Evidence for one order | What it would establish |
|---|---|
| Sorting list with L1 and L2 | Which bags to look for |
| Two dryer records, both for L1 | Drying is recorded for L1. We still need to account for L2. |
| Dryer records for L1 and L2 | Drying is recorded for both loads. Delivery to the bench remains an open question. |
| Receipt of L1 and L2 recorded at the bench | Both bags reached the bench, assuming the labels stayed with the bags and staff checked them on receipt |

If we want to locate the loss, we can compare the sorting list with the bags received at successive handoffs.
Starting our list with the first recorded wash would exclude a bag lost on the way to the washer.
If the customer is missing a shirt from a bag that arrived, we need finer evidence still.
Following a bag cannot establish which garments went into it.

### C2

#### Would more frequent messages have saved Friday’s late orders?

Suppose the laundry sends messages individually instead of waiting for a batch.
Before asking anyone to change the way they work, the manager wants to know how many missed promises the change could have prevented.

For this calculation we use `same_day_promise`, our account of the rule in the [Friday case instructions](../scripts/experiments/washnfold/washnfold_control.md).
It applies to customers who join the drop-off queue by 9 a.m. and calls for notification by 5 p.m.
Everyone who qualifies has the same deadline, however early they arrived.

In the order summary, select rows with `Arrival` at or before minute 120.
Among those, count a miss when `Ready and notified` exceeds minute 600.
These cutoffs use the Friday clock. The field gives us the stop event for the promise, leaving readiness for collection a separate question.

Of 39 orders, 18 fell outside the promise.
Of the 21 that qualified, 15 met the deadline and six missed it.
We can learn something about all six by tracing the orders back through preparation.
For these orders, read `Queue Entry` on the *Fold and package* and *Stage for collection* rows of the activity log.
The latter marks entry to `notification_queue`, where packages wait for the next batch before staging.
All readings are in operating minutes.

| Order | Entered folding queue | Entered notification queue | Notification complete |
|---|---:|---:|---:|
| WNF-016 | 625.5 | 637.5 | 686.3 |
| WNF-017 | 625.0 | 640.8 | 685.7 |
| WNF-018 | 630.1 | 650.0 | 688.8 |
| WNF-019 | 717.9 | 732.5 | 782.0 |
| WNF-020 | 716.5 | 736.7 | 781.5 |
| WNF-021 | 723.6 | 761.1 | 786.7 |

Take WNF-016.
It waited 45 minutes between entering the notification queue at 637.5 and the start of staging at 682.5.
That looks like a promising place to intervene.
Yet by the time the order entered the folding queue it was already 25.5 minutes late.

The earliest folding queue entry in the table is minute 625.0.
With the earlier work unchanged, even instantaneous folding, packaging, staging and notification would have saved **none of the six promises**.
More frequent messages might still shorten customer waits.
If the objective is to meet the deadline, the next question is what kept these orders from reaching folding sooner.

That conclusion depends on the boundary of the proposed change.
If the same attendants both stage packages and release loads for washing, a new batching policy might also change when they are available upstream.
We would need evidence about those assignments to estimate that effect.

### C3

#### Which loads were we waiting for?

An attendant suggests looking at the time orders spent waiting for the last dryer.
For each order we need to know which loads to follow, when each finished drying and when the order entered the folding queue.
These are three separate pieces of information.

Consider WNF-003, an order that met the deadline.
The recorded washes identify loads L1 and L2.
For this calculation assume those records cover all the loads assigned to the order, with one drying cycle per load.
We use the order number and load label together.
Another customer’s L2 cannot complete WNF-003.

| Load | Wash ended | Drying began | Drying ended | Minutes from dry completion to folding queue entry |
|---|---:|---:|---:|---:|
| L1 | 55.1 | 57.0 | 108.5 | 0.6 |
| L2 | 56.3 | 57.6 | 109.1 | 0.0 |

The first load spent 0.6 minutes waiting for the second.
The order entered the folding queue at 109.1, exactly when the last recorded load finished drying.
The [folding record for WNF-003](https://github.com/shanewilkins/lss4py/blob/4cc592c6c80b2d15ca7de45627494385e5b3239c/tests/fixtures/reference/washnfold-friday91/event_log.csv#L26) gives `Setup Start` as 129.1 and `Work Start` as 129.6.
We can therefore account for the 20.5 minutes between reunion and folding.
The order waited $129.1-109.1=20.0$ minutes and setup took $129.6-129.1=0.5$ minutes.

We would investigate those intervals in different places.
A delay between loads takes us back to machine assignment and release.
A delay after reunion takes us to the folding bench.
What about the six late orders?
For each order take the earliest and latest `Work End` among its *Dry* records and compare them with entry to the folding queue.
A single load supplies both readings.

| Order | Loads | First load finished drying | Last load finished drying | Gap (min) | Entered folding queue |
|---|---:|---:|---:|---:|---:|
| WNF-016 | 1 | 625.5 | 625.5 | 0.0 | 625.5 |
| WNF-017 | 2 | 624.4 | 625.0 | 0.6 | 625.0 |
| WNF-018 | 1 | 630.1 | 630.1 | 0.0 | 630.1 |
| WNF-019 | 2 | 717.2 | 717.9 | 0.7 | 717.9 |
| WNF-020 | 1 | 716.5 | 716.5 | 0.0 | 716.5 |
| WNF-021 | 2 | 723.0 | 723.6 | 0.6 | 723.6 |

All six entered the folding queue as soon as the last recorded load finished drying.
The earliest drying completion in the table, 624.4 for WNF-017, was already 24.4 minutes past the deadline.
We have a reason to look further upstream before changing how the shop reunites loads.

Friday’s records give us load counts at receipt and individual load labels at washing.
They let us estimate the wait between recorded loads under the assumption we made above.
For the missing bag inquiry we would want the independent list at sorting.

### C4

#### Which minutes count as value-added?

The attendant spent 12.9 minutes folding and packaging WNF-003.
How many of those minutes go into Friday’s value-added time?

The packaging check failed.
Under the book’s convention the answer is zero.
The 12.9 minutes still count as processing time and the customer still experienced the delay.
After another wait, the attendant spent 4.1 minutes correcting the package.
Both the failed attempt and the correction count as non-value-added work (NVA).

That gives us a reason to keep the finding of the check when we draw a simpler map.
Across the 39 first attempts at folding and packaging, 630.8 minutes went into the work.
The five attempts that failed account for 85.5 of those minutes.
Counting all 630.8 as value-added because the map says “Fold and package” would lose the distinction.

For this investigation, successful first-pass washing, drying, folding and packaging, and sending the readiness message contribute value-added time (VA).
Intake, sorting and staging are required non-value-added work (RNVA).
Waiting and setup stay outside the VA total.
The [Friday order summary](https://github.com/shanewilkins/lss4py/blob/4cc592c6c80b2d15ca7de45627494385e5b3239c/tests/fixtures/reference/washnfold-friday91/order_summary.csv) supplies the order intervals using the case’s convention for overlapping loads.

What share of the total operating lead time for all 39 orders went into VA work?
Sum `VA time (min)` and `Operating L/T (min)` over those same rows.
The book calls this measure *process cycle efficiency* (PCE).

$$
\mathrm{PCE}=\frac{3{,}535.3}{25{,}840.5}\times100\%\approx13.7\%.
$$

Taking the mean of the 39 individual percentages gives about 19.0%.
That calculation gives a short order and a long order equal weight.
For the share of all the minutes, each minute gets equal weight.

The team can now ask what led to the five failed checks.
Nothing in the percentage alone tells us whether removing a check would improve the service.

### C5

#### What would moving the scale save?

A bakery makes chocolate chip cookies.
The baker proposes moving the scale closer to the preparation bench.
To evaluate the suggestion we can start with a small part of the [recipe](../examples/reference/chocolate_chip_cookies/materials.flo).
Each batch calls for 160 grams of all-purpose flour and 60 grams of bread flour.
Our example ends when the two portions have been combined.
The weighing procedure and proposed layout change are illustrative.

At first we might write just `- process: prepare_flour`.
When we ask where the baker carries the flour, we need to open that box.
Here is a description of that part of the work for one batch.

```yaml
process: prepare_flour
name: Prepare flour for one batch
unit_of_analysis: batch
start: weighing_begins
end: flours_combined
inputs: [ap_flour, bread_flour]
outputs: [blend]
items:
  - id: ap_flour
    name: All-purpose flour
    kind: material
    quantity: {kind: measure, value: 160, unit: g}
  - id: bread_flour
    name: Bread flour
    kind: material
    quantity: {kind: measure, value: 60, unit: g}
  - {id: portions, name: Weighed portions, kind: material}
  - {id: blend, name: Flour blend, kind: material}
resources:
  - {id: baker, name: Lead baker, kind: person}
  - {id: scale, name: Kitchen scale, kind: equipment}
locations:
  - id: pantry
    name: Pantry
    spatial: {x: 0, y: 2, unit: m}
  - id: bench
    name: Preparation bench
    spatial: {x: 3, y: 2, unit: m}
steps:
  - process: weigh
    location: pantry
    performed_by: [baker]
    uses: [scale]
    inputs: [ap_flour, bread_flour]
    outputs: [portions]
  - process: combine
    location: bench
    performed_by: [baker]
    inputs: [portions]
    outputs: [blend]
```

Follow `portions` from the output of `weigh` to the input of `combine`.
We now have a reason to draw a material movement from the pantry to the bench.
Follow `scale` instead.
The baker uses it in the pantry and the description gives us no reason to draw it travelling with the flour.

The [station coordinates](../examples/reference/chocolate_chip_cookies/locations.flo) put the two points three metres apart.
If the baker carries both portions together once per batch, ten batches mean ten trips from pantry to bench.
Counting only those outward trips gives 30 metres of straight-line travel.
If the baker walks straight back after every trip, including the last, the ten round trips total 60 metres.
Carrying the portions separately would double the outward distance to 60 metres before we count any returns.
The recipe specifies 220 grams of flour per batch in either case.
Counting ingredients cannot tell us how many journeys the baker made.

To describe the proposal we can change the location of `weigh` to `bench` and mark the new revision `status: proposed` under `document`.
Now the weighed portions begin and end at the same station.
Has the baker saved 30 metres of walking?

The flour is still stored in the pantry.
Our description begins with weighing and says nothing about retrieving the flour.
Moving the scale may simply move the journey outside the boundary we chose.
We should follow the baker from storage through preparation, count trips with and without the scale at the bench, and include return journeys in both accounts.

The laundry manager and the baker have the same reason to go back to where the work happens.
A shorter interval on a report and a shorter line on a map are both worth investigating.
In each case we can say exactly what we still need to observe before we can call the change an improvement.

### C6

#### What did washing accomplish?

A customer brings in a dry, stained shirt and expects to collect it clean, dry and undamaged.
The attendant washes it and takes a wet shirt out of the machine.
The dryer then spends time and energy removing water that the shop introduced.

What should we make of that observation?
With the present washing method, the shop needs a way to get the shirt dry again.
The observation might prompt the team to investigate how much water the washer leaves in the load and how that affects drying time.
A longer spin might save time overall.
Before recommending it, we would want to know what it does to delicate garments.

The customer cares both about a change the shop should bring about and a condition it should preserve.
The stain should come out and the shirt should remain undamaged.
A record of completed cycles establishes neither fact.
The team needs a way to judge the result, perhaps by inspecting the shirt with the customer at collection.

The FLO description lets us follow a particular load through washing and drying.
To establish what happened to the shirt we would have to identify it within that load and compare its condition before and after cleaning.
With the shirt identified, we could ask for `shirt.clean: true` at the end of cleaning.
The people doing the assessment would have to agree on what counts as clean and how to check it.
To investigate damage they would also need to know which defects were present when the customer brought the shirt in.
Deciding which changes create value, for whom and at what cost remains part of the investigation.
