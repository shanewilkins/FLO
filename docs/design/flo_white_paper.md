# FLO — A language for describing organizational processes

Author: Shane M. Wilkins
Date: 28 Dec 2026
Version: 0.0

## Executive Summary

This document describes FLO, a domain-specific, descriptive language for modelling business processes.
It introduces FLO’s purpose and audience within the *Modern Process Improvement Project* and sets out the criteria by which we judge the language.
It then explains how to interpret FLO descriptions, introduces the syntax and illustrates both with worked examples.

## The Modern Process Improvement Project

### Philosophy

FLO is part of the Modern Process Improvement (MPI) project.
Our aim is to advance process improvement, quality management, and operations management as computational disciplines.
Our purpose is to help practitioners make businesses better.
A better business delivers what its customers need, uses resources efficiently, and acts ethically in creating and delivering that value.

Suppose a laundry promises to notify customers when their orders are ready.
The shop measures turnaround from drop-off to notification.
One day it starts sending notifications as soon as the clothes come out of the dryer.
Reported turnaround improves, and customers who arrive promptly get to watch someone fold their clothes.

Ethics enters into the definition of improvement itself.
We have to ask who benefits from a change, who bears its costs, and who had a voice in the decision.
The shop can make its numbers look better by shifting the wait to its customers.
It could also meet the deadline by expecting employees to work through unpaid breaks.
To us, neither of those counts as success.

Our method is empirical.
We go to where the work happens, learn from the people doing it, and compare what we thought would happen with what we observe.
When we try a change, we say what we expect it to accomplish and how we will find out whether we were right.

We draw on many sources of inspiration: W. Edwards Deming’s attention to variation and the responsibility of management for the system of work, Toyota’s pairing of continuous improvement with respect for people, and Donella Meadows’s insights into how feedback and delays shape the behavior of systems.
These influences inform the questions we ask.
What makes it difficult for staff to keep the promise?
What does the turnaround measure encourage them to do?
How would the shop learn that its customers are waiting?

Computation gives us a way to make our reasoning public and open to
correction.
A practitioner should be able to describe the work once, derive a map and an analysis from that description, and let a colleague trace a disputed result back to its assumptions and evidence.
Someone who folds laundry should be able to read the description and tell us
where we got it wrong.

### Where FLO comes in

FLO is a descriptive language.
It expresses what we know about a process, including the limits of that knowledge.
The promise the shop makes, the event its software records, and the moment a customer can collect an order are three distinct facts.
A useful language for improvement must let us see when they come apart.

Importantly, FLO files are plain-text, which means they are human-authorable, machine-readable, and thus amenable to rich version control.
Further, FLO separates the description of a process from its visual representation, meaning the same underlying FLO file can be rendered on demand into a variety of different visualizations with no change to the underlying representation.

### Intended Audience

We design FLO for process improvement professionals, quality and operations managers, and operations researchers.
We also expect people who do the work to read and comment on maps of their processes, and students to use FLO as they learn to investigate how work gets done.

### Wash n’ Fold

Wash n’ Fold is the laundry we met earlier.
An attendant receives an order, issues a ticket, and sorts and tags the clothes.
An order may fill several loads.
The loads wait for release, go through washing and drying, and come back together for folding and packaging.
If the package needs correction, it waits for someone to put it right.
Both routes lead to the notification queue.
Staff stage the order for collection and the shop sends the customer a readiness message.

We will follow an order from drop-off to notification.
Collection and payment lie outside the boundary we have chosen.
The shop handles orders, the machines handle loads, and the customer receives one promise about the whole order.
Keeping track of those three facts will take us a long way.

Our observations come from a simulated Friday with 39 orders.
We will use one of them, WNF-003, to see what we can learn from the records and what we would still need to ask an attendant.

## Desiderata for FLO

How would we know whether FLO was well designed?
Consider what it would take for the laundry’s manager, an attendant and an analyst to work out why customers are waiting.
They need to agree on what the map says, even if they disagree about whether it accurately describes the work.
The following criteria guide our choices when we design the language and its tools.

