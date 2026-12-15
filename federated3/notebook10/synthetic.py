from queue10 import *
from functools import partial
replay=partial(replay,fixed=True)
if __name__=='__main__':
    rows=[]
    for seed in range(30):
        args=simulate(seed)
        for k in [1,2,5,10]:
            for p in range(7):rows.append(dict(seed=seed,**replay(*args,p,k)))
        for cost in [.1,.5,1]:
            for p in [3,4,5]:rows.append(dict(seed=seed,**replay(*args,p,5,cost=cost)))
        for lam in [0,.25,.5]:rows.append(dict(seed=seed,**replay(*args,5,lam=lam)))
        assert rows[-3]['hits']==rows[-40+14+4]['hits']
        assert len({r['candidates'] for r in rows[-40:] if r['policy']>=2})==1
    x=pd.DataFrame(rows)
    x.to_csv(out/'synthetic.csv',index=False)
    z=x[(x.cost==0)&(x.lam==1)]
    print(z.groupby(['k','policy']).priority.mean().unstack().round(4))
    print(z[z.k==5].groupby('policy')[['hits','coverage','duplicates','mixed']].mean())
