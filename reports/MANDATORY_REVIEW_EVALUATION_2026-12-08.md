# Mandatory independent agent review: evaluation results

Date: December 8, 2026. New branch: codex/mandatory-agent-review. Production commit used for the run: a7ec754.

Status: COMPLETE — 120/120 new requests recorded.

## Policy and comparison

The prior improved implementation could bypass Qwen when source checks were established and recover deterministically from a unique valid fact. This branch requires all six independent Qwen Verifier observations for every candidate reaching verification in agents mode, and Qwen Corrector participation in every eligible recovery round. Python assessments remain advisory to the agents. Source contracts, hard admissibility, finite budgets and final calculation guards remain enforced.

Deterministic controls still disable generation. Missing-year requests can stop before any candidate exists. FinBERT and hybrid retrieval remain enabled. The same frozen files, references, scorer, Qwen digest, CPU encoder, context/output limits and budgets are used. Previous main and improved outcomes are retained historical controls; they were not rerun concurrently, so latency differences are descriptive rather than a fresh counterbalanced causal estimate.

## Request outcomes

| Outcome | Main | Prior improved | Mandatory agents |
|---|---:|---:|---:|
| CORRECT_ANSWER | 50 | 78 | 78 |
| CORRECT_ABSTENTION | 35 | 42 | 42 |
| UNEXPECTED_ABSTENTION | 11 | 0 | 0 |
| OPERATIONAL_ERROR | 24 | 0 | 0 |
| WRONG_ANSWER | 0 | 0 | 0 |
| TIMEOUT | 0 | 0 | 0 |
| INPUT_MISMATCH | 0 | 0 | 0 |

## Generative calls and observed runtime

| Measure | Main | Prior improved | Mandatory agents |
|---|---:|---:|---:|
| planner | 6 | 6 | 6 |
| verifier | 112 | 6 | 120 |
| corrector | 39 | 0 | 6 |
| All generation calls | 157 | 12 | 132 |
| Summed pipeline seconds | 1012.34 | 195.55 | 2539.19 |

Pipeline seconds exclude host scoring. Failed cases can be fast. Do not interpret more agent participation as inherently safer or more accurate.

## Per-company correct closures

| Company | Main | Prior improved | Mandatory agents |
|---|---:|---:|---:|
| AAPL | 19 | 20 | 20 |
| TSLA | 17 | 20 | 20 |
| MSFT | 0 | 20 | 20 |
| AMZN | 15 | 20 | 20 |
| WMT | 15 | 20 | 20 |
| NVDA | 19 | 20 | 20 |

Each completed version plans 20 requests per company; unfinished new counts must not be treated as full denominators.

## Policy audit

Verification records inspected: 150. Correction records inspected: 6. Policy violations: 0.

The audit checks method=qwen and all six open checks in agent-enabled verification records, and method=qwen for recovery decisions. It does not mistake absent candidate review on a missing-year request for a bypass. Decoder or contract failures remain failures, even if the model was called.

## New failures and unexpected abstentions

None in the completed records.

## Artifacts

[Full case records](../artifacts/full-evaluation-120/cases) · [Run manifest](../artifacts/full-evaluation-120/manifest.json) · [Summary JSON](mandatory-review-summary.json) · [Three-version case comparison](mandatory-review-three-version-cases.csv)

The smoke-v1 contract failure was a pre-evaluation development observation. Smoke-v2 passed three live cases after tightening PASS/FAIL citation grammar. Neither smoke is included in the 120-request counts.

## Interpretation and validation

All 120 new requests match the prior improved grades: 78 correct answers and 42 correct abstentions. All 78 emitted numerical results match the prior improved results. Every company has 13 correct answers and 7 correct abstentions.

The Planner runs on six requests; the Verifier runs on 60 requests, generating 120 reviews; the Corrector runs once on each of six controlled-recovery requests. Every model review covers all six checks. The six incorrect Total assets proposals are rejected; all six model-selected replacements return through mandatory review and final guards. Thirty verification records from the deterministic formula controls remain programmatic, as intended.

The 120 model reviews contain 720 check observations: 708 PASS and 12 FAIL. The failures concern the concept and formula-role checks for the six deliberately wrong Total assets candidates. Corrector returns six REPLACE decisions. There are no transport retries or extra contract-repair calls in the formal run.

Mandatory participation changes the division of responsibility but does not improve the observed answer score over the prior improved policy: both close 120/120 correctly. Generation calls increase from 12 to 132. Summed pipeline time is 2539.19 seconds versus 195.55 in the prior improved run and 1012.34 in original main. This is an observed cost tradeoff; the historical timings are not a new hardware-controlled speed comparison. The mandatory run still uses fewer generation calls than main (132 versus 157), partly because bounded recovery no longer repeatedly fails on these controls.

Functional independence means the model can disagree with deterministic advice; all roles still share Qwen weights and receive that advice. This does not establish statistically independent judgment or broad safety. The suite is known material, with repeated requests and three metric families. Stronger claims require unseen and genuinely ambiguous evidence, including misleading deterministic recommendations.

The complete offline regression suite passed: 286 passed, 2 optional live encoder/CUDA tests skipped. The live evaluation itself uses real CPU FinBERT and local Qwen. Runtime source SHA-256 was checked against the manifest after execution: 7a414a8eba116dd1b0ab139cd5049eede7c4769e7a0cb8bfc861b3e13c311708. Only tests and documentation were updated during inference, and the production source remained unchanged.