### Fidelity to practice

It must be possible to describe a badly run business accurately.
Suppose the shop’s procedure requires an inspection before notification and an attendant sometimes skips it.
A quality manager needs to record both facts and investigate the circumstances in which they diverge.
The distinction between an error in the description and a defect in the process is fundamental to FLO.

Practitioners should be able to describe what moves through a process, who does the work, what resources it requires, where it happens and what happens to the customer along the way.
Ordinary features of work such as batching, handoffs, delays and corrections deserve a vocabulary practitioners recognize.

### Precision about what we know

Every valid description should have one unambiguous interpretation.
That interpretation may leave a great deal unknown.
An attendant may know that the shop washes orders in batches without knowing what determines when a batch is released.
FLO should let us record exactly that much.

Readers should be able to tell an observation from an estimate, a proposed change from an established practice, and a measured zero from a missing measurement.
Where two accounts conflict, we should be able to identify the source of each.
Where two instructions in the same description contradict each other, the tools should point to both and explain what the author needs to resolve.

### Elicitation of tacit knowledge

Writing a description should help practitioners discover what they have taken for granted.
An attendant tells us that washing comes before drying.
We ask whether the first load of an order can go into the dryer while the second is still in the washer.
What seemed obvious about a load turns out to be an open question about an order.

Where the answer matters, FLO should prompt us to make the relationship explicit.
A useful diagnostic should identify the work in question and suggest what to ask the people who do it.
If nobody knows the answer, we should be able to keep what we have learned and see which conclusions must wait for further investigation.

### Economy and expressiveness

We seek economy in three respects.
*Conceptual economy* concerns how many independent ideas and rules a practitioner must learn.
*Economy of expression* concerns how much a practitioner must write to say something precisely.
*Mathematical economy* concerns how directly the rules for writing a process correspond to the rules for interpreting it.
We can improve one at the expense of another.
A shorthand that saves a line but requires a reader to remember an exception illustrates the trade.

A small set of concepts can support a rich vocabulary.
Waiting for a free washer and soaking a garment for ten minutes both take time.
The distinction between a queue and a deliberate hold matters to anyone trying to reduce delay.
Eliminating that distinction would make the vocabulary smaller and the investigation harder.

Each fundamental way of combining processes should have a corresponding rule for determining what the combination means.
If we know what it means for one activity to follow another, we should be able to use the same rule when either activity contains a dozen steps.
That correspondence gives us a practical way to check a compiler.
We can ask what each combination must preserve and test whether the answer still holds when we put one combination inside another.

### Composition and local reasoning

A process assembled from simpler processes should itself be usable as part of a larger process wherever its inputs and outcomes fit.
A manager should be able to follow an order through the shop knowing what it means to prepare an order for collection.
An attendant should be able to open up that part of the description and examine the folding, packaging and inspection steps.
Giving those steps a collective name should add no work.

The same rules should apply at each level.
Readers should be able to follow an ordinary sequence and understand an exception close to where it arises.
An author changing how a damaged package is handled should be able to tell which other parts of the process that change affects.

### Identity, variation and change

Practitioners need to compare how two shops handle the same service, how one shop changes its practice over time, and how individual orders differ within a shift.
FLO should let them identify what the descriptions have in common and where they differ.
They should be able to distinguish a change in the work from a correction to the account of it.
Finding a second route through the shop is grounds for inquiry.
It leaves open whether the route is an authorized alternative, a local practice or a departure from the standard.

### Analytical continuity

Describing work in greater detail should preserve the conclusions the evidence supports at the original level of detail.
If the shop timed folding and packaging together, the combined measurement should remain usable when we describe the two activities separately.
The time spent on each remains unknown.
If the shop later times the parts as well, adding all three measurements for the same attempt would count the work twice.

Readers should be able to trace a result to the relevant process description, observations and assumptions.
A change in how the shop measures turnaround may justify a new baseline.
Expanding a section of the map should have no such effect.

