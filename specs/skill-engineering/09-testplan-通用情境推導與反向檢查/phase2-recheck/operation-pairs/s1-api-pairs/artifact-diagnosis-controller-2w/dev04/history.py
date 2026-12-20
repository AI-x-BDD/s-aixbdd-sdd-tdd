import runpy,sys
from bridge import *
import gate_tests
jobs=[['tests/mechanical.py','a01'],['tests/regress.py','b01'],['tests/transport.py','sim01'],
      ['tests/checkpoints.py','cut01','sim01'],['tests/correctness.py'],['batch_checks.py','batch'],
      ['negatives.py','fault'],['stress.py','stress'],['offline.py','final']]
def run():
    gate_tests.test(HERE/'evidence')
    for argv in jobs:
        sys.argv=argv.copy()
        runpy.run_path(str(HERE/argv[0]),run_name='__main__')
