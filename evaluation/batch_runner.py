"""Serial live evaluation with isolated workers, append-only results and explicit grades."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import multiprocessing
import os
from pathlib import Path
import subprocess
import time
import uuid

from evaluation.cases import Case, score
from evaluation.integrity import check_input, preflight
from evaluation.metrics import summarize, company_matrix, CASE_CATEGORIES
from financial_filing_agent.config.settings import Settings
from financial_filing_agent.services.cache import atomic_json


def code_identity():
    digest = hashlib.sha256()
    for root in (Path("src"), Path("evaluation")):
        for path in sorted(root.rglob("*.py")):
            digest.update(str(path).encode())
            digest.update(path.read_bytes())
    try:
        revision = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        revision = None  # Exported code packages still have a full source digest.
    return {"git_revision": revision, "working_source_sha256": digest.hexdigest()}


def memory(pid):
    try:
        rss = subprocess.run(["ps", "-o", "rss=", "-p", str(pid)], capture_output=True, text=True, check=True)
        return round(int(rss.stdout.strip()) / 1024, 2)
    except (OSError, ValueError, subprocess.CalledProcessError):
        return None


def worker(connection, overrides):
    os.environ["HF_HUB_OFFLINE"] = "1"
    from financial_filing_agent.services.pipeline import Pipeline

    class FaultRetriever:
        def __init__(self, real, fault):
            self.real = real
            self.fault = fault

        def rank(self, rows, component, periods, query):
            ranked, diagnostics = self.real.rank(rows, component, periods, query)
            if component == "current_assets":
                withheld_ids = []
                if self.fault == "withhold_current_assets":
                    withheld_ids = [row.evidence_id for row in rows
                                    if row.label.lower() in {"current assets", "total current assets"}
                                    or any(f.concept == "us-gaap:AssetsCurrent" for f in row.facts)]
                    ranked = [r for r in ranked if r["evidence_id"] not in withheld_ids]
                by_id = {row.evidence_id: row for row in rows}
                wrong = next((r for r in ranked
                              if {f.concept for f in by_id[r["evidence_id"]].facts if f.period in periods}
                              == {"us-gaap:Assets"}), None)
                if wrong:
                    ranked = [wrong] + [r for r in ranked if r is not wrong]
                    diagnostics["controlled_fault"] = {
                        "promoted_id": wrong["evidence_id"], "promoted_label": wrong["label"],
                        "promoted_concepts": sorted({f.concept for f in by_id[wrong["evidence_id"]].facts if f.period in periods}),
                        "withheld_ids": withheld_ids, "wrong_concept": "total assets instead of current assets"}
            return ranked, diagnostics

    while True:
        request = connection.recv()
        if request is None:
            return
        try:
            settings = Settings(**{**overrides, "qwen_enabled": request["agents"], "sec_user_agent": ""})
            pipeline = Pipeline(settings)
            if request["fault"]:
                pipeline.retriever = FaultRetriever(pipeline.retriever, request["fault"])

            def progress(event):
                connection.send({"kind": "progress", "event": event,
                                 "audit_path": str(pipeline.audit.directory / "audit.json")})

            result = pipeline.run(request["question"], request["source"], request["periods"],
                                  formula_id=request["formula"], on_progress=progress)
            result.pop("config", None)
            calls = pipeline.decoder.calls
            connection.send({"kind": "result", "result": result,
                             "role_attempts": dict(Counter(c["role"] for c in calls)),
                             "role_generation_calls": dict(Counter(c["role"] for c in calls if c.get("attempt", 0) == 0)),
                             "transport_retries": sum(c.get("attempt", 0) > 0 for c in calls)})
        except Exception as exc:
            connection.send({"kind": "result", "result": {"final_status": "ERROR", "errors": [
                {"node": "batch_worker", "type": type(exc).__name__, "message": str(exc)}]}, "role_attempts": {},
                "role_generation_calls": {}, "transport_retries": 0})


def write_reports(output, cases, records, status):
    counts = Counter(r["grade"] for r in records)
    by_company, by_group, by_mode = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
    for r in records:
        by_company[r["ticker"]][r["grade"]] += 1
        by_group[r["group"]][r["grade"]] += 1
        by_mode[r["mode"]][r["grade"]] += 1
    aggregate = {"status": status, "planned": len(cases), "completed": len(records), "counts": dict(counts),
                 "evaluation_version": "3", "metrics": summarize(records, cases),
                 "company_test_matrix": company_matrix(cases, records),
                 "by_company": dict(by_company), "by_group": dict(by_group), "by_mode": dict(by_mode),
                 "incorrect_case_ids": [r["case_id"] for r in records if r["grade"] == "WRONG_ANSWER"],
                 "input_mismatch_case_ids": [r["case_id"] for r in records if r["grade"] == "INPUT_MISMATCH"],
                 "other_failed_case_ids": [r["case_id"] for r in records if r["grade"] not in {"CORRECT_ANSWER", "CORRECT_ABSTENTION", "WRONG_ANSWER", "INPUT_MISMATCH"}]}
    atomic_json(output / "aggregate.json", aggregate)
    columns = ["case_id", "ticker", "group", "mode", "grade", "incorrect_result", "actual_status", "expected_value", "actual_value",
               "numeric_error", "scoring_version", "strict_label_grade", "label_reviews", "seconds", "role_attempts", "role_generation_calls", "transport_retries", "corrections", "expansions", "controlled_faults", "worker_rss_mb", "reasons", "input_check", "audit_path"]
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    for record in records:
        writer.writerow({k: json.dumps(v) if isinstance(v, (dict, list)) else v for k, v in record.items()})
    (output / "summary.csv").write_text(stream.getvalue(), encoding="utf-8")
    lines = ["# Multi-company live test results", "", f"Status: **{status}**. Recorded {len(records)} of {len(cases)} planned requests.", "",
             "Frozen references are used only after execution. Agent mode uses local Qwen where needed; deterministic mode makes no decoder calls. Acquisition is outside timing.",
             "These are known-company regression filings. Recovery fault injections and repeated requests are separate from natural accuracy.",
             "Expected missing-period abstentions are separate from unexpected abstentions on answerable sources.", "",
             "## Grades", "", "| Grade | Count |", "|---|---:|"]
    lines += [f"| {grade} | {number} |" for grade, number in sorted(counts.items())]
    lines += ["", "## Same test categories by company", "",
              "Cells show passed / planned requests. Recorded counts are provided separately; incomplete or failed requests are not passes.", "",
              "| Company | " + " | ".join(CASE_CATEGORIES.values()) + " | Total | Recorded |",
              "|---|" + "---:|" * (len(CASE_CATEGORIES) + 2)]
    company_rows = []
    for ticker, cells in sorted(aggregate["company_test_matrix"].items()):
        passed = sum(c["passed"] for c in cells.values())
        planned = sum(c["planned"] for c in cells.values())
        recorded = sum(c["recorded"] for c in cells.values())
        row = {"ticker": ticker, **{key: f"{cells.get(key, {}).get('passed', 0)}/{cells.get(key, {}).get('planned', 0)}" for key in CASE_CATEGORIES},
               "total": f"{passed}/{planned}", "recorded": recorded}
        company_rows.append(row)
        lines.append("| " + " | ".join(str(v) for v in row.values()) + " |")
    if company_rows:
        company_csv = io.StringIO()
        company_writer = csv.DictWriter(company_csv, fieldnames=list(company_rows[0]))
        company_writer.writeheader()
        company_writer.writerows(company_rows)
        (output / "company_summary.csv").write_text(company_csv.getvalue(), encoding="utf-8")
    lines += ["", "## Metrics", "", "```json", json.dumps(aggregate["metrics"], indent=2), "```", "",
              "Rates exclude INPUT_MISMATCH. Zero denominators are null, not 100%. Repeats and fault controls are not independent observations.",
              "", "## Failed cases", "", "WRONG_ANSWER marks financial/source/control failure on valid inputs. INPUT_MISMATCH is a benchmark preparation failure, not a financial wrong answer.", ""]
    failures = [r for r in records if r["grade"] not in {"CORRECT_ANSWER", "CORRECT_ABSTENTION"}]
    for record in failures:
        lines += [f"- **{record['grade']} — {record['case_id']}**: " + "; ".join(record["reasons"])]
    if not failures:
        lines.append("No failures recorded so far; this is not a claim about unfinished requests.")
    lines += ["", "## Every recorded request", "", "| Case | Assessment | Program status | Seconds |", "|---|---|---|---:|"]
    for r in records:
        grade = r["grade"] if r["grade"] in {"CORRECT_ANSWER", "CORRECT_ABSTENTION"} else f"**{r['grade']}**"
        lines.append(f"| {r['case_id']} | {grade} | {r['actual_status']} | {r['seconds']:.2f} |")
    lines += ["", "Details: `summary.csv`, append-only `cases.jsonl`, per-case snapshots, `progress.json`, and each request's audit path.",
              "Generation calls and transport attempts are recorded separately. Timing comparisons include cache/residency effects and are not a controlled speed benchmark.",
              "Worker RSS samples are current application-process resident memory; they exclude Ollama's separate process and GPU allocations.",
              "Streamlit GUI spot checks are reported separately and are not implied by backend completion."]
    (output / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(args, settings=None):
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    lock = output / "RUNNING.lock"
    try:
        with lock.open("x", encoding="utf-8") as handle:
            json.dump({"pid": os.getpid()}, handle)
    except FileExistsError:
        raise ValueError("This output directory is locked by another invocation. Use a new directory; remove a stale lock only after confirming its process has stopped.")
    try:
        return _run(args, settings)
    finally:
        lock.unlink(missing_ok=True)


def _run(args, settings=None):
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    source = Path(args.cases)
    cases = [Case.model_validate(c) for c in json.loads(source.read_text(encoding="utf-8"))["cases"]]
    if len({c.case_id for c in cases}) != len(cases):
        raise ValueError("Duplicate case IDs")
    if any(not c.case_id or any(ch not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-' for ch in c.case_id) for c in cases):
        raise ValueError("Case IDs must contain only letters, numbers, underscores and hyphens")
    checks = {row["case_id"]: row for row in preflight(cases)}
    settings = settings or (Settings.from_file(args.config) if getattr(args, "config", None) else
                           Settings(sec_user_agent="", artifact_dir=Path("artifacts/multi-company/pipeline")))
    settings = settings.model_copy(update={"sec_user_agent": ""})
    from financial_filing_agent.models.local_decoder import OllamaDecoder
    needs_decoder = any(c.mode == "agents" and checks[c.case_id]["valid"] for c in cases)
    status = OllamaDecoder(settings).status() if needs_decoder else {"available": True, "digest": None}
    if not status["available"]:
        if not (output / "manifest.json").exists():
            atomic_json(output / "preflight.json", list(checks.values()))
        raise RuntimeError("Configured local agent model is unavailable; no cases were started. Input diagnostics are saved in preflight.json")
    if needs_decoder and settings.expected_decoder_digest and settings.expected_decoder_digest != status["digest"]:
        raise ValueError("Local decoder digest differs from the configured frozen model")
    settings.expected_decoder_digest = status["digest"]
    identity = {**code_identity(), "cases_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                "config_hash": settings.fingerprint(), "model_digest": status["digest"], "evaluation_version": "3", "comparison_scoring": getattr(args, "comparison_scoring", False)}
    manifest_path = output / "manifest.json"
    if manifest_path.exists():
        if json.loads(manifest_path.read_text(encoding="utf-8"))["identity"] != identity:
            raise ValueError("Resume refused: code, cases, configuration or model changed. Use a new output directory.")
    else:
        if source.resolve() != (output / "cases.json").resolve():
            (output / "cases.json").write_bytes(source.read_bytes())
        atomic_json(output / "settings.json", settings.model_dump(mode="json"))
        atomic_json(manifest_path, {"identity": identity, "started_at": datetime.now(timezone.utc).isoformat(),
                                   "model": settings.decoder_model, "planned": len(cases), "case_deadline_seconds": args.case_seconds,
                                   "request_ids": [c.case_id for c in cases], "corpus_manifest": "artifacts/multi-company/corpus/manifest.json"})
    atomic_json(output / "preflight.json", list(checks.values()))
    journal = output / "cases.jsonl"
    records = [json.loads(line) for line in journal.read_text(encoding="utf-8").splitlines() if line.strip()] if journal.exists() else []
    done = {r["case_id"] for r in records}
    session = uuid.uuid4().hex[:12]
    context = multiprocessing.get_context("spawn")
    process, connection = None, None
    started, completed_here, batch_status = time.monotonic(), 0, "RUNNING"
    write_reports(output, cases, records, batch_status)
    try:
        for case in cases:
            if (output / "STOP_REQUESTED").exists():
                batch_status = "STOPPED"
                break
            if case.case_id in done:
                continue
            if args.limit is not None and completed_here >= args.limit:
                batch_status = "CHECKPOINT_LIMIT"
                break
            if time.monotonic() - started > args.max_batch_seconds:
                batch_status = "BATCH_TIME_LIMIT"
                break
            stamp, case_started = datetime.now(timezone.utc).isoformat(), time.monotonic()
            print(f"START {len(records)+1}/{len(cases)} {case.case_id}", flush=True)
            request = case.request()
            latest = {"case_id": case.case_id, "started_at": stamp, "stage": "preflight"}
            atomic_json(output / "progress.json", latest)
            message = None
            # Recheck immediately before dispatch; preflight results cannot authorize changed bytes.
            input_check = check_input(case)
            if not input_check["valid"]:
                message = {"result": {"final_status": "INPUT_MISMATCH", "errors": [{"type": "InputMismatch", "message": reason} for reason in input_check["reasons"]]}}
            else:
                if process is None or not process.is_alive():
                    if process is not None:
                        process.join()
                        connection.close()
                    connection, child = context.Pipe()
                    process = context.Process(target=worker, args=(child, settings.model_dump(mode="json")))
                    process.start()
                    child.close()
                connection.send(request)
                while time.monotonic() - case_started < args.case_seconds:
                    if connection.poll(1):
                        try:
                            event = connection.recv()
                        except EOFError:
                            break
                        if event["kind"] == "result":
                            message = event
                            break
                        latest.update({"stage": event["event"]["node"], "phase": event["event"]["phase"], "audit_path": event["audit_path"]})
                        atomic_json(output / "progress.json", latest)
                    if not process.is_alive():
                        break
            elapsed = time.monotonic() - case_started
            if message is None:
                timed_out = elapsed >= args.case_seconds
                assessment = {"grade": "TIMEOUT" if timed_out else "OPERATIONAL_ERROR", "reasons": ["Worker exceeded case deadline" if timed_out else "Worker exited without a result"]}
                result = {"final_status": "ABORTED", "audit_path": latest.get("audit_path")}
                message = {}
                if process is not None:
                    process.terminate()
                    process.join(timeout=5)
                    if process.is_alive():
                        process.kill()
                        process.join()
            else:
                result = message["result"]
                assessment = score(case, result)
                if getattr(args, "comparison_scoring", False):
                    from evaluation.common_scoring import common_score
                    assessment = common_score(case, result)
            record = {"case_id": case.case_id, "ticker": case.ticker, "group": case.group, "mode": case.mode,
                      "scoring_version": case.scoring_version,
                      "formula": case.formula, "development_company": case.development_company,
                      "started_at": stamp, "worker_session": session, "source_hash": case.source_hash,
                      "input_check": input_check,
                      "actual_status": result["final_status"], **assessment, "incorrect_result": assessment["grade"] == "WRONG_ANSWER",
                      "seconds": elapsed, "role_attempts": message.get("role_attempts", {}),
                      "role_generation_calls": message.get("role_generation_calls", {}), "transport_retries": message.get("transport_retries", 0),
                      "corrections": result.get("correction_count", 0), "expansions": result.get("expanded_search_count", 0),
                      "controlled_faults": [d["controlled_fault"] for d in result.get("retrieval_diagnostics", {}).get("current_assets", []) if d.get("controlled_fault")],
                      "worker_rss_mb": memory(process.pid) if process is not None and process.is_alive() else None,
                      "audit_path": result.get("audit_path"), "errors": result.get("errors", []), "warnings": result.get("warnings", []),
                      "accepted_evidence": result.get("accepted_evidence", {}), "calculation": result.get("calculation_result"),
                      "timings": result.get("timings", {}), "eligibility": {c: ds[0].get("eligibility", {}) for c, ds in result.get("retrieval_diagnostics", {}).items()}}
            atomic_json(output / "cases" / f"{case.case_id}.json", {"record": record, "result": result})
            with journal.open("a", encoding="utf-8") as log:
                log.write(json.dumps(record, allow_nan=False) + "\n")
                log.flush()
                os.fsync(log.fileno())
            records.append(record)
            completed_here += 1
            done.add(case.case_id)
            write_reports(output, cases, records, "RUNNING")
            atomic_json(output / "progress.json", {**latest, "phase": "recorded", "grade": record["grade"], "completed": len(records), "planned": len(cases)})
            print(f"RESULT {case.case_id} {record['grade']} status={record['actual_status']} seconds={elapsed:.2f} reasons={record['reasons']}", flush=True)
        else:
            batch_status = "COMPLETE"
    finally:
        if process is not None and process.is_alive():
            connection.send(None)
            process.join(timeout=10)
            if process.is_alive():
                process.terminate()
                process.join(timeout=5)
        write_reports(output, cases, records, batch_status)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", default="evaluation/cases/pilot_cases.json")
    parser.add_argument("--output", default="artifacts/multi-company/pilot-2026-11-11")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--case-seconds", type=int, default=300)
    parser.add_argument("--max-batch-seconds", type=int, default=7200)
    parser.add_argument("--comparison-scoring", action="store_true", help="Version-neutral evaluation with independently raw-bound legacy issuer fields")
    parser.add_argument("--config", help="Frozen settings JSON (used by the evaluation UI as well)")
    run(parser.parse_args())


if __name__ == "__main__":
    main()