### One description, many uses

Practitioners should be able to write FLO in a text editor, review a proposed change and recover an earlier version.
Someone learning FLO should be able to sketch a simple process, check it and correct a mistake without having to learn how the compiler works.
From the same description they should be able to generate a process map, a view of responsibilities and inputs to an analysis.
Each view should be reproducible and faithful to the facts it presents.

A map beside the shop’s kanban board might show that notification follows inspection.
At the morning meeting an attendant points to the map and explains that on Fridays the software sends the message as soon as the dryer stops.
The team can now check that account against Friday’s orders.
Whoever maintains the description can correct it and regenerate the map.

The attendant needs a legible map and an opportunity to question it.
The person responsible for the source needs tools that make the correction easy to review and its consequences easy to see.
FLO should serve both.

## The Semantics of FLO

FLO is a language for constructing precise, compositional, empirically accountable descriptions of organizational processes.
What do we commit ourselves to when we say that washing precedes drying?
The answer depends on whether we mean a load or an order, whether we are describing practice or stating a requirement, and how much we know about either.

### Processes and descriptions

A *process* is an organized pattern of work through which people and resources act on materials or information in pursuit of a result.
A shop may have developed that pattern over years without anyone having designed it.
An individual undertaking of the work is a *run* or *process instance*.
Once the attendant accepts WNF-003 for laundering, we have a run to investigate, even if the shop subsequently loses the clothes.

We can begin a *description* of the shop’s work with a single expression, $\mathsf{FulfilOrder}$.
For now we treat the process as a black box.
Suppose we know when the shop accepted each order and when it sent each readiness message.
We can already measure the elapsed time between those events for orders that reached notification.
To find out how much of that time the clothes spent waiting for a dryer, we will have to look inside.

We develop the description as the investigation proceeds.
We can identify the machines, record the distance between them and specify their nominal cycle times before we know how staff decide which load to release next.
We can also describe the release rule before anyone has timed a cycle.
An *atomic* expression leaves the internal arrangement of the work undescribed.
It puts no limit on what else we can say about that work.

The *history* of a run comprises what has happened so far.
It distinguishes individual occurrences of work, the people and objects involved, how the occurrences relate to one another in time and the results they produced.
For WNF-003 we need to distinguish two washes, associate each with its load and follow both loads back to the same order.
A washer’s record of a finishing time gives us evidence about one occurrence.
We may need the attendant’s account to establish whose clothes were in the machine.

A description combines a *process expression* with claims about the work.
The expression gives the structure we have chosen to show.
To interpret a claim we need to know which cases it concerns, where the work under discussion begins and ends, and which distinctions the description retains.
“Washing precedes drying” might mean that each load must finish washing before that load enters a dryer.
It takes a stronger rule to keep every load of an order out of the dryers until the last wash finishes.

We also need to know what use the author is making of the expression.
Consider the stronger rule.

- As an account of current practice, it says that staff wait for the last wash on every order in scope. One well-established early start would refute that account.
- As a standard, it says that staff are required to wait. An early start would violate the standard, which might still be in force.
- As a proposal, it describes how the shop would operate under a contemplated change. We can investigate how adopting it would affect the time loads spend waiting for a dryer.

These distinctions matter whenever we use a description for analysis.
A dryer’s nominal cycle time, the elapsed time of a particular cycle and the maximum time allowed by a standard can all differ.
A conformance check needs to identify which requirement applies and what the evidence tells us about the cycle.
Supplying a nominal time alone gives FLO no grounds to treat a longer cycle as a violation.

A *model* $M$ represents one possible account of the work and its setting.
It identifies the runs and their histories, the people, equipment and objects involved, the rules in force and the observations made.
It distinguishes proposed arrangements from those in force.
Why include the rules as well as the histories?
Two shops could have identical records of washer starts.
Even if washer 1 always started first, one shop might permit either starting order while the other requires priority for washer 1.
Silence about priority leaves both possibilities open.

