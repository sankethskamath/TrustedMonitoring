"""Regenerate the offline shareable analysis with all socket operations disabled."""
import sys
from verify_release import replicate  # installs network block before project imports
from contextlib import closing
from hashlib import sha256
import sqlite3

import diagnostics
import evidence
import extra_checks
import figures
import route_checks
import sensitivity
import summarize
import supplement
from summarize import D,PRIVATE,PUBLIC


def reproduce():
    replicate()
    summarize.main()
    with closing(sqlite3.connect((PRIVATE/'phase2.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        summarize.validate(db)
        data=diagnostics.load(db)
    diagnostics.forensic(data)
    diagnostics.sensitivity(data)
    sensitivity.routes(data)
    sensitivity.policies(data)
    extra_checks.run()
    route_checks.compare(data)
    evidence.join()
    supplement.prepare()
    supplement.compare()
    figures.cost()
    figures.queue()
    figures.recovery()
    products=sorted(p for p in PUBLIC.iterdir() if p.suffix in ('.csv','.svg','.json'))
    manual=[D/'tables'/p for p in ['coding.csv','defects.csv','supplement_coding.csv']]
    lines=[f'{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(D)}\n' for p in manual+products]
    (PUBLIC/'checksums.sha256').write_text(''.join(lines))
    print('Verified frozen outputs. Regenerated',len(products),'public tables, charts and manifest.')


if __name__=='__main__':
    if not __debug__:
        sys.exit('Assertions are required for replication')
    reproduce()
