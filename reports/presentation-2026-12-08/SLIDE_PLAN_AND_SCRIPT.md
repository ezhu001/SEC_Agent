# Twelve-slide plan and speaking script

Date: December 8, 2026. Main talk: **9:15**, leaving **0:45** in a ten-minute slot. The spoken text below is a draft for rehearsal, not a promise of timing at every speaking rate. Use the full brief and evaluation guide for questions rather than adding their tables to the main slides.

Use the same version names throughout: **Main** for the original committed baseline and **Final** for the validated mandatory-agent implementation. Compare only these two versions.

## Slide 1 — Agentic AI Risk Management — 0:15

**Visible content:** Financial Filing Evidence; From original main to mandatory agent review; December 8, 2026.

**Visual:** Minimal white academic cover with navy title and a small teal evidence-flow motif. No stock-market photography or invented presenter names.

**Speaking script:**

Our project examines how agents can answer financial questions while remaining accountable to source evidence. We compare our original implementation with a current design that requires explicit agent review and controlled recovery.

**Transition:** The arithmetic is only one part of the problem.

## Slide 2 — Correct arithmetic still needs the right evidence — 0:40

**Visible content:** Final assets and current liabilities × FY2024 and FY2025; correct issuer, scope and units; supported answer or justified abstention.

**Visual:** Question → four-cell evidence grid → Python formula. Distinguish ratio change from percent growth.

**Speaking script:**

Consider current-ratio change. We need two components for two years, giving four monetary inputs. The filing can contain similarly named facts for the consolidated issuer and for a restricted entity. Selecting the wrong scope can produce a wrong financial answer even when the division is correct. Our goal is therefore a supported answer, or a justified abstention when evidence is missing. A crash or an unnecessary refusal is a separate failure, and our evaluation measures those outcomes separately.

**Source:** Formula registry and frozen references; see integrated brief Sections 1.1 and 3.

## Slide 3 — Three model roles work through evidence and tools — 1:05

**Visible content:** Brain: Planner, Verifier, Corrector; Vision: structured source facts and context; Tools: parser, FinBERT, guards, calculator; LangGraph controller and audit.

**Visual:** Five architecture layers with different shapes/colors for model roles and deterministic tools. Put the calculator behind the final guard.

**Speaking script:**

We explain the architecture through brain, vision and tools. The brain contains three role-specific Qwen agents. Planner selects a registered task. Verifier reviews a proposed input. Corrector proposes recovery from existing candidates. They share model weights, so they are not statistically independent reviewers. Their vision is structured evidence: labels, dated facts, concepts, headings and reporting contexts. Tools parse the filing, check constraints and execute formulas. FinBERT still ranks relevant rows together with lexical and XBRL signals; it is a retrieval tool, not another autonomous agent. LangGraph controls the sequence through shared state. Models propose decisions, while Python validates what effect those decisions may have.

**Source:** Final production agents, retrieval and workflow; brief Sections 1.2–1.5.

## Slide 4 — Agents must participate; guards still control acceptance — 0:55

**Visible content:** Filter → Retrieve → Python reference checks → Qwen Verifier → Final guard; failed/uncertain → Qwen Corrector → Reverify; all components accepted → Python calculation.

**Visual:** Per-component loop with mandatory agent steps. Use two parallel input-year columns to show that every required input must be accepted. A small note separates deterministic controls and missing-year early stops.

**Speaking script:**

The current policy separates assistance from authority. We first remove clearly inadmissible candidates and retrieve relevant evidence. Python provides checks, but those checks do not replace the Verifier. In agent-enabled mode, a proposed row receives all six model observations, covering concept, statement, periods, units, scope and formula role. A failed or uncertain selection can enter recovery. Python may recommend a unique fact, but Corrector must make the recovery proposal. Replacements return through verification and the final guard. Only complete accepted inputs reach the Python calculator. Missing-year requests can stop earlier, and deterministic controls deliberately disable generation.

**Source:** Final verification contract and pipeline. Same fourteen-node topology; revised participation inside nodes.

## Slide 5 — The same 120 requests compare original and final versions — 0:45

**Visible content:** Six companies × twenty requests; three metrics, planning, missing years, controlled recovery and repeats; same frozen inputs and model; Main → Final.

**Visual:** Shared test set branching to two version columns and one independent scorer. Small bottom strip: input identity checked before inference.

**Speaking script:**

