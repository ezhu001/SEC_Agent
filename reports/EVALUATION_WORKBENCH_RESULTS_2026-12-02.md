# Evaluation workbench and equal-coverage regression results

Completed December 2, 2026.

## Implementation

- Added a Streamlit Evaluation workspace: rules and explicit metric denominators, case selection, read-only input checks, isolated execution, progress, checkpoint/resume, stop-after-current-case, per-case inspection and report downloads.
- Preserved exact HTML fixture bytes with .gitattributes. Local source, frozen-case and version-2 reference hashes are checked before inference. Input mismatches are separate from financial wrong answers and excluded from evaluated-case denominators.
- Registered every company through the same reference-matching source lookup. Historical grades remain unchanged; current batches are shown newest first.
- Applied the same 20-request profile to all six companies. Recovery injection targets the us-gaap:Assets concept and must demonstrably trigger correction; a numerically correct ordinary run is insufficient.
- Shipped the 120-request version-2 default snapshot. Retained the original 96-request version-1 snapshot separately for historical comparison.

## Equal test coverage

FY2025 versus FY2024 metrics: revenue growth, operating-margin change and current-ratio change. Missing-year controls request FY2010/FY2009. Cells show passed/planned requests. Correct abstention counts as a passing negative control.

| Company | Metrics / two modes | Planner | Missing years / two modes | Recovery | Ratio repeats | Missing-year repeats | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| AAPL | 6/6 | 1/1 | 2/2 | 1/1 | 5/5 | 5/5 | 20/20 |
| AMZN | 6/6 | 1/1 | 2/2 | 1/1 | 5/5 | 5/5 | 20/20 |
| MSFT | 6/6 | 1/1 | 2/2 | 1/1 | 5/5 | 5/5 | 20/20 |
| NVDA | 6/6 | 1/1 | 2/2 | 1/1 | 5/5 | 5/5 | 20/20 |
| TSLA | 6/6 | 1/1 | 2/2 | 1/1 | 5/5 | 5/5 | 20/20 |
| WMT | 6/6 | 1/1 | 2/2 | 1/1 | 5/5 | 5/5 | 20/20 |

**120 requests: 78 correct answers and 42 correct abstentions. No wrong answers, unexpected abstentions, operational errors, timeouts or input mismatches.** Each company produced 13 correct answers and 7 correct abstentions. The first pass contains 60 requests and repetitions contain 60 requests.

All six recovery controls recorded a promoted total-assets row, executed correction, rejected the wrong selection and reverified the accepted replacement. Audit consistency and missing-year no-calculation/no-model checks found no issues.

Generation calls: 6 Planner, 6 Verifier, 0 generative Corrector. Transport retries: 0. Deterministic XBRL recovery accounts for the successful replacements.

## Reproduction and evidence

Use the repository README to install and start Streamlit, then select Evaluation. Acquire the registered filings with evaluation.acquire_corpus or supply retained local files. Prepare a registered benchmark, include every case group (including repeats), and set the invocation limit to 0 for all 120 requests. Real FinBERT requires cached model weights; agent-mode cases require the configured local Ollama model. Expected answers never enter runtime worker requests.

The live batch used local qwen2.5:latest, not the historical qwen2.5:3b model. This was one full execution, not a composite of company-specific reruns. Application source stayed fixed during the batch. The shipped default snapshot changes only registration paths relative to the tested corpus; financial references and test definitions are unchanged.

| Recorded execution identity | Value |
|---|---|
| git_revision | f9adc50c800bbd0e4707ea0dfe895b9e3dfe93f8 |
| working_source_sha256 | add86b1280276fc327b0cf697d537e537275b786144d00604dcb8a818303c33d |
| cases_sha256 | 344cd0b0286bd86118a58cca10a1ae9d050e2e70e654543f9d1e50f212ba8514 |
| config_hash | 75e54b9c1fe38bab38e69ce241bfe34b4dbde3ca57c6524562345a11c2294d71 |
| model_digest | 845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e |
| evaluation_version | 3 |

The execution identity records the pre-commit working tree based on f9adc50. The report is committed with the implementation after validation; it does not claim that the new commit already existed when the run began.

Full raw snapshots, HTML, embeddings, environments and model weights remain under ignored local artifacts and are not published in Git. The independently reviewed references, case definitions, evaluation code and compact company results are included. See [company results CSV](EVALUATION_COMPANY_RESULTS_2026-12-02.csv).

Automated validation before publication: **282 passed, 2 optional live tests skipped**. The final affected evaluation/UI checks passed **48 tests**, without additional model inference.

## Limits

All six filings are known regression inputs. Repeated requests are correlated; controlled recovery is separate from natural retrieval accuracy. No held-out accuracy or universal reliability claim follows. The successful controls exercised deterministic recovery, not generative Corrector accuracy on ambiguous custom tags. Backend/UI tests do not constitute a native-browser visual inspection. Timing includes caching and model residency and is not a controlled speed benchmark.
