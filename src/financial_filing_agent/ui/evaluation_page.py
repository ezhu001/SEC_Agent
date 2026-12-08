"""Evaluation workbench: rules, read-only preflight, isolated runs and saved results."""
from collections import Counter
from datetime import datetime
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from evaluation.integrity import preflight
from evaluation.metrics import GRADE_RULES, summarize, company_matrix, CASE_CATEGORIES
from evaluation.workbench import (freeze_local_cases, load_cases, read_results, start_job,
                                 default_filing_paths, prepare_benchmark, current_case_path, saved_batches)


def _show_results(directory, prefix="saved"):
    key_suffix = prefix + str(directory)
    directory = Path(directory)
    aggregate, records = read_results(directory)
    if not records:
        st.info("No recorded outcomes yet. Loading results does not run a model.")
        return
    if aggregate.get("evaluation_version") != "3":
        st.warning("Historical batch: original grades are preserved. Its old rules may classify input-integrity problems as WRONG_ANSWER. Viewing this batch does not regrade it.")
    snapshot = directory / "cases.json"
    cases = load_cases(snapshot) if snapshot.exists() else None
    metrics = summarize(records, cases)
    st.write("Batch status", aggregate.get("status", "Recorded outcomes"))
    st.caption(f"Recorded: {len(records)} / {aggregate.get('planned', '?')}. Evaluated: {metrics['evaluated']}. Input mismatches: {metrics['input_mismatches']}.")
    cols = st.columns(3)
    for col, key, label in zip(cols, ["pass_rate", "answer_precision", "answerable_completion"],
                               ["Valid-case pass rate", "Emitted-answer precision", "Answerable completion"]):
        value = metrics[key]
        col.metric(label, "N/A" if value["value"] is None else f"{value['value']:.1%}")
        col.caption(f"{value['numerator']} / {value['denominator']}")
    with st.expander("All metrics and denominators"):
        st.json(metrics)
        st.caption("Answerable/negative denominators require a frozen case snapshot; N/A means unavailable, not zero failures.")
    counts = Counter(r["grade"] for r in records)
    st.dataframe(pd.DataFrame([{"Grade": k, "Count": v} for k, v in counts.items()]), hide_index=True)
    matrix = company_matrix(cases, records) if cases else aggregate.get("company_test_matrix", {})
    if matrix:
        st.write("Same test categories by company — passed / planned")
        st.dataframe(pd.DataFrame([{"Company": ticker,
                                   **{label: f"{cells.get(key, {}).get('passed', 0)}/{cells.get(key, {}).get('planned', 0)}" for key, label in CASE_CATEGORIES.items()},
                                   "Recorded": sum(c["recorded"] for c in cells.values())}
                                  for ticker, cells in sorted(matrix.items())]), hide_index=True)
    frame = pd.DataFrame([{k: r.get(k) for k in ("case_id", "ticker", "group", "mode", "grade", "actual_status", "expected_value", "actual_value", "numeric_error", "seconds")}
                          | {"reasons": "; ".join(r.get("reasons", [])), "model_generations": json.dumps(r.get("role_generation_calls", {}))}
                          for r in records])
    group_by = st.selectbox("Break down recorded outcomes by", ["ticker", "group", "mode"], key="eval_breakdown_" + key_suffix)
    st.dataframe(frame.groupby([group_by, "grade"], dropna=False).size().rename("count").reset_index(), hide_index=True)
    st.dataframe(frame, hide_index=True, use_container_width=True)
    chosen = st.selectbox("Inspect recorded case", [r["case_id"] for r in records], key="eval_case_" + key_suffix)
    row = next(r for r in records if r["case_id"] == chosen)
    with st.expander("Case reasons, source check and audit location"):
        st.json({k: row.get(k) for k in ("case_id", "source_module", "comparison_cohort", "grade", "scoring_version", "strict_label_grade", "native_strict_grade", "native_issuer_complete", "accepted_fact_count", "evaluation_only_raw_joins", "label_reviews", "reasons", "input_check", "controlled_faults", "corrections", "accepted_evidence", "calculation", "role_generation_calls", "audit_path")})
        st.write("Stage timings (seconds)")
        st.json({k: v for k, v in row.get("timings", {}).items() if isinstance(v, (int, float))})
        detail_path = directory / "cases" / f"{chosen}.json"
        if detail_path.exists():
            st.download_button("Download case snapshot", detail_path.read_bytes(), file_name=detail_path.name,
                               mime="application/json", key="eval_case_download_" + key_suffix)
    for name, mime in [("report.md", "text/markdown"), ("summary.csv", "text/csv"), ("company_summary.csv", "text/csv"), ("aggregate.json", "application/json")]:
        path = directory / name
        if path.exists():
            st.download_button("Download " + name, path.read_bytes(), file_name=name, mime=mime, key="eval_download_" + prefix + str(path))