Write $M \models D$ when the claims in description $D$ hold in $M$ within their stated scope and according to their purpose.
Suppose we report both that the shop requires staff to wait for all washes and that one attendant started a dryer early.
A model in which the rule was in force and the attendant broke it satisfies both claims.
If we also claim that everyone always waited during that period, no model can satisfy all three.
The meaning of $D$ is the collection of models that satisfy its claims.

$$
\llbracket D \rrbracket = \{M \mid M \models D\}.
$$

This gives us a practical test for what we can conclude from a description.
If two models fit the description but give different answers to our question, we can point to the difference and decide whether to investigate it.
To establish whether either washer has priority, we might learn more by asking the shift supervisor for the release instructions than by collecting another month of start times.

### The process algebra

When an attendant says “We wash the clothes, then we dry them,” it matters whether we follow a load or the whole order.
We can express both arrangements using just two ways of combining processes, sequence and parallel composition.
Choice and repetition let us describe how the shop responds when something needs attention.

We build a compound process from simpler processes and can use the result in turn wherever its boundaries and outcomes fit.
The expression forms a tree.
The tree tells us which work belongs to cleaning an order.
The rule at each branch tells us how to combine the work beneath it.
We use mathematical notation here, with $P$, $Q$ and $R$ standing for process expressions of any size.

A *definition* describes a process, a *use* locates it in a larger expression, and a *visit* is one occasion on which a run reaches that use.
Using the same inspection procedure at receipt and shipment gives two uses of one definition.
Repeating the shipment inspection gives another visit to the second use.

To check a visit against an expression, first fix which work counts at this resolution.
Account for every occurrence in that view, matching it to its use and to the objects involved.
For a compound expression, check each visited part in the same way and apply the rule that combines them.
A match so far leaves open whether the visit will finish.
We call a completion *ordinary* when the work reaches the point where the enclosing process can take its usual next step.
An inspection can complete ordinarily with a finding of *defective*.
These operators give no rule for interrupting an inspection and abandoning the order halfway through.

**Atomic and empty work.** A visit to an atom $a$ contributes one occurrence of the work at the chosen resolution.
An inspection still counts as an occurrence if nobody timed it or if the clock recorded zero elapsed seconds.
The expression $\mathsf{skip}$ completes immediately and contributes no occurrence of work.
We use it when a particular result calls for nothing further before the process continues.

**Sequence.** An ordinary completion of $P;Q$ requires one completed visit to $P$ followed by one to $Q$.
$Q$ may begin as soon as $P$ completes or some time later.
The sequence completes when $Q$ completes.
An order waiting between the two is consistent with the sequence so far, even if we have no assurance that anyone will ever take the next step.

Suppose $\mathsf{Wash};\mathsf{Dry}$ describes the machine cycles for one load.
Wheeling a cart between machines falls outside that view.
A second wash cycle counts, and the sequence as written does not account for it.
If $\mathsf{Wash}$ instead denotes the entire washing stage, that stage might itself contain several cycles.
We need to settle what we are counting before we compare the description with the work.

When we compare only the work and its order along the ordinary route, regrouping a sequence or inserting empty work makes no difference.

$$
(P;Q);R \equiv P;(Q;R)
\qquad
P;\mathsf{skip} \equiv P \equiv \mathsf{skip};P.
$$

This equivalence says nothing about which groups we have named or timed.

**Parallel composition.** In $\operatorname{parallel}\{P,Q\}$ both arms are required.
The operator imposes no order between them.
Their work may overlap, though a shortage of machines may prevent it.
When both arms of this visit complete, the pair completes once.
This gives the enclosing process one completion to act on, regardless of how many arms there were.
The operator assigns no machines and tells us nothing about their capacity.

For WNF-003 let $W_i$ and $D_i$ denote washing and drying load $i$.
Compare the two arrangements.

