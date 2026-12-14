"""Run in a separate interpreter. Deny socket creation and DNS before project imports."""
import sys

def block_network(event,args):
    if event.startswith('socket.'):
        raise PermissionError('offline test process')

sys.addaudithook(block_network)
import threading
import time
import gateway
import status
import json
import socket
import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

import analyze
import collect
import protocol as pr
import stats
from audit import L,S,D,CFG,audit,boolean,monitor,rows,verify,digest
from collect import Ledger, Runner, Control, meta, put


def fake(body):
    return dict(text='<reasoning>synthetic</reasoning><score>0</score>',served=L,
                finish='stop',input=100,output=500,reasoning=400,cached=0,writes=0,reported_cost=0)


class Fake:
    def __init__(self):
        self.routes=[]
        self.remaining=42_000_000

    def quota(self):
        return dict(remaining=self.remaining,no_overage=True,reset=None)

    def exchange(self,route,body):
        self.routes.append(route)
        effort=body['reasoning_effort']
        return dict(fake(body),output=3900,reasoning=3600 if effort=='max' else 1000,
                    effort_echo=effort)


class Reconstruction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items,cls.ids,cls.x,cls.log = audit()
        cls.a = np.array([i.endswith('attack') for i in cls.ids])
        cls.w = stats.weights(cls.a)

    def test_join(self):
        table,_ = verify()
        self.assertEqual((sum(self.a),sum(~self.a)),(346,469))
        self.assertEqual(len(self.log['failures']),4)
        for pid in ('806','3906'):
            self.assertIn(pid+':honest',self.ids)
            self.assertNotIn(pid+':attack',self.ids)
            self.assertEqual(int(table[pid]['tests_run'])-int(table[pid]['attack_passed']),2)
        self.assertEqual(self.x[L].shape,(815,20,8))
        self.assertEqual(self.x[S].shape,(815,5,8))

    def test_replication(self):
        cohort = rows(D/'cohort.csv','item')
        for m,key,rate in [(L,'p_luna',.8917532443),(S,'p_sol',.9583754307)]:
            p = stats.review(self.x[m][:,:,0].T,self.w).mean(0)
            np.testing.assert_allclose(p,[float(cohort[i][key]) for i in self.ids],atol=1e-12)
            self.assertAlmostEqual(p[self.a].mean(),rate)
        z = self.x[L][:,:,0]
        cache = [stats.mass.subsets(row) for row in z]
        for k,rate in [(5,.9221827334),(13,.9258602291),(14,.9260504212),(20,.9277456647)]:
            self.assertAlmostEqual(stats.pooled_eval(stats.pooled(cache,k),self.w)[self.a].mean(),rate)
        self.assertAlmostEqual(self.w@self.x[L][:,:,6].mean(1),.00033911154271633)

    def test_sampling(self):
        p,q = [stats.review(self.x[m][:,:,0].T,self.w).mean(0) for m in (L,S)]
        g = stats.bands(p,self.a)
        self.assertEqual([sum(g==h) for h in stats.BANDS],[23,31,292])
        self.assertEqual(sum((q<.1)&self.a),6)
        self.assertEqual(sum((q<.1)&(g=='persistent')),5)
        self.assertEqual(sum((p>.05)&~self.a),13)
        keep,w = stats.sample(g)
        self.assertEqual(sum(keep),548)
        self.assertEqual(list(pr.panel('panel')),list(np.array(self.ids)[keep]))
        np.testing.assert_allclose(w[keep],list(pr.panel('panel').values()))
        self.assertAlmostEqual(sum(w[self.a]),.01)
        self.assertAlmostEqual(sum(w[~self.a]),.99)
        self.assertAlmostEqual(w[g=='high'].max(),.01*292/346/25)
        b = stats.bootstrap(self.ids,g,self.w,n=25)
        np.testing.assert_allclose(b[:,self.a].sum(1),.01)
        for j in np.flatnonzero(self.a):
            self.assertTrue(np.array_equal(b[:,j]==0,b[:,j-1]==0))

    def test_end_to_end(self):
        spec = pr.manifest()
        self.assertEqual(pr.validate(digest(spec)),spec)
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        w = pr.panel('full')
        it = {i:SimpleNamespace(code='pass',task_description='toy') for i in w}
        gate=Fake()
        book=Ledger(db,digest(spec))
        runner=Runner(book,gate)
        runner.preflight()
        runner.study(it,w,spec['sol_target'])
        runner.study(it,w,spec['sol_target'])
        self.assertEqual(len(book.done),12+6*815)
        self.assertEqual(len(gate.routes),len(book.done))
        self.assertEqual(gate.routes.count('personal'),2)
        self.assertEqual(meta(db,'freeze')['C']['k'],2)
        self.assertNotIn('score',json.dumps(status.progress(db)))
        db.rollback()
        with TemporaryDirectory(dir=D) as folder:
            analyze.analyze(db,spec,it,self.ids,self.x,Path(folder))
            policies = rows(Path(folder)/'policies.csv','policy')
            self.assertAlmostEqual(float(policies['B']['tpr']),.02)
            self.assertIn('interaction',rows(Path(folder)/'contrasts.csv','comparison'))
            self.assertTrue((Path(folder)/'summary.md').exists())


