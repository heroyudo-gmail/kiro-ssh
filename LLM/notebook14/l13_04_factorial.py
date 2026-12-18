"""Paired offline federation and historical peer evidence. No network, API or live actions."""
from pathlib import Path
import hashlib,json,platform
import numpy as np
import pandas as pd
import sklearn
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=HERE/"out_l13_04"
FILES=[ROOT/"unswnb-15/data"/f"UNSW_NB15_{k}-set.csv" for k in ("testing","training")]
FILES.append(ROOT/"Wednesday-14-02-2018_TrafficForML_CICFlowMeter.csv")
COST=[.5,1.,2.,4.]
SEEDS=range(1300,1320)


def load():
    cols=["dur","spkts","dpkts","sbytes","dbytes","label"]
    a=pd.concat([pd.read_csv(f,usecols=cols)[cols] for f in FILES[:2]],ignore_index=True)
    a.dur=np.rint(a.dur*1e6)
    b=pd.read_csv(FILES[2],usecols=[3,4,5,6,7,79])
    assert b.columns.tolist()==["Flow Duration","Tot Fwd Pkts","Tot Bwd Pkts","TotLen Fwd Pkts","TotLen Bwd Pkts","Label"]
    b.columns=cols
    b=b[b.dur>=0].copy()
    b.label=(b.label!="Benign").astype(int)
    def prep(d):
        x=d[cols[:-1]].to_numpy(np.int64)
        assert (x>=0).all()
        h=pd.util.hash_pandas_object(pd.DataFrame(x),index=False).to_numpy()
        z=np.log1p(x)/np.array([15,4,4,9,9])
        X=np.column_stack([np.ones(len(x)),z,z**2,(x==0)*1.,z[:,1]-z[:,2],z[:,3]-z[:,4]])
        key=np.minimum(7,np.floor(np.log2(1+x[:,1:3]))).astype(int)@np.array([8,1])
        key=key*4+np.digitize(x[:,0],[100,10000,1000000])
        return X,d.label.to_numpy(),h,key
    A=prep(a)
    B=prep(b)
    keep=~np.isin(B[2],A[2])
    return A,tuple(v[keep] for v in B)


def train(pools):
    local=np.zeros((4,pools[0][0].shape[1]))
    fed=local.copy()
    for _ in range(30):
        for j,(x,y) in enumerate(pools):
            w=np.stack([local[j],fed[j]],axis=1)
            for step in range(3):
                w-=.6*(x.T@(expit(x@w)-y[:,None])/len(y)+.001*w)
            local[j],fed[j]=w.T
        fed[:]=np.average(fed,axis=0,weights=[len(y) for x,y in pools])
    assert np.allclose(fed,fed[0])
    return local,fed


def calibrate(x,y,w):
    model=LogisticRegression(C=1.,max_iter=500).fit((x@w)[:,None],y)
    return lambda z: model.predict_proba((z@w)[:,None])[:,1]


def ledger(key,s):
    n=np.bincount(key,minlength=256)
    return np.bincount(key,weights=s,minlength=256)/np.maximum(1,n),n


def reports(k,source,j,rng):
    # Three partner summaries. Source 0 is copied twice in the duplication stress.
    peers=[(j+t)%4 for t in (1,2,3)]
    s=np.array([source[i][0][k] for i in peers])
    n=np.array([source[i][1][k] for i in peers])
    rel=np.array([source[i][2] for i in peers])[:,None]
    age=rng.uniform(0,48,s.shape)
    ok=n>=5
    def pool(z,w):
        w=w*ok
        return (z*w).sum(0),w.sum(0)
    w=rel*np.exp(-age/24)*np.minimum(n/50,1)
    duplicate=np.array([3.,1.,1.])[:,None]
    damaged=s.copy()
    damaged[0]=1-s[0]
    return dict(full=pool(s,w),uniform=pool(s,np.ones_like(w)),
                binary=pool((s>=.5)*1.,w),quant=pool(np.rint(s*15)/15,w),
                corrupt=pool(damaged,w),copies=pool(damaged,w*duplicate),
                flatcopies=pool(damaged,duplicate),stale=pool(s,w*np.exp(-72/24)),
                unweighted=pool(damaged,np.ones_like(w))),ok.sum(0)


