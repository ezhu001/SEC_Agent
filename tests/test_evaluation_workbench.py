import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from streamlit.testing.v1 import AppTest

from evaluation.batch_runner import run, write_reports
from evaluation.cases import Case
from evaluation.integrity import check_input
from evaluation.metrics import summarize
from evaluation.workbench import freeze_local_cases, read_results, start_job
from financial_filing_agent.config.settings import Settings


def example(tmp_path, mismatch=None):
    raw = b"<html>same financial amount: 100\n</html>\n"
    source = tmp_path / "filing.html"
    source.write_bytes(raw.replace(b"\n", b"\r\n") if mismatch == "bytes" else raw)
    digest = hashlib.sha256(raw).hexdigest()
    refs = json.loads(Path("evaluation/cases/scope_references_v2.json").read_text(encoding="utf-8"))["references"]["TSLA"]
    refs["identity_source_sha256"] = "different" if mismatch == "reference" else digest
    return Case(case_id="integrity-test", ticker="TSLA", group="formula", mode="agents",
                formula="current_ratio_change", source=str(source), source_hash=digest,
                reference=refs, scoring_version="2", development_company=True)


def test_bundled_apple_bytes_match_the_independent_reference():
    refs = json.loads(Path("evaluation/cases/scope_references_v2.json").read_text(encoding="utf-8"))
    path = Path("evaluation/fixtures/apple_2025_10k.html")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == refs["references"]["AAPL"]["identity_source_sha256"]
    assert "evaluation/fixtures/*.html -text" in Path(".gitattributes").read_text(encoding="utf-8")


@pytest.mark.parametrize("mismatch", ["bytes", "reference", "missing"])
def test_bad_inputs_are_recorded_before_any_model_or_worker(tmp_path, monkeypatch, mismatch):
    case = example(tmp_path, mismatch)
    if mismatch == "missing":
        Path(case.source).unlink()
    assert not check_input(case)["valid"]
    cases = tmp_path / "cases.json"
    cases.write_text(json.dumps({"cases": [case.model_dump()]}), encoding="utf-8")
    from financial_filing_agent.models.local_decoder import OllamaDecoder
    monkeypatch.setattr(OllamaDecoder, "status", Mock(side_effect=AssertionError("No Ollama request allowed")))
    monkeypatch.setattr("evaluation.batch_runner.code_identity", lambda: {"git_revision": "test", "working_source_sha256": "test"})
    context = Mock()
    context.Process.side_effect = AssertionError("No inference worker allowed")
    monkeypatch.setattr("evaluation.batch_runner.multiprocessing.get_context", lambda _: context)
    output = tmp_path / "batch"
    run(SimpleNamespace(cases=str(cases), output=str(output), config=None, limit=None, case_seconds=1, max_batch_seconds=10))
    aggregate, records = read_results(output)
    assert aggregate["counts"] == {"INPUT_MISMATCH": 1}
    assert records[0]["actual_status"] == "INPUT_MISMATCH"
    assert records[0]["role_generation_calls"] == {}
    assert records[0]["calculation"] is None
    assert aggregate["metrics"]["evaluated"] == 0
    assert aggregate["metrics"]["pass_rate"]["value"] is None
    assert aggregate["incorrect_case_ids"] == []


def test_metric_denominators_keep_errors_and_exclude_invalid_inputs(tmp_path):
    base = example(tmp_path)
    cases = [base.model_copy(update={"case_id": x, "expected_status": expected}) for x, expected in
             [("good", "SUCCESS"), ("wrong", "SUCCESS"), ("abstain", "INSUFFICIENT_EVIDENCE"),
              ("error", "SUCCESS"), ("invalid", "SUCCESS")]]
    rows = [{"case_id": name, "grade": grade, "actual_status": status, "seconds": 1} for name, grade, status in
            [("good", "CORRECT_ANSWER", "SUCCESS"), ("wrong", "WRONG_ANSWER", "SUCCESS"),
             ("abstain", "CORRECT_ABSTENTION", "INSUFFICIENT_EVIDENCE"), ("error", "OPERATIONAL_ERROR", "ERROR"),
             ("invalid", "INPUT_MISMATCH", "INPUT_MISMATCH")]]
    metrics = summarize(rows, cases)
    assert metrics["evaluated"] == 4
    assert metrics["pass_rate"]["value"] == .5
    assert metrics["answer_precision"]["value"] == .5
    assert metrics["answerable_completion"]["value"] == 1 / 3
    assert metrics["expected_abstention_rate"]["value"] == 1
    assert metrics["operational_failure_rate"]["value"] == .25


