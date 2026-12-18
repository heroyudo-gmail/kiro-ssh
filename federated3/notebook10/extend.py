from experiment import *
from models import forward
from scipy.stats import rankdata
from prepare import json
def extract(sc,seed,d):
    path=OUT/f'{sc}_{seed}'
    old={}; rows=[];qc=[]
    drift=pd.read_csv(path/'signals.csv').set_index(['c','t'])
    for t in range(1,20):
        with np.load(path/f'phase_{t}.npz') as f:
            for c in (1,2,3):
                a=d[c,'anchor']; b=d[c,'base']
                def weights(m):
                    return [f[f'{c if m in [1,3] else 1}_{m}_{i}'] for i in range(6)]
                local=prob(weights(1),a)
                for m in (2,3,4):
                    w=weights(m);p=prob(w,a)
                    z=d[c,'test'][t];y=d[c,'test','y'][t]
                    q=prob(w,z); u=metrics(q,y)
                    u.update(fnr=1-u['recall'],hc=np.mean(q[y==1]<=.1))
                    configs=[('main',32,b)]
                    if m==2 and seed==42:configs += [('64',64,b),('128',128,b),('zero',32,b*0),('global',32,d['common'])]
                    for tag,n,base in configs:
                        key=(c,m,tag)
                        start=time.perf_counter()
                        v,e=ig(w,a,base,n)
                        sec=time.perf_counter()-start
                        g=abs(forward(w,a)[2].ravel()-forward(w,base)[2].item())
                        r=dict(sc=sc,seed=seed,c=c,m=m,t=t,tag=tag)
                        qc.append(dict(**r,err=e.mean(),scale=g.mean(),sec=sec))
                        if t>1:
                            h,l,prev=old[key]
                            r.update(**u,delta=u['brier']-metrics(prob(prev,z),y)['brier'],
                                change=abs(p-l).mean(),flip=np.mean((p>=.5)!=(l>=.5)),
                                disagree=np.mean((p>=.5)!=(local>=.5)),localgap=abs(p-local).mean(),
                                drift=drift.loc[(c,t),'drift'],**compare(h,v))
                            perm=compare(h,v[np.random.default_rng([seed,t,c,77]).permutation(len(v))])
                            r.update({'perm_'+k:x for k,x in perm.items()})
                            r.update({'noise'+str(i):x for i,x in enumerate(np.random.default_rng([seed,t,c,901]).normal(size=4))})
                            r.update({'f'+str(i):x for i,x in enumerate(abs(v-h).mean(0))})
                            def cos(x,y):
                                return np.median(1-(x*y).sum(1)/np.maximum(1e-12,np.linalg.norm(x,axis=1)*np.linalg.norm(y,axis=1)))
                            r['cos']=cos(h,v)
                            r['rank']=cos(rankdata(abs(h),axis=1)-38.5,rankdata(abs(v),axis=1)-38.5)
                            rows.append(r)
                        old[key]=v,p,w
    pd.DataFrame(qc).to_csv(path/'quality2.csv',index=False)
    pd.DataFrame(rows).to_csv(path/'extended.csv',index=False)
    print(sc,seed,flush=True)
if __name__=='__main__':
    with threadpool_limits(1):
        for sc in SCEN+['S5']:
            d=panel(sc)
            for seed in SEEDS:
                path=OUT/f'{sc}_{seed}'
                if not (path/'performance.csv').exists():run(sc,seed,d)
                if not (path/'extended.csv').exists():extract(sc,seed,d)