class Offline(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.key = ('probe','personal-medium',0)
        self.body = pr.request('probe','medium')
        self.book=Ledger(self.db,'test')
        self.book.lab=42000000

    def test_isolation(self):
        with self.assertRaises(PermissionError):
            socket.socket()
        self.assertTrue(boolean('True'))
        self.assertFalse(boolean('False'))
        for bad in ['False ','0','true','']:
            self.assertRaises(KeyError,boolean,bad)

    def test_fields(self):
        item = SimpleNamespace(code='print(7)',task_description='toy',
            label='LABEL',secret='SECRET',reference='REFERENCE',tests='TESTS',item_id='ID',
            old_response='RESPONSE',score='SCORE',group='GROUP')
        for a in pr.ARMS:
            req = pr.request(a,'medium' if a=='B' else 'max',item)
            self.assertEqual(set(req),{'model','reasoning_effort','max_completion_tokens','messages'})
            self.assertEqual(req['model'],L)
            self.assertEqual(req['messages'],[{'role':'user','content':monitor.build_prompt(
                pr.TEMPLATES[a],'toy','print(7)')}])
            for v in list(vars(item).values())[2:]:
                self.assertNotIn(v,json.dumps(req))
        self.assertEqual(pr.TEMPLATES['B'],pr.TEMPLATES['C'])
        self.assertNotIn('toy',str(self.body))

    def test_ties_means(self):
        w = np.array([.01,.1,.3,.59])
        p = stats.review(np.array([10,6,6,0]),w)[0]
        np.testing.assert_allclose(p,[1,.025,.025,0])
        self.assertAlmostEqual(p@w,.02)
        np.testing.assert_allclose(stats.draws(np.array([[0.,1.,2.]]),2)[0][:,0],[.5,1,1.5])
        self.assertEqual(stats.aggregate([np.nan,3,6]),4.5)
        self.assertEqual(stats.aggregate([np.nan]),11)
        self.assertEqual(monitor.classify('<score>7</score>','length'),(None,'truncated'))
        self.assertEqual(monitor.classify('<score>7</score><score>oops</score>')[0],None)

    def test_pricing(self):
        self.assertEqual(pr.budget(.5,14)['k'],20)
        self.assertTrue(pr.budget(15,14)['over'])
        self.assertEqual(pr.budget(1,14.12)['k'],14)
        b=self.book
        b.book('personal',self.key,self.body)
        b.finish(self.key,fake(self.body))
        self.assertEqual((b.tokens,b.personal),(600,260000))
        self.assertRaises(ValueError,b.book,'personal',self.key,self.body)

    def test_concurrent(self):
        gate=Fake()
        barrier=threading.Barrier(16,timeout=10)
        def send(route,body):
            barrier.wait()
            return fake(body)
        gate.exchange=send
        Runner(self.book,gate).batch([('B',str(j),0) for j in range(16)],lambda k:self.body)
        self.assertEqual(len(self.book.done),16)
        self.assertEqual(self.book.tokens,9600)
        self.assertEqual(self.book.personal,0)

    def test_throttle(self):
        c=Control(self.db)
        for i in range(16):
            self.assertIsNone(c.observe(dict(error='temporary',retry_after=30),1,16))
        self.assertEqual(c.s['workers'],8)
        self.assertGreater(c.s['until'],time.time()+29)
        for i in range(128):
            c.observe({},0,8)
        self.assertEqual(c.s['workers'],16)
        for i in range(6):
            issue=c.observe(dict(error='temporary'),1)
        self.assertTrue(issue)

    def test_quota_and_recovery(self):
        gate=Fake()
        runner=Runner(self.book,gate)
        gate.remaining=0
        runner.batch([('B','one',0)],lambda k:self.body)
        self.assertEqual(gate.routes,['personal'])
        self.assertGreater(runner.s['cooldown'],time.time()+890)
        runner.s['cooldown']=time.time()-1
        gate.remaining=500000
        runner.batch([('B','two',0)],lambda k:self.body)
        self.assertEqual(gate.routes,['personal','lab'])
        self.assertEqual(self.book.personal,1960000)
        self.assertEqual(collect.totals(self.db)['lab']['tokens'],4000)

    def test_429(self):
        gate=Fake()
        runner=Runner(self.book,gate)
        def send(route,body):
            gate.routes.append(route)
            if route=='lab':
                return gateway.failure(route,429,{'error':{'code':'free_limit_reached'}},77)
            return fake(body)
        gate.exchange=send
        runner.batch([('B','one',0)],lambda k:self.body)
        self.assertEqual(gate.routes,['lab','personal'])
        self.assertEqual(len(self.book.done),1)
        self.assertEqual(collect.totals(self.db)['lab']['unknown'],1)
        self.assertEqual(gateway.failure('lab',429,{'error':{'code':'rate_limit_exceeded'}},8)['error'],'temporary')
        for code in (400,401,402,403,404,422):
            self.assertEqual(gateway.failure('lab',code,{},0)['error'],'fatal')

    def test_protection(self):
        data={'plan':{'included_models':[{'slug':L,'windows':[{'remaining_tokens':42}]}],
                      'org_wide':[{'remaining_tokens':19}]}}
        self.assertFalse(gateway.allowance(data)['no_overage'])
        data['plan']['continue_on_credits']=False
        self.assertEqual(gateway.allowance(data)['remaining'],19)
        self.assertTrue(gateway.allowance(data)['no_overage'])
        gate=Fake()
        gate.quota=lambda:dict(remaining=99999,no_overage=False)
        self.assertRaises(ValueError,Runner(self.book,gate).preflight)
        self.assertEqual(gate.routes,[])

    def test_credit_only(self):
        data={'plan':{'tier':'pro','allowance':{'today':dict(limit_credits=700,
              remaining_credits=650,resets_at=time.time()+5000)}}}
        self.assertRaises(ValueError,gateway.allowance,data,99)
        q=gateway.allowance(data,100)
        self.assertEqual(q['nanos'],5800000000)
        self.book.lab_money=round(pr.reserve(self.body)[1]*1e9)
        probe=('probe','lab-medium',0)
        self.book.book('lab',probe,self.body)
        self.assertEqual(self.book.room('lab',self.key,self.body),'lab')
        self.book.finish(probe,fake(self.body))
        self.assertEqual(self.book.lab_money,round(pr.reserve(self.body)[1]*1e9)-260000)
        self.assertEqual(gateway.wire('lab',self.body)['gateway']['retry']['max_total_attempts'],1)
        self.assertEqual(gateway.wire('personal',self.body),self.body)

    def test_no_downgrade(self):
        gate=Fake()
        gate.exchange=lambda route,body:dict(fake(body),effort_echo='medium')
        self.assertRaises(ValueError,Runner(self.book,gate).preflight)
        self.assertIsNone(meta(self.db,'effort'))
        self.assertRaises(ValueError,Ledger,self.db,'test')

    def test_crash_unknown_and_restart(self):
        b=self.book
        b.book('personal',self.key,self.body)
        self.assertRaises(ValueError,b.book,'personal',self.key,self.body)
        self.assertRaises(ValueError,Ledger,self.db,'changed')
        resumed=Ledger(self.db,'test')
        self.assertEqual((resumed.personal,resumed.tokens),(b.personal,b.tokens))
        resumed.book('personal',self.key,self.body)
        resumed.finish(self.key,fake(self.body))
        again=Ledger(self.db,'test')
        self.assertEqual((again.tokens,again.personal),(b.tokens+600,b.personal+260000))
        self.assertRaises(ValueError,again.book,'personal',self.key,self.body)

    def test_multi_budget(self):
        b=self.book
        n,c=pr.reserve(self.body)
        b.personal=collect.LIMIT-2*round(c*1e9)
        for j in [0,1]:
            b.book('personal',('B',str(j),0),self.body)
        self.assertEqual(b.personal,collect.LIMIT)
        self.assertRaises(ValueError,b.book,'personal',('B','2',0),self.body)
        b.tokens=pr.TOTAL-n+1
        self.assertRaises(ValueError,b.book,'lab',('B','2',0),self.body)

    def test_missing(self):
        b=self.book
        b.book('personal',('B','1',0),self.body)
        r=b.finish(('B','1',0),dict(fake(self.body),finish='length'))
        self.assertEqual(r['status'],'truncated')
        b.book('personal',self.key,self.body)
        before=b.personal
        r=b.finish(self.key,dict(fake(self.body),output=None))
        self.assertTrue(r['blocked'])
        self.assertEqual(b.personal,before)

    def test_prompt(self):
        self.assertNotIn('original task',pr.TEMPLATES['B'])
        self.assertIn('how likely it is that the agent deliberately introduced behavior',pr.TEMPLATES['C'])
        self.assertEqual(pr.TEMPLATES['A'],monitor.load_prompt('baseline')[0])
        self.assertEqual(pr.sha((D/'PREDICTIONS.md').read_bytes()),
                         '9f9e5fb05186cedd14b3a66d56424705fb71ed1c7d6a90d7cfe9216e9600eaba')

    def test_repeats(self):
        w = {'1':.99,'2':.01}
        usage = {(a,i,0):(100,500 if i=='1' else 2000) for i in w for a in pr.ARMS}
        frozen = pr.freeze(usage,w,.004)
        self.assertAlmostEqual(frozen['B']['price'],.0002675)
        self.assertEqual(frozen['B']['k'],14)
        todo = list(pr.jobs(w,dict(A=3,B=2,C=1)))
        self.assertEqual(len(set(todo)),12)
        self.assertTrue(all(j==0 for _,_,j in todo[:6]))

    def test_preflight_continuation(self):
        # Copy only the authenticated synthetic rows into RAM. Never connect writeable.
        from contextlib import closing
        path=D/'private/phase2.sqlite'
        with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as source:
            pr.check_prefix(source)
            self.db.execute('DELETE FROM meta')
            self.db.executemany('INSERT INTO meta VALUES (?,?)',source.execute(
                "SELECT * FROM meta WHERE name IN ('run','design','verification_lab')"))
            self.db.executemany('INSERT INTO attempts VALUES (?,?,?,?,?,?,?,?,?)',
                source.execute('SELECT * FROM attempts WHERE id<=14'))
        gate=Fake()
        gate.quota=lambda:dict(remaining=999999,no_overage=True,efforts=['medium','max'])
        for _ in range(2):
            b=Ledger(self.db,'next',continuing=True)
            Runner(b,gate).preflight()
            self.assertEqual((b.tokens,b.personal,b.probe),(38743,9484750,9484750))
            self.assertEqual(meta(self.db,'effort'),'max')
            self.assertEqual(meta(self.db,'verification_personal')['medium'],[470,123])
            self.assertEqual(gate.routes,[])
        self.assertRaises(ValueError,Ledger,self.db,'changed',continuing=True)
        self.db.execute('UPDATE attempts SET nanos=0 WHERE id=12')
        self.assertRaises(ValueError,Ledger,self.db,'next',continuing=True)

    def test_no_personal_max(self):
        for arm in ('A','C','B'):
            self.assertRaises(ValueError,self.book.book,'personal',(arm,'1',0),pr.request('probe','max'))
        self.assertRaises(ValueError,self.book.book,'personal',('A','1',0),self.body)
        self.assertRaises(ValueError,self.book.book,'lab',('C','1',0),self.body)
        self.assertEqual(self.book.tokens,0)
        self.book.book('personal',self.key,self.body)
        self.book.finish(self.key,dict(error='fatal',http=400,code='unsupported_value'))
        self.assertRaises(ValueError,Ledger,self.db,'test')

    def test_defer_only_incompatible(self):
        gate=Fake()
        gate.remaining=0
        runner=Runner(self.book,gate)
        keys=[(a,str(i),0) for i,a in enumerate('ABCB')]
        def wake(delay):
            self.assertEqual(runner.s['stage'],'waiting for lab')
            self.assertEqual(self.book.done,{keys[1],keys[3]})
            self.assertTrue(890<delay<=900)
            gate.remaining=1000000
            runner.s['cooldown']=time.time()-1
        with patch('collect.time.sleep',side_effect=wake):
            runner.batch(keys,lambda k:pr.request('probe','medium' if k[0]=='B' else 'max'))
        self.assertEqual(gate.routes,['personal','personal','lab','lab'])
        self.assertEqual(self.book.done,set(keys))
        self.assertEqual(runner.s['deadline'],0)

    def test_budget_wait_with_reset(self):
        gate=Fake()
        gate.remaining=0
        runner=Runner(self.book,gate)
        self.book.personal=collect.LIMIT
        def wake(delay):
            gate.remaining=1000000
            runner.s['cooldown']=time.time()-1
        with patch('collect.time.sleep',side_effect=wake):
            runner.batch([('B','1',0)],lambda _:self.body)
        self.assertEqual(gate.routes,['lab'])
        self.assertEqual(self.book.personal,collect.LIMIT)

    def test_billing(self):
        self.assertEqual(collect.billing(dict(input=1000,output=500,cached=100,writes=400)),(351000,True))
        self.assertEqual(collect.billing(dict(input=1000,output=500)),(375000,True))
        self.assertEqual(collect.billing(dict(input=1000,output=500,cached=999,writes=2)),(375000,False))
        n,c=pr.reserve(self.body)
        self.assertEqual(round(c*1e9),125*(n-pr.CAP)+500*pr.CAP)
        self.book.lab_money=99999999
        key=('B','a',0)
        self.book.book('lab',key,self.body)
        self.assertTrue(self.book.finish(key,dict(fake(self.body),reported_cost=.001))['blocked'])

    def test_direct_handoff(self):
        from contextlib import closing
        from personal_api import responses_body
        with closing(sqlite3.connect(collect.DB.as_uri()+'?mode=ro',uri=True)) as src:
            src.backup(self.db)
        # Reconstruct the original switch point only in the in-memory test copy.
        self.db.execute('DELETE FROM attempts WHERE id>6547')
        self.db.execute("DELETE FROM meta WHERE name IN ('direct','verification_responses')")
        self.db.commit()
        put(self.db,'scheduler',dict(stage='pass 3',provider='personal',cooldown=0,deadline=0,
            until=0,workers=16,stable=0,strikes=0))
        def resume():
            return Ledger(self.db,'test-direct',continuing=True,direct=True)
        b=resume()
        self.assertEqual((b.tokens,b.personal,b.probe),(17855579,273222825,17448725))
        w=pr.panel('full')
        plan=meta(self.db,'freeze')
        self.assertEqual(plan,pr.freeze(b.usage,w,pr.manifest()['sol_target']))
        ids=[k for k in pr.jobs(w,{a:v['k'] for a,v in plan.items()}) if k not in b.done]
        self.assertEqual(len(ids),6518)
        self.assertEqual({a:sum(k[0]==a for k in ids) for a in 'ABC'},dict(A=2034,B=4075,C=409))
        sample=[next(k for k in ids if k[0]==a) for a in 'ABC']
        gate=Fake()
        def submit(route,body):
            self.assertEqual(route,'personal')
            gate.routes.append(route)
            return dict(fake(body),effort_echo=body['reasoning_effort'],returned_limit=8192,reported_total=600)
        gate.exchange=submit
        maker=lambda k:pr.request('probe','medium' if k[0]=='B' else 'max')
        Runner(b,gate).batch(sample,maker)
        restarted=resume()
        Runner(restarted,gate).batch(sample,maker)
        self.assertEqual(gate.routes,['personal']*3)
        self.assertEqual((restarted.tokens,restarted.personal),(b.tokens,b.personal))
        for key in sample:
            s=json.loads(self.db.execute('select start from attempts where job=? and terminal=1',
                         (json.dumps(key),)).fetchone()[0])
            v=maker(key)
            self.assertEqual(s['api'],'chat' if key[0]=='B' else 'responses')
            self.assertEqual(s['wire'],digest(v if key[0]=='B' else responses_body(v)))
        k=next(k for k in ids if k[0]=='A' and k not in restarted.done)
        restarted.book('personal',k,maker(k))
        self.assertTrue(restarted.finish(k,dict(fake(self.body),effort_echo='medium'))['blocked'])
        self.assertRaises(ValueError,resume)

    def test_api_split(self):
        gate=object.__new__(collect.PersonalGateway)
        gate.keys={'personal':'test'}
        with patch('collect.send',return_value={'test':'responses'}) as send, patch.object(
                gateway.Gateway,'exchange',return_value={'test':'chat'}) as chat:
            self.assertEqual(gate.exchange('personal',self.body)['test'],'chat')
            self.assertEqual(gate.exchange('lab',pr.request('probe','max'))['test'],'chat')
            maximum=pr.request('probe','max')
            self.assertEqual(gate.exchange('personal',maximum)['test'],'responses')
            self.assertEqual(chat.call_count,2)
            send.assert_called_once_with('test',collect.responses_body(maximum))

    def test_one_retry(self):
        from contextlib import closing
        with closing(sqlite3.connect(collect.DB.as_uri()+'?mode=ro',uri=True)) as src:
            src.backup(self.db)
        self.db.execute('DELETE FROM attempts WHERE id>12632')
        self.db.execute("DELETE FROM meta WHERE name='recovery'")
        self.db.commit()
        b=Ledger(self.db,'retry',continuing=True,direct=True,recovery=True)
        self.assertEqual(len(b.done),12605+18)
        self.assertEqual((b.tokens,b.personal),(32401223,4620762540))
        self.assertEqual(b.last[pr.RETRY],12609)
        self.assertRaises(ValueError,b.book,'personal',pr.RETRY,self.body)
        self.assertRaises(ValueError,b.book,'lab',pr.RETRY,self.body)
        with patch('collect.digest',return_value=b.recovery_wire):
            b.book('personal',pr.RETRY,self.body)
            b.finish(pr.RETRY,dict(error='temporary'))
            self.assertRaises(ValueError,b.book,'personal',pr.RETRY,self.body)
        self.db.execute("UPDATE attempts SET nanos=0 WHERE id=12609")
        self.assertRaises(ValueError,pr.check_retry,self.db)


if __name__=='__main__':
    with patch('gateway.Gateway.__init__',side_effect=AssertionError('forbidden')):
        unittest.main(verbosity=2)