Each version receives twenty requests for each of six companies. They include three metric families in two modes, natural-language planning, missing years, a deliberate evidence-selection fault and repeats. Gold references stay outside agent requests. The current run uses the same filing bytes, model identity and scoring rules as the earlier comparison. We also check input identity before inference, so a newline-induced hash mismatch is not called a financial error. These are known regression cases, and repeated requests are not independent new financial problems.

**Source:** Frozen cases, manifests and current summary; see EVALUATION_CASE_GUIDE.md.

## Slide 6 — Improvements restore completion without hiding refusals — 0:45

**Visible table:**

| Outcome | Main | Final |
| --- | ---: | ---: |
| Correct answers | 50 | 78 |
| Correct abstentions | 35 | 42 |
| Unexpected abstentions | 11 | 0 |
| Operational errors | 24 | 0 |
| Correct closures | 85/120 | 120/120 |

**Caption:** Wrong final financial answers: zero in both primary runs.

**Speaking script:**

Main returned fifty correct answers and thirty-five correct abstentions, but eleven supported requests were unnecessarily refused and twenty-four failed operationally. Final produces seventy-eight correct answers and forty-two correct abstentions, closing all 120 requests correctly. Importantly, Main also emitted no wrong final financial answers in this primary benchmark. Its guards already blocked some mistakes. Our evidence demonstrates improved completion and reliability, rather than correcting a large observed wrong-answer rate. We report refusals and operational errors separately so that precision alone cannot conceal missing answers.

**Source:** Approved data; separate Walmart challenge excluded.

## Slide 7 — Filter known-invalid scope before agent judgment — 0:50

**Visible content:** Tesla VIE subset → model PASS → original guard rejection → recovery; current: filter subset → review consolidated facts → guard. Natural ratio task calls: Main V4/C2; Final V2/C0.

**Visual:** Old and current swimlanes with a small call table. Show the same final ratios 2.0249 → 2.1644, change approximately +0.1395.

**Speaking script:**

Tesla illustrates a blocked near miss. Main's Verifier approved VIE-only assets and liabilities. Python rejected their scope, and recovery eventually found consolidated facts, producing the correct answer. Final moves dimension and other eligibility checks before ranking, then retains two Verifier calls, one per component. Main needed six model calls for this task; Final needs two, with the same correct ratio. Known-invalid options should be removed early, while model review and final acceptance checks remain. This reduces unnecessary recovery without treating retrieval relevance as proof of correctness.

**Source:** Natural Tesla traces. The controlled Total assets recovery is a different test; see brief Section 4.1.

## Slide 8 — A parser error can disable every agent downstream — 0:45

