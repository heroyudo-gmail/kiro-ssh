from factor import *
from scipy.stats import binomtest
def run():
    rows=[];pols=[8,9,18,19,20,21,22,10]
    for seed in range(30):
        b,truth=generate(seed,2,1);g,_=cluster(b,5)
        sev=sum(v[1]==3 for v in truth.values())
        for k in [2,5,10]:
            for c in [0,.1,.5,1]:
                for p in pols+([11,23,24,25] if k==5 else []):
                    r=evaluate(g,truth,p,c,k)
                    h=round((r['weighted']*(len(truth)+2*sev)-r['hit'])/2)
                    z={f'w{w}':(r['hit']+(w-1)*h)/(len(truth)+(w-1)*sev) for w in [1,3,5,10]}
                    assert 0<=h<=sev and np.isclose(z['w3'],r['weighted'])
                    rows.append(dict(seed=seed,k=k,**r,**z))
    return pd.DataFrame(rows)
def stats(d):
    r=d.query('policy not in [11,23,24,25]').groupby(['k','cost','policy'])[['coverage','weighted']].mean().reset_index()
    r['front']=False
    for _,g in r.groupby(['k','cost']):
        v=g[['coverage','weighted']].values
        r.loc[g.index,'front']=[not ((v>=x).all(1)&(v>x).any(1)).any() for x in v]
    r.to_csv(out/'front.csv',index=False)
    x=d.query('cost==.1 and k==5')
    assert x.groupby('policy').size().eq(30).all()
    rng=np.random.default_rng(2026)
    ix=rng.integers(30,size=(10000,30))
    signs=rng.choice([-1,1],(100000,30))
    tests=[]
    for p,q in [(10,8),(10,20),(20,8)]:
        for w in ([1,3,5,10] if q==8 and p==10 else [1,3]):
            a=x.pivot(index='seed',columns='policy',values=f'w{w}')
            delta=(a[p]-a[q]).values*100
            raw=(1+(abs((signs*delta).mean(1))>=abs(delta.mean())-1e-12).sum())/100001
            tests.append([p,q,w,delta.mean(),*np.quantile(delta[ix].mean(1),[.025,.975]),raw])
    v=pd.DataFrame(tests,columns='p q weight diff low high raw'.split())
    idx=v.raw.sort_values().index
    v.loc[idx,'holm']=np.minimum(1,np.maximum.accumulate(v.loc[idx,'raw'].values*np.arange(len(idx),0,-1)))
    v.to_csv(out/'holm.csv',index=False)
    print(v.round(5).to_string(index=False))
    print(x.groupby('policy')[['coverage','weighted','archived','delay']].mean().round(4))
    print(r[r.front].groupby(['k','cost']).policy.agg(list))
if __name__=='__main__':
    d=run()
    d.to_csv(out/'ablation.csv',index=False)
    stats(d)
