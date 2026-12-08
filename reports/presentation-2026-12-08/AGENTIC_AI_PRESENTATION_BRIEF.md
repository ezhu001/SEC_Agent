# Agentic AI Risk Management in Financial Filing Analysis

Prepared December 8, 2026. This is the detailed reference brief, not a script to read in full. The companion slide plan contains the ten-minute speaking version.

## 1. The project and its original main implementation

### 1.1 The financial problem is an evidence problem before it is an arithmetic problem

A filing question such as “How did current ratio change?” requires more than locating a familiar phrase. We need current assets and current liabilities, in two fiscal years, for the correct issuer and consolidation scope, with compatible units and dates. A filing may contain the same accounting concept for a variable-interest entity, a product group or a consolidated total. A mathematically correct answer using the wrong context is still financially incorrect.

The SEC Agent is a bounded filing-analysis application. It turns a user question or selected metric into a registered calculation, retrieves source evidence, reviews the proposed inputs and returns an audited answer or an explicit non-answer. It does not trade, forecast unsupported values or delegate investment recommendations to an analyst agent.

Ten formulas are registered: revenue growth, operating margin, operating-margin change, current ratio, current-ratio change, gross margin, gross-margin change, research-and-development intensity, inventory growth and accounts-receivable growth. The live comparison covers three families: revenue growth, operating-margin change and current-ratio change. Unit tests cover a broader set than the live benchmark.

Authoritative arithmetic is always Python. For example:

- Revenue growth = (new revenue / old revenue − 1) × 100%, expressed as percent.
- Operating-margin change = (new operating income / new revenue − old operating income / old revenue) × 100, expressed as percentage points.
- Final-ratio change = new current assets / new current liabilities − old current assets / old current liabilities, expressed as an absolute ratio change.

Correct evidence, correct formula and correct interpretation of units are separate requirements. A small model is not asked to calculate the final result.

### 1.2 Brain: three roles, one shared local model

The project uses three role-specific agents served by local Qwen 2.5. Their prompts, input contracts and output schemas differ, but their weights are shared. They are functionally separate agents, not statistically independent reviewers, separate fine-tuned models or a voting committee.

| Role | Its task | Information and tools supplied | Effect it may propose | What it cannot authorize |
|---|---|---|---|---|
| Planner | Interpret the question as a registered task | Question, periods, metadata and supported formula vocabulary | Formula, required components, periods and retrieval queries | New financial facts, invented formulas or unsupported years |
| Verifier | Review one proposed row for one active component | Candidate facts, source context, concept definition, formula role, evidence catalogue and deterministic assessments | Cited PASS, FAIL or UNCERTAIN observations | Replacement selection, search expansion, arithmetic or direct calculation permission |
| Corrector | Recover after failed or uncertain evidence | Rejected selection, validated findings, guard feedback, candidate-level facts and assessments, remaining budget | Existing replacement ID, allowed expansion or no valid evidence | New values, invented IDs, unlimited search or bypass of verification |

The system gives these roles bounded interfaces. They do not independently execute arbitrary Python, browse any file or mutate evidence values. Python performs parsing, retrieval and calculation and controls when a role runs. In the original main, these same three roles, the local model, deterministic calculator and final guard already exist. They should not be described as newly introduced by later improvements.

### 1.3 Vision: structured source evidence

The agents see a representation of the filing, not unlimited direct access to the complete document. HTML and inline XBRL are parsed into EvidenceRow objects containing a source hash/ID, table and row location, label, raw/textual material, statement classification and dated facts. Facts include monetary value, scale, currency/unit, accounting concept, context ID, duration or instant dates and dimensions.

The model-visible payload is a selected view of this evidence. Original main relies on relatively short nearby context and lacks later structured heading and per-fact issuer information. This can make a valid note total hard to establish, or a restricted fact look like a consolidated total.

Improved evidence preserves statement headings, row-group headings, issuer/context identity and consolidation declarations with source locations. Empty dimensions alone do not prove consolidated scope. Repeated tables can be acceptable when the underlying issuer-wide XBRL facts are equivalent; different labels are not automatically different facts. Conversely, identical concepts are not equivalent if issuer, period or dimensions differ.

This is why the project's “vision” deserves its own diagram component: adding another model cannot compensate for absent or misleading evidence context.

### 1.4 Tools: retrieval remains separate from verification

