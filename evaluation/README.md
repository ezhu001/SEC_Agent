# Multi-company live evaluation

## Equal coverage: 20 requests per company

New case sets use the identical 20-request profile for AAPL, TSLA, MSFT, AMZN, WMT and NVDA: three FY2025/FY2024 metrics in both deterministic and agent modes (6), one free-text current-ratio plan (1), missing FY2010/FY2009 in both modes (2), a promoted-total-assets recovery control (1), five current-ratio repeats (5), and five missing-year repeats (5). This is **120 requests: 60 first-pass and 60 repeats**. Historical 96-request snapshots are retained with their original, unequal coverage.

The shipped default case snapshot and case-generator default use this 120-request profile with version-2 fact-identity scoring. The original version-1 96-request snapshot is retained as cases/pilot_cases_legacy_v1.json. Source HTML must still be acquired or registered before execution. See [the December 2 result summary](../reports/EVALUATION_WORKBENCH_RESULTS_2026-12-02.md).

Recovery injection chooses the wrong row by the reported us-gaap:Assets concept rather than a company-specific display label. Passing requires recorded promotion, actual correction, rejection of the wrong selection, and all normal source/fact/numeric checks. The controlled_faults field preserves the promoted ID, label and concepts. The reports and UI display identical category columns by company; company_summary.csv uses passed/planned cells. Partial runs and failed controls are not counted as passes. All six filings are known regression inputs, not held-out companies.

## UI workbench and input integrity

Run Streamlit from the repository root and choose **Evaluation** in the sidebar. No live experiment starts when opening the page.

1. Read **Rules and metrics** for all grades, absolute tolerances and denominator definitions.
2. Under **Prepare and run**, **Prepare registered benchmark for all companies** creates one new byte-exact corpus and case set using a shared lookup for every company: matching retained files, then matching registered fixtures. There is no Apple-specific scoring or path override. All files must match the independent reference before registration. **Use current registered benchmark** switches an already-open UI to that case set. Alternatively, expand **Build cases from local filings** to supply individual paths; blank company paths are omitted. Existing source files, references and old reports are not normalized or overwritten.
3. Select companies, the three supported benchmark metrics, deterministic/agent modes and case groups. The default excludes repeats. **Check inputs only** makes no model request.
4. Choose a new output directory and a checkpoint size (default 3), case deadline and batch budget. **Run evaluation** launches the same isolated backend as the CLI. Progress refreshes automatically; **Stop after current case** preserves the current case and its deadline. A checkpoint is not a completed benchmark.
5. To resume, keep identical filters/cases and the same output directory and check **Resume this exact batch**. The frozen settings are reused; code, case or model changes are rejected by the runner. A recorded failure is not retried or removed. Legacy reports without UI snapshots can be viewed, but need a new directory for new execution.
6. Inspect grades by company, mode and case group, inspect case source checks and audit paths, and download reports. **Saved results** defaults to current-evaluator batches, newest first. Enable **Include historical evaluations** to view old batches; their original grades are preserved and old classification rules are labelled. Test views use no runtime gold data and make no inference calls.

The evaluator now records evaluation version **3**, separately from scoring version 1/2. `INPUT_MISMATCH` means a missing/changed source or inconsistent case/reference hashes. It is neither `WRONG_ANSWER` nor an operational/model error. The local SHA-256 must match the frozen case, and scoring version 2 also requires the case SHA-256 to match the reviewed reference. Checks run before model setup and immediately before worker dispatch. No reference or expected amount is sent to the worker. Source-file mismatches never start an inference worker for that case.

The repository's `.gitattributes` marks HTML fixtures `-text`, so Git preserves their original bytes instead of converting LF to Windows CRLF. The bundled Apple fixture matches the original reviewed hash. Existing artifact copies and old case reports are not rewritten: register the bundled fixture in a new case set if an old local copy has different bytes. A hash establishes input identity, not financial correctness. Ordinary changed row values, contexts, units or selected evidence are still financial/source scoring failures on valid inputs.

Rates report explicit numerators/denominators. Input mismatches are excluded from evaluated-case denominators. Operational failures remain failures, expected abstentions count only against explicit negative controls, and answerable completion requires a frozen case snapshot. An empty denominator is `null`/N/A. Repeats, injected controls and deterministic/model modes must be interpreted separately. Time, generation counts and transport retries are descriptive rather than a controlled performance comparison.

