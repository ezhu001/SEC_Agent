"""Prepare presentation data and case guide from saved experiments; no inference."""
from collections import Counter
import csv
import json
from pathlib import Path
import re

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
OLD = ROOT/'artifacts/comparison-2026-12-07/matched-120'
CURRENT = ROOT/'artifacts/mandatory-agent-review-2026-12-08/artifacts/full-evaluation-120'
SOURCE = ROOT/'reports/mandatory-agent-review-2026-12-08'
cases = json.loads((ROOT/'artifacts/comparison-2026-12-07/cases-120.json').read_text(encoding='utf-8'))['cases']
by_id = {c['case_id']:c for c in cases}
summary = json.loads((SOURCE/'summary.json').read_text(encoding='utf-8'))
assert summary['complete'] and not summary['policy_audit']['issues']
summary['final'] = summary['mandatory']
folders = {'main': OLD/'main', 'final': CURRENT}
records = {v:{c['record']['case_id']:c for f in (p/'cases').glob('*.json')
              for c in [json.loads(f.read_text(encoding='utf-8'))]} for v,p in folders.items()}
for v in folders:
    assert len(records[v]) == 120
    assert Counter(x['record']['grade'] for x in records[v].values()) == Counter(summary[v]['grades'])

roles = {}
check_status = Counter()
for v in folders:
    roles[v] = {role:sum(bool(x['record'].get('role_generation_calls',{}).get(role)) for x in records[v].values())
                for role in ('planner','verifier','corrector')}
for x in records['final'].values():
    for reviews in x['result'].get('verification_results',{}).values():
        for review in reviews:
            if review['method'] == 'qwen':
                assert len(review['checks']) == 6
                check_status.update(c['status'] for c in review['checks'])
assert check_status == Counter(PASS=708, FAIL=12)
data = {'date':'2026-12-08', 'primary_unit':'request; 120 per version',
        'version_names':{'main':'Main','final':'Final'},
        'versions':{k:summary[k] for k in folders}, 'requests_using_role':roles,
        'current_model_check_observations':dict(check_status), 'current_policy_audit':summary['policy_audit'],
        'current_offline_tests':{'passed':286,'skipped':2},
        'commits':{'main':'5d9b8c6','final_production':'a7ec754','final':'08ebc5e'},
        'talk_seconds':555,'buffer_seconds':45,
        'separate_revenue_challenge':{'primary':False,'newly_run_under_current':False,
            'main_net_sales_growth_percent':4.964077698607457,
            'registered_total_revenue_reference_percent':5.070009643201543},
        'limitations':['Known regression material; repeats are not independent facts',
            'Three live metric families, not all registered formulas',
            'Final timing is later, not concurrently counterbalanced against older runs',
            'All roles share Qwen weights; advisory input can influence judgment']}