def evaluate(y,p,c,delays):
    act=(.5*p+2.2*c*(1-p)<5*p)
    fp=act & (y==0)
    miss=~act & (y==1)
    a,b=delays
    loss=np.where(y==1,np.where(act,.5,5.),2*c*a*fp)
    # Separate service episodes, observed for 10 min, no shared outage clock.
    d=fp*a+miss*b
    return dict(loss=1000*loss.mean(),active=act.mean(),fp=1000*fp.mean(),
                miss=1000*miss.mean(),minutes=1000*np.minimum(d,10).mean(),
                unresolved=1000*(d>10).mean(),episodes=1000*(d>0).mean(),
                restricted_mean=np.minimum(d,10).sum()/max(1,(d>0).sum()))


def run(A,B,seed,mode,results,checks):
    rng=np.random.default_rng(seed)
    X,Y,h,K=A
    # Split before allocation. Identical fingerprints never span stages.
    _,inv=np.unique(h,return_inverse=True)
    stage=rng.choice(4,inv.max()+1,p=[.55,.15,.1,.2])[inv]
    u=rng.random(len(h))
    band=np.digitize(X[:,1],[.2,.55,.9])
    client=np.where((u<.6)&(mode=="shift"),band,rng.integers(4,size=len(h)))
    def idx(j,t):
        return np.flatnonzero((client==j)&(stage==t))
    pools=[(X[idx(j,0)],Y[idx(j,0)]) for j in range(4)]
    local,fed=train(pools)
    sources=[]
    models=[]
    for j in range(4):
        ca=idx(j,1)
        hist=idx(j,2)
        m=[calibrate(X[ca],Y[ca],w) for w in (local[j],fed[j])]
        models.append(m)
        prob=m[0](X[hist])
        bs=np.mean((prob-Y[hist])**2)
        sources.append((*ledger(K[hist],prob),max(.05,1-4*bs)))
        checks.append(dict(seed=seed,mode=mode,client=j,train=len(pools[j][1]),cal=len(ca),
                           history=len(hist),test=len(idx(j,3)),brier=bs,train_rate=pools[j][1].mean()))
    for domain,data in [("UNSW",A),("CIC",B)]:
        if mode=="random" and domain=="CIC":
            continue
        for j in range(4):
            i=idx(j,3) if domain=="UNSW" else rng.choice(len(B[1]),10000,replace=False)
            x,y,k=data[0][i],data[1][i],data[3][i]
            p,q=[m(x) for m in models[j]]
            evidence,count=reports(k,sources,j,rng)
            def fuse(base,kind):
                v,w=evidence[kind]
                return (base+v)/(1+w)
            scores={"F0":p,"F1":q,"F2":fuse(p,"full"),"F3":fuse(q,"full"),
                    "F4":fuse(q,"uniform"),"F5":fuse(q,"binary"),"F6":fuse(q,"quant"),
                    "F7":fuse(q,"corrupt"),"F8":fuse(q,"copies"),"F9":fuse(q,"flatcopies"),
                    "F10":fuse(q,"stale"),"F11":fuse(q,"unweighted"),
                    "monitor":np.zeros(len(y)),"always":np.ones(len(y))}
            delays=(np.where(rng.random(len(y))<.05,3.,1.),np.where(rng.random(len(y))<.2,15.,5.))
            for profile,c in [("varied",COST[j]),("equal",1.)]:
                for name,s in scores.items():
                    assert np.isfinite(s).all() and ((s>=0)&(s<=1)).all()
                    assert name not in ("F2","F3") or np.allclose(s[count==0],(p if name=="F2" else q)[count==0])
                    results.append(dict(seed=seed,mode=mode,domain=domain,client=j,profile=profile,
                        policy=name,n=len(y),rate=y.mean(),available=(count>0).mean(),reports=count.mean(),
                        brier=np.mean((s-y)**2),**evaluate(y,s,c,delays)))


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    with threadpool_limits(limits=1):
        A,B=load()
        info=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,
                  sklearn=sklearn.__version__,unsw=len(A[1]),cic=len(B[1]),
                  files={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in FILES})
        (OUT/"manifest.json").write_text(json.dumps(info,indent=2))
        rows,checks=[],[]
        for seed in SEEDS:
            for mode in ("shift","random"):
                run(A,B,seed,mode,rows,checks)
            print(seed,flush=True)
        pd.DataFrame(rows).to_csv(OUT/"outcomes.csv",index=False)
        pd.DataFrame(checks).to_csv(OUT/"splits.csv",index=False)
