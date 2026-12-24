"""Exact ID resampling with recalculated top quota, using multiplicities."""
from p03_fit import SCEN,SEEDS,CACHE,DATA,OUT,np,pd
def run():
    results=[]
    metrics=pd.read_csv(OUT/'metrics.csv').query('budget==10')
    pairs=[(8,6),(7,5),(2,1),(3,1),(4,1),(10,1)]
    for (src,tgt),s in SCEN.items():
        y=np.load(DATA/f'{tgt}test.npz')['y']
        n=len(y);k=n//10
        orders={}
        for seed in SEEDS:
            with np.load(CACHE/f'{s}_{seed}.npz') as z:
                err=((z['p']>=.5)!=y).astype('int32')
                for j in set(sum(([a,b] for a,b in pairs),[])):
                    rank=z['ranks'][j]
                    if rank.min()<0:continue
                    order=np.argsort(rank)
                    orders[seed,j]=(order,err[order])
        rng=np.random.default_rng(2026)
        draws=[]
        for start in range(0,2000,50):
            sample=rng.integers(n,size=(50,n),dtype='int32')
            counts=np.bincount((sample+np.arange(50)[:,None]*n).ravel(),minlength=n*50).reshape(50,n).astype('int32')
            if not start:counts=np.vstack([np.ones(n,dtype='int32'),counts])
            captured={}
            for key,(order,e) in orders.items():
                length=k+500
                w=counts[:,order[:length]]
                if w.sum(1).min()<k:
                    w=counts[:,order];length=n
                upto=np.cumsum(w,1,dtype='int32')
                used=np.clip(k-upto+w,0,w)
                assert (used.sum(1)==k).all()
                captured[key]=used@e[:length]
            draws.append(np.stack([np.mean([captured[sd,b]-captured[sd,a] for sd in SEEDS if (sd,a) in captured],0)/(n-k) for a,b in pairs]))
        for (a,b),values in zip(pairs,np.hstack(draws)):
            block=metrics[metrics.s==s].pivot(index='seed',columns='policy',values='risk')
            dif=block[f'P{a}']-block[f'P{b}']
            assert np.isclose(dif.mean(),values[0])
            results.append([s,f'P{a}-P{b}',dif.count(),dif.mean(),dif.std(),*np.quantile(values[1:],[.025,.975])])
        print(s,flush=True)
    pd.DataFrame(results,columns='s contrast seeds delta sd low high'.split()).to_csv(OUT/'bootstrap.csv',index=False)
if __name__=='__main__':run()
