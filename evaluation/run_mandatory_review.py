"""Run the frozen 120 cases once against this branch; never send gold to workers."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import time
from urllib.request import urlopen

from evaluation.cases import Case
from evaluation.comparison import Server, source_identity
from evaluation.common_scoring import common_score
from evaluation.integrity import check_input
from evaluation.batch_runner import write_reports
from financial_filing_agent.services.cache import atomic_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cases', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--case-seconds', type=int, default=300)
    parser.add_argument('--resume', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = Path(args.output).resolve()
    if output.exists() and any(output.iterdir()) and not args.resume:
        raise ValueError('Use fresh output or --resume')
    output.mkdir(parents=True, exist_ok=True)
    cases = [Case.model_validate(c) for c in json.loads(Path(args.cases).read_text(encoding='utf-8'))['cases']]
    checks = [check_input(c) for c in cases]
    atomic_json(output/'preflight.json', checks)
    if not all(c['valid'] for c in checks):
        raise ValueError('Input mismatch before inference')
    config = json.loads((root/'comparison-settings.json').read_text(encoding='utf-8'))
    with urlopen(config['ollama_url']+'/api/tags', timeout=10) as response:
        models = json.load(response)['models']
    model = next(m for m in models if m['name'] == config['decoder_model'])
    assert model['digest'] == config['expected_decoder_digest'], 'Different Qwen model'
    identity = {'source': source_identity(root), 'config': config,
                'cases_sha256': hashlib.sha256(Path(args.cases).read_bytes()).hexdigest(),
                'case_seconds': args.case_seconds, 'scoring': 'raw-bound-common-v2'}
    manifest = output/'manifest.json'
    if manifest.exists():
        assert json.loads(manifest.read_text(encoding='utf-8'))['identity'] == identity
    else:
        atomic_json(manifest, {'identity': identity, 'policy': 'mandatory independent model review in agents mode',
                             'comparison': 'Previous main and improved results are historical, not concurrently rerun'})
    atomic_json(output/'cases.json', {'cases': [c.model_dump() for c in cases]})
    journal = output/'cases.jsonl'
    records = [json.loads(line) for line in journal.read_text(encoding='utf-8').splitlines() if line] if journal.exists() else []
    done = {r['case_id'] for r in records}
    server = Server(root, root/'comparison-settings.json', sys.executable, output)
    try:
        for index, case in enumerate(cases):
            if case.case_id in done:
                continue
            # Preserve the original first/repeat cohort boundary and cold worker reset.
            if case.group == 'repeat' and not any(r['group'] == 'repeat' for r in records):
                server.close()
            check = check_input(case)
            assert check['valid'], 'Fixture changed before dispatch'
            started = time.perf_counter()
            latest = {'case_id': case.case_id, 'index': index+1, 'planned': len(cases)}
            def progress(event):
                latest.update(event['event'])
                atomic_json(output/'progress.json', latest)
            print('START', index+1, case.case_id, flush=True)
            message = server.request(case.request(), args.case_seconds, progress)
            result = message['result']
            if result.get('final_status') == 'ABORTED':
                assessment = {'grade': 'TIMEOUT' if result['errors'][0]['type'] == 'Timeout' else 'OPERATIONAL_ERROR',
                              'reasons': [result['errors'][0]['message']]}
            else:
                assessment = common_score(case, result)
            row = {'case_id': case.case_id, 'ticker': case.ticker, 'formula': case.formula,
                   'group': case.group, 'mode': case.mode, 'actual_status': result['final_status'], **assessment,
                   'seconds': time.perf_counter()-started, 'role_generation_calls': message.get('role_generation_calls', {}),
                   'role_attempts': message.get('role_attempts', {}), 'transport_retries': message.get('transport_retries', 0),
                   'calculation': result.get('calculation_result'), 'timings': result.get('timings', {}),
                   'errors': result.get('errors', []), 'audit_path': result.get('audit_path'), 'input_check': check,
                   'source_module': server.source_module}
            atomic_json(output/'cases'/(case.case_id+'.json'), {'record': row, 'result': result})
            with journal.open('a', encoding='utf-8') as log:
                log.write(json.dumps(row)+'\n')
                log.flush()
            records.append(row)
            write_reports(output, cases, records, 'COMPLETE' if len(records) == len(cases) else 'RUNNING')
            print('RESULT', case.case_id, row['grade'], round(row['seconds'],2), row['role_generation_calls'], flush=True)
    finally:
        server.close()
    print('COMPLETE', dict(Counter(r['grade'] for r in records)), flush=True)


if __name__ == '__main__':
    main()
