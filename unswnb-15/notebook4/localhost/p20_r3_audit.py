"""Verify paired replications and create the focused review tables."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from p17_r3_data import R, D, CACHE, digest
from p19_r3_policy import ALL, CASES, need
from p10_revision import wilson

def audit():
    a=pd.read_csv(R/'original.csv')
    alt=pd.read_csv(R/'within.csv')
    prev=pd.read_csv(D/'stage2/runs.csv')
    keys=['day','model','seed','budget']
    assert len(a)==210*len(CASES) and len(alt)==210
    for data in [a,alt]:
        assert not data.duplicated(keys+['method']).any()
        assert (data.labels<=180*data.budget).all()
        assert data[['tp','tn','fp','fn']].sum(axis=1).eq(18000).all()
        tn,fp,fn,tp=(data[k].astype(float) for k in ('tn','fp','fn','tp'))
        den=np.sqrt((tn+fn)*(tn+fp)*(tp+fn)*(tp+fp))
        assert np.allclose(data.mcc0,((tn*tp-fn*fp)/den).fillna(0))
        assert np.allclose(data.recall,tp/(tp+fn))
        assert np.allclose(data.fpr,fp/(fp+tn))
    def arm(data,m):
        return data[data.method==m].set_index(keys).sort_index()
    cols=['tn','fp','fn','tp','labels','updates','candidates']
    for new,old in [('P1','fixed'),('P2','full')]:
        pd.testing.assert_frame_equal(arm(a,new)[cols],arm(prev,old)[cols],check_dtype=False)
    p2,p3=arm(a,'P2'),arm(a,'P3')
    assert (p3.labels<=p2.labels).all() and not p3.impossible_requests.sum()
    pd.testing.assert_frame_equal(p2[cols[:4]],p3[cols[:4]])
    assert need([10,10],[35,10])==90 and need([0,1],[3,2])==10
    assert wilson(0,34)[1]>.1>=wilson(0,35)[1]
    for tag in ['original','within']:
        trace=pd.read_csv(R/(tag+'_trace.csv'))
        assert (trace.ready>=trace.t+250).all()
        assert not ((trace.method=='P3') & (trace.minimum>trace.left) & (trace.requested>0)).any()
    daily=prev.groupby(['budget','day','method']).mcc0.mean().unstack()
    dif=daily.full-daily.static
    loo=[dict(budget=b,excluded=k,delta=g.drop(k).mean() if k else g.mean())
         for b in (1,5) for g in [dif.loc[b]] for k in (0,*ALL)]
    pd.DataFrame(loo).to_csv(R/'lodo.csv',index=False)
    prof=pd.read_csv(R/'original_profile.csv')
    prof.drop(columns='seed').groupby(['day','model']).mean(numeric_only=True).to_csv(R/'profile.csv')
    combined=pd.concat([a,alt.assign(method='within')])
    summary=combined.groupby(['budget','method']).agg(mcc0=('mcc0','mean'),recall=('recall','mean'),
        fpr=('fpr','mean'),labels=('labels','mean'),impossible=('impossible_requests','sum'),
        stops=('stops','sum'),candidates=('candidates','sum'),updates=('updates','sum'))
    summary.to_csv(R/'summary.csv')
    cost=pd.read_csv(R/'cost.csv')
    assert len(cost)==600 and cost.ms.notna().eq(cost.eligible).all()
    original=pd.read_csv(D/'runs.csv')
    for act,base in [('target','refit'),('threshold','T5')]:
        v=arm(cost.rename(columns={'action':'method'}),act)
        assert np.allclose(v.mcc0[v.eligible],arm(original,base).mcc0[v.eligible])
    cost[cost.eligible].groupby(['model','action']).agg(n=('ms','size'),median_ms=('ms','median'),
        mcc0=('mcc0','mean')).to_csv(R/'timing.csv')
    files=list(Path(__file__).parent.glob('p*_r3_*.py'))+list(R.glob('*.csv'))+[R/'cpu.txt']
    files += [base/f'{day}.npz' for day in ALL for base in (CACHE,R/'cache')]
    files += [D/'stage2/runs.csv',D/'runs.csv',D.parent/'out_p3/c14.npz']
    (R/'manifest.json').write_text(json.dumps({str(p.relative_to(D.parent)):digest(p) for p in files},indent=2))
    print(summary.round(5).to_string())
    print('Paired checks OK')

if __name__=='__main__':
    audit()