FinBERT is still used in the current branch, including deterministic mode. It encodes queries and rows; semantic similarity participates in hybrid ranking alongside lexical and XBRL signals. It is a retrieval tool, not a fourth autonomous agent and not the final authority on accounting correctness.

The tested retrieval configuration uses semantic, lexical and XBRL weights of 1.0, 0.25 and 0.25, with top-k five. FinBERT is yiyanghkust/finbert-pretrain at revision 88ab954a39ea6d3ce2b62cff086dd5ad1172c664, running on CPU. The local decoder is qwen2.5:latest, pinned by digest in the experiment manifest. “Latest” in the model name is not allowed to substitute for recorded model identity.

| Tool | Responsibility | Risk boundary |
|---|---|---|
| Loader | Read and identify the supplied filing | Establish the document being analyzed |
| HTML/inline-XBRL parser | Extract facts, periods and contexts | Preserve source values; leave ambiguous fragments unresolved |
| Input inventory | Check component/year availability | Stop unsupported periods before downstream work |
| Eligibility and revenue policy | Admit structurally compatible candidates and a consistent metric basis | Exclude known-invalid choices before ranking |
| Hybrid retriever | Rank eligible candidates using FinBERT, lexical and XBRL signals | Relevance is not correctness |
| Source catalogue and response validator | Bind model observations to permitted evidence IDs | Reject invented references and malformed reviews |
| Final guard | Enforce reviewed identity and hard acceptance conditions | Model approval alone cannot authorize invalid inputs |
| Registered calculator | Execute formulas and comparisons | No model arithmetic; validate coverage, units and denominators |
| Audit/cache services | Preserve decisions and reuse parsing/embeddings | Cache reuse does not replace current mandatory model approval |

### 1.5 Orchestration: fourteen nodes, three agent roles

LangGraph controls shared state through fourteen workflow nodes: validate_request, load_filing, plan_task, build_evidence, check_inputs, retrieve_component, assess_sufficiency, expand_search, verify, guard, correct, next_component, calculate and finish. They are not fourteen agents.

Shared state records the request, source metadata/hash, registered plan, components and years, retrieval candidates and proposed ID, verification and guard records, accepted evidence, budgets, calculation, warnings/errors and timings. Audit records bind decisions to the source facts that were visible at the time.

The main graph topology, formula registry and calculator are unchanged across the compared production snapshots. Improvements change evidence representation, admission, review contracts and routing within this structure. In the tested configuration, correction and expansion budgets are finite: two correction rounds and one expansion per component. Candidate inspection also has a chunk budget.

For a drawable architecture figure, use five layers: (1) user/Streamlit; (2) LangGraph and shared state; (3) Planner, Verifier and Corrector; (4) evidence store and tools; (5) audited answer or abstention. Distinguish model-role boxes from tool boxes. Put the calculator after the final guard. Draw recovery returning to verification rather than directly to calculation.

## 2. Original and final implementations

| Version | What it represents | Reviewer participation |
|---|---|---|
| Main — 5d9b8c6 | Original committed baseline | Model review/recovery occurs frequently, including avoidable failures |
| Final — branch codex/mandatory-agent-review | Retains the substantive improvements and requires explicit model participation | Every candidate reaching verification in agents mode gets six model observations; every eligible recovery round uses Corrector |

The final live run uses production source a7ec754 on codex/mandatory-agent-review. Commit 08ebc5e adds the final tests and reports without changing that production source. This presentation compares only original Main and Final.

### 2.1 Final agent-enabled path

1. Validate the request and load the filing.
2. Use Planner for a natural-language task, or read the explicit registered metric and periods.
3. Parse evidence and check necessary components/years. Stop when the required periods are absent.
4. Exclude clearly inadmissible candidates and apply revenue-basis rules, then use hybrid retrieval.
5. Propose evidence and assess sufficiency. Expand only within budget.
6. Build deterministic assessments as advisory references. Always call Qwen Verifier for a candidate reaching this stage.
7. Obtain one source-backed observation for each of concept, statement, periods, monetary unit, reporting scope and formula role. Python validates response structure, references and verdict aggregation.
8. If review passes, run final acceptance checks. A hard contradiction, invalid source/structure, mismatched reviewed ID or invalid denominator cannot be overridden by model prose.
9. On failure/uncertainty, enter bounded recovery. Python supplies candidates and any unique-fact recommendation, but Qwen Corrector must make the recovery proposal.
10. A replacement returns to mandatory verification and the final guard. Only accepted evidence advances to the next component.
11. Once all components and years are supported, Python calculates and reports the result with evidence and audit records.

