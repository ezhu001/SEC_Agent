# One-slide generation prompts — current mandatory-agent system

Use one block at a time. Each requests exactly one slide and includes its own layout and style. The twelve prompts match SLIDE_PLAN_AND_SCRIPT.md and total 9:15 of planned speaking time. They prepare a future deck; no deck is created here.

Prefer editable text, tables and diagrams when the authoring system supports them. If generating a raster slide, inspect every label, numeral and formula afterward. Do not allow a generator to invent financial values, recalculate results or quietly change version labels.

Use these version names exactly: **Main** and **Final**. Compare the original committed baseline and the final mandatory-agent system only. Final requires Qwen review of existing candidates in agent-enabled mode; deterministic controls and missing-input early stops remain separate.

## 01 — Cover — 0:15

~~~text
Create exactly one English academic slide, 16:9, 1920×1080. White background, large navy Georgia Bold title, Arial subtitle, restrained teal line and generous whitespace. Use flat technical styling similar to a financial systems research presentation. No robots, trading screens, stock-price backgrounds, invented names or logos.

Visible text:
Agentic AI Risk Management
Financial Filing Evidence
From original main to mandatory agent review
December 8, 2026

Place title at upper left and subtitle/date below. Add only a small outline motif at lower right: Filing → Evidence → Controlled answer. Minimal academic cover; no statistics.
~~~

## 02 — Task — 0:40

~~~text
Create one English 16:9 slide, 1920×1080. White background, navy Georgia Bold headline, Arial labels at least 28 px, teal connectors and pale gray panels. Flat icons, no stock photography, generous whitespace.

Headline: Correct arithmetic still needs the right evidence

Build a left-to-right visual:
Question card: “How did current ratio change?”
Evidence grid: columns FY2024, FY2025; rows Final assets, Final liabilities. Use checkmarks rather than invented amounts.
Calculation card: Final ratio = Final assets / Final liabilities
Below: Change = Ratio FY2025 − Ratio FY2024

Under the grid: Correct issuer · Consolidated scope · Compatible units
Endpoints: Supported answer / Justified abstention
Small caption: Crashes and unnecessary refusals are separate failures.

Do not add a percentage sign to the absolute ratio change. No model arithmetic or unsupported numbers. Make evidence selection the main visual emphasis.
~~~

## 03 — Architecture — 1:05

~~~text
Create one English 16:9 architecture slide, 1920×1080. White background, navy Georgia Bold headline, Arial body, teal connections, blue model-role boxes, gray deterministic-tool boxes. Use a clean layered technical diagram with readable labels.

Headline: Three model roles work through evidence and tools

Five layers:
1. User / Streamlit UI
2. LangGraph controller | Shared state | Finite budgets
3. Brain: three blue parallel boxes:
Planner — Registered task and periods
Verifier — Cited evidence review
Corrector — Existing replacement proposal
4. Vision: Structured evidence store — facts, headings, periods, contexts
Beside it, separate tool boxes: HTML / inline-XBRL parser; FinBERT hybrid retrieval; Python checks and final guard; Registered calculator
5. Audited answer or abstention | Evidence IDs | Decision trace

Connect the controller to roles and tools, and connect the evidence store to the roles. Place the calculator after the final guard. Do not draw models freely executing tools or a debate/voting circle.
Footer: Role-specific prompts share Qwen weights; not statistically independent reviewers.
Legend: Blue = agent role; gray = deterministic tool; teal = orchestration. FinBERT is a retrieval tool, not a fourth agent.
~~~

## 04 — Final workflow — 0:55

~~~text
Create one English 16:9 workflow slide, 1920×1080. White background, navy Georgia Bold headline, Arial labels, teal main arrows, amber recovery and gray Python tools. Model steps must have visibly different blue borders. Keep connectors simple and readable.

Headline: Agents must participate; guards still control acceptance

Top preparation strip: Load → Plan / select metric → Parse → Check inputs
Main lane explicitly labeled “Final agent-enabled path”:
Eligibility filter → FinBERT hybrid retrieval → Python reference checks → Qwen Verifier → Final Python guard → Accept component
Label Qwen Verifier: Six independent observations
Label Python reference checks: Advisory to agent
From failed/uncertain review or guard: Candidate assessments + recommendation → Qwen Corrector → Replacement → Qwen Verifier
Label Corrector: Agent decides; existing IDs only
Only after all required components/years are accepted: Registered Python calculation → Audited result

Show a tiny two-components × two-years evidence grid beside the acceptance step.
Footer: Same 14-node topology. Finite recovery budgets. Missing years may stop early; deterministic controls disable generation.

