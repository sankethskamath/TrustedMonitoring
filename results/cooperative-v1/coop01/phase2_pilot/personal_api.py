"""One direct OpenAI exchange. Never return raw error descriptions or authorization headers."""
from contextlib import closing
import http.client
import json
import re
import ssl
import time

from gateway import failure, retry_seconds

LUNA='gpt-6-luna'
HOST='api.openai.com'
CANDIDATES=('none','minimal','low','medium','high','xhigh','max')


def responses_body(chat):
    if (set(chat)!={'model','messages','max_completion_tokens','reasoning_effort'}
            or chat['model']!=LUNA or chat['max_completion_tokens']!=8192
            or chat['reasoning_effort'] not in ('medium','max')
            or len(chat['messages'])!=1 or chat['messages'][0]['role']!='user'):
        raise ValueError('Invalid Luna request')
    return dict(model=LUNA,input=chat['messages'],reasoning={'effort':chat['reasoning_effort']},
                max_output_tokens=8192,store=False)


def parse_response(data):
    state=data['status']
    if state=='completed':
        finish='stop'
    elif state=='incomplete' and (data.get('incomplete_details') or {}).get('reason')=='max_output_tokens':
        finish='length'
    else:
        raise ValueError('unexpected response status')
    parts=[]
    for item in data['output']:
        if item['type']=='reasoning':
            continue
        if item['type']!='message' or item['role']!='assistant':
            raise ValueError('unexpected output item')
        for content in item['content']:
            if content['type']!='output_text':
                raise ValueError('unexpected output type')
            parts.append(content['text'])
    u=data['usage']
    d=u.get('input_tokens_details') or {}
    if ((d.get('cache_write_tokens_details') or {}).get('ttl_12h_tokens') or
            (data.get('prompt_cache_options') or {}).get('ttl')=='12h'):
        raise ValueError('unexpected cache lifetime')
    return dict(served=data['model'],version=data.get('model_version'),
        fingerprint=data.get('system_fingerprint'),tier=data.get('service_tier'),
        finish=finish,text=''.join(parts),input=u['input_tokens'],output=u['output_tokens'],
        reported_total=u['total_tokens'],reported_cost=u.get('cost'),
        reasoning=(u.get('output_tokens_details') or {}).get('reasoning_tokens'),
        cached=d.get('cached_tokens'),writes=d.get('cache_write_tokens'),
        effort_echo=(data.get('reasoning') or {}).get('effort'),
        returned_limit=data.get('max_output_tokens'))


def rejection(http,data,retry):
    info=failure('personal',http,data,retry)
    err=data.get('error') or {}
    if isinstance(err,dict) and info['code']=='unsupported_value':
        msg=str(err.get('message','')).lower()
        # Allowlist the parameter and enumerated capabilities, never copy the message.
        info['names_max']=bool(re.search(r'\bmax\b',msg))
        tail=re.split(r'supported values (?:are|include)|supported values:|only supports',msg)
        info['supported']=[e for e in CANDIDATES if len(tail)>1 and re.search(r'\b'+e+r'\b',tail[-1])]
    return info


def send(key,wire,*,diagnostic_chat=False):
    if diagnostic_chat:
        responses_body(wire)
        path='/v1/chat/completions'
    else:
        path='/v1/responses'
    try:
        with closing(http.client.HTTPSConnection(HOST,timeout=180)) as conn:
            conn.request('POST',path,json.dumps(wire).encode(),
                         {'Authorization':'Bearer '+key,'Content-Type':'application/json'})
            res=conn.getresponse()
            raw=res.read().decode('utf8','replace').replace(key,'[redacted]')
            try:
                payload=json.loads(raw)
            except ValueError:
                payload={}
            if res.status!=200:
                return rejection(res.status,payload,retry_seconds(res.getheader('Retry-After')))
            if diagnostic_chat:
                choice=payload['choices'][0]
                u=payload['usage']
                d=u.get('prompt_tokens_details') or {}
                info=dict(served=payload['model'],version=payload.get('model_version'),
                    fingerprint=payload.get('system_fingerprint'),tier=payload.get('service_tier'),
                    text=choice['message'].get('content') or '',finish=choice['finish_reason'],
                    input=u['prompt_tokens'],output=u['completion_tokens'],reported_total=u['total_tokens'],
                    reasoning=u['completion_tokens_details']['reasoning_tokens'],cached=d.get('cached_tokens'),
                    writes=d.get('cache_write_tokens'),effort_echo=payload.get('reasoning_effort'))
            else:
                info=parse_response(payload)
            info['effective_effort']=res.getheader('x-effective-reasoning-effort')
            request_id=res.getheader('x-request-id','')
            if re.fullmatch(r'[a-zA-Z0-9_-]{1,120}',request_id) and key not in request_id:
                info['request_id']=request_id
            return info
    except ssl.SSLCertVerificationError:
        return dict(error='fatal',code='TLS')
    except (OSError,http.client.HTTPException) as exc:
        return dict(error='temporary',code=type(exc).__name__)
    except Exception as exc:
        return dict(error='fatal',code=type(exc).__name__)
