"""One HTTPS exchange per call. Never pass response bodies or credentials to diagnostics."""
from contextlib import closing
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import http.client
import json
import math
import re
import ssl
import time

from audit import L, monitor, check
from protocol import LAB

HOSTS = {'lab':LAB, 'personal':'api.openai.com'}
TEMP = {408, 429, 500, 502, 503, 504}
QUOTA = {'free_limit_reached','plan_limit_reached','plan_allowance_exhausted',
         'included_tokens_exhausted','free_quota_exhausted','daily_token_limit_reached'}


def timestamp(value):
    if not value:
        return None
    try:
        if str(value).replace('.', '', 1).isdigit():
            t = float(value)
            return t/1000 if t>1e12 else t
        d = datetime.fromisoformat(value.replace('Z','+00:00'))
        return d.timestamp() if d.tzinfo else None
    except (TypeError, ValueError, AttributeError):
        return None


def retry_seconds(raw):
    if not raw:
        return 0
    try:
        delay = float(raw)
    except ValueError:
        delay = parsedate_to_datetime(raw).timestamp()-time.time()
    check(math.isfinite(delay),'invalid retry time')
    return max(0,math.ceil(delay))


def allowance(data):
    """Accept only explicitly non-spilling plan windows. Keep a sanitized account view."""
    plan = data.get('plan') or {}
    core = plan.get('free_core') or {}
    entry = next((r for r in plan.get('included_models',[]) if
                  r.get('slug','').split('/')[-1]==L),None)
    def windows(group):
        return list(group.values()) if isinstance(group,dict) else list(group or [])
    if entry:
        periods = windows(entry.get('windows'))+windows(plan.get('org_wide'))
        switches = [o[k] for o in (plan,data,entry) for k in
                    ('continue_on_credits','keep_going_on_credits','overage_enabled') if k in o]
        safe = bool(switches) and all(x is False for x in switches)
    elif any((m.get('slug') if isinstance(m,dict) else m)==L for m in core.get('models',[])):
        periods = [core['today']]
        safe = core.get('continue_on_credits') is False
    else:
        raise ValueError('No verified Luna allowance in credits response')
    check(periods and all(type(p.get('remaining_tokens')) is int and
                          p['remaining_tokens']>=0 for p in periods),'invalid lab windows')
    available = min(p['remaining_tokens'] for p in periods)
    resets = [timestamp(p.get('resets_at')) for p in periods if p['remaining_tokens']==available]
    return dict(remaining=available,reset=max((v for v in resets if v),default=None),
                no_overage=safe,windows=[dict(remaining=p['remaining_tokens'],
                limit=p.get('limit_tokens'),reset=timestamp(p.get('resets_at'))) for p in periods])


def failure(route,status,payload,retry):
    error = payload.get('error',{}) if isinstance(payload,dict) else {}
    if not isinstance(error,dict):
        error = {}
    code = error.get('code') or error.get('type')
    if route=='lab' and status==429 and code in QUOTA:
        kind = 'quota'
    elif status in TEMP and (status!=429 or code in
            {'rate_limit_exceeded','rate_limit_error','too_many_requests','rate_limit','rate_limited'}):
        kind = 'temporary'
    else:
        kind = 'fatal'
    allowed = QUOTA | {'invalid_api_key','insufficient_quota','unsupported_value','model_not_found',
                        'rate_limit_exceeded','rate_limit_error','invalid_request_error'}
    return dict(error=kind,http=status,code=code if code in allowed else 'other',
                reset=timestamp(error.get('resets_at')),retry_after=retry)


class Gateway:
    def __init__(self):
        self.keys = {r:monitor.read_key(key) for r,key in
                     [('lab','LAB_API_KEY'),('personal','OPENAI_API_KEY')]}
        check(self.keys['lab']!=self.keys['personal'],'credential routes must be distinct')

    def exchange(self,route,body=None):
        account = body is None
        check(not account or route=='lab','wrong account route')
        key = self.keys[route]
        try:
            with closing(http.client.HTTPSConnection(HOSTS[route],timeout=180)) as conn:
                conn.request('GET' if account else 'POST',
                             '/api/v1/credits' if account else '/v1/chat/completions',
                             None if account else json.dumps(body).encode(),
                             {'Authorization':'Bearer '+key,'Content-Type':'application/json'})
                resp = conn.getresponse()
                raw = resp.read().decode('utf8','replace')
                for secret in self.keys.values():
                    raw = raw.replace(secret,'[redacted]')
                try:
                    payload = json.loads(raw)
                except ValueError:
                    payload = {}
                if resp.status!=200:
                    return failure(route,resp.status,payload,retry_seconds(resp.getheader('Retry-After')))
                if account:
                    return allowance(payload['data'])
                usage = payload.get('usage') or {}
                choice = payload['choices'][0]
                return dict(served=payload.get('model'),version=payload.get('model_version'),
                    fingerprint=payload.get('system_fingerprint'),tier=payload.get('service_tier'),
                    finish=choice.get('finish_reason'),text=choice['message'].get('content') or '',
                    input=usage.get('prompt_tokens'),output=usage.get('completion_tokens'),
                    reported_total=usage.get('total_tokens'),reported_cost=usage.get('cost'),
                    reasoning=(usage.get('completion_tokens_details') or {}).get(
                        'reasoning_tokens',usage.get('reasoning_tokens')),
                    cached=(usage.get('prompt_tokens_details') or {}).get('cached_tokens'),
                    effort_echo=payload.get('reasoning_effort') or
                        (payload.get('reasoning') or {}).get('effort'),
                    effective_effort=resp.getheader('x-effective-reasoning-effort'))
        except ssl.SSLCertVerificationError:
            return dict(error='fatal',code='TLS')
        except (OSError,http.client.HTTPException) as exc:
            return dict(error='temporary',code=type(exc).__name__)
        except Exception as exc:
            return dict(error='fatal',code=type(exc).__name__)

    def quota(self):
        for delay in (2,6,15,0):
            info = self.exchange('lab')
            if info.get('error')!='temporary' or not delay:
                return info
            time.sleep(max(delay,info.get('retry_after',0)))
