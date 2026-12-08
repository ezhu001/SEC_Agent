# Mandatory independent agent review

This branch starts from improved commit f1c2e480433b85e09751c52edb5d766c27ea7c03. It includes the evaluation-only comparison overlay used on December 7, and changes agent participation as requested on December 8, 2026.

## Policy

- In Qwen-enabled mode, every existing candidate reaching verification calls the Qwen Verifier. All six checks remain open: concept, formula role, statement, periods, monetary unit and reporting scope. Deterministic assessments are supplied as advisory references, never used to auto-approve or skip model review.
- Every recovery round within budget calls Qwen Corrector, including when Python identifies a unique supported fact or the admissible candidate set is empty. The agent can accept or decline the recommendation, request permitted expansion, or report no valid evidence.
- The Corrector cannot invent values or IDs. Replacements return through mandatory verification and the final guard. Candidate-level model assessments can disagree with deterministic recommendations.
- PASS/FAIL observations require source IDs in the JSON grammar. UNCERTAIN can report missing evidence. A scope claim still requires source support; independence does not permit fabricated references.
- Final guards independently enforce hard concept/scope contradictions, structural eligibility, reviewed selection identity and denominators. Python remains the only authoritative calculator.
- Pre-ranking structural filtering, finite budgets, hashes, FinBERT, formula definitions and graph topology remain. Requests missing required periods may stop before any candidate exists; mandatory review does not fabricate a candidate or run a meaningless verifier.
- Qwen-disabled deterministic controls remain unchanged in intent. They do not call generation agents. Agent-enabled and disabled requests remain distinct in evaluation.

## Evaluation

Use the same frozen six-company, 120-request suite and raw-bound common scorer. References are never sent to the model worker. Local Qwen digest and all inference limits remain pinned as in the prior run; prompt version is 6-mandatory-independent. No historical run is overwritten. The new run is sequential and later in time, so time comparisons against December 7 are descriptive rather than a newly counterbalanced speed experiment.

Copy comparison-settings.example.json to comparison-settings.json before using the runner on a new checkout. The example uses a relative artifact directory; the ignored local comparison-settings.json records experiment-specific absolute paths for the recorded run. The ordinary UI uses config/research.json. Start the UI with python -m streamlit run app.py after installing the project dependencies and providing the local model.

Run the full suite from this repository with its environment and PYTHONPATH pointing to this checkout:

~~~powershell
python -m evaluation.run_mandatory_review --cases <absolute-path-to-cases-120.json> --output artifacts/full-evaluation
~~~

Add --resume only for unchanged source, configuration and case files. Completed cases are preserved. Per-case results, progress, input checks, model calls and audits are saved. The six missing-period repeat controls per company are negative controls, not model-review opportunities.

## Validation

The new tests assert that all six checks remain open despite deterministic PASS results; the Verifier may disagree; the Corrector may decline a deterministic recommendation; empty candidate sets still reach the model; and a unique valid recovery candidate still invokes Corrector followed by re-verification. Existing source-contract tests are adapted to full-check review without weakening source provenance checks.

The initial smoke trace exposed missing citations for formula_role. Before the full run, the response grammar was tightened to require at least one source ID for PASS/FAIL and the prompt explained the appropriate row/fact references. Three subsequent live smoke cases succeeded: Apple normal ratio, Apple controlled recovery and Microsoft operating-margin change. The Apple recovery used three Verifier calls and one Corrector call.

The full offline regression suite passed: 286 tests passed and 2 optional live encoder/CUDA tests skipped. The actual 120-request evaluation uses the real CPU FinBERT encoder and local Qwen. Existing source-check tests were updated to expect mandatory model review while preserving final rejection of invalid units, foreign scopes and disallowed revenue bases.

Full evaluation completed: 78 correct answers, 42 correct abstentions; Planner 6, Verifier 120 and Corrector 6 calls. See [results](reports/MANDATORY_REVIEW_EVALUATION_2026-12-08.md). The validated production source remains identical to a7ec754; the subsequent commit records the updated tests and final reports.
