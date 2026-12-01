# Yellow Belt A3 Workflow Contract

Planning snapshot from the [book-owned workflow contract](https://github.com/shanewilkins/modern-process-improvement/blob/master/docs/specifications/yellow_belt_workflow_contract.md), copied 2026-11-28.
Use the book copy for revisions to chapter scope and the shared walkthrough.

The chapter numbers below reflect the snapshot. The current full book numbers
“Building a Process Model in FLO” as Chapter 24 and “Transforming and Summarizing
Data” as Chapter 26, formerly Chapters 22 and 24 respectively.

Status: Proposed; draft 1, 2026-11-06, under [ADR-0015](https://github.com/shanewilkins/modern-process-improvement/blob/master/docs/adr/0015-yellow-belt-workflow-contract.md).
Owner: book/curriculum team.
External FLO and lss4py delivery commitments: not yet confirmed by this document.

## Capability and Scope

Yellow Belt develops bounded analysis, problem framing, and disciplined countermeasure work under the [capability policy](https://github.com/shanewilkins/modern-process-improvement/blob/master/docs/policy/capability_by_belt.md).
The learner should frame a bounded operational problem, build a reproducible account of current conditions, interpret variation, and recommend a modest pilot with proportionate follow-up.
The A3 connects the reasoning, evidence, action, and remaining uncertainty.
Learners work within stated authority, with Black Belt support, and recognize decisions requiring other owners.

Use the [learning map](https://github.com/shanewilkins/modern-process-improvement/blob/master/book/content/appendices/learning_map.qmd) to calibrate domain and Bloom expectations.
The [Riverside coverage review](https://github.com/shanewilkins/mpi-yellow-belt-data/blob/main/docs/riverside/coverage_review.md) identifies evidence gaps; the [annotated chapter outline](https://github.com/shanewilkins/modern-process-improvement/blob/master/docs/specifications/yellow_belt_annotated_outline.md) supplies candidate objective anchors, investigations, and evidence dependencies, not adopted chapter contracts.
The 2026-11-06 learning-map pass records provisional YB refinements for testing against that outline; it does not confirm external-team delivery or complete assessment validation.
This specification defines teaching targets, not a claim that the present chapter sequence or packages already satisfy them.

## Workflow Inventory

Identifiers below are planning references, not replacements for curriculum-contract objective identities.
Each row must eventually resolve to chapter objectives, instruction, supported practice, feedback, and an assessed artifact at the stated belt scope.

| ID | Learner workflow and outcome | Map/Bloom relationship | A3 evidence | Tool support to confirm |
|---|---|---|---|---|
| YBW-01 | Open the managed project, locate inputs, launch marimo, and inspect what a row represents. | Computing and import: Apply; environment relationships: Understand. | Working investigation and input/coverage notes. | Book supplies setup and recovery instruction; teams supply usable released dependencies and examples. |
| YBW-02 | Define a cohort, parse and check data, join related records, and reshape/group without changing the intended unit or denominator. | Data preparation and computing: Apply; baseline/graph interpretation: Analyze. | Checked preparation trail for Box 3. | Polars is the teaching interface; teams document any required conversions at package boundaries. |
| YBW-03 | Calculate and interpret descriptive and process measures with explicit units, routes, missingness, and follow-up. | Statistics: Apply; process metrics and baseline analysis: Analyze. | Center, spread, tails, proportions, elapsed times, and appropriately defined yields in Box 3. | lss4py reusable analytics and explicit underlying dependencies; return inspectable results and exclusions. Touch time/PCE require the missing observation evidence. |
| YBW-04 | Describe a bounded current-state process in FLO, validate it, render it, and correct common errors. | FLO and rendered representations: Apply; process-map investigation: Analyze. | Source and rendered map for Box 3, with roles, handoffs, branches, parallel work, and clarification/rework. | FLO-supported syntax, validation feedback, and notebook/print export path. |
| YBW-05 | Attach measurements and evidence references to the model; inspect current/proposed representations against the records. | FLO: Apply; process metrics and map interpretation: Analyze. | Evidence-linked current condition and proposed change for Boxes 3 and 6–7. | FLO measurement profiles and analytical handoff; preserve measured/estimated/synthetic basis, sample unit/count, and timing semantics. |
| YBW-06 | Select and use basic quality tools for a stated question, and interpret their limits. | Seven tools: Apply; visual interpretation: Analyze; control-chart interpretation: Understand. | Check sheet, distributions, Pareto, hypotheses, scatter/stratified and time-ordered evidence for Boxes 2–5 and 8. | Book supplies collection and interpretation work; lss4py or named plotting/statistical dependencies support reproducible outputs. Instructor prepares reviewed control charts. |
| YBW-07 | Use supplied probability models, including standard-normal calculations; predict, enumerate or simulate under a supplied null model, and interpret the result. | Standard normal and hypothesis-testing foundations: Apply; common distributions/error types: Understand; scientific reasoning: Analyze. | Lady Tasting Tea investigation, probability examples, and a bounded transfer to process reasoning in Boxes 5 and 8. | Supported probability calculations and exact/enumeration or simulation paths with visible assumptions, assignments, seed where relevant, and outcomes. |
| YBW-08 | Estimate a mean or mean difference, apply a specified appropriate t procedure, interpret an interval and practical effect, and examine supplied sample-size/precision examples. | t-tests and confidence intervals/sample-size concepts: Apply. Supplied suitability checklist: Apply in the provisional YB scope; independent assumption checking remains GB. | Controlled-study evidence and qualified comparisons for Boxes 5 and 8. | Released lss4py support or named established statistical dependency; explicit pairing/unit/target, effect estimate, interval, and test results. No automatic causal verdict. |
| YBW-09 | Compare candidate changes and their workload, business, risk, and stakeholder consequences; record a bounded pilot and follow-up decision. | Business/stakeholder methods: Apply; problem/goal analysis: Analyze; introductory FMEA: Apply and bounded decision review: Evaluate in the provisional YB scope. | Options, assumptions, responsibilities, costs/benefits, safeguards, and measures for Boxes 4–9. | Book owns reasoning and evidence. Ordinary notebook calculations suffice unless a reusable supported workflow is agreed with a team. |
| YBW-10 | Rerun the investigation, trace claims to records, revise after review, and transfer taught workflows to the capstone process. | Reproducible notebook/script workflows and A3 framework: Apply; reflective practice: Apply; integrated bounded investigation: Create in the provisional YB scope. | Reviewable A3 with supporting notebook, supplied script, model, evidence references, and revised claims. | Teams support stable released behavior; book supplies the end-to-end example, review guidance, and transfer task. |

## Chapter-by-chapter computational walkthrough

This walkthrough uses full-book chapter numbers from the [active Quarto sequence](https://github.com/shanewilkins/modern-process-improvement/blob/master/book/_quarto-full.yml). The [Yellow Belt outline](https://github.com/shanewilkins/modern-process-improvement/blob/master/docs/specifications/yellow_belt_annotated_outline.md) uses belt-relative numbers and defines the evidence abbreviations below. Each chapter lists the work learners do, the resources they need, and the artifact or dependency it hands forward.

**Available** means the named resource already exists. **Prototype** means an example demonstrates a tool path on a different or simplified case. **Planned** identifies something still to select, author, or verify for Riverside or the capstone. These labels apply to the resource described. Chapter readiness still depends on the [shared acceptance evidence](#shared-acceptance-evidence).

### 14. The Three O’Clock Call

- **Learner work.** Follow one referral across offices and see why the team needs to know which records and filters produced a result.
- **Resources.** The [story](https://github.com/shanewilkins/modern-process-improvement/blob/master/book/content/yellow_belt/threshold_story_referral_delays.qmd) supplies the account, referral history, and failed attempt to reconstruct a spreadsheet summary. Reading the story requires no software.
- **Handoff.** Morgan's question, the distinction between one referral and many activity records, and the December extract cutoff motivate the setup and first trace.

### 15. Working with Python and Your Computer

- **Learner work.** Find the project folder, save and verify a plain-text CSV, install the course dependencies, and diagnose a basic setup failure.
- **Resources.** The [setup chapter](https://github.com/shanewilkins/modern-process-improvement/blob/master/book/content/yellow_belt/working_with_python_and_your_computer.qmd) supplies the two small Riverside CSV excerpts and platform-specific instructions. The pinned course checkout supplies Python, its lockfile, and the learner extra. The verification command imports Polars. The setup also installs marimo, FLO, and lss4py for later use.
- **Handoff.** A verified environment and the neurology and cardiology practice inputs. Keep the verification steps as the first diagnostic for later notebooks.

### 16. Introduction to Python for Process Improvement

- **Learner work.** Calculate a mean at the Python prompt, change an assignment and predict the result, then save and adapt a script.
- **Resources.** The [worked script](https://github.com/shanewilkins/modern-process-improvement/blob/master/book/content/yellow_belt/python_intro.qmd) uses Python for the calculation, `pathlib` for paths, and Polars to read the two CSV excerpts from Chapter 15. The examples and expected reports are available in the book.
- **Handoff.** `summarize_waits.py`, checked output files, and referral ID `RV2-0002006` for the first notebook trace.

### 17. Your First Computational Investigation

- **Learner work.** Reconstruct one referral interval, predict which cells update when the selected ID changes, and save a source-checked claim.
- **Resources.** The [marimo lesson](https://github.com/shanewilkins/modern-process-improvement/blob/master/book/content/yellow_belt/first_computational_investigation.qmd) uses the course preparation command, the pinned initial Riverside archive (OPS-I), its dictionary and cutoff metadata, the supplied `investigate.py`, and Polars. It uses `referrals.csv` and `events.csv` for the trace. The separate synthetic workbook is an optional prototype for the later FLO/lss4py workflow.
- **Handoff.** A saved notebook that reproduces the two-day order-to-first-recorded-administrative-completion interval for `RV2-0002006` and states a limit of the activity records. The referral and event files support this trace now.

### 18. Organizing a Yellow Belt Investigation

- **Learner work.** Screen a candidate scope, draft A3 Boxes 1 and 2, and convene a team for the first evidence decision.
- **Resources.** Use the [marimo A3 template](https://github.com/shanewilkins/modern-process-improvement/blob/master/templates/yellow_belt_a3.py), the saved Chapter 17 trace, and the story's roles and authority facts. The template opens independently of the evidence files. The fuller ROLES brief needs named access and approval owners for the worked process.
- **Handoff.** `a3.py` with the background, proposed problem boundary, first evidence check, and meeting brief. The evidence check has an owner or a named person responsible for resolving access.

### 19. Understanding Customer and Stakeholder Requirements

- **Learner work.** Turn patient and staff accounts into observable requirements and agree on what better service would mean.
- **Resources.** Use an A3 or marimo table to preserve source accounts, proposed measures, and disagreements. Plain Python or Polars can tally coded accounts when the exercise needs counts. OPS-I complaints are available as examples. The VOC packet still needs varied accounts and elicited responses suitable for guided Kano work.
- **Handoff.** A requirements-to-measures table with source and coverage notes for the baseline and target. Complaint frequency and elicited Kano responses have different definitions and uses.

### 20. Making the Business Case

- **Learner work.** Calculate an initial cost and benefit estimate and explain what releasing staff time would mean in practice.
- **Resources.** Use a plain-Python calculation in marimo with a small BIZ input table for rates, effort, volume, pilot cost, and stated assumptions. Supply worked inputs for ROI, payback, and the planned present-value comparison. This chapter needs an authored Riverside BIZ packet.
- **Handoff.** A reproducible estimate with assumptions and a distinction between released capacity and realizable cash savings. Preserve the estimate so later observations and pilot costs can revise it.

### 21. Investigating the Process as It Works

- **Learner work.** Use a check sheet on selected histories and observations, compare the described and observed process, and draft the current-state map.
- **Resources.** Use OPS-I histories, supplied accounts, a CSV or printable check sheet, and Polars for a simple tally. Supply an OBS packet with inspection units, timing protocol, and layout or route observations for any spaghetti map. Include a small repeated-observer example if teaching the planned measurement-foundation comparison.
- **Handoff.** A checked process account with named handoffs, exceptions, and a draft map for FLO. Hands-on durations and movement geometry require dedicated observation evidence.

### 22. Building a Process Model in FLO

- **Learner work.** Create, validate, render, and revise a bounded model against a known referral history.
- **Resources.** Use the [FLO chapter's command examples](https://github.com/shanewilkins/modern-process-improvement/blob/master/book/content/yellow_belt/building_a_process_model_in_flo.qmd), pinned `flo-lang`, a partial `.flo` source, and validation feedback. Produce an SPPM view and a portable export for downstream use. The generic template demonstrates estimates. The Riverside model, repair exercise, and chosen branch, parallel, and rework examples still need authoring and verification in the course environment.
- **Handoff.** Versioned `.flo` source, stable step IDs, SVG for the A3 and print, and JSON for the analytical handoff. Record measurement basis and source references wherever the example includes timing.

### 23. Obtaining and Preparing Improvement Data

- **Learner work.** Inventory sources, parse dates and categories, check identities, and establish who had enough follow-up to answer the question.
- **Resources.** Use OPS-I CSVs and the data dictionary in marimo with Polars. Author a separate MESSY practice input with named repairs and expected checks. Preserve the dated extracts and keep prepared tables and exclusions in the learner workspace.
- **Handoff.** Typed tables retaining the referral and activity IDs, a coverage and exclusion note, and a reproducible cohort selection for Chapter 24. Checking a future appointment outcome should expose a legitimate blank.

### 24. Transforming and Summarizing Data

- **Learner work.** Build one checked time measure, compare subgroup results, and explain how joining referrals and activities can change the denominator.
- **Resources.** Use Polars for eligibility, matching and derivation, then pass the prepared table to a released lss4py summary function. Use the Chapter 22 model export and stable mapping from the relevant recorded activity to its FLO step. Use OPS-I for the first elapsed-time example. Route-specific first-pass and rolled yield need a defined packet-check exercise. Touch time and process-cycle efficiency need OBS. Supply a defined unit and opportunity count for DPU/DPMO.
- **Handoff.** The first joint FLO/lss4py deliverable. Box 3 contains the current-state map, a labeled observation table linked by step ID, and a trace from the result to the cohort, exclusions, and original rows. The first candidate measure is specified in [the integration decisions](#portfolio-integration-decisions).

### 25. Understanding Variation and Distributions

- **Learner work.** Inspect center, spread, and tails within specialties and compare what a pooled result hides. Use separate small examples to reason about probability models.
- **Resources.** Use the checked Chapter 24 table, Polars strata, and released lss4py descriptive results. Use notebook arithmetic or named NumPy/SciPy functions for the probability exercises. Select and verify the course API for quartiles and percentiles, and state its convention in the worked example.
- **Handoff.** A checked baseline distribution and an explanation of which summary captures the service issue. The learner drafts a target that respects the underlying population and customer requirement.

### 26. Making Evidence Visible

- **Learner work.** Select and build a display that answers a process question, then use it with the map to review the baseline and target.
- **Resources.** Use the prepared strata and time series, lss4py descriptive outputs, and its released reporting helpers or Matplotlib as appropriate. Supply small reference tables for categorical, histogram, Pareto, and time-ordered examples. Use labeled SVG or PNG alongside the FLO model. Retain chart data, units, ordering and source references.
- **Handoff.** A visual baseline and revised Boxes 1–4. The learner can explain how aggregation or a different denominator changes the display.

### 27. Investigating Likely Causes

- **Learner work.** State competing explanations and predictions, then use records to see which explanations survive.
- **Resources.** Use the FLO map, OPS-I plus the dated investigation update (OPS-U) when the lesson calls for it, selected VOC/OBS, and Polars with lss4py summaries or Matplotlib scatterplots. Supply the paired variables, known coverage limits, and any regression readout used for interpretation. The book supplies the cause-and-effect organizer.
- **Handoff.** Box 5 records the evidence for and against each explanation and identifies the next useful observation. An ordinary scatterplot can support a question about association without requiring independent regression fitting.

### 28. Learning from Experiments

- **Learner work.** Enumerate the Lady Tasting Tea assignments under a specified null model, then transfer the design questions to a bounded process study.
- **Resources.** Author TEA as a small, independently hand-checkable notebook using Python enumeration, with NumPy or SciPy for a seeded sampling comparison if included. Supply assignments, statistic, tail convention, and a separate Riverside STUDY protocol for transfer. The lss4py workflow can supply released support where it improves the explanation.
- **Handoff.** A rerunnable comparison under the stated null and a proposed measurement or study design. The teaching example and the later operational pilot have distinct designs.

### 29. Estimating Effects and Comparing Results

- **Learner work.** Apply supplied interval and t procedures to known designs and interpret effects against an operational threshold.
- **Resources.** Author the paired and independent records or other reviewed fixtures under STUDY. Use a confirmed lss4py interface or explicit SciPy calls for mean and mean-difference intervals and the supplied one-sample, paired, and independent comparisons. Preserve pair IDs, eligibility, units, estimator choice, and independently checked results.
- **Handoff.** A qualified effect estimate for Boxes 5 or 8, plus a statement of where the design supports the comparison. Keep the nonrandom operational follow-up distinct from the controlled teaching data.

### 30. Developing Countermeasures

- **Learner work.** Compare plausible changes, predict where each might help or shift work, and choose a feasible pilot.
- **Resources.** Reuse the current FLO model and baseline. Author one small, separately revisioned proposed `.flo` variant and render comparable views. Use simple notebook calculations for BIZ assumptions and a supplied WORKSPACE example for the planned 5S exercise. lss4py results carry forward as evidence for the mechanism and baseline.
- **Handoff.** Box 6 contains a justified choice, its prediction, and a current/proposed comparison. Label changes to the model as proposed and retain the observed baseline separately.

### 31. Examining Risk and Unintended Consequences

- **Learner work.** Apply a guided FMEA and decide what safeguard or escalation the proposal requires.
- **Resources.** Supply a small FMEA table, scales, and risk vignette alongside the proposed map and stakeholder evidence. Use plain-Python arithmetic or a table expression for any illustrative risk-priority number. The reasoning and safeguard decision belong in the learner artifact.
- **Handoff.** Revised Box 6 and explicit safeguards, monitors, and escalation conditions for Box 7.

### 32. Putting the Change into Practice

- **Learner work.** Convert the proposed change into a bounded pilot with owners, approvals, dependencies, and measures.
- **Resources.** Use A3 Box 7, a small action/decision table, the FLO source revision for the tested change, BIZ cost inputs, and a supplied pilot protocol. The book must supply any compact Gantt or work-breakdown example used for interpretation, plus a way to record actual implementation status.
- **Handoff.** A pilot plan and a record of what was actually implemented, with monitoring and stop rules. Release the follow-up evidence in the next chapter.

### 33. Checking Results and Sustaining Gains

- **Learner work.** Recheck the cohort and observation window, compare before and after, interpret supplied charts, and recommend what to retain or change.
- **Resources.** Use the dated follow-up extract (OPS-F), implementation record, reused Polars definitions and suitable lss4py summaries. Supply reviewed operational and X-bar/R chart examples with retrievable inputs, time order, baseline, subgroup and signal rules. Include a control plan and a revised work instruction with owners. A controlled-study example can support an inferential comparison when the design warrants it.
- **Handoff.** Boxes 8–9 with a comparable result, qualification for operational follow-up, and named ownership of the next decision. The learner interprets a reviewed chart. The instructor's production path can use a released analytical API or a verified reference calculation.

### 34. Making the Investigation Reproducible and Reviewable

- **Learner work.** Rerun a completed analysis, adapt a supplied script, and review the evidence and claim as separate checks.
- **Resources.** Use one clean course environment, pinned staged inputs, the A3 and analysis notebooks, `.flo` source and exports, a small regeneration script, and peer-review criteria. Preserve case and step IDs, method choices and exclusions. The existing lss4py evidence-bundle mechanism is a candidate for retaining results and provenance once the Riverside rerun is checked.
- **Handoff.** A package a teammate can reopen and audit without the author's environment or memory. The rerun checks stated expected results and links the exported evidence to the A3.

### 35. Yellow Belt Capstone

- **Learner work.** Transfer the workflow to the inventory/ordering case, choosing measures and tools that fit its process and decision.
- **Resources.** Supply CAP with a process and stakeholder brief, data dictionary, staged observations, constraints and authority, a compatible FLO source starter, and a marimo A3/analysis starter. Reuse the taught Polars and lss4py paths. The capstone needs its own checked outputs and rubric. The outline still needs a decision about supplied intervention results versus a learner-led trial.
- **Handoff.** A rerunnable nine-box A3, source model, evidence files and reasoned recommendation or follow-up. Label a proposed or pending test as such in the submission.

## Portfolio integration decisions

1. **Start with one source-to-result example for Box 3.** Use calendar days from referral order to the first recorded administrative completion. Reuse the two-day hand check from Chapter 17. In Chapter 24, select and document one cohort, preserve one row per referral and the activity source ID, and report eligibility, recorded completions, and unresolved records. In FLO, identify a stable step for administrative completion. Associate the observed interval table with that step and keep its start and end definitions explicit. Verify the notebook outputs, portable projection, SVG and A3 reference together. The calendar-day event records already support this example. Obtain an observation supplement before teaching measured touch time or process-cycle efficiency.
2. **Define an exchange small enough to verify.** FLO supplies a validated source, portable JSON, stable steps and rendered diagrams. The course notebook owns the explicit mapping from source activities to model steps. Polars supplies prepared tables, and lss4py supplies the supported calculation and result evidence. Store the observed table alongside the model and label modeled estimates where shown. The synthetic workbook demonstrates the projection on its own model. The Riverside model and evidence must pass this path with their own identities and expected results. Confirm any future measured diagram overlay separately. [Synthetic prototype](https://github.com/shanewilkins/modern-process-improvement/blob/master/templates/yellow_belt_browser_probe.py)
3. **Choose one tested dependency set for the required learner path.** The Riverside course pins FLO `0.5.0` and lss4py `0.2.0`. The optional workbook pins the same FLO version and lss4py `0.2.2`. The course already has `describe` and the portable projection adapter. The optional workbook uses `distribution_profile` and `mean_confidence_interval`, which are absent from the course pin. Choose the common pin against the actual Box 3 example and later analytical notebooks. Identify SciPy, Matplotlib, or a transparent reference calculation by name wherever it supplies the main teaching path. [Optional workbook pins](https://github.com/shanewilkins/modern-process-improvement/blob/master/templates/local_workbook/pyproject.toml)
4. **Order the evidence work by its first teaching use.** Keep OPS-I, OPS-U, and OPS-F as dated stages. Prioritize a realistic observation packet and a small Riverside FLO source for Chapters 21–22, then the checked cohort and measure for Chapter 24. Build TEA and the controlled STUDY examples independently for Chapters 28–29. Build the reviewed monitoring examples and CAP only once their measurement and interpretation tasks are specified. Use the [evidence register](https://github.com/shanewilkins/modern-process-improvement/blob/master/docs/specifications/yellow_belt_annotated_outline.md#evidence-register-and-release-discipline) to track ownership, release stage and readiness.
5. **Use the book walkthrough to assign implementation work.** For each required example, the book team records the learner task, source or dataset owner, exact package interface or notebook calculation, expected output, and verification command. The course repository owns staged evidence and the tested learner environment. FLO and lss4py teams can use the same runnable example to verify their parts of the exchange. Publication and LMS delivery use the reviewed learner artifact and feedback for that chapter.

## Responsibility Boundary

- **Book:** learning objectives, scaffolding, protocols, evidence, operational definitions, interpretation, feedback, assessment, and the A3 argument.
- **Project-role teaching:** the book supplies explicit instruction and a case brief covering sponsor/champion, process owner, project leader, belt/member contributions, functional approval, data access, escalation, and sustainment ownership. Explain the roles early, apply a supplied responsibility record, and revisit it in implementation and follow-up; this is not a FLO or lss4py feature request.
- **Introductory breadth:** the book supplies measurement-foundation, regression-purpose, DMAIC/charter, planning-diagram, team-decision, and operating-document examples added after the ASQ comparison. Conceptual explanation does not create a requirement for independent MSA, regression fitting, or enterprise scheduling APIs; any actual calculation workflow still needs a confirmed supported path.
- **FLO:** supported process source, validation, measurement representation, and rendering/export behavior.
- **lss4py:** supported reusable process analytics and analytical workflows within its agreed scope.
- **Other named dependencies:** tabular manipulation, statistical implementations, and plotting where these provide the supported path; delegation must be explicit and reproducible.

Neither tool is asked to infer a correct cause, generate authoritative fishbone branches, classify Kano requirements without elicitation, or select the preferred intervention.
Library support need not mean a new dedicated function for every teaching operation.
Simple conversions are acceptable if documented and checked; the learner should not have to reverse-engineer an internal package representation.

## Shared Acceptance Evidence

For each workflow claimed ready to teach, record:

1. The mapped outcome, chapter objective and A3 artifact.
2. The selected evidence release, observation unit, cohort, and required inputs.
3. The supported released interfaces, versions, and any boundary conversion.
4. A runnable marimo example, with inspection of intermediate tables or calculations and an appropriate hand check.
5. Useful error messages and recovery instruction for the failures taught at this level.
6. Explicit treatment of units, missing/unfinished observations, measurement basis, and analytical limitations.
7. Practice with reduced support, feedback, and evidence that the learner can interpret or transfer the result.

Require one integrated Riverside example connecting checked records and supplemental observations to summaries, an evidence-linked FLO map, exportable outputs, and A3 claims.
Reported tables and figures retain their input, definition, and source references.
Parallel paths, repeated work, and branch probabilities must not silently turn node totals into patient elapsed time or a sum of percentiles into an end-to-end percentile.

The target sequence includes useful findings, challenged predictions, and unresolved questions as proposed in [ADR-0013](https://github.com/shanewilkins/modern-process-improvement/blob/master/docs/adr/0013-contrastive-investigations-and-bounded-claims.md).
Complementary observations and controlled studies follow the proposed design discipline in [ADR-0014](https://github.com/shanewilkins/modern-process-improvement/blob/master/docs/adr/0014-layered-case-evidence-and-synthetic-study-design.md).
The current operational pilot is not reclassified as randomized to satisfy YBW-08.

## Implementation and Change Record

For each workflow, maintain separate teaching-evidence and tool-support status.
Teaching status distinguishes planned, in development, ready for learner trial, and reviewed for teaching.
Tool status distinguishes unconfirmed, confirmed, gap, and provided through another named dependency.
A confirmed entry identifies the supported interface/version, executable example, responsible owner, and confirmation date.
All team support in this initial draft awaits that explicit confirmation; existing installed dependencies are not a promise of every workflow listed here.

Changing a package interface may require migration without changing the learner capability.
Changing the learner outcome or belt scope requires review against the governing capability policy, learning map, objectives, practice, and assessment.
Proposed capability changes must be recorded as such rather than silently folded into this contract.
Dataset/component changes retain the identity and compatibility rules of [ADR-0012](https://github.com/shanewilkins/modern-process-improvement/blob/master/docs/adr/0012-case-owned-scenarios-and-datasets.md).
This Markdown contract introduces no machine-readable schema or external consumer contract.