def test_start_job_freezes_settings_without_contact_and_refuses_overwrite(tmp_path, monkeypatch):
    case = example(tmp_path)
    process = Mock()
    popen = Mock(return_value=process)
    monkeypatch.setattr("evaluation.workbench.subprocess.Popen", popen)
    output = tmp_path / "new-batch"
    start_job([case], output, Settings(sec_user_agent="Private contact"), 3, 300, 600)
    assert json.loads((output / "settings.json").read_text(encoding="utf-8"))["sec_user_agent"] == ""
    assert json.loads((output / "cases.json").read_text(encoding="utf-8"))["cases"][0]["reference"] == case.reference
    command = popen.call_args.args[0]
    assert command[:3][1:] == ["-m", "evaluation.batch_runner"]
    assert "--config" in command and "--limit" in command
    assert not popen.call_args.kwargs.get("shell", False)
    with pytest.raises(ValueError, match="empty"):
        start_job([case], output, Settings(), 3, 300, 600)


def test_local_case_registration_never_rewrites_input_bytes(tmp_path):
    case = example(tmp_path, "bytes")
    before = Path(case.source).read_bytes()
    refs = {"scoring_version": "2", "references": {"TSLA": case.reference}}
    frozen = freeze_local_cases({"TSLA": case.source}, refs, tmp_path / "new.json")
    assert Path(case.source).read_bytes() == before
    assert all(not check_input(c)["valid"] for c in frozen)


def test_concurrent_batch_cannot_reuse_output(tmp_path):
    (tmp_path / "RUNNING.lock").write_text('{"pid": 123}', encoding="utf-8")
    with pytest.raises(ValueError, match="locked"):
        run(SimpleNamespace(output=str(tmp_path)))
    assert (tmp_path / "RUNNING.lock").exists()


