"""Offline tests. Run against a read-only snapshot of the waiting checkpoint."""
import sys

def offline(event,args):
    if event.startswith('socket.'):
        raise PermissionError('offline only')

sys.addaudithook(offline)
import json
import sqlite3
import time
import unittest
from contextlib import closing

import probe_api as p
from personal_api import rejection,parse_response
from collect import put


def response(e,reason):
    return dict(model='gpt-6-luna',status='completed',reasoning={'effort':e},max_output_tokens=8192,
        output=[dict(type='reasoning'),dict(type='message',role='assistant',content=[dict(type='output_text',
             text='<reasoning>test</reasoning><score>1</score>')])],
        usage=dict(input_tokens=500,output_tokens=400,total_tokens=900,
           input_tokens_details=dict(cached_tokens=10,cache_write_tokens=20),
           output_tokens_details=dict(reasoning_tokens=reason)))


class ProbeTests(unittest.TestCase):
    def test_request(self):
        for (api,e,j),chat,body in p.requests():
            if api=='responses':
                self.assertEqual(body,dict(model='gpt-6-luna',input=chat['messages'],reasoning={'effort':e},
                                     max_output_tokens=8192,store=False))
            else:
                self.assertEqual(body,chat)
        self.assertEqual(len(p.JOBS),7)

    def test_errors(self):
        info=rejection(400,dict(error=dict(param='reasoning_effort',code='unsupported_value',
            message="max rejected. Supported values are: medium, high, xhigh. SECRET")),0)
        self.assertEqual(info['supported'],['medium','high','xhigh'])
        self.assertTrue(info['names_max'])
        self.assertNotIn('SECRET',json.dumps(info))
        r=response('max',300)
        r.update(status='incomplete',incomplete_details={'reason':'max_output_tokens'},output=[])
        self.assertEqual(parse_response(r)['finish'],'length')
        self.assertRaises(ValueError,parse_response,dict(r,status='failed'))

    def test_diagnostic_reservations(self):
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        with closing(sqlite3.connect(p.DB.as_uri()+'?mode=ro',uri=True)) as src:
            src.backup(db)
        p.prefix(db)
        db.execute('delete from attempts where id>6540')
        db.execute("delete from meta where name='api_check'")
        db.commit()
        put(db,'scheduler',dict(stage='waiting for lab',cooldown=time.time()+5000))
        tickets=p.book(db,'test')
        self.assertRaises(ValueError,p.book,db,'test')
        amounts=p.totals(db)
        self.assertGreater(amounts['personal']['nanos'],265258850)
        self.assertLess(amounts['personal']['probe'],100000000)
        self.assertLess(sum(r['tokens'] for r in amounts.values()),50000000)
        data={}
        for t in tickets:
            api,e,j=t[1]
            result=(parse_response(response(e,300 if e=='max' else 60)) if api=='responses'
                    else rejection(400,dict(error=dict(code='unsupported_value')),0))
            data[t[1]]=p.reconcile(db,t,result)
        self.assertEqual(p.evidence(data),[[60,300]]*3)
        self.assertEqual(p.totals(db)['personal']['nanos'],265258850+tickets[0][4]+6*249600)
        self.assertRaises(ValueError,p.reconcile,db,tickets[-1],result)
        data['responses','max',1]['blocked']=True
        self.assertRaises(ValueError,p.evidence,data)
        with self.assertRaises(sqlite3.IntegrityError):
            db.execute("INSERT INTO attempts(job,start,provider,tokens,nanos,probe) VALUES (?,?,?,?,?,?)",
                       ('other',json.dumps(dict(run=p.PARENT3)),'lab',50000000,1,0))


if __name__=='__main__':
    unittest.main(verbosity=2)
