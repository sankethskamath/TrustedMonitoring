import sys
sys.path.insert(0,'.')
import api_check_test as a, test_offline as b
import runpy,unittest
runpy.run_path('protocol.py',run_name='__main__')
suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromModule(m) for m in (a,b))
with b.patch('gateway.Gateway.__init__',side_effect=AssertionError('forbidden')):
    result=unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not result.wasSuccessful())