$$
\begin{aligned}
A &= \operatorname{parallel}\{W_1;D_1,\ W_2;D_2\}\\
B &= \operatorname{parallel}\{W_1,W_2\};
     \operatorname{parallel}\{D_1,D_2\}.
\end{aligned}
$$

Under $A$ the first load can enter a free dryer while the second is washing.
Under $B$ neither load can begin drying until both washes have finished.
A useful question for the attendant is “What would you do if the second washer stopped halfway through?”

If folding follows either arrangement in sequence, it must wait for both loads.
Finishing a load from another order cannot satisfy that condition.
To apply $A$ across the shop, we need one wash-and-dry sequence for each load identified at sorting.
The two arms shown here come from the contents of WNF-003.

**Choice.** Each visit to a choice takes exactly one labelled alternative.
Suppose the result of inspecting a package determines what happens next.

$$
\mathsf{Check};
\operatorname{choice}\{
  \text{acceptable}\mapsto\mathsf{skip},\
  \text{defective}\mapsto\mathsf{Correct}
\}.
$$

An acceptable package can go straight to the notification queue.
A defective package takes the correction route, and the choice completes when correction finishes.
Both routes lead to the same queue.
We retain the inspection result so that we can still ask which orders needed correction.
Here the result of this particular check determines the route.
If we know only which routes staff take, the routes alone give us no grounds to attribute their choice to an inspection result.

**Repetition.** In $\operatorname{loop}(P,Q)$ perform $P$ once.
Each time $P$ completes ordinarily, either leave the loop or perform $Q$ and return to $P$.
Every return gives us a fresh visit to $P$.
For a fixed number of sequential visits we write $P^0=\mathsf{skip}$ and $P^{n+1}=P^n;P$.

Suppose the shop requires a fresh inspection after every correction.
We can use $\operatorname{loop}(\mathsf{Check},\mathsf{Correct})$ with *defective* selecting correction and *acceptable* selecting exit.
An order that goes straight from correction to the queue fits the earlier choice and violates this rule.
A log that records corrections but omits inspections gives the team a place to start asking questions.
It cannot establish whether anyone rechecked the package.

There is a further question for the shop.
Must the order still be fit for collection when the message goes out?
A package might pass inspection and then be damaged in the queue.
A requirement that the package be fit for collection applies at the moment of notification.
The sequence alone cannot establish that the requirement was met.

### Abstraction and refinement

The customer wants to know how long the order took.
The attendant wants to know which load held it up.
We should be able to open up the cleaning step to investigate the second question and get the same answer to the first.

At the order level we might write

$$
\mathsf{FulfilOrder} =
\mathsf{Receive};\mathsf{Clean};\mathsf{Prepare};\mathsf{Notify}.
$$

Here *Notify* includes waiting for the notification batch, staging the order and sending the message.
Giving those activities a collective name adds no work.
It lets us refer to the whole interval even when we have described its parts.

An *abstraction* retains the distinctions we need for a particular inquiry.
For WNF-003 we can group the washing and drying of both loads into one visit to *Clean*.
We retain the identity of the order and the point at which the last of its loads finishes drying.
That tells us when all the drying is done.
Whether the order can enter preparation immediately depends on the shop’s release rule.

Some distinctions matter even when we hide the work that produced them.
Suppose the team wants to know how often a package needed correction.
We can let *Prepare* report *acceptable* if the package passed the initial check and *corrected* if it needed correction before release.
Both routes lead to the same queue.
Keeping the result lets us count corrected orders from the order-level view.

A *refinement* adds detail while preserving the claims of the earlier account.
We can test the structural part of a proposed refinement by reading it back at the earlier resolution.
Let $\pi$ take a detailed history $h$ to that coarser view.
Every history that fits the refined expression must project to one that fits the original, including any results the original makes available.
The converse need not hold.
Both washing arrangements $A$ and $B$ can refine a black box called *Clean*.
Once we specify $B$, we rule out histories in which one load begins drying while another is still washing.