def test_all_companies_use_same_reference_matching_lookup(tmp_path, monkeypatch):
    from evaluation.workbench import default_filing_paths
    monkeypatch.chdir(tmp_path)
    Path("evaluation/cases").mkdir(parents=True)
    Path("artifacts/multi-company/corpus").mkdir(parents=True)
    good = tmp_path / "bundled.html"
    good.write_bytes(b"unchanged\n")
    old = tmp_path / "old.html"
    old.write_bytes(b"unchanged\r\n")
    other = tmp_path / "other.html"
    other.write_bytes(b"another company\n")
    Path("evaluation/cases/pilot_manifest.json").write_text(json.dumps({"filings": [
        {"ticker": "AAA", "existing_path": str(good)}, {"ticker": "BBB"}]}), encoding="utf-8")
    Path("artifacts/multi-company/corpus/manifest.json").write_text(json.dumps({"filings": [
        {"ticker": "AAA", "local_path": str(old)}, {"ticker": "BBB", "local_path": str(other)}]}), encoding="utf-8")
    refs = {"references": {ticker: {"identity_source_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
                           for ticker, path in [("AAA", good), ("BBB", other)]}}
    assert default_filing_paths(refs) == {"AAA": str(good), "BBB": str(other)}
    assert old.read_bytes() == b"unchanged\r\n"


def test_saved_batches_default_to_current_results_not_old_failures(tmp_path, monkeypatch):
    from evaluation.workbench import saved_batches
    monkeypatch.chdir(tmp_path)
    for name, version in [("old-full", None), ("new-full", "3")]:
        folder = Path("artifacts/multi-company") / name
        folder.mkdir(parents=True)
        (folder / "aggregate.json").write_text(json.dumps({"evaluation_version": version}), encoding="utf-8")
    assert saved_batches() == [str(Path("artifacts/multi-company/new-full"))]
    assert saved_batches(True) == [str(Path("artifacts/multi-company/new-full")), str(Path("artifacts/multi-company/old-full"))]


def test_runner_releases_its_lock_on_setup_failure(tmp_path):
    with pytest.raises(FileNotFoundError):
        run(SimpleNamespace(output=str(tmp_path), cases=str(tmp_path / "missing.json")))
    assert not (tmp_path / "RUNNING.lock").exists()


def test_ui_launch_and_finished_progress_render_without_a_model(tmp_path, monkeypatch):
    from financial_filing_agent.services.pipeline import Pipeline
    from financial_filing_agent.ui import evaluation_page
    from financial_filing_agent.models.local_decoder import OllamaDecoder
    monkeypatch.setattr(Pipeline, "run", Mock(side_effect=AssertionError("No pipeline call")))
    monkeypatch.setattr(OllamaDecoder, "status", Mock(side_effect=AssertionError("No Ollama call")))
    case = example(tmp_path)
    record = {"case_id": case.case_id, "ticker": case.ticker, "mode": "agents", "group": "formula",
              "grade": "INPUT_MISMATCH", "actual_status": "INPUT_MISMATCH", "reasons": ["Test fixture mismatch"], "seconds": 0}
    write_reports(tmp_path, [case], [record], "COMPLETE")
    (tmp_path / "cases.jsonl").write_text(json.dumps(record) + "\n", encoding="utf-8")
    process = Mock()
    process.poll.return_value = 0
    launch = Mock(return_value={"process": process, "output": str(tmp_path)})
    monkeypatch.setattr(evaluation_page, "start_job", launch)
    app = AppTest.from_file(Path("app.py").resolve(), default_timeout=30).run()
    app.radio[0].set_value("Evaluation").run()
    next(b for b in app.button if b.label == "Run evaluation").click().run()
    assert not app.exception
    assert launch.call_count == 1
    assert any("invocation finished" in value.value for value in app.success)
    assert any("0 / 0" in value.value for value in app.caption)


def test_ui_exposes_rules_preflight_and_saved_reports_without_inference(tmp_path, monkeypatch):
    from financial_filing_agent.models.local_decoder import OllamaDecoder
    from financial_filing_agent.services.pipeline import Pipeline
    monkeypatch.setattr(OllamaDecoder, "status", Mock(side_effect=AssertionError("No status call")))
    monkeypatch.setattr(Pipeline, "run", Mock(side_effect=AssertionError("No model experiment")))
    app = AppTest.from_file(Path("app.py").resolve(), default_timeout=30).run()
    app.radio[0].set_value("Evaluation").run()
    assert not app.exception
    assert any(t.label == "Rules and metrics" for t in app.tabs)
    assert any(b.label == "Run evaluation" for b in app.button)
    assert any(b.label == "Check inputs only" for b in app.button)
    assert any("INPUT_MISMATCH" in str(table.value) for table in app.table)
    next(b for b in app.button if b.label == "Check inputs only").click().run()
    assert not app.exception
    assert "eval_preflight" in app.session_state
    # Register a local source and exercise the widget update path as well.
    for field in app.text_input:
        if field.label.endswith(" local filing"):
            field.set_value(str(Path("evaluation/fixtures/apple_2025_10k.html").resolve()) if field.label.startswith("AAPL") else "")
    next(b for b in app.button if b.label == "Build case set from these local files").click().run()
    assert not app.exception
    assert app.session_state["eval_case_path_input"].startswith("artifacts/evaluation-prepared/") or app.session_state["eval_case_path_input"].startswith("artifacts\\evaluation-prepared\\")