def show_evaluation(settings):
    st.header("Evaluation workbench")
    st.info("Comparison overlay: production agents are unchanged. Shared scoring independently binds legacy issuer fields to raw XBRL source facts only after execution; native strict grades and missing-field diagnostics are retained separately.")
    st.write("Run frozen, independently reviewed cases through the same Pipeline used by Analysis. Inspect source integrity before inference; score results with Python afterwards.")
    rules, prepare, saved = st.tabs(["Rules and metrics", "Prepare and run", "Saved results"])
    with rules:
        st.table([{"Grade": grade, "Rule": rule} for grade, rule in GRADE_RULES.items()])
        st.markdown("""- **Valid-case pass rate:** (correct answers + correct abstentions) / evaluated cases.
- **Emitted-answer precision:** correct answers / valid-input cases returning SUCCESS.
- **Answerable completion:** correct answers / evaluated cases whose reference expects SUCCESS.
- **Expected-abstention rate:** correct abstentions / evaluated missing-evidence controls.
- **Operational failure rate:** errors and timeouts / evaluated cases.
- Input mismatches are reported separately and excluded from these denominators. Unfinished cases are not successes; an empty denominator is N/A.
- Numeric tolerance: **1e-8 ratio units**, **1e-6 percent or percentage points**; source-amount checks use **0.5 USD** absolute tolerance. Version 2 additionally requires exact reviewed XBRL fact identity.
- Repeated requests, deterministic/model modes and injected recovery faults must be reported separately. Six known companies are a regression set, not held-out accuracy.
- Agents never receive expected answers, reference facts or evaluation scoring settings. The evaluator checks inputs, fiscal periods, units, source identities, intermediate values, direction and final arithmetic.
""")
        st.info("A hash identifies exact file bytes, not financial correctness. Git is configured to leave HTML fixture bytes unchanged. A missing/changed file or reference mismatch stops that case before inference; no automatic normalization or reference rewriting occurs.")
        st.caption("Current frozen benchmark supports revenue growth, operating-margin change and current-ratio change for FY2025/FY2024. Extra metrics require independently reviewed references and a corresponding scorer before inclusion.")
    with prepare:
        st.caption("Every company uses the same source registration, exact-reference preflight and scoring. Preparing a benchmark creates a new shared corpus; old files and grades are retained.")
        if st.button("Prepare registered benchmark for all companies"):
            try:
                from uuid import uuid4
                destination = Path("artifacts/multi-company") / ("benchmark-" + uuid4().hex[:12])
                prepare_benchmark(destination)
                st.session_state.eval_case_path_input = current_case_path()
                st.success("Registered all companies in one benchmark: " + str(destination))
            except (OSError, ValueError, KeyError) as exc:
                st.error(str(exc))
        if st.button("Use current registered benchmark"):
            st.session_state.eval_case_path_input = current_case_path()
        with st.expander("Build cases from local filings"):
            refs_path = st.text_input("Independent reference file", "evaluation/cases/scope_references_v2.json")
            st.caption("All companies use the same lookup: prefer retained files matching the reference, then registered local fixtures. Existing filings and reports are never overwritten.")
            try:
                refs = json.loads(Path(refs_path).read_text(encoding="utf-8"))
                defaults = default_filing_paths(refs)
                paths = {}
                for ticker in refs["references"]:
                    paths[ticker] = st.text_input(ticker + " local filing", defaults[ticker])
                if st.button("Build case set from these local files"):
                    from uuid import uuid4
                    target = Path("artifacts/evaluation-prepared") / (uuid4().hex[:12] + ".json")
                    freeze_local_cases(paths, refs, target)
                    st.session_state.eval_case_path_input = str(target)
                    st.success("Created " + str(target))
            except (OSError, ValueError, KeyError) as exc:
                st.error(str(exc))
        if "eval_case_path_input" not in st.session_state:
            st.session_state.eval_case_path_input = current_case_path()
        path = st.text_input("Frozen case-set JSON", key="eval_case_path_input")
        try:
            cases = load_cases(path)
        except (OSError, ValueError, KeyError) as exc:
            st.error("Cannot load case set: " + str(exc))
            cases = []
        if cases:
            tickers = st.multiselect("Companies", sorted({c.ticker for c in cases}), default=sorted({c.ticker for c in cases}))
            formulas = st.multiselect("Metrics", sorted({c.formula for c in cases}), default=sorted({c.formula for c in cases}))
            modes = st.multiselect("Evaluation modes", ["deterministic", "agents"], default=["deterministic", "agents"])
            groups = st.multiselect("Case groups", ["formula", "planner", "missing_periods", "recovery", "repeat"],
                                    default=["formula", "planner", "missing_periods", "recovery"])
            selected = [c for c in cases if c.ticker in tickers and c.formula in formulas and c.mode in modes and c.group in groups]
            st.caption(f"Selected {len(selected)} cases. Case mode overrides the Analysis sidebar toggle. Deterministic-only batches need no Ollama; FinBERT still needs cached weights.")
            st.dataframe(pd.DataFrame([{k: c.model_dump()[k] for k in ("case_id", "ticker", "formula", "group", "mode", "periods", "expected_status")} for c in selected]), hide_index=True)
            if st.button("Check inputs only", disabled=not selected):
                st.session_state.eval_preflight = preflight(selected)
            if "eval_preflight" in st.session_state:
                st.write("Last input check (each run checks again)")
                st.dataframe(pd.DataFrame([{**r, "reasons": "; ".join(r["reasons"])} for r in st.session_state.eval_preflight]), hide_index=True)
            if "eval_output" not in st.session_state:
                st.session_state.eval_output = "artifacts/multi-company/ui-" + datetime.now().strftime("%Y%m%d-%H%M%S")
            output = st.text_input("Evaluation output directory", key="eval_output")
            limit = st.number_input("Maximum new cases this invocation (0 = all selected)", min_value=0, value=3)
            seconds = st.number_input("Per-case deadline (seconds)", min_value=1, value=300)
            budget = st.number_input("Batch time budget (seconds)", min_value=1, value=7200)
            resume = st.checkbox("Resume this exact batch", value=False)
            st.caption("Resume requires unchanged source code, filters/cases, frozen settings and model digest. Recorded failures are retained. Changed code or inputs require a new output directory.")
            job = st.session_state.get("eval_job")
            active = job is not None and job["process"].poll() is None
            if st.button("Run evaluation", disabled=not selected or active, type="primary"):
                try:
                    st.session_state.eval_job = start_job(selected, output, settings, limit, seconds, budget, resume)
                    st.rerun()
                except (OSError, ValueError) as exc:
                    st.error(str(exc))
        job = st.session_state.get("eval_job")
        if job:
            @st.fragment(run_every=2 if job["process"].poll() is None else None)
            def monitor():
                directory = Path(job["output"])
                exit_code = job["process"].poll()
                st.subheader("Evaluation execution")
                st.caption("Results directory: " + str(directory))
                if exit_code is None:
                    st.info("Running in an isolated process. The page refreshes progress without starting new inference.")
                    if st.button("Stop after current case"):
                        (directory / "STOP_REQUESTED").write_text("stop", encoding="utf-8")
                        st.warning("Stop requested; the current case retains its normal deadline.")
                elif exit_code:
                    st.error(f"Evaluation process exited with code {exit_code}; inspect the console log.")
                else:
                    st.success("Evaluation invocation finished. Check batch status for completion or checkpoint.")
                progress = directory / "progress.json"
                if progress.exists():
                    st.json(json.loads(progress.read_text(encoding="utf-8")))
                with st.expander("Runner console"):
                    console = directory / "console.log"
                    if console.exists():
                        st.code(console.read_text(encoding="utf-8", errors="replace")[-6000:], language="text")
                try:
                    _show_results(directory, prefix="live")
                except (OSError, ValueError, KeyError) as exc:
                    st.warning("Result snapshot is being updated: " + str(exc))
            monitor()
    with saved:
        historical = st.checkbox("Include historical evaluations", value=False)
        options = saved_batches(historical)
        st.caption("Current evaluator batches are shown newest first. Historical results keep their original grades and are only included when requested.")
        if options:
            chosen = st.selectbox("Saved evaluation batch", options)
            try:
                _show_results(chosen)
            except (OSError, ValueError, KeyError) as exc:
                st.error("Cannot read saved result: " + str(exc))
        else:
            st.info("No matching saved batch reports. Prepare a benchmark and run a checkpoint, or include historical evaluations.")
