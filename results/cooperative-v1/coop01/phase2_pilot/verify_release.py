"""Offline validation. Rebuild frozen tables in a disposable location and compare."""
import sys

def offline(event,args):
    if event.startswith("socket."):
        raise PermissionError("offline replication")

sys.addaudithook(offline)
from contextlib import closing
from tempfile import TemporaryDirectory
import sqlite3
from pathlib import Path
import analyze
from summarize import PRIVATE, RAW

DIGEST='4fa0154fa59660b2739293c084e540695f2447cefa27a3d57a905957581c42a8'


def replicate():
    spec=analyze.validate(DIGEST)
    with TemporaryDirectory(dir=PRIVATE) as folder:
        with closing(sqlite3.connect((PRIVATE/'phase2.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
            db.execute('pragma mmap_size=134217728')
            db.execute('begin')
            analyze.analyze(db,spec,*analyze.audit()[:3],Path(folder))
        files=list(Path(folder).iterdir())
        assert len(files)>=12
        for p in files:
            assert p.read_bytes()==(RAW/p.name).read_bytes(),p.name
        print('Verified',len(files),'frozen products byte for byte')


if __name__=='__main__':
    replicate()