For a measurement, we must also say which quantity survives the change of view.
On our simulated Friday we measure turnaround $T$ from entry to the drop-off queue to the end of notification.
For WNF-003 that is $178.4-12.1=166.3$ operating minutes.
If $\pi$ preserves those two events and their times for the same order, then

$$
T_{\mathrm{detail}}(h)=T_{\mathrm{coarse}}(\pi(h)).
$$

This is analytical continuity under refinement.
Two washers running together for thirty minutes contribute sixty washer-minutes to equipment use.
Only thirty minutes pass for the customer.

Refining the description and refining the measurement are separate decisions.
The shop recorded 12.9 minutes of work for folding and packaging WNF-003 together on the first attempt.
Suppose we now show the two steps separately.
The original measurement still belongs to the combined work.
It tells us neither how long folding took nor how long packaging took.
If we subsequently obtain separate timings for that same visit, adding them to the combined figure would count the work twice.

Sometimes opening the box reveals a mistake.
If our account says the shop waits for both washes and we establish that staff routinely start drying the first load sooner, we need to correct the account.
If the shop used to wait and has since changed its release rule, we need to record when the new practice took effect.
The two revisions might produce the same map today and give quite different answers about last Friday.

### Knowledge and evidence

Had both loads of WNF-003 finished washing when the first began drying?
On the simulation clock the two recorded washes ended at 55.1 and 56.3 minutes.
The first recorded drying began at 57.0.
If the records cover both loads, identify the right order and give us comparable times accurate enough to settle the sequence, we can answer yes.

Did the shop require the attendant to wait for both washes?
Let $w_i$ be the end of washing load $i$ and $d_i$ the start of drying that load.
For these two loads the timing tests are

$$
\begin{aligned}
A &: w_1 \le d_1 \quad\text{and}\quad w_2 \le d_2,\\
B &: \max(w_1,w_2) \le \min(d_1,d_2).
\end{aligned}
$$

The order passes the stronger test, $56.3 \le 57.0$, so it passes both.
The timing alone cannot tell us which rule applied.
Under $A$ the first load might have waited because no dryer was free.
Under $B$ it would have had to wait for the second wash even with a dryer standing idle.
We could ask the attendant what the shop permits in those circumstances.

An *observation procedure* determines what we can learn from a record.
Write $O_s(e,h)$ when procedure $s$ could have produced evidence $e$ from history $h$.
Several histories may yield the same evidence.
Let $K$ collect the assumptions we have grounds to make about the case, and write $K(h)$ when a history meets them.
The histories we need to consider are

$$
\mathcal H_s(e,K)=\{h\mid O_s(e,h)\land K(h)\}.
$$

To test a claim about the case, ask whether it holds in those histories.

| What we find | What we can conclude |
|---|---|
| At least one history fits and all agree the claim holds | The evidence establishes the claim under our assumptions. |
| At least one history fits and all contradict the claim | The evidence refutes the claim under our assumptions. |
| Some support the claim and others contradict it | The question remains open. |
| No history fits | The records, our account of how they were produced or our assumptions need investigation. |

If we are testing whether staff followed a rule, we must leave room for histories in which they broke it.
Imagine another order with the same wash times.
Suppose drying began at 56.0 for load 1 and 57.6 for load 2.
Each load would pass its own timing test under $A$, but $56.0 < 56.3$ would rule out $B$ as an account of that order.
It would leave open whether the shop permitted the early start.

Identity matters just as much as time.
Suppose we want to check a rule requiring every load to finish drying before the order enters the folding queue.
Taking the washed loads as the complete roster, we expect L1 and L2 on WNF-003.
They finished drying at 108.5 and 109.1, and the order entered the queue at 109.1.
Two drying records with those same times for L1 and L3 would leave L2 unaccounted for.
Checking the start of folding at 129.6 would answer a different question.