Do not draw a bypass from successful Python reference checks directly to acceptance. Do not replace Corrector with a deterministic recommendation. Replacements cannot skip re-verification.
~~~

## 05 — Evaluation design — 0:45

~~~text
Create one English 16:9 research-method slide, 1920×1080. White background, navy Georgia Bold headline, Arial text, teal structure and pale gray panels. Use a compact test-design table and two version columns.

Headline: The same 120 requests compare original and final versions
Top: Apple · Tesla · Microsoft · Amazon · Walmart · NVIDIA
Large line: 6 companies × 20 requests per version

Requests per company:
Three metrics × two modes | 6
Natural-language planning | 1
Missing-year tests | 2
Controlled recovery | 1
Ratio repeats | 5
Missing-year repeats | 5

Below: one shared frozen test set branches to Main / Final, then to Independent scorer.
Control strip: Same filing bytes and model identity · Gold outside agent requests · Input hash checked before inference
Footer: Known regression cases; repeats are not independent new financial questions. Final is a later run, not a concurrent two-version timing experiment.

Do not imply 20 distinct metrics, unseen-company evaluation, model-based grading or gold facts provided to the agents.
~~~

## 06 — Outcomes — 0:45

~~~text
Create one English 16:9 results slide, 1920×1080. White background, navy Georgia Bold headline, Arial table. Use green correct answers, blue correct abstentions, amber unexpected abstentions and red errors sparingly. No redundant decorative chart.

Headline: Improvements restore completion without hiding refusals

Exact table:
Outcome | Main | Final
Correct answers | 50 | 78
Correct abstentions | 35 | 42
Unexpected abstentions | 11 | 0
Operational errors | 24 | 0
Correct closures | 85/120 | 120/120

Readable caption: Wrong final financial answers: zero in both primary runs.
Small note: Main errors = 20 Microsoft parser failures + 4 Verifier contract failures.
Footer: Request-level outcomes, including repeats and controlled recovery. Separate Walmart challenge excluded.

Do not label these findings “general 100% accuracy.” Final improves correct closures from 85/120 to 120/120. Main’s emitted answers were correct; its gaps were failures and unnecessary abstentions.
~~~

## 07 — Early scope filtering — 0:50

~~~text
Create one English 16:9 technical case slide, 1920×1080. White background, navy Georgia Bold headline, Arial labels, teal valid path, red restricted subset and amber recovery. Use two short swimlanes and a compact call table.

Headline: Filter known-invalid scope before agent judgment

Lane “Observed Main trace”:
Tesla VIE-only assets / liabilities → Qwen PASS → Python guard rejects scope → Recovery → Correct consolidated result
Lane “Final path”:
Filter restricted scope → Review consolidated candidates with Qwen → Final guard → Correct result

Table labeled “Natural Tesla current-ratio task”:
Version | Verifier calls | Corrector calls
Main | 4 | 2
Final | 2 | 0

Bottom: Same correct result: 2.0249 (FY2024) → 2.1644 (FY2025); absolute change ≈ +0.1395
Footer: Final filters known-invalid scope before model review. The controlled Total assets recovery is a different test.

Do not suggest Main emitted a wrong final ratio. Final retains Verifier review of both components. No percent sign on +0.1395 and no unsupported speed multiplier.
~~~

## 08 — Parser availability — 0:45

~~~text
Create one English 16:9 case-study slide, 1920×1080. White background, navy Georgia Bold headline, Arial body, monospace only for the token. Two spacious before/after panels, red failure accent on Main and teal supported extraction on improved.

Headline: A parser error can disable every agent downstream