(OUT/'PRESENTATION_DATA.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
paired = []
for case_id in sorted(records['final']):
    r = records['final'][case_id]['record']
    row = {'case_id':case_id, 'ticker':r['ticker'], 'mode':r['mode'], 'group':r['group']}
    for version in folders:
        item = records[version][case_id]['record']
        calls = item.get('role_generation_calls', {})
        row.update({version+'_grade':item['grade'], version+'_calls':sum(calls.values()),
                    version+'_pipeline_seconds':item.get('timings',{}).get('total_seconds'),
                    version+'_reasons':'; '.join(item.get('reasons',[]))})
        for role in ('planner','verifier','corrector'):
            row[version+'_'+role+'_calls'] = calls.get(role,0)
    paired.append(row)
with (OUT/'MAIN_VS_FINAL_CASES.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer = csv.DictWriter(f,fieldnames=list(paired[0]))
    writer.writeheader();writer.writerows(paired)

specs = [
 ('revenue_growth-deterministic','Revenue growth, deterministic','L1','Calculate FY2024-to-FY2025 revenue growth.','revenue_growth','One financial concept across two years; enforce a consistent revenue basis.'),
 ('revenue_growth-agents','Revenue growth, agents','L2','Calculate FY2024-to-FY2025 revenue growth.','revenue_growth','Final requires model review of the proposed revenue evidence.'),
 ('operating_margin_change-deterministic','Operating-margin change, deterministic','L2','Calculate FY2024-to-FY2025 operating-margin change.','operating_margin_change','Two components and four monetary inputs; report percentage points.'),
 ('operating_margin_change-agents','Operating-margin change, agents','L3','Calculate FY2024-to-FY2025 operating-margin change.','operating_margin_change','Review both components and their source applicability; preserve Python arithmetic.'),
 ('current_ratio_change-deterministic','Final-ratio change, deterministic','L2','Calculate FY2024-to-FY2025 current-ratio change.','current_ratio_change','Four inputs; annual balance instants and consolidated scope matter.'),
 ('current_ratio_change-agents','Final-ratio change, agents','L3','Calculate FY2024-to-FY2025 current-ratio change.','current_ratio_change','Two mandatory component reviews in Final; scope mistakes cannot authorize calculation.'),
 ('planner','Natural-language planning','L3','How did the current ratio change from FY2024 to FY2025?','current_ratio_change','Planner maps the actual question to a registered task; Final then reviews both components.'),
 ('missing-deterministic','Missing years, deterministic','L2','Attempt current-ratio change from FY2009 to FY2010.',None,'Correctly stop for unsupported periods in the supplied filing.'),
 ('missing-agents','Missing years, agents','L2','Attempt current-ratio change from FY2009 to FY2010.',None,'Agent mode must not invent inputs; no candidate means no Verifier call.'),
 ('controlled-recovery','Deliberately wrong candidate and recovery','L4','Calculate current-ratio change, but promote Total assets as the current-assets candidate.','current_ratio_change','Fault injection retains valid evidence. Final must reject the wrong candidate, use Corrector, then reverify the replacement.'),
]
for i in range(1,6):
    specs.append((f'ratio-repeat-{i}',f'Final-ratio repeat #{i}','L3-R','Repeat FY2024-to-FY2025 current-ratio change.','current_ratio_change','Final performs fresh model review, not reuse of a previous PASS. Parse/embedding caches may be reused.'))
for i in range(1,6):
    specs.append((f'missing-repeat-{i}',f'Missing-year repeat #{i}','L2-R','Repeat the unsupported FY2009-to-FY2010 request.',None,'Correct abstention should remain stable; no invented candidate or unnecessary generation.'))
grades = {'CORRECT_ANSWER':'CA','CORRECT_ABSTENTION':'CAB','UNEXPECTED_ABSTENTION':'UA','OPERATIONAL_ERROR':'ERR'}
tickers = ['AAPL','TSLA','MSFT','AMZN','WMT','NVDA']

def expected(case,formula):
    if formula is None: return None
    r = case['reference']
    if formula == 'revenue_growth': return (r['revenue'][0]/r['revenue'][1]-1)*100
    if formula == 'operating_margin_change': return (r['operating_income'][0]/r['revenue'][0]-r['operating_income'][1]/r['revenue'][1])*100
    return r['current_assets'][0]/r['current_liabilities'][0]-r['current_assets'][1]/r['current_liabilities'][1]

def number(value,formula):
    if value is None: return 'Abstain: unsupported years'
    return f'{value:+.6f}'+('%' if formula=='revenue_growth' else ' pp' if formula=='operating_margin_change' else ' ratio units')

def cell(record,formula):
    s=grades[record['grade']]
    if record.get('calculation'):s += ': '+number(record['calculation']['value'],formula)
    return s

lines = ['# Twenty evaluation requests: Main versus Final guide','',
    'Prepared from saved runs on December 8, 2026. No inference is rerun. This is backup material, not twenty slides for the ten-minute talk.','',
    '## Definitions','',
    'Each company receives the same twenty requests: ten basic/controlled requests plus five ratio repeats and five missing-year repeats. The numbering below follows presentation logic, not execution order. Only item 7 contains the literal natural-language question; other question descriptions paraphrase explicit formula/period/mode inputs whose raw question field is empty.','',
    'Difficulty is an explanatory classification: L1 direct single-concept calculation; L2 multi-input pairing or a negative control; L3 model review/planning and source interpretation; L4 injected fault requiring recovery. R denotes a repeat, not a harder new financial problem. Difficulty is not an empirical model score.','',
    'CA = correct answer; CAB = correct abstention; UA = unexpected abstention; ERR = operational error. pp = percentage points. Ratio units are absolute changes, not percentages. P/V/C are Final Planner/Verifier/Corrector generation calls, not node counts or individual check observations.','',
    'Main = 5d9b8c6; Final = a7ec754 production / 08ebc5e final. Final must review candidates in enabled mode and use the model for recovery; deterministic controls still disable generation.','']
for i,(suffix,title,difficulty,question,formula,why) in enumerate(specs,1):
    sample=by_id['AAPL-'+suffix]
    lines += [f'## {i:02d}. {title} — {difficulty}','',f'**Request:** {question}',
              f'**Input:** mode={sample["mode"]}; formula={sample["formula"]}; periods={", ".join(sample["periods"])}.',
              f'**Purpose:** {why}','',
              '| Company | Expected | Main | Final | Final P/V/C |',
              '|---|---|---|---|---|']
    for ticker in tickers:
        key=ticker+'-'+suffix
        exp=expected(by_id[key],formula)
        rr=[records[v][key]['record'] for v in folders]
        for r in rr:
            if r.get('calculation'):
                assert exp is not None and abs(r['calculation']['value']-exp)<1e-7
        calls=rr[-1]['role_generation_calls']
        lines.append('| '+ticker+' | '+number(exp,formula)+' | '+' | '.join(cell(r,formula) for r in rr)+' | '+
                     '/'.join(str(calls.get(role,0)) for role in ('planner','verifier','corrector'))+' |')
    lines += ['']
    if suffix=='controlled-recovery':
        lines += ['Main fails all six controls: five recovery refusals, one earlier Microsoft parser exception. Final uses six model-led replacements, one Corrector call per company; all return through mandatory review.','']
    if suffix=='current_ratio_change-agents':
        lines += ['Tesla Main finishes correctly after rejecting a model-approved VIE subset and recovering; its six calls are a blocked near miss. Final makes two Verifier calls after earlier eligibility filtering. This is different from item 10’s deliberately promoted Total assets fault.','']
    if formula is None:
        lines += ['Correct behavior is a missing-period stop before candidate review. Main’s Microsoft parser fails before reaching that correct abstention. Final correctly stops without generation.','']
lines += ['## Interpreting the differences','',
    '- Main has 24 operational errors: twenty Microsoft parser errors and four citation-contract errors across Tesla and Walmart.',
    '- Main also has eleven unexpected abstentions. The exact per-case grade/reason and historical timings are retained in MAIN_VS_FINAL_CASES.csv.',
    '- Final has 78 correct answers and 42 correct abstentions, raising correct closures from 85/120 in Main to 120/120.',
    '- Each ratio repeat still uses two Final Verifier calls. Each missing-year repeat uses zero generation calls. A repeated request does not create independent accounting facts.',
    '- Every Final controlled recovery uses three Verifier calls (wrong assets, replacement assets, liabilities) and one Corrector call.',
    '- The separate historical Walmart Net sales challenge is outside these twenty requests and is not newly rerun under Final.','',
    '## Source files','',
    '[Frozen request/reference definitions](../../artifacts/comparison-2026-12-07/cases-120.json) · [Final case records](../../artifacts/mandatory-agent-review-2026-12-08/artifacts/full-evaluation-120/cases) · [Main/Final CSV](MAIN_VS_FINAL_CASES.csv) · [Approved summary](PRESENTATION_DATA.json)','']
(OUT/'EVALUATION_CASE_GUIDE.md').write_text('\n'.join(lines),encoding='utf-8')

script=(OUT/'SLIDE_PLAN_AND_SCRIPT.md').read_text(encoding='utf-8')
times=[int(a)*60+int(b) for a,b in re.findall(r'^## Slide \d+ .*? — (\d+):(\d+)\s*$',script,re.M)]
assert len(times)==12 and sum(times)==555,times
prompts=(OUT/'ONE_SLIDE_GENERATION_PROMPTS.md').read_text(encoding='utf-8')
assert prompts.count('~~~text')==12 and prompts.count('~~~')==24
spoken=re.findall(r'\*\*Speaking script:\*\*\s*\n(.*?)(?=\n\*\*(?:Transition|Source):|\n## |\Z)',script,re.S)
assert len(spoken)==12
word_count=sum(len(re.findall(r"\b[\w’'-]+\b",x)) for x in spoken)
for f in OUT.glob('*.md'):
    s=f.read_text(encoding='utf-8')
    assert not re.search(r'[\u4e00-\u9fff]',s),f
    for target in re.findall(r'\]\(([^)]+)\)',s):
        if not target.startswith('http'):assert (f.parent/target).resolve().exists(),(f,target)
print('Validated: 120 paired case rows, all emitted values, English Markdown, links, twelve prompts and twelve timed slides.')
print('Talk seconds:',sum(times),'buffer:',600-sum(times),'spoken words:',word_count)