“Independent” means the model must produce its own cited observations rather than inheriting automatic PASS statuses. It does not imply statistical independence from the tools, advice or other Qwen roles. The model can disagree, but cannot fabricate sources or nullify hard financial restrictions.

### 2.2 Deterministic controls and legitimate early stops

Qwen-disabled mode remains an explicit comparison condition: use registered tasks and rule-based review/recovery, with FinBERT still available. Agent-enabled mode permits model planning and requires review/recovery participation when those stages are reached. It does not require calling a model when no candidate exists.

This distinction explains the live counts. There are 96 agent-mode requests, but 36 ask for missing years and stop before candidate review. The remaining 60 agent-mode requests generate 120 Verifier calls. The other 24 requests are deterministic controls. Mandatory review is not a claim that every one of 120 requests calls every role.

## 3. Evaluation design and results

Six frozen FY2025 filings—Apple, Tesla, Microsoft, Amazon, Walmart and NVIDIA—receive the same twenty requests. Per company: three metrics in two modes (6); natural-language current-ratio planning (1); missing FY2010/FY2009 in two modes (2); controlled promotion of Total assets for current-assets recovery (1); five ratio repeats (5); five missing-year repeats (5).

These are ten basic/controlled requests and ten repeats, not twenty distinct financial concepts. The case guide lists all twenty separately. Repeats test consistency on the same facts; they are not independent issuer samples.

Main was measured in two cohorts, sixty first-pass and sixty repeat requests. Final subsequently runs the same 120 definitions, preserving the cohort boundary with a worker reset. It uses the same source bytes, references, scorer, pinned Qwen digest, CPU FinBERT, inference limits and budgets. References and gold values are not sent to the agent worker. The two versions were run at different times, so runtime comparisons are descriptive rather than a concurrent hardware-controlled experiment.

### 3.1 Financial outcomes and operational completion

| Outcome | Main | Final |
| --- | ---: | ---: |
| Correct answers | 50 | 78 |
| Correct abstentions | 35 | 42 |
| Unexpected abstentions | 11 | 0 |
| Operational errors | 24 | 0 |
| Wrong final answers | 0 | 0 |
| Timeouts / input mismatches | 0 / 0 | 0 / 0 |
| Correct closures / planned | 85/120 | 120/120 |

Main's emitted answers are all correct, but it completes only 50 of 78 answerable requests correctly. Reporting precision alone would conceal failures and unnecessary abstentions. Its 24 errors comprise twenty Microsoft parser failures and four Verifier contract failures, two each in Tesla and Walmart.

Main's company-level correct closures are Apple 19/20, Tesla 17/20, Microsoft 0/20, Amazon 15/20, Walmart 15/20 and NVIDIA 19/20. Final achieves 20/20 for each company: thirteen correct answers and seven correct abstentions. Its 78 numerical outputs satisfy the frozen financial references.

### 3.2 Participation and execution cost

| Measure | Main | Final |
| --- | ---: | ---: |
| Planner calls | 6 | 6 |
| Verifier calls | 112 | 120 |
| Corrector calls | 39 | 6 |
| Total generation calls | 157 | 132 |
| Summed pipeline seconds | 1,012.34 | 2,539.19 |

Final's 120 Verifier calls contain 720 observations: 708 PASS and twelve FAIL. The twelve failures are concept and formula-role checks for six deliberately wrong Total assets candidates. Corrector produces six REPLACE decisions, and all replacements are reverified. There are no transport retries or extra contract-repair calls in the formal current run.

The policy audit inspects 150 verification records: 120 Qwen reviews and thirty deterministic control reviews, plus six Qwen recovery records. It finds no agent-review bypass. Source hashes were checked before execution, and the production source hash remained identical to the run manifest through completion. The complete offline regression suite records 286 passed and two optional live encoder/CUDA tests skipped; the filing evaluation itself uses real FinBERT and Qwen.

Final records 132 generation calls versus 157 in Main, with Corrector calls falling from 39 to six while Verifier calls rise from 112 to 120. Its pipeline sum is about 42 minutes 19 seconds versus 16 minutes 52 seconds in Main. Full six-check reviews are more extensive than many Main reviews, so fewer calls do not imply lower runtime. Timing also depends on caches, cold starts, prompt size and machine state, and excludes host scoring. The observed gains are completion, traceability and successful recovery, not overall speed.

