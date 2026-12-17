"""Matched small-budget nonlinear sensitivity and mixed-dataset federation."""
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
from scipy.special import expit
from threadpoolctl import threadpool_limits
from l13_07_models import OUT,arrays,split
from l13_04_factorial import COST,ledger,calibrate,evaluate,reports,SEEDS

def hidden(x,w):
    return np.tanh(x@w[:-1])

def logit(x,w):
    return hidden(x,w)@w[-1]

def train_mlp(pools,rng):
    # One vector of eight hidden bias terms is encoded via the input intercept.
    start=rng.normal(0,.15,(pools[0][0].shape[1]+1,8))
    W=np.tile(start,(3,4,1,1))
    for rnd in range(30):
        for j,(x,y) in enumerate(pools):
            anchor=W[2,j].copy()
            for _ in range(3):
                idx=rng.integers(len(x),size=256)
                a=x[idx]
                for method in range(3):
                    w=W[method,j]
                    h=hidden(a,w)
                    err=(expit(h@w[-1])-y[idx])/len(a)
                    grad=np.vstack([a.T@((1-h*h)*err[:,None]*w[-1]),err@h])
                    if method==2:
                        grad+=.1*(w-anchor)
                    w-=.25*grad
        W[1:]=W[1:].mean(axis=1,keepdims=True)
    return W

def trial(args):
    seed,mode=args
    A,B=arrays("A"),arrays("B")
    rng=np.random.default_rng(seed+51000)
    _,ids=split(A,seed)
    parts=[(A,s) for s in ids]
    if mode=="mixed":
        # Grouped CIC split, then allocate rows uniformly to two additional-domain clients.
        _,inv=np.unique(B[2],return_inverse=True)
        st=rng.choice(4,inv.max()+1,p=[.55,.15,.1,.2])[inv]
        cid=rng.integers(2,size=len(st))
        for j in range(2):
            parts[2+j]=(B,[np.flatnonzero((cid==j)&(st==t)) for t in range(4)])
    W=train_mlp([(d[0][s[0]],d[1][s[0]]) for d,s in parts],rng)
    preds=[]
    sources=[]
    for j,(d,(_,ca,h,te)) in enumerate(parts):
        x,y,_,k=d
        assert len(np.unique(y[ca]))==2
        prob=[]
        for w in W[:,j]:
            m=calibrate(logit(x[ca],w)[:,None],y[ca],np.ones(1))
            prob.append(m(logit(x[te],w)[:,None]))
            if len(prob)==1:
                p=m(logit(x[h],w)[:,None])
                sources.append((*ledger(k[h],p),max(.05,1-4*np.mean((p-y[h])**2))))
        preds.append(prob)
    rows=[]
    for j,(d,(_,ca,h,te)) in enumerate(parts):
        y=d[1][te]
        e,_=reports(d[3][te],sources,j,rng)
        v,w=e["full"]
        delays=(np.where(rng.random(len(y))<.05,3.,1.),np.where(rng.random(len(y))<.2,15.,5.))
        for model,p in zip(["local","fedavg","prox"],preds[j]):
            for share,z in enumerate((p,(p+v)/(1+w))):
                rows.append(dict(seed=seed,mode=mode,client=j,domain="CIC" if d is B else "UNSW",
                   model=model,share=share,n=len(y),rate=y.mean(),**evaluate(y,z,COST[j],delays)))
    return rows

if __name__=="__main__":
    rows=[]
    with threadpool_limits(limits=1),ThreadPoolExecutor(3) as pool:
        for r in pool.map(trial,[(s,m) for s in SEEDS for m in ("source","mixed")]):
            rows.extend(r)
            print(len(rows),flush=True)
    d=pd.DataFrame(rows)
    d.to_csv(OUT/"mlp.csv",index=False)
    print(d.groupby(["mode","domain","model","share"]).loss.mean())