New batches save `cases.json`, sanitized `settings.json`, `preflight.json`, `manifest.json`, `cases.jsonl`, per-case snapshots, `progress.json`, `aggregate.json`, `summary.csv` and `report.md`. Reading historical batches does not rewrite their grades. A schema-valid request can still have invalid input bytes: preparing a case set does not certify it until preflight succeeds.

The pilot uses frozen FY2025 HTML for AAPL, TSLA, MSFT, AMZN, WMT and NVDA. Expected inputs are independently reviewed source amounts in `cases/pilot_references.json`; no gold labels enter agent requests. The live runner tests the same `Pipeline.run` backend used by Streamlit.

Run from the repository root:

```bash
# Register existing files and acquire missing ones. Mirror fallback is explicit.
.venv/bin/python -m evaluation.acquire_corpus --allow-mirror

# Freeze the new symmetric profile: 60 first-pass requests and 60 repeats.
.venv/bin/python -m evaluation.cases

# Execute three smoke requests, recording each outcome immediately.
HF_HUB_OFFLINE=1 .venv/bin/python -m evaluation.batch_runner --limit 3

# Resume remaining requests without replacing prior outcomes.
HF_HUB_OFFLINE=1 .venv/bin/python -m evaluation.batch_runner
```

Default corpus: `artifacts/multi-company/corpus/manifest.json`. Default batch: `artifacts/multi-company/pilot-2026-11-11/`. Use `--output` to select a new batch directory. Resume refuses changed source code, case definitions, settings or model digest. A recorded failure remains recorded; use a separate batch/attempt when rerunning after a fix.

Acquisition requires the existing identifiable SEC contact setting for direct SEC requests. Missing contact or download failure is recorded; explicitly enabled Barchart fallback is labelled in provenance. Replays use local paths only, verify hashes, disable SEC acquisition credentials, and set Hugging Face offline mode. Local Ollama must already provide the configured decoder model.

Case outputs include an append-only `cases.jsonl`, a per-case result snapshot, `summary.csv`, `aggregate.json`, `progress.json` and `report.md`. Incorrect `SUCCESS` results are marked `WRONG_ANSWER`; unexpected abstentions, errors and timeouts have separate failure grades. Expected missing-period abstentions must avoid both model calls and calculation. Recovery fault injections are marked separately and do not measure ordinary retrieval accuracy.

Agent calls and physical transport attempts are recorded separately by role. Case deadlines default to 300 seconds; the per-invocation batch budget defaults to 7200 seconds. A persistent isolated worker reuses the encoder across cases; a timed-out worker is terminated and restarted. Worker RSS records application-process memory and excludes Ollama/GPU allocations. Initial smoke execution and resume have separate worker sessions; timings include cache and residency effects.

The main result is a source-grounded correctness/reliability pilot, not a population accuracy estimate. Apple/Tesla are known development inputs. First-pass and repeated observations, agent-enabled and deterministic modes, negative cases and controlled faults must be reported separately. Existing scripted demos remain tests of control flow rather than live model accuracy.

Streamlit's UI is checked separately using integration tests and, where available, explicit GUI spot checks. A completed backend batch does not imply GUI observations were made.

## Version-2 fact-equivalence scoring

`cases/scope_references_v2.json` adds 48 raw XBRL fact identities from the previously reviewed primary rows. `review_fact_identities.py` independently extracts them from retained HTML and checks the old reviewed amounts, end dates, issuer, currency and dimensions. The runtime parser and its scope conclusions are not used to construct or grade these references. Evaluation identities and scoring versions are excluded by `Case.request()`.

Version 1 remains the default for old cases. Version 2 requires complete same-filing reviewed fact identity, including concept, context/entity, units/scale, values, fiscal dates and dimensions; it can accept a different display label for the same fact. `label_reviews` records label agreement and identity agreement separately. `strict_label_grade` retains a version-1 comparison. Matching values alone are insufficient; Walmart Net sales remains different from the reviewed Total revenues.

Generate cases and run in a new directory, preserving historical batches:

```bash
.venv/bin/python -m evaluation.cases --references evaluation/cases/scope_references_v2.json --output artifacts/multi-company/scope-v2/cases.json
HF_HUB_OFFLINE=1 .venv/bin/python -m evaluation.batch_runner --cases artifacts/multi-company/scope-v2/cases.json --output artifacts/multi-company/scope-v2
```

Optional independent reference regeneration must use a new path, since the builder refuses to overwrite files:

```bash
.venv/bin/python -m evaluation.review_fact_identities --output artifacts/reviewed-identities-check.json
```