## 4. Risks, modifications and evidence of their effect

### 4.1 Scope confusion: reduce invalid exposure before judgment

In a real Tesla ratio request, original main approves VIE-only assets and liabilities, then Python rejects their consolidated scope. Recovery ultimately finds valid consolidated rows. The final ratio is correct; the trace is a blocked near miss, not a wrong final answer.

Earlier eligibility excludes incompatible dimensions, periods, statement types and monetary properties before ranking/model review. A probe finds 57 balance rows in main, including nineteen dimensioned rows. A dimensions-only filter leaves 38; the full improved filter leaves 36. It is inaccurate to call the entire filter a dimension-only change.

For that natural Tesla task, Main uses four Verifier and two Corrector calls; Final uses two Verifier and zero Corrector calls, one review for each component after eligibility filtering. Both return the same correct ratio change, approximately +0.1395. This whole-workflow comparison supports reduced unnecessary recovery; it does not isolate the numerical contribution of each code edit.

The current policy retains the early filter to remove known-inadmissible choices while retaining model review of remaining evidence. It does not aim to remove the final two review calls. This separates efficient evidence admission from mandatory interpretive responsibility.

### 4.2 Parser availability: prevent a local formatting anomaly from stopping every task

Main fails converting the incomplete Microsoft token “(4,901”. Evidence construction stops, so all twenty Microsoft requests fail, including negative controls unrelated to that row.

Improved parsing leaves incomplete fragments unresolved. Inline XBRL supplies sign/scale where supported; plain HTML reconstruction requires an explicitly mapped year group with one numeric payload. It does not strip punctuation and guess a positive value. Explicit dates and cache metadata also correct a stored FY2025 period end from erroneous 2026-06-30 to 2025-06-30. That metadata correction is separate from the parser exception responsible for the observed failures.

Final produces thirteen correct answers and seven correct abstentions for Microsoft. This solves execution availability and protects source meaning; it is not evidence that Qwen learned to parse malformed HTML.

### 4.3 Evidence vision and output contracts: make review usable and inspectable

Preserving headings, row-group context, issuer and XBRL context reduces ambiguity in what the model sees. Responses reference supplied evidence IDs; Python binds them to original source locations and allowed check types. Main has four observed contract errors; Final has zero in its primary benchmark.

The current review contract keeps all six checks open and supplies deterministic findings as advice. No check receives automatic model PASS. PASS/FAIL observations require at least one supporting source ID in the response grammar; UNCERTAIN can express absent evidence. The model must cite facts even for formula role, rather than saying a registered formula makes citation unnecessary.

A development smoke run exposed missing formula-role citations; the grammar and instructions were tightened before the formal 120-request run. That smoke failure is not counted as a primary evaluation error. Grammar establishes a reference contract, not accounting truth; appropriate source interpretation and guards remain necessary.

### 4.4 False “no valid evidence” decisions: keep the model responsible for recovery

Five main recovery controls reach Corrector with valid primary current-assets evidence available but end in abstention. Microsoft's sixth control fails before recovery. Thus zero of six passes, but only five demonstrate a recovery refusal.

Final supplies candidate concept/scope assessments and any unique-fact recommendation to Corrector. That recommendation cannot replace the agent. Corrector reviews supplied candidates and proposes an existing replacement ID. It can accept or decline the recommendation; it cannot invent amounts or choose an unknown row.

Final passes six of six with six Corrector calls, one per control, followed by re-verification. This establishes successful model-led recovery for these clear cases. It does not establish superior recovery on conflicting facts, unfamiliar custom tags or misleading program advice. The shared model weights can still produce correlated errors.

### 4.5 Revenue ontology: correct arithmetic can preserve the wrong accounting meaning

Walmart separately reports Net sales and Total revenues. The registered reported-total revenue metric should not interchange them. Improvements prefer a supported separately reported total and keep the same basis across years. Net sales remains allowed where no distinct total exists, including the tested Apple/Amazon bases. Conflicting or partial evidence cannot justify silently mixing bases.

A separate Main-only deterministic challenge promotes Walmart's real Net sales row. Main reports SUCCESS with growth of 4.9640776986%, using USD 674,538 million versus 642,637 million. The registered Total revenues reference instead uses USD 680,985 million versus 648,125 million and yields 5.0700096432%. This illustrates the wrong-basis risk, not a new Final challenge result. The error is in admitted meaning, not arithmetic.

The challenge is outside the primary 120 counts and was not newly rerun under Final. In the matched ordinary Walmart revenue-growth tests, Main gives an unexpected abstention in deterministic mode and a Verifier contract error in agent mode; Final correctly reports 5.0700096432% in both modes. Final enforces the reported-total policy while requiring agent review in enabled mode. A model cannot redefine the declared metric or override a hard disallowed basis by assertion.

### 4.6 Evaluation risk: identify the input and grade the right failure

Earlier Apple problems included Git/Windows newline conversion changing fixture bytes while preserving economic content. Fixture preservation and pre-inference reference hashes separate INPUT_MISMATCH from financial error. A hash establishes byte identity, not the truth of financial content. Both compared runs have zero input mismatches under shared registered bytes.

Common scoring also avoids treating main's absent newer issuer fields as wrong financial answers. An evaluation-only copy can join missing issuer fields only after exact raw-source binding of file, locator, context, concept, value, units, dates and dimensions. It never repairs selected values, periods or decisions. Fact-equivalence scoring allows different labels only when reviewed fact identity matches. These are evaluation-integrity measures, not runtime arithmetic improvements.

The Evaluation UI exposes cases, rules, denominators, progress, saved reports, checkpoints and case downloads. Correct abstention, unnecessary abstention, operational error and wrong answer remain separate. A system that avoids mistakes by failing on every question is not successful.

## 5. What the current design demonstrates

The project now combines three boundaries: useful evidence must be admitted; an agent must provide the required review/recovery decision; and Python must validate its effect before calculation. The Verifier cannot be replaced by automatic acceptance in enabled mode, and Corrector cannot be replaced by a unique-candidate recommendation. At the same time, model participation does not override source contracts or hard financial conditions.

Compared with Main, substantive parsing, scope, context, ontology and recovery changes raise correct closures from 85 to 120. Final retains model participation: 120 Verifier calls and six Corrector calls, with deterministic analysis serving as input rather than a substitute. Total generation calls fall from 157 to 132, but recorded runtime rises. This is a reliability and controlled-participation improvement with a measured cost tradeoff, not an overall speed optimization.

The practical research contribution is inspectable control over how an agent proposal changes system state: what it saw, what it decided, which source it cited, which permission it had, and what guard accepted or blocked its effect. Agentic AI risk includes tool availability, incomplete vision, semantic misclassification, recovery refusal, malformed contracts and misleading evaluation—not only hallucinated final numbers.

Next work should use unseen issuers, custom concepts, ambiguous candidates, misleading deterministic recommendations and additional metric families. Tests should distinguish agent disagreement from program advice and measure whether that disagreement is correct. Final evidence does not establish broad safety, independent consensus, general accounting competence or an implemented multi-company analyst.

## 6. Presentation and evidence rules

- Compare only original Main and Final; attribute every figure to its measured version.
- Keep main's zero wrong final answers visible. Its observed gaps are completion and operational reliability.
- Final uses 132 generation calls: six Planner, 120 Verifier and six Corrector. Recovery recommendations do not replace Corrector.
- Separate the Tesla natural trace from the controlled Total assets recovery.
- Label the Walmart wrong-success challenge as separate and historical; do not add it to primary counts.
- Explain that current mandatory review applies when a candidate exists in agent-enabled mode, not to missing-year early stops or deterministic controls.
- Use “role-specific judgment” rather than statistically independent models.
- Keep timing descriptive and repeats clearly identified.

Primary sources: [current results](../mandatory-agent-review-2026-12-08/MANDATORY_AGENT_REVIEW_RESULTS.md), [original paired analysis](../comparison-2026-12-07/MAIN_VS_IMPROVED_AGENTIC_RISK_COMPARISON_2026-12-07.md), [current policy](../../artifacts/mandatory-agent-review-2026-12-08/MANDATORY_REVIEW.md), [current source](../../artifacts/mandatory-agent-review-2026-12-08/src/financial_filing_agent), [run manifest](../../artifacts/mandatory-agent-review-2026-12-08/artifacts/full-evaluation-120/manifest.json), and this package's approved data/case guide. Historical architecture and implementation documents were used as context; pinned code and audits determine current behavior.
