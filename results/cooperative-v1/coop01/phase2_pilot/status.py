"""Read-only progress, deliberately excludes response content and scores."""
import json
from pathlib import Path
import sqlite3
from contextlib import closing
from datetime import datetime, timezone


def progress(db):
    db.execute('BEGIN')
    meta=dict((k,json.loads(v)) for k,v in db.execute('SELECT name,value FROM meta'))
    state=meta.get('scheduler',{})
    forecast=meta.get('freeze',{})
    counts=dict(db.execute("""SELECT json_extract(job,'$[0]'),count(*) FROM attempts
        WHERE terminal=1 GROUP BY 1"""))
    amounts={}
    for provider,n,t,c,missing,pending,actual,usd,reasoning,priced,complete in db.execute("""
        SELECT provider,COUNT(*),sum(tokens),sum(nanos),sum(json_extract(result,'$.cost') IS NULL),
        sum(result IS NULL),sum(CASE WHEN json_extract(result,'$.cost') IS NOT NULL THEN tokens ELSE 0 END),
        sum(json_extract(result,'$.cost')),sum(json_extract(result,'$.reasoning')),
        sum(json_extract(result,'$.personal_estimated_usd')),
        count(json_extract(result,'$.personal_estimated_usd')) FROM attempts GROUP BY 1"""):
        c+=meta.get('prefix_margin_nanos',{}).get(provider,0)
        amounts[provider]=dict(attempts=n,known_tokens=actual,tokens_with_reserves=t,
            reasoning_in_output=reasoning or 0,known_list_usd=usd or 0,
            budget_upper_usd=c/1e9,unknown=missing,inflight=pending)
        if provider=='personal':
            amounts[provider].update(cache_priced_attempts=complete,cache_priced_usd=priced or 0)
    stats={a:dict(done=counts.get(a,0),remaining=815*forecast.get(a,{'k':1})['k']-counts.get(a,0))
           for a in 'ABC'}
    errors,latency=db.execute("""SELECT avg(error),avg(seconds) FROM (
      SELECT terminal=0 error,json_extract(result,'$.latency') seconds FROM attempts
      WHERE result IS NOT NULL ORDER BY id DESC LIMIT 100)""").fetchone()
    left=sum(v['remaining'] for v in stats.values())
    eta=round(left*latency/state.get('workers',16)) if latency and state.get('stage')!='paused' else None
    for key in ('cooldown','until','deadline'):
        if state.get(key):
            state[key+'_utc']=datetime.fromtimestamp(state[key],timezone.utc).isoformat()
    if state.get('quota',{}).get('reset'):
        state['reset_utc']=datetime.fromtimestamp(state['quota']['reset'],timezone.utc).isoformat()
    return dict(as_of=datetime.now(timezone.utc).isoformat(),state=state,providers=amounts,
        personal_upper_usd=amounts.get('personal',{}).get('budget_upper_usd',0),
        tokens_with_reserves=sum(a['tokens_with_reserves'] for a in amounts.values()),
        equivalent_usd=sum(a['known_list_usd'] for a in amounts.values()),
        arms=stats,horizon='final' if forecast else 'first pass',recent_error_rate=errors,
        active_seconds_estimate_excludes_pauses=eta,freeze=forecast,projection=meta.get('projection'),
        checks={k:v for k,v in meta.items() if k.startswith('verification_')})


if __name__=='__main__':
    path=Path(__file__).resolve().parent/'private/phase2.sqlite'
    if path.is_file():
        with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as db:
            print(json.dumps(progress(db),indent=2))
    else:
        print('No Phase 2 ledger.')