**Visible content:** Microsoft incomplete token “(4,901”; Main: twenty errors; robust extraction: thirteen answers + seven correct abstentions; incomplete fragments remain unresolved.

**Visual:** Before/after parser panels, followed by a small tool → agent dependency chain.

**Speaking script:**

Microsoft exposed availability risk at a tool boundary. Main attempted to convert an incomplete parenthesized number and failed before evidence construction completed. All twenty requests failed, including questions that should correctly abstain. Improved parsing uses supported XBRL sign and scale, or constrained year-group reconstruction, and leaves ambiguous fragments unresolved. Final produces thirteen correct answers and seven correct abstentions. The model did not learn to repair the HTML. We fixed the tool on which every later agent depends, and retained uncertainty instead of inventing a value.

**Source:** Parser traces and company outcomes; metadata date fix is separate supporting detail in the brief.

## Slide 9 — Source contracts make agent review and repair traceable — 1:05

**Visible content:** Verifier: six observations + evidence IDs; Corrector: program recommendation → model decision → reverify → guard; Main contract errors 4 → Final 0; recovery controls 0/6 → 6/6; Final Corrector calls 6.

**Visual:** Two horizontal tracks, reviewer above and recovery below. Mark deterministic assessments as advisory and final constraints as binding.

**Speaking script:**

We improved what agents see and how their decisions are represented. Headings, issuer information and contexts make the evidence clearer. Verifier returns source IDs for six observations, and Python validates those references. A program recommendation is not automatic model approval. During recovery, Corrector reviews supplied candidates even when Python identifies a unique supported fact. It chooses an existing ID, and the replacement is reverified and guarded. Final has no contract errors and passes all six recovery controls with six actual Corrector calls. Main's six failed controls include five recovery refusals and one earlier parser failure. These results support traceable, bounded agent recovery on clear cases, not general mastery of ambiguous evidence.

**Source:** Final policy audit, source catalogue, six recovery traces and main comparison.

## Slide 10 — Financial meaning must be constrained before calculation — 0:50

**Visible content:** Walmart Net sales and Total revenues are different bases. Matched revenue-growth tests: Main deterministic = unexpected abstention; Main agent = contract error; Final both modes = correct 5.0700%.

**Visual:** Net sales versus Total revenues reference cards above a compact Main/Final outcome comparison. A small note distinguishes the optional Main-only fault probe from primary counts.

**Speaking script:**

Walmart shows why financial meaning must be constrained before calculation. It reports both Net sales and Total revenues. The registered metric requires the latter, whose growth is approximately 5.0700 percent. Net sales would give approximately 4.9641 percent using perfectly valid arithmetic on a different basis. Final selects a supported reported total and keeps that basis across years. Main's ordinary revenue cases end in an unnecessary refusal or contract error; Final answers correctly in both modes. Net sales remains valid where no distinct total exists. The improvement concerns admissible meaning, not model arithmetic.

**Source:** Frozen Walmart revenue references and matched Main/Final revenue-growth cases. A Main-only controlled wrong-basis probe is separate supporting evidence, outside primary totals.

## Slide 11 — Fewer recovery calls do not guarantee faster execution — 0:50

**Visible table:**

| Calls | Main | Final |
| --- | ---: | ---: |
| Planner | 6 | 6 |
| Verifier | 112 | 120 |
| Corrector | 39 | 6 |
| Total | 157 | 132 |

**Small timing strip:** Summed pipeline seconds: Main 1,012.34 / Final 2,539.19. Different-time local observations, not a concurrent speed experiment.

**Speaking script:**

Final uses 132 generation calls compared with 157 in Main. Planner calls remain six, Verifier calls rise from 112 to 120, and Corrector calls fall from thirty-nine to six. All six controlled recoveries now succeed. However, recorded pipeline time rises from about seventeen to forty-two minutes. Reviews now cover all six checks, so the number of calls does not measure equal work. Timing also depends on caches and machine state. The demonstrated benefit is reliable completion and bounded, traceable agent participation, not an overall speed improvement.

**Source:** Three-version summary; no transport retries in Final formal run.

## Slide 12 — Risk management controls how agent decisions take effect — 0:30

**Visible content:** Reliable tools; explicit agent responsibility; source-backed decisions; independent acceptance checks. Next: unseen filings, ambiguous evidence, misleading program advice.

**Visual:** Four compact control boundaries around an evidence-to-answer arrow. Small qualification: known regression material; shared Qwen weights.

**Speaking script:**

Our progress is a working system with reliable tools, required agent participation and controlled effects. Final completes the known suite while preserving source and calculation safeguards. The next challenge is unseen and ambiguous evidence, especially when program advice is misleading. Agentic AI risk management means knowing what each agent saw, what it decided, and why the system allowed that decision to affect the answer.

## Backup discussion notes — outside the timed talk

**Why not call Verifier on all 120 requests?** Twenty-four are deterministic controls. Thirty-six agent-mode missing-year requests stop before a candidate exists. Sixty agent-mode requests reach model review and generate 120 calls. Corrector is required on recovery, not on every successful task.

**Does deterministic mode still use AI?** It can use FinBERT embeddings for retrieval. Here deterministic mode disables Qwen generation, not every machine-learning operation.

**What is independently judged?** The model must produce its own six observations and cannot inherit program PASS statuses. It receives deterministic advice and shares weights with other roles; statistical independence is not established.

**What remains binding after model review?** Source-ID/type/file validation, hard concept/scope contradictions, structural eligibility, reviewed-ID matching, coverage, unit compatibility, denominators and Python-only arithmetic.

**What does the hash prove?** Input byte identity against a registered reference. It does not authenticate the filing's economic truth. A mismatch is an input diagnostic, not a financial error.

**Is there a real efficiency improvement?** Early filtering avoids known-invalid options and unnecessary recovery. The natural Tesla task drops from six generation calls to two across the full implementations, but this does not isolate one edit. Final retains model review; its full measured runtime is higher, so do not generalize a speed claim.

**What is the test limitation?** Known companies, repeated facts, three live metric families and clear recovery controls. Neither 120/120 nor 286 passing unit tests establishes general financial accuracy or safe autonomous investment analysis.
