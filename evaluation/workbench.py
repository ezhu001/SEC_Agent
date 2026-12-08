"""Small UI helpers; live execution delegates to the existing isolated runner."""
import json
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import uuid

from evaluation.cases import Case, build_cases
from financial_filing_agent.services.cache import atomic_json


def default_filing_paths(references):
    """Same lookup and reviewed-byte check for every registered company."""
    specs = json.loads(Path("evaluation/cases/pilot_manifest.json").read_text(encoding="utf-8"))["filings"]
    retained = {}
    for manifest in [Path("artifacts/multi-company/corpus/manifest.json")]:
        if manifest.exists():
            retained.update({r["ticker"]: r.get("local_path", "") for r in json.loads(manifest.read_text(encoding="utf-8"))["filings"]})
    paths = {}
    for ticker, reference in references["references"].items():
        spec = next((s for s in specs if s["ticker"] == ticker), {})
        candidates = [retained.get(ticker, ""), spec.get("existing_path", "")]
        expected = reference.get("identity_source_sha256")
        paths[ticker] = next((str(Path(p)) for p in candidates if p and Path(p).is_file()
                              and (not expected or hashlib.sha256(Path(p).read_bytes()).hexdigest() == expected)),
                             next((p for p in candidates if p), ""))
    return paths


def prepare_benchmark(destination, references_path="evaluation/cases/scope_references_v2.json"):
    """One frozen corpus and case set for all companies; old runs stay untouched."""
    root = Path(destination)
    if root.exists() and any(root.iterdir()):
        raise ValueError("Benchmark preparation requires an empty destination")
    references = json.loads(Path(references_path).read_text(encoding="utf-8"))
    paths = default_filing_paths(references)
    raw_inputs = {}
    for ticker, source in paths.items():
        raw = Path(source).read_bytes()
        if hashlib.sha256(raw).hexdigest() != references["references"][ticker].get("identity_source_sha256"):
            raise ValueError(f"{ticker}: no local file matches the independently reviewed reference; register the correct filing first")
        raw_inputs[ticker] = raw
    inputs = root / "inputs"
    inputs.mkdir(parents=True, exist_ok=True)
    frozen_paths, records = {}, []
    for ticker, raw in raw_inputs.items():
        target = inputs / f"{ticker}_FY2025.html"
        target.write_bytes(raw)
        frozen_paths[ticker] = str(target.resolve())
        records.append({"ticker": ticker, "status": "AVAILABLE", "local_path": str(target.resolve()),
                        "sha256": hashlib.sha256(raw).hexdigest(), "registered_from": paths[ticker]})
    atomic_json(root / "corpus.json", {"schema_version": 1, "filings": records})
    cases = freeze_local_cases(frozen_paths, references, root / "cases.json")
    atomic_json(Path("artifacts/multi-company/current-benchmark.json"), {"cases_path": str((root / "cases.json").resolve()),
                                                                       "corpus_path": str((root / "corpus.json").resolve())})
    return cases


def current_case_path():
    pointer = Path("artifacts/multi-company/current-benchmark.json")
    if pointer.exists():
        return json.loads(pointer.read_text(encoding="utf-8"))["cases_path"]
    return "evaluation/cases/pilot_cases.json"


def saved_batches(include_historical=False):
    paths = list(Path("artifacts/multi-company").rglob("aggregate.json"))
    preferred = None
    index = Path("artifacts/multi-company/external-evaluations.json")
    if index.exists():
        external = json.loads(index.read_text(encoding="utf-8"))
        paths += [Path(p) / "aggregate.json" for p in external.get("directories", [])]
        preferred = external.get("preferred")
    paths = list({str(p.resolve()): p for p in paths}.values())
    current, historical = [], []
    for path in paths:
        try:
            version = json.loads(path.read_text(encoding="utf-8")).get("evaluation_version")
            (current if version == "3" else historical).append(path)
        except (OSError, ValueError):
            continue
    ordered = sorted(current, key=lambda p: (str(p.parent.resolve()) != str(Path(preferred).resolve()) if preferred else False, -p.stat().st_mtime))
    if include_historical:
        ordered += sorted(historical, key=lambda p: p.stat().st_mtime, reverse=True)
    return [str(p.parent) for p in ordered]


def load_cases(path):
    cases = [Case.model_validate(row) for row in json.loads(Path(path).read_text(encoding="utf-8"))["cases"]]
    if len({c.case_id for c in cases}) != len(cases):
        raise ValueError("Case IDs must be unique")
    return cases


def freeze_local_cases(paths, references, destination):
    """Register the selected local bytes; never rewrite a filing or a reference."""
    import hashlib
    corpus = {"filings": [{"ticker": ticker, "status": "AVAILABLE", "local_path": str(Path(source).resolve()),
                           "sha256": hashlib.sha256(Path(source).read_bytes()).hexdigest()}
                          for ticker, source in paths.items() if source.strip()]}
    if not corpus["filings"]:
        raise ValueError("Provide at least one local filing")
    cases = build_cases(corpus, references)
    atomic_json(Path(destination), {"schema_version": 1, "reference_review": references.get("review_method"),
                                   "cases": [c.model_dump() for c in cases]})
    return cases


def start_job(cases, output, settings, limit, case_seconds, batch_seconds, resume=False):
    """No shell, no background network acquisition, no silent overwrite/resume."""
    output = Path(output).resolve()
    if (output / "RUNNING.lock").exists():
        raise ValueError("This output directory has a running-task lock; do not start another invocation")
    if resume:
        if not (output / "manifest.json").is_file():
            raise ValueError("Resume requires an existing evaluation manifest")
        case_path = output / "cases.json"
        config_path = output / "settings.json"
        if not case_path.is_file() or not config_path.is_file():
            raise ValueError("This legacy batch has no frozen UI snapshot; use a new directory")
        old = load_cases(case_path)
        if [c.model_dump() for c in old] != [c.model_dump() for c in cases]:
            raise ValueError("Resume requires the identical cases and filters")
    else:
        if output.exists() and any(output.iterdir()):
            raise ValueError("New runs require an empty output directory")
        output.mkdir(parents=True, exist_ok=True)
        case_path = output / "cases.json"
        config_path = output / "settings.json"
        atomic_json(case_path, {"schema_version": 1, "cases": [c.model_dump() for c in cases]})
        atomic_json(config_path, settings.model_copy(update={"sec_user_agent": ""}).model_dump(mode="json"))
    (output / "STOP_REQUESTED").unlink(missing_ok=True)
    command = [sys.executable, "-m", "evaluation.batch_runner", "--cases", str(case_path),
               "--output", str(output), "--config", str(config_path), "--case-seconds", str(case_seconds),
               "--max-batch-seconds", str(batch_seconds)]
    command += ["--comparison-scoring"]
    if limit:
        command += ["--limit", str(limit)]
    root = Path(__file__).resolve().parents[1]
    with (output / "console.log").open("a", encoding="utf-8") as log:
        process = subprocess.Popen(command, cwd=root, stdout=log, stderr=subprocess.STDOUT,
                                   env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"},
                                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return {"process": process, "output": str(output), "command": command, "job_id": uuid.uuid4().hex}


def read_results(directory):
    directory = Path(directory)
    aggregate_path = directory / "aggregate.json"
    aggregate = json.loads(aggregate_path.read_text(encoding="utf-8")) if aggregate_path.exists() else {}
    journal = directory / "cases.jsonl"
    records = []
    if journal.exists():
        # A concurrent writer may not yet have finished its final line.
        lines = journal.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            if not line.strip():
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                if i != len(lines) - 1:
                    raise
    return aggregate, records
