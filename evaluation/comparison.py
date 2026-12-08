"""Counterbalanced paired evaluation without changing either version's agents."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import queue
import subprocess
import sys
import threading
import time

from evaluation.batch_runner import write_reports
from evaluation.cases import Case
from evaluation.common_scoring import common_score
from evaluation.integrity import check_input
from financial_filing_agent.services.cache import atomic_json


def source_identity(root):
    root = Path(root)
    digest = hashlib.sha256()
    for path in sorted((root / "src").rglob("*.py")):
        digest.update(path.relative_to(root).as_posix().encode())
        digest.update(path.read_bytes())
    revision = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    return {"git_revision": revision, "source_sha256": digest.hexdigest(), "root": str(root.resolve())}


class Server:
    def __init__(self, root, config, python, output):
        self.root, self.config, self.python, self.output = Path(root).resolve(), config, python, output
        self.process = None
        self.session = 0

    def start(self):
        self.events = queue.Queue()
        self.session += 1
        self.error_log = (self.output / "worker-stderr.log").open("a", encoding="utf-8")
        env = {**os.environ, "PYTHONPATH": os.pathsep.join([str(self.root / "src"), str(self.root)]),
               "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1", "HF_HUB_OFFLINE": "1"}
        self.process = subprocess.Popen([self.python, "-m", "evaluation.comparison_worker", str(self.config)],
            cwd=self.root, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.error_log,
            text=True, encoding="utf-8", bufsize=1, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        process, events = self.process, self.events
        def read():
            for line in process.stdout:
                try:
                    events.put(json.loads(line))
                except ValueError:
                    pass
            events.put({"kind": "exited"})
        threading.Thread(target=read, daemon=True).start()
        ready = self.events.get(timeout=60)
        if ready.get("kind") != "ready" or not Path(ready["source_module"]).resolve().is_relative_to(self.root / "src"):
            raise RuntimeError("Worker source isolation failed")
        self.source_module = ready["source_module"]

    def close(self):
        if self.process:
            if self.process.poll() is None:
                try:
                    self.process.stdin.write("null\n")
                    self.process.stdin.flush()
                    self.process.wait(timeout=10)
                except (OSError, subprocess.TimeoutExpired):
                    self.process.terminate()
                    self.process.wait(timeout=10)
            self.error_log.close()
            self.process = None

    def request(self, request, deadline, progress):
        if self.process is None or self.process.poll() is not None:
            self.close()
            self.start()
        self.process.stdin.write(json.dumps(request) + "\n")
        self.process.stdin.flush()
        started = time.monotonic()
        while time.monotonic() - started < deadline:
            try:
                event = self.events.get(timeout=.5)
            except queue.Empty:
                if self.process.poll() is not None:
                    break
                continue
            if event["kind"] == "result":
                return event
            if event["kind"] == "progress":
                progress(event)
            elif event["kind"] == "exited":
                break
        elapsed = time.monotonic() - started
        if self.process.poll() is None:
            self.process.terminate()
            self.process.wait(timeout=10)
        self.close()
        return {"result": {"final_status": "ABORTED", "errors": [{"type": "Timeout" if elapsed >= deadline else "WorkerExit",
                                                                  "message": "Comparison worker did not return a result"}]}}


def run(args):
    output = Path(args.output).resolve()
    if output.exists() and any(output.iterdir()) and not args.resume:
        raise ValueError("Use a fresh output directory or explicitly resume the same comparison")
    output.mkdir(parents=True, exist_ok=True)
    lock = output / "RUNNING.lock"
    with lock.open("x", encoding="utf-8") as handle:
        json.dump({"pid": os.getpid()}, handle)
    servers = {}
    try:
        cases = [Case.model_validate(c) for c in json.loads(Path(args.cases).read_text(encoding="utf-8"))["cases"]]
        if args.first_pass:
            cases = [c for c in cases if c.group != "repeat"]
        if len({c.case_id for c in cases}) != len(cases):
            raise ValueError("Duplicate case IDs")
        checks = [check_input(c) for c in cases]
        if not all(c["valid"] for c in checks):
            atomic_json(output / "preflight.json", checks)
            raise ValueError("Shared input integrity failed before worker startup")
        roots = {"main": Path(args.baseline).resolve(), "improved": Path(args.improved).resolve()}
        configs = {name: json.loads((root / "comparison-settings.json").read_text(encoding="utf-8")) for name, root in roots.items()}
        allowed_differences = {"artifact_dir", "parser_version", "prompt_version"}
        assert {k:v for k,v in configs["main"].items() if k not in allowed_differences} == {
            k:v for k,v in configs["improved"].items() if k not in allowed_differences}, "Unmatched runtime settings"
        identity = {"sources": {name: source_identity(root) for name,root in roots.items()},
                    "cases_sha256": hashlib.sha256(json.dumps([c.model_dump() for c in cases], sort_keys=True).encode()).hexdigest(),
                    "configs": configs, "scoring": "raw-bound-common-v2", "case_seconds": args.case_seconds}
        manifest = output / "manifest.json"
        if manifest.exists():
            if json.loads(manifest.read_text(encoding="utf-8"))["identity"] != identity:
                raise ValueError("Resume refused: sources, cases, scoring or configurations changed")
        else:
            atomic_json(manifest, {"identity": identity, "started_at": datetime.now(timezone.utc).isoformat(),
                                  "planned_per_version": len(cases), "order": "main-first on even pairs, improved-first on odd pairs",
                                  "model_calls": "serial across both versions; separate persistent worker/encoder/cache per version"})
        atomic_json(output / "preflight.json", checks)
        records = {}
        for name in roots:
            folder = output / name
            folder.mkdir(exist_ok=True)
            atomic_json(folder / "cases.json", {"cases": [c.model_dump() for c in cases]})
            journal = folder / "cases.jsonl"
            records[name] = [json.loads(line) for line in journal.read_text(encoding="utf-8").splitlines() if line] if journal.exists() else []
            servers[name] = Server(roots[name], roots[name] / "comparison-settings.json", args.python, folder)
        done = {name:{r["case_id"] for r in rows} for name,rows in records.items()}
        completed_here = 0
        for index,case in enumerate(cases):
            if all(case.case_id in done[name] for name in roots):
                continue
            if args.limit is not None and completed_here >= args.limit or (output / "STOP_REQUESTED").exists():
                break
            for name in (["main","improved"] if index % 2 == 0 else ["improved","main"]):
                if case.case_id in done[name]:
                    continue
                server = servers[name]
                started = time.perf_counter()
                cold = server.process is None
                latest = {"case_id": case.case_id, "version": name, "pair": index+1, "planned_pairs": len(cases)}
                def progress(event):
                    latest.update({"node": event["event"]["node"], "phase": event["event"]["phase"],
                                   "audit_path": event.get("audit_path")})
                    atomic_json(output / "progress.json", latest)
                atomic_json(output / "progress.json", latest)
                print("START", index+1, name, case.case_id, flush=True)
                # Strict request allowlist in Case.request(); no gold crosses process boundary.
                check = check_input(case)
                if not check["valid"]:
                    message = {"result": {"final_status":"INPUT_MISMATCH","errors":[{"message":r} for r in check["reasons"]]}}
                else:
                    message = server.request(case.request(), args.case_seconds, progress)
                result = message["result"]
                if result.get("final_status") == "ABORTED":
                    grade = "TIMEOUT" if result["errors"][0]["type"] == "Timeout" else "OPERATIONAL_ERROR"
                    assessment = {"grade":grade,"reasons":[result["errors"][0]["message"]]}
                else:
                    assessment = common_score(case, result)
                row = {"case_id":case.case_id, "ticker":case.ticker,"formula":case.formula,
                       "group":case.group,"mode":case.mode,"scoring_version":case.scoring_version,
                       "actual_status":result["final_status"],**assessment, "seconds":time.perf_counter()-started,
                       "cold_worker":cold, "worker_session":server.session, "source_module":getattr(server,"source_module",None),
                       "role_attempts":message.get("role_attempts",{}),"role_generation_calls":message.get("role_generation_calls",{}),
                       "transport_retries":message.get("transport_retries",0),"corrections":result.get("correction_count",0),
                       "expansions":result.get("expanded_search_count",0),"calculation":result.get("calculation_result"),
                       "accepted_evidence":result.get("accepted_evidence",{}),"timings":result.get("timings",{}),
                       "errors":result.get("errors",[]),"audit_path":result.get("audit_path") or latest.get("audit_path"),
                       "source_hash":case.source_hash,"input_check":check,
                       "controlled_faults":[d["controlled_fault"] for d in result.get("retrieval_diagnostics",{}).get("current_assets",[]) if d.get("controlled_fault")]}
                folder = output / name
                atomic_json(folder / "cases" / (case.case_id + ".json"), {"record":row,"result":result})
                with (folder / "cases.jsonl").open("a",encoding="utf-8") as log:
                    log.write(json.dumps(row)+"\n")
                    log.flush()
                    os.fsync(log.fileno())
                records[name].append(row)
                done[name].add(case.case_id)
                write_reports(folder,cases,records[name],"COMPLETE" if len(records[name])==len(cases) else "RUNNING")
                print("RESULT",name,case.case_id,row["grade"],round(row["seconds"],2),row["reasons"],flush=True)
            completed_here += 1
        complete = all(len(rows)==len(cases) for rows in records.values())
        for name in roots:
            write_reports(output/name,cases,records[name],"COMPLETE" if complete else "CHECKPOINT")
        atomic_json(output/"comparison.json", {"complete":complete,"planned_per_version":len(cases),
                    "counts":{name:dict(Counter(r["grade"] for r in rows)) for name,rows in records.items()}})
    finally:
        for server in servers.values():
            server.close()
        lock.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline",required=True)
    parser.add_argument("--improved",required=True)
    parser.add_argument("--cases",required=True)
    parser.add_argument("--output",required=True)
    parser.add_argument("--python",default=sys.executable)
    parser.add_argument("--case-seconds",type=int,default=300)
    parser.add_argument("--first-pass",action="store_true")
    parser.add_argument("--limit",type=int)
    parser.add_argument("--resume",action="store_true")
    run(parser.parse_args())


if __name__ == "__main__":
    main()