Left:
Microsoft incomplete token: (4,901
Main: numeric conversion error
20 operational failures

Right:
Supported XBRL sign / scale
Constrained year-group reconstruction
Ambiguous fragments remain unresolved
Final: 13 correct answers + 7 correct abstentions

Small bottom diagram: Parser → Evidence → Agents → Calculation
Lesson: Reliable tools preserve availability and source meaning.

Do not depict deleting parentheses as the fix, guessing a positive number, or a model repairing the HTML. Final uses robust source extraction before agent review.
~~~

## 09 — Verification and recovery — 1:05

~~~text
Create one English 16:9 architecture-improvement slide, 1920×1080. White background, navy Georgia Bold headline, Arial labels, blue agent boxes, gray tools and teal arrows. Use two horizontal tracks with clear advisory versus binding labels.

Headline: Source contracts make agent review and repair traceable

Verifier track:
Headings / issuer / context + Python assessments → Qwen Verifier → Evidence IDs + six observations → Source validation → Final guard
Label assessments: Advisory, not automatic PASS

Recovery track:
Rejected selection → Candidate assessments + program recommendation → Qwen Corrector → Existing replacement ID → Reverify → Final guard
Label Corrector: Must participate, even for a unique recommendation

Evidence callouts:
Main contract errors 4 → Final 0
Recovery controls passed 0/6 → 6/6
Final Corrector calls: 6

Footer: Main’s six failed controls include five recovery refusals and one parser failure. All replacements are reverified; no invented values or IDs.

Do not portray deterministic selection as the final recovery decision. Independence is functional role judgment, not separate model weights. No broad claim of general Corrector intelligence.
~~~

## 10 — Revenue meaning — 0:50

~~~text
Create one English 16:9 financial-evidence slide, 1920×1080. White background, navy Georgia Bold headline, Arial numbers, teal emphasis. Use two source-basis cards and a compact Main/Final result strip. No stock-price chart.

Headline: Financial meaning must be constrained before calculation
Subtitle: Walmart reported-total revenue growth

Reference card 1:
Net sales
FY2025: USD 674,538 million
FY2024: USD 642,637 million
Implied growth: 4.9641%
Different basis from the registered total-revenue metric

Reference card 2:
Total revenues
FY2025: USD 680,985 million
FY2024: USD 648,125 million
Registered growth: 5.0700%

Matched primary outcome strip:
Main deterministic: unexpected abstention
Main agent: Verifier contract error
Final both modes: correct 5.0700%

Policy: Prefer a supported separate total; keep basis consistent across years. Net sales remains valid when no distinct total exists.
Footer: Values are source references; Primary Main did not emit the 4.9641% answer. A separate Main-only fault probe is outside primary counts.

Do not depict 4.9641% as Main’s ordinary evaluation answer or as a newly run Final challenge. Both formulas use Python; the issue is the accounting input basis.
~~~

## 11 — Participation and cost — 0:50

~~~text
Create one English 16:9 research-results slide, 1920×1080. White background, navy Georgia Bold headline, Arial table; navy for Main and teal for Final. Use a large readable call table and a smaller timing strip. No 3D charts or exaggerated axes.

Headline: Fewer recovery calls do not guarantee faster execution

Exact table:
Generation calls | Main | Final
Planner | 6 | 6
Verifier | 112 | 120
Corrector | 39 | 6
Total | 157 | 132

Timing strip, clearly labeled “Summed pipeline seconds”:
Main 1,012.34 | Final 2,539.19

Takeaway: Correct closures improve from 85/120 to 120/120. Total calls decrease, but recorded runtime increases; six-check reviews are more extensive.
Footer: Historical local timings, not a concurrent speed experiment; pipeline time excludes host scoring.

Do not claim Final is faster than Main. Fewer calls, review coverage and better completion are separate measures.
~~~

## 12 — Conclusion — 0:30

~~~text
Create one English 16:9 closing research slide, 1920×1080. White background, navy Georgia Bold headline, Arial text, teal flat icons and generous whitespace. Avoid a decorative standalone Thank You slide.

Headline: Risk management controls how agent decisions take effect

Four compact boundaries around an evidence-to-answer arrow:
Reliable tools
Explicit agent responsibility
Source-backed decisions
Independent acceptance checks

Bottom: Next: unseen filings · ambiguous evidence · misleading program advice
Readable qualification: Known regression cases; shared Qwen weights; no universal safety claim.

The visual should show model decisions passing through source validation and guards, not autonomous expansion of permissions. Do not invent an implemented analyst agent or additional evaluation results. Leave space for questions.
~~~

## Authoring checks before using the slides

- Slides 3, 4 and 9 must show mandatory model participation in enabled mode, with program advice and final constraints distinguished.
- Slides 6 and 11 compare Main and Final only. Final has 132 calls: Planner 6, Verifier 120, Corrector 6.
- Slide 7 concerns the natural Tesla ratio request; its V2/C0 is not the controlled recovery trace, which uses V3/C1.
- Slide 10 separates financial reference bases from measured Main/Final ordinary outcomes; do not invent a primary wrong answer.
- The ratio change has no percent sign; operating-margin change uses percentage points.
- Main has zero wrong final answers in the primary benchmark. Completion failures must not be relabeled as wrong financial answers.
- The talk is 9:15 plus 0:45 buffer. Do not add case-guide tables to the main slides.
- Source details and limitations can be expanded in notes using the integrated brief and case guide.
