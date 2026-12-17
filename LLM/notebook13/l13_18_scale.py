"""Sensitivity to actual number of simulated recipients, fixed data budget."""
from concurrent.futures import ThreadPoolExecutor
from threadpoolctl import threadpool_limits
from scipy.special import expit
from l13_15_certify import OUT,draw_delta,upper
from l13_07_models import arrays
from l13_04_factorial import calibrate,ledger,COST
from l13_08_recipient import action,cell,learn
import pandas as pd
import numpy as np

def simulate(args):
    seed,N=args
    X,Y,H,K=arrays("A")
    r=np.random.default_rng(seed)
    _,inv=np.unique(H,return_inverse=True)
    stage=r.choice(4,inv.max()+1,p=[.55,.15,.1,.2])[inv]
    band=np.digitize(X[:,1],[.2,.55,.9])
    group=np.where(r.random(len(Y))<.6,band,r.integers(4,size=len(Y)))
    peer=group+4*r.integers(N//4,size=len(Y))
    ids=[[np.flatnonzero((peer==j)&(stage==t)) for t in range(4)] for j in range(N)]
    pools=[(X[s[0]],Y[s[0]]) for s in ids]
    local=np.zeros((N,18))
    fed=local.copy()
    for _ in range(30):
        for j,(x,y) in enumerate(pools):
            w=np.stack([local[j],fed[j]],axis=1)
            for _ in range(3):
                w-=.6*(x.T@(expit(x@w)-y[:,None])/len(y)+.001*w)
            local[j],fed[j]=w.T
        fed[:]=np.average(fed,axis=0,weights=[len(y) for x,y in pools])
    catalog=[]
    models=[]
    for j,(_,ca,h,te) in enumerate(ids):
        p=calibrate(X[ca],Y[ca],local[j])(X[h])
        catalog.append((*ledger(K[h],p),max(.05,1-4*np.mean((Y[h]-p)**2))))
        models.append(calibrate(X[ca],Y[ca],fed[j]))
    data=[]
    for j,(_,_,h,te) in enumerate(ids):
        c=COST[j%4]
        for i in [h,te]:
            q=models[j](X[i])
            den=np.ones(len(i))
            num=q.copy()
            for l,(s,n,rel) in enumerate(catalog):
                if l==j: continue
                key=K[i]
                w=rel*np.exp(-r.uniform(0,48,len(i))/24)*np.minimum(1,n[key]/50)*(n[key]>=5)
                num+=s[key]*w
                den+=w
            z=num/den
            if i is h:
                b=learn(q,z,c,Y[i],H[i])
            else:
                gains=(action(z,c)-action(q,c))*np.where(Y[i],4.5,-2*c*np.where(r.random(len(i))<.05,3.,1.))
                data.append((gains,gains*(b[cell(q,z,c)]>0)))
    results=[]
    for name,vals in zip(["F3","G0"],zip(*data)):
        d=np.array([draw_delta(v,r) for v in vals])
        harm=-d.min(axis=0)
        results.append(dict(seed=seed,K=N,policy=name,gain=np.mean([1000*v.mean() for v in vals]),
            change=np.mean([1000*(v!=0).mean() for v in vals]),rate=(harm>25).mean(),
            upper=upper((harm>25).sum(),2000),cvar=np.sort(harm)[-100:].mean()))
    return results

if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    with threadpool_limits(limits=1),ThreadPoolExecutor(3) as pool:
        rows=[]
        for block in pool.map(simulate,[(s,n) for s in range(1800,1810) for n in (4,8,16)]):
            rows.extend(block)
            print(len(rows),flush=True)
    df=pd.DataFrame(rows)
    df.to_csv(OUT/"scale.csv",index=False)
    print(df.groupby(["K","policy"]).mean().round(4))
