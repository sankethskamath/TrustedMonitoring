"""Run in a separate interpreter. Deny socket creation and DNS before project imports."""
import sys

def block_network(event,args):
    if event.startswith('socket.'):
        raise PermissionError('offline test process')

sys.addaudithook(block_network)
import csv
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
from collect import Ledger


def fake(body):
    return dict(text='<reasoning>synthetic</reasoning><score>0</score>',served=L,
                finish='stop',input=100,output=500,reasoning=400)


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
        w = pr.panel('panel')
        it = {i:SimpleNamespace(code='pass',task_description='toy') for i in w}
        def mock(body):
            return dict(fake(body),output=3900,reasoning=3600)
        book = Ledger(db,digest(spec),42_000_000,100,mock)
        collect.metadata(db,'design','panel')
        for stage in ['preflight','pass','collect','collect']:
            collect.run(book,stage,'high',w,it,spec['sol_target'])
        self.assertEqual(len(book.done),2+6*548)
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
        self.key = ('probe','high',0)
        self.body = pr.request('probe','high')

    def book(self,send=fake,quota=42000000,cap=1,**kw):
        return Ledger(self.db,'test',quota,cap,send,**kw)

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
            req = pr.request(a,'medium' if a=='B' else 'high',item)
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
        book = self.book()
        book.call(self.key,self.body)
        self.assertAlmostEqual(book.spent,(100*.1+500*.5)/1e6)
        self.assertEqual(book.left,42000000-600)
        self.assertRaises(ValueError,self.book,quota=42000001)
        self.assertRaises(ValueError,self.book,quota=0)
        self.assertRaises(ValueError,self.book,cap=float('nan'))
        for book in [self.book(cap=.001),self.book(quota=100)]:
            self.assertRaises(ValueError,book.call,('probe','medium',0),pr.request('probe','medium'))

    def test_no_repeat(self):
        sender = unittest.mock.Mock(side_effect=fake)
        first = self.book(sender)
        first.call(self.key,self.body)
        first.call(self.key,self.body)
        self.book(sender).call(self.key,self.body)
        self.assertEqual(sender.call_count,1)
        self.assertRaises(ValueError,Ledger,self.db,'changed',100,1,fake)

    def test_interrupted(self):
        sender = unittest.mock.Mock(side_effect=KeyboardInterrupt)
        self.assertRaises(KeyboardInterrupt,self.book(sender).call,self.key,self.body)
        self.assertRaises(ValueError,self.book)
        retry = self.book(retry=1)
        self.assertAlmostEqual(retry.spent,pr.reserve(self.body)[1])
        retry.call(self.key,self.body)
        self.assertEqual(len(self.book().done),1)

    def test_failure(self):
        sender = unittest.mock.Mock(return_value={'error':'HTTP 503'})
        book = self.book(sender)
        self.assertRaises(ValueError,book.call,self.key,self.body)
        self.assertRaises(ValueError,book.call,self.key,self.body)
        self.assertEqual(sender.call_count,1)
        self.assertRaises(ValueError,self.book)
        self.assertRaises(ValueError,self.book,unsupported=1)

    def test_no_downgrade(self):
        book = self.book(lambda b:dict(fake(b),effort_echo='medium'))
        self.assertRaises(ValueError,book.call,self.key,self.body)
        self.assertRaises(ValueError,self.book)

    def test_rejected_probe(self):
        sender = unittest.mock.Mock(return_value={'error':'HTTP 422'})
        probe = pr.request('probe','xhigh')
        self.assertRaises(ValueError,self.book(sender).call,('probe','xhigh',0),probe)
        self.assertRaises(ValueError,self.book)
        book = self.book(unsupported=1)
        self.assertRaises(ValueError,book.call,('probe','xhigh',0),probe)
        book.call(self.key,self.body)
        self.assertIn(self.key,self.book().done)

    def test_missing(self):
        book = self.book(lambda b:dict(fake(b),finish='length'))
        key = ('A','1',0)
        book.call(key,self.body)
        self.assertEqual(self.book().done[key]['status'],'truncated')
        unknown = self.book(lambda b:dict(fake(b),output=None))
        self.assertRaises(ValueError,unknown.call,self.key,self.body)
        self.assertRaises(ValueError,self.book)

    def test_repeats(self):
        w = {'1':.99,'2':.01}
        usage = {(a,i,0):(100,500 if i=='1' else 2000) for i in w for a in pr.ARMS}
        frozen = pr.freeze(usage,w,.004)
        self.assertAlmostEqual(frozen['B']['price'],.0002675)
        self.assertEqual(frozen['B']['k'],14)
        todo = list(pr.jobs(w,dict(A=3,B=2,C=1)))
        self.assertEqual(len(set(todo)),12)
        self.assertTrue(all(j==0 for _,_,j in todo[:6]))


if __name__=='__main__':
    with patch('collect.lab',side_effect=AssertionError('forbidden')):
        unittest.main(verbosity=2)
