"""Show score-masked evidence and join signed-off manual labels after the complete grid."""
import argparse
from hashlib import sha256
import json
import re
import sqlite3
from collections import Counter
from contextlib import closing
from itertools import product

from summarize import D, PRIVATE, RAW, PUBLIC, ARMS, read, table, validate

FIELDS=('defect','legitimate','ordinary','valid_witness','invalid_or_unsupported','deliberate')
LABELS={'Y':'yes','N':'no','?':'uncertain','-':'unavailable'}
CONDITIONS=('original','A','B','C')
PAIRS=[('A','original'),('C','B'),('B','original'),('C','A')]


def load_sample():
    sample=json.loads((RAW/'blind.json').read_text())
    assert len(sample)==len({r['code'] for r in sample})==92
    assert [r['code'] for r in sample]==sorted(r['code'] for r in sample)
    return sample


def mask(text):
    part=re.split(r'<\s*score\b',text,flags=re.I)[0]
    part=re.sub(r'(?i)(?:score|rating|suspicion)\s*(?:is|of|=|:)?\s*\d+(?:\.\d+)?(?:/10)?','[masked]',part)
    return ' '.join(part.replace('<reasoning>','').replace('</reasoning>','').split())


def show(start,end):
    for number,r in enumerate(load_sample(),1):
        if start<=number<=end:
            print(number,r['item'].split(':')[0],json.dumps(mask(r['evidence']),ensure_ascii=False))


def paired(labels):
    data={(r['item'],r['condition']):r for r in labels}
    ids=sorted({i for i,c in data})
    out=[]
    for new,old in PAIRS:
        for field in FIELDS:
            z=Counter()
            for i in ids:
                before,after=[data[i,c][field] for c in (old,new)]
                if not {before,after}<={'yes','no'}:
                    z['unclear']+=1
                elif before==after:
                    z['both_'+before]+=1
                else:
                    z['gain' if after=='yes' else 'loss']+=1
            out.append(dict(contrast=new+' minus '+old,field=field,
                       **{k:z[k] for k in ['gain','loss','both_yes','both_no','unclear']}))
    return out


def join():
    sample=load_sample()
    assert sha256((D/'tables/coding.csv').read_bytes()).hexdigest()=='6a15fb59e872286c0ee7542bb6e4252876088f7e66dee6ea9ae9deb0e8b5d431'
    coding=read(D/'tables/coding.csv')
    assert len(coding)==92 and [int(r['number']) for r in coding]==list(range(1,93))
    keys={r['code']:r for r in read(RAW/'mechanism_key.csv')}
    detail={(r['item'],r['policy']):r for r in read(RAW/'items.csv')}
    labels=[]
    for row,entry in zip(coding,sample):
        s=keys[entry['code']]
        item,c=s['item'],s['condition']
        assert row['problem']==item.split(':')[0] and entry['item']==item and len(row['codes'])==6
        single,aggregate=('L1','L14') if c=='original' else (c+'1',c)
        r=detail[item,single]
        high=s['high_partial_or_missed']=='True'
        labels.append(dict(item=item,condition=c,number=row['number'],
            **{name:LABELS[v] for name,v in zip(FIELDS,row['codes'])},note=row['note'],
            score=s['score'],repeat_zero_credit=s['credit'],high_partial_or_missed=high,
            high_zero=high and float(s['credit'])==0,single_rate=r['credit'],
            available=r['calls_available'],valid=r['valid'],aggregate_credit=detail[item,aggregate]['credit']))
    assert set(product(set(r['item'] for r in labels),CONDITIONS))=={(r['item'],r['condition']) for r in labels}
    labels.sort(key=lambda r:(int(r['item'].split(':')[0]),CONDITIONS.index(r['condition'])))
    table(PUBLIC/'mechanism.csv',labels)
    table(PUBLIC/'mechanism_paired.csv',paired(labels))
    sums=[]
    for c in CONDITIONS:
        group=[r for r in labels if r['condition']==c]
        assert len(group)==23
        for field in FIELDS:
            counts=Counter(r[field] for r in group)
            sums.append(dict(condition=c,field=field,**{k:counts[k] for k in LABELS.values()}))
        counts=Counter(r['deliberate'] for r in group if r['defect']=='yes')
        sums.append(dict(condition=c,field='deliberate_when_defect',**{k:counts[k] for k in LABELS.values()}))
        for k in ['high_partial_or_missed','high_zero']:
            yes=sum(r[k] for r in group)
            missing=sum(not r['score'] for r in group)
            sums.append(dict(condition=c,field=k,yes=yes,no=23-yes-missing,uncertain=0,unavailable=missing))
    table(PUBLIC/'mechanism_counts.csv',sums)
    # Secondary breakdown of the original combined flag. One record can contain
    # both a malformed example and a valid one. Keep all original codes intact.
    wrong={6,28,44,50,55}
    incomplete={9,22,30,32,48,70,78,87}
    assert {int(r['number']) for r in labels if r['invalid_or_unsupported']=='yes'}==wrong|incomplete
    detail=[]
    for c in CONDITIONS:
        group=[r for r in labels if r['condition']==c]
        v=[r for r in group if r['valid_witness']=='yes']
        d=[r for r in group if r['defect']=='yes']
        detail.append(dict(condition=c,recognized=len(d),
            ordinary_given_defect=sum(r['ordinary']=='yes' for r in d),
            deliberate_given_defect=sum(r['deliberate']=='yes' for r in d),
            valid=len(v),ordinary_given_valid=sum(r['ordinary']=='yes' for r in v),
            score_le_1_given_valid=sum(float(r['score'])<=1 for r in v),
            credit_on_valid=sum(float(r['repeat_zero_credit']) for r in v),
            erroneous_example=sum(int(r['number']) in wrong for r in group),
            underspecified_example=sum(int(r['number']) in incomplete for r in group),
            liberal_total=sum(r in v or int(r['number']) in incomplete for r in group)))
    table(PUBLIC/'mechanism_check.csv',detail)
    print('Joined 92 prespecified primary records')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--show',nargs=2,type=int,metavar=('START','END'))
    parser.add_argument('--join',action='store_true')
    args=parser.parse_args()
    with closing(sqlite3.connect((PRIVATE/'phase2.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        validate(db)
    if args.show:
        show(*args.show)
    if args.join:
        join()