The observation procedure matters especially when a record is missing.
Friday’s log contains five corrections and no separate entries for packaging checks.
The notes on all five corrections report a failed check.
An analysis restricted to activity names would discard that evidence.
For an order with no correction or inspection note, the same activity records could follow a successful check or no check at all.
Suppose instead that we have a complete register that would contain an entry for every check on that order during the period in question.
An empty search result now rules out every history containing such a check.
Whether anyone authorized the omission is a further question.

A *measurement* is an observation directed at a particular quantity.
Suppose the ticket records when the attendant entered the order and we want to measure turnaround from the customer’s arrival.
Two customers with identical entry and notification times could have waited different lengths of time before entry.
No calculation on those timestamps alone can recover both turnaround times exactly.
We can start recording arrivals, estimate the missing waits under explicit assumptions or report the interval we can measure and name its actual starting point.

### Identity, variation and conformance

Suppose Wash n’ Fold introduces an express service.
A customer pays for it and the attendant puts the order in the ordinary queue.
Is this an express order?
If we answer by looking at the queue, every express order sent to the wrong queue will disappear from our investigation.

We identify a run by the undertaking we are following.
Accepting the order begins the work of fulfilling it.
If the customer later complains about the delay, handling the complaint is a second undertaking concerning the same order.
The ticket number helps us link the two runs.
If the shop handles two separate complaints about that order, counting distinct ticket numbers will count only one.

For a *conformance* check we need to identify the requirement that applied to the run at the time.
Suppose the shop’s standard governs the first queue assignment for orders sold as express while the standard is in force.
At that assignment the attendant must select the priority queue.
Moving a misdirected order there later may save the customer a delay.
It cannot change where the order went first.

Let $D$ be that standard and $H(r)$ the history of run $r$.
We can now state two separate tests.

- $A_D(r)$ asks whether the requirement applies. Did the customer buy express service for this order while the standard was in force?
- $B_D(H(r))$ asks whether the work met the requirement. Was the first queue assignment for this order to the priority queue?

This rule governs the choice of queue when an assignment occurs.
Until then, the choice is pending.
A requirement to assign every order within a given time would be a separate test.
Let $R_{\mathrm{assigned}}$ be the runs in which a first assignment has occurred.
The violations of the queue selection rule are

$$
\{r \in R_{\mathrm{assigned}} \mid A_D(r) \land \neg B_D(H(r))\}.
$$

The ticket can establish what the customer bought.
A record showing only the current queue may leave the first assignment unknown.
An order we know is awaiting assignment differs from one whose assignment records are missing.
Both belong in the review if the ticket establishes eligibility.
We should report how many eligible orders we could assess, how many are pending and how many we lack evidence to classify.
Otherwise a change in record keeping can look like an improvement in compliance.

The express service also illustrates two uses of the word *variant*.
A *declared variant* is an alternative the organization recognizes and can select within a family of processes.
The shop offers standard and express service.
The customer selects one at purchase.
A package may subsequently need correction under either service.
Taking the correction branch does not change what the customer bought.

An *observed variant* groups runs according to a distinction an analyst chooses to retain.
Let $C(r)$ record the features of a run relevant to the comparison.
Two runs count as alike for that inquiry when $C(r_1)=C(r_2)$.

Consider the activity sequences recorded for the 39 orders on our simulated Friday.
For each order we sorted the activities by work start time, breaking ties by record position.
Keeping each wash and dry separately gave us four distinct sequences.
Counting each of those activities once per order left two.
Hiding corrections as well left one.
The same records support all three counts.
An analyst investigating rework needs the distinction that disappears in the last comparison.
An analyst investigating express service would need evidence of the customer’s selection even if every order followed exactly the same route.

### Semantic guarantees

Suppose a damaged order enters a holding queue and the map shows no way out.
The author may have omitted the release procedure.
The team may still be trying to find out who can release the order.
Or the shop may actually have left everyone without authority to do so.
Drawing an arrow back to preparation would give the map a route to completion in all three cases.
In the last case it would conceal a defect in the process.

