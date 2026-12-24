"""Check timing and budget invariants, then compare paired day means."""
import itertools
import pandas as pd
import numpy as np
from p15_stage2 import METHODS, ALL, ROOT, CACHE, SEEDS, replay, DELAY

def audit():
    r=pd.read_csv(ROOT/'runs.csv')
    e=pd.read_csv(ROOT/'events.csv')
    keys=['day','budget','model','seed','method']
    assert len(r)==len(ALL)*2*3*len(SEEDS)*len(METHODS) and not r.duplicated(keys).any()
    assert r[['tp','tn','fp','fn']].sum(axis=1).eq(18000).all()
    assert (r.labels<=180*r.budget).all()
    assert (e.ready>=e.request+DELAY).all()
    assert (e.ready<18000).all()
    assert r.set_index(keys).labels.sub(e.groupby(keys).requested.sum(),fill_value=0).eq(0).all()
    for day in ALL:
        with np.load(CACHE/f'{day}.npz') as a:
            end,y=a['end'],a['y']
        for _,g in e[e.day==day].groupby(keys):
            seen=set()
            u,v=[],[]
            last=0
            for row in g.itertuples():
                ids=list(map(int,row.ids.split()))
                assert row.request>=last and min(ids)>=row.request-1000 and max(ids)<row.request
                assert end[row.ready]>end[row.ready-1]
                assert len(set(ids))==row.requested and not seen.intersection(ids)
                seen.update(ids)
                u.extend(ids[::2])
                v.extend(ids[1::2])
                assert len(seen)==row.total and row.fit==len(u) and row.check==len(v)
                assert sum(y[u])==row.fit_pos and sum(y[v])==row.check_pos
                last=row.ready
                if row.action!='wait':
                    assert min(sum(y[u]),len(u)-sum(y[u]),sum(y[v]))>=10 and len(v)-sum(y[v])>=35
                    assert row.deploy==int(row.gate=='pass' or row.method=='no_gate')
                    u,v=[],[]
    days=r.groupby(['budget','day','method'])[['mcc0','recall','fpr','labels','updates']].mean()
    days.to_csv(ROOT/'daily.csv')
    res=[]
    signs=np.array(list(itertools.product((-1,1),repeat=len(ALL))))
    for pct in [1,5]:
        w=days.loc[pct].mcc0.unstack()
        for m in METHODS:
            if m=='full': continue
            diff=(w.full-w[m]).to_numpy()
            p=(np.abs(signs@diff)>=abs(diff.sum())-1e-12).mean()
            res.append(dict(budget=pct,comparison=m,delta=diff.mean(),median=np.median(diff),
                wins=(diff>1e-12).sum(),losses=(diff< -1e-12).sum(),p=p))
    a=pd.DataFrame(res).sort_values('p')
    a['holm']=np.minimum(1,(a.p*np.arange(len(a),0,-1)).cummax())
    a.sort_values(['budget','comparison']).to_csv(ROOT/'paired.csv',index=False)
    print(a.round(5).to_string(index=False))
    print(r.groupby(['budget','method']).agg(mcc=('mcc0','mean'),recall=('recall','mean'),
        fpr=('fpr','mean'),labels=('labels','mean'),updates=('updates','sum')).round(5))
    print('verified',len(r),len(e))

if __name__=='__main__':
    audit()
