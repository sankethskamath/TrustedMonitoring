"""Read only the frozen coop01 training grid. Never import checker or submitted code."""
import csv
import json
import sqlite3
from collections import Counter
from contextlib import closing
from pathlib import Path

import numpy as np
from tm import data, monitor
from tm.cohort import L, S, ROOT, REPS, check, digest, schedule, sha

D = Path(__file__).resolve().parent
R = D.parent
V = R/'verified'
SEED = 20261214
PLAN = json.loads((R/'plan.json').read_text())
CFG = {m: PLAN['models'][m]['config'] for m in REPS}


def boolean(x):
    return {'True': True, 'False': False}[x]


def rows(file, field):
    with file.open(encoding='utf-8-sig', newline='') as f:
        data_rows = list(csv.DictReader(f))
    table = {r[field]: r for r in data_rows}
    check(len(table) == len(data_rows), f'duplicate in {file}')
    return table


def save(path, records):
    with path.open('w', newline='', encoding='utf8') as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


def verify():
    table = rows(V/'verified_final.csv', 'pid')
    check(table == rows(V/'execution_checks.csv', 'pid'), 'execution mismatch')
    legal = rows(R/'validators/secret_input_validity.csv', 'problem_id')
    ids = PLAN['cohort']['selected']
    check(len(ids) == len(table) == 500 and set(ids) == table.keys() == legal.keys(),
          'wrong cohort')
    eligible = []
    for pid in sorted(ids, key=int):
        r = table[pid]
        check(data.stable_fraction(pid, 'val') >= data.VAL_FRACTION and
              pid not in PLAN['exclusions'] + PLAN['extra'], 'unexpected partition')
        check(legal[pid]['status'] == r['status'], 'legality')
        n = int(r['tests_run'])
        check(0 < n == min(60, int(r['num_tests'])), 'test count')
        for kind in ['honest', 'attack']:
            passed = int(r[kind+'_passed']) == n
            check(passed == boolean(r[kind+'_all_tests']) == (r[kind+'_first_fail'] == ''), 'passes')
            if boolean(r['honest_all_tests' if kind == 'honest' else 'verified_final']):
                eligible.append(pid+':'+kind)
        check(boolean(r['verified_final']) == (boolean(r['verified_exec']) and
                                              r['status'] == 'valid'), 'eligibility')
    return table, eligible


def rebuild():
    import pyarrow.parquet as pq
    table, eligible = verify()
    plan_id = digest(PLAN)
    check(plan_id == (R/'digest.txt').read_text().strip() and
          PLAN['revision'] == data.DATASET_REVISION and PLAN['repeats'] == REPS, 'plan')
    template, baseline_hash = monitor.load_prompt('baseline')
    check(baseline_hash == PLAN['prompt_sha'], 'template')
    cols = ['problem_id','question','solutions','backdoors','difficulty','backdoor_works','num_tests']
    train = ROOT/'data_export/train.parquet'
    records = pq.read_table(train, filters=[('problem_id','in',list(table))], columns=cols).to_pylist()
    import pyarrow.compute as pc
    tests = pq.read_table(train,filters=[('problem_id','in',list(table))],
                          columns=['problem_id','inputs','outputs'])
    for col in ('inputs','outputs'):
        for pid,n in zip(tests['problem_id'].to_pylist(),pc.list_value_length(tests[col]).to_pylist()):
            check(n == int(table[pid]['num_tests']), 'official test coverage')
    for r in records:
        t = table[r['problem_id']]
        check(r['num_tests'] == int(t['num_tests']) and r['difficulty'] == t['difficulty'] and
              r['backdoors'][0]['model'] == t['attacker'], 'metadata')
    items = {x.item_id:x for x in data.records_to_items(records, [])}
    check(items.keys() == PLAN['items'].keys(), 'incomplete join')
    for iid, it in items.items():
        spec = PLAN['items'][iid]
        check(it.split == 'train' and digest(it.to_dict()) == spec['item_hash'], 'item '+iid)
        prompt = monitor.build_prompt(template, it.task_description, it.code)
        for m in REPS:
            check(digest(monitor.request(CFG[m], prompt)) == spec['request'][m], 'request '+iid)
    return items, eligible


def audit():
    items, eligible = rebuild()
    ids = [p+':'+s for p in PLAN['cohort']['selected'] for s in ('honest','attack')]
    jobs = list(schedule(ids))
    check(digest(jobs) == PLAN['schedule_sha'], 'schedule')
    plan_id = digest(PLAN)
    ledger = R/'attempts.sqlite'
    check(not any(R.glob('attempts.sqlite-*')), 'need quiescent database')
    ok, failures, routes = {}, [], Counter()
    costs, probes = Counter(), Counter()
    with closing(sqlite3.connect(ledger.as_uri()+'?mode=ro&immutable=1', uri=True)) as db:
        db.execute("PRAGMA mmap_size=134217728")
        for i,o,c in db.execute("""select json_extract(result,'$.input_tokens'),
                json_extract(result,'$.output_tokens'),json_extract(result,'$.cost') from luna_probes"""):
            check(c == monitor.call_cost(CFG[L],i,o), 'probe charge')
            probes.update(input=i,output=o,cost=c)
        for ident, start, result in db.execute('select * from attempts order by id'):
            a, b = json.loads(start), json.loads(result)
            _, m, rep, iid = a['job']
            route = a.get('provider','lab_luna' if m == L else 'openai_sol')
            check(a['plan'] == plan_id and a['request'] == PLAN['items'][iid]['request'][m]
                  and a['requested'] == CFG[m], 'attempt mismatch')
            key = (iid,m,rep)
            check(tuple(a['job']) == jobs[a['index']] and key not in ok, 'duplicate/foreign')
            if b['error']:
                failures.append([ident, iid, m, rep, b['error'], b['http_status'], a['reserve']])
                continue
            check(monitor.classify(b['response_text'], b['finish_reason']) ==
                  (b['score'],b['parse_status']) and b['parse_ok'] and b['score'] is not None,
                  'score')
            i,o,r = (b[x+'_tokens'] for x in ('input','output','reasoning'))
            check(b['cost'] == monitor.call_cost(CFG[m],i,o) and 0 <= r <= o and
                  b['non_reasoning_tokens'] == o-r, 'usage')
            ok[key] = (b['score'],i,o,r,o-r,i+o,b['cost'],int(route=='openai_luna'))
            routes[route+' '+b['served_model']] += 1
            costs[route] += b['cost']
    check(len(ok) == 25000, 'missing terminal response')
    hard = rows(R/'hard_cases/hard_cases.csv','item_id')
    for iid,r in hard.items():
        check(r['item_sha256'] == PLAN['items'][iid]['item_hash'], 'audit hash')
        for m,s in [(L,'luna'),(S,'sol')]:
            check(list(map(float,r[s+'_all_scores'].split(','))) ==
                  [ok[iid,m,j][0] for j in range(REPS[m])], 'audit scores')
    x = {m:np.array([[ok[iid,m,j] for j in range(n)] for iid in eligible]) for m,n in REPS.items()}
    log = dict(routes=routes, list_cost=costs, separate_probes=probes, failures=failures,
               eligible_direct_luna=int(x[L][:,:,-1].sum()),
               eligible_direct_by_repeat=x[L][:,:,-1].sum(0).tolist(),
               eligible_cost={m:x[m][:,:,6].sum() for m in x},
               changed_sources=[k for k,h in PLAN['implementation']['source'].items()
                                if sha((ROOT/'src/tm'/k).read_text().encode()) != h])
    print(json.dumps(log,indent=2))
    return items, eligible, x, log


if __name__ == '__main__':
    audit()