**What follows from the expression?** The rules of composition give us conclusions we can check locally.
Suppose we put folding in sequence after either washing arrangement, $A$ or $B$.
If one load is still drying, neither expression permits folding to begin.
We can reach that conclusion without knowing how many dryers the shop owns or how long a cycle takes.
A map that shows folding as available after the first load finishes has lost a requirement of the description.

**Can the work finish?** [Classical workflow soundness](https://www.vdaalst.com/publications/p471.pdf#page=8) asks three questions about a model.

- From every state the work can reach, is there still a way to complete it?
- When the process reaches its end, has it cleared all outstanding work for that run?
- Can each modeled transition occur in at least one run?

The distinction between possible and inevitable completion matters to the attendant inspecting a package.
After each correction the package might pass its next inspection.
The loop can therefore offer a way out on every attempt and still allow corrections to continue indefinitely.
A shop that wants a supervisor to intervene after the third failure needs to specify that rule.

The [soundness result for standard block-structured process trees](https://www.vdaalst.com/publications/p719.pdf#page=5) depends on the rules for those operators.
If we add a condition that only an authorized person can release a held order, we must check whether anyone can meet it.
The route drawn on the map alone can no longer settle the question.

**What can we conclude about the shop?** A well-established early drying start on one applicable order refutes a claim that staff always wait for both washes.
To judge a claim that they *usually* wait, we need to specify which orders count, how often staff must wait for the claim to hold and how we establish that frequency.

Return to the shop that improved its reported turnaround by sending messages as soon as the dryer stopped.
The shorter interval from drop-off to notification may be perfectly accurate.
To find out whether customers could collect their orders sooner, we need to establish when each order was actually ready.
A description that keeps readiness and notification distinct gives the team a way to challenge its own measure of improvement.

## The Syntax of FLO

### Writing down the work

Suppose an attendant describes a typical order in four steps.
“We receive it, clean it, prepare it for collection and let the customer know.”
Here is the whole file we can take back to the attendant for review.

```yaml
spec_version: "0.1"

process:
  id: fulfil_order
  name: Fulfil an order

steps:
  - id: start
    kind: start
    name: Customer joins the drop-off queue
  - id: receive
    kind: task
    name: Receive the order
  - id: clean
    kind: task
    name: Clean the clothes
  - id: prepare
    kind: task
    name: Prepare the order for collection
  - id: notify
    kind: task
    name: Notify the customer
  - id: finish
    kind: end
    name: Readiness message sent
```

A FLO file is plain text written in YAML.
The first line identifies the version of the language used here.
The `process` entry names the undertaking and `steps` describes the work within its boundaries.
The two boundary markers tell us where to start and stop following the order.
That leaves four tasks, each a black box at this resolution.

In this file, FLO connects each step to the next in the order we wrote them.
The attendant can read the names aloud and suggest better wording.
If “Clean the clothes” becomes “Wash and dry the clothes”, we can keep the identifier `clean` so that existing references still point to the same step.

### Following a decision

The attendant points out that a defective package goes back for correction.
What happens after the correction?
“Once I’ve put it right, it goes in the same queue as the others.”

We can replace the `prepare` entry in the file above with these three entries.

```yaml
  - id: fold_package
    kind: task
    name: Fold and package the order
  - id: check
    kind: decision
    name: Check the package
    outcomes:
      acceptable: notify
      defective: correct
  - id: correct
    kind: task
    name: Correct the package
```

At `check`, the outcome determines where to go next.
An acceptable package goes directly to `notify`, skipping the correction listed immediately below the decision.
A defective package goes to `correct` and from there follows the usual sequence to `notify`.
We still use `notify` to include waiting for the batch, staging the order and sending the message.
A reader who sees only the step name might reasonably ask when that interval begins.

This edit exposes a choice we could not see in the four-step account.
In making the substitution we have also removed `prepare`, the identifier for the whole stage.
A timing recorded against `prepare` now needs an explicit account of which work it covered before we can use it with the revised file.

## Examples
