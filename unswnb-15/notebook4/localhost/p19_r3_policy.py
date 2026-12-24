"""Focused comparisons. Retain the stage-two replay conventions and random streams."""
from dataclasses import dataclass
from math import ceil
import numpy as np
import pandas as pd
from p17_r3_data import R
from p15_stage2 import ALL, CACHE, OUT, SEEDS, DELAY, monitor, windows, both
from p10_revision import auc, best, evaluate, classifier, wilson

@dataclass(frozen=True)
class Config:
    gate: bool=True
    fixed: bool=False
    lo: float=.4
    factor: int=4
    fpr: float=.10
    recall: float=.5
    active: bool=False

CASES={'P1':Config(False,True),'P2':Config(False),'P3':Config(),
       'A30':Config(lo=.3),'A35':Config(lo=.35),'A45':Config(lo=.45),
       'K2':Config(factor=2),'K6':Config(factor=6),
       'F05':Config(fpr=.05),'F20':Config(fpr=.20),
       'R30':Config(recall=.30),'R70':Config(recall=.70),'active':Config(active=True)}

def need(fit,check):
    # Smallest additional total with an alternating fit/check assignment.
    return 2*max(sum(fit),sum(check))

def replay(x,y,end,source,events,pct,kind,seed,day,c,memo):
    limit=len(y)*pct//100
    spent=0
    pred=source>=.5
    current=source
    u,v=[],[]
    logs=[]
    n0=max(10,ceil(1.96**2*(1-c.fpr)/c.fpr))
    n1=max(10,ceil(1.96**2*c.recall/(1-c.recall)))
    used=set()
    ready=0
    for t in events:
        if t+DELAY>=len(y) or spent>=limit:
            break
        assert t>=ready
        ready=int(np.searchsorted(end,end[t+DELAY-1],side='right'))
        if ready==len(y): break
        fit=[max(0,10-int((y[u]==k).sum())) for k in (0,1)]
        check=[max(0,n0-int((y[v]==0).sum())),max(0,n1-int((y[v]==1).sum()))]
        minimum=need(fit,check)
        row=dict(t=t,ready=ready,minimum=minimum,left=limit-spent,requested=0,
                 impossible=int(minimum>limit-spent),accepted=0,action='wait')
        logs.append(row)
        if row['impossible'] and c.gate:
            row['action']='stop'
            break
        size=90 if not u or c.fixed else min(120,max(20,c.factor*max(fit+check)))
        size=min(size,limit-spent)
        ids=np.random.default_rng([seed,day,t]).permutation(np.arange(t-1000,t))[:size]
        assert not used.intersection(ids) and size%2==0 and max(ids)<t
        used.update(ids)
        spent+=size
        row['requested']=size
        u.extend(ids[::2])
        v.extend(ids[1::2])
        if both(y[u])<10 or sum(y[v])<n1 or len(v)-sum(y[v])<n0:
            continue
        score=current if c.active else source
        a=auc(y[u],score[u])
        if c.lo<=a<=1-c.lo:
            if tuple(u) not in memo:
                model=classifier(kind,seed).fit(x[u],y[u])
                memo[tuple(u)]=model.predict_proba(x)[:,1].astype(float)
            s=memo[tuple(u)]
            tau=.5
            action='refit'
        else:
            s=1-score if a<c.lo else score
            tau=best(y[u],s[u])
            action='reverse' if a<c.lo else 'threshold'
        candidate=s>=tau
        b=evaluate(y[v],candidate[v])
        old=evaluate(y[v],pred[v])
        passed=(b['mcc0']>old['mcc0'] and wilson(b['fp'],b['fp']+b['tn'])[1]<=c.fpr
                and wilson(b['tp'],b['tp']+b['fn'])[0]>=c.recall)
        row.update(action=action,fit_auc=a,accepted=int(passed),normal=len(v)-sum(y[v]))
        if passed:
            current=s
            pred[ready:]=candidate[ready:]
        u,v=[],[]
    return pred,logs

def run(within=False):
    tag='within' if within else 'original'
    src=np.load(OUT/'c14.npz')
    X,Y=src['x'],src['y'].astype(int)
    data={}
    for d in ALL:
        with np.load((R/'cache' if within else CACHE)/f'{d}.npz') as f:
            data[d]=(f['x'],f['y'].astype(int),f['end'])
    out,trace,profile=[],[],[]
    for seed in SEEDS:
        print(tag,seed,flush=True)
        tr,ref,cal=np.split(np.random.default_rng(seed).choice(len(Y),71000,replace=False),[30000,35000,47000])[:3]
        base=windows(X[cal],X[ref]).mean(1)
        events={}
        for d,(x,y,end) in data.items():
            dist=windows(x,X[ref])
            events[d]=monitor(dist,base.mean(),base.std(ddof=1),DELAY,False)[0]
        for kind in ['XGB','RF','LR']:
            model=classifier(kind,seed).fit(X[tr],Y[tr])
            for d,(x,y,end) in data.items():
                s=model.predict_proba(x)[:,1].astype(float)
                memo={}
                profile.append(dict(day=d,seed=seed,model=kind,attacks=int(y.sum()),auc=auc(y,s),
                    median_duration=np.median(x[:,0]),median_forward_bytes=np.median(x[:,3]),
                    unique_scores=len(np.unique(s)),p95=np.quantile(s,.95)))
                for pct in (1,5):
                    for name,c in CASES.items():
                        if within and name!='P3': continue
                        key=dict(day=d,model=kind,seed=seed,budget=pct,method=name)
                        pred,log=replay(x,y,end,s,events[d],pct,kind,seed,d,c,memo)
                        if name in ('P1','P2','P3','active'):
                            trace.extend(dict(**key,**r) for r in log)
                        out.append(dict(**key,**evaluate(y,pred),labels=sum(r['requested'] for r in log),
                            impossible_requests=sum(r['impossible'] and r['requested']>0 for r in log),
                            stops=sum(r['action']=='stop' for r in log),
                            candidates=sum(r['action'] not in ('wait','stop') for r in log),
                            updates=sum(r['accepted'] for r in log)))
    pd.DataFrame(out).to_csv(R/f'{tag}.csv',index=False)
    pd.DataFrame(trace).to_csv(R/f'{tag}_trace.csv',index=False)
    pd.DataFrame(profile).to_csv(R/f'{tag}_profile.csv',index=False)

if __name__=='__main__':
    import sys
    run('--within' in sys.argv)
