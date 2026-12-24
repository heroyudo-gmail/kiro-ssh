"""Paper 4 supplementary replay. Read historical inputs without changing them."""
from itertools import product
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from p19_r3_policy import (ALL,CACHE,OUT,R,SEEDS,DELAY,monitor,windows,both,need,
                          classifier,auc,best,wilson,evaluate,replay,CASES)
from p06_monitors import alarms
DEST=Path(__file__).resolve().parents[2]/'paper4_results'
DEST.mkdir(exist_ok=True)
KEY=['day','model','seed','budget']
DATA={}

def stages(x,y,src,u,v,kind,seed,training,memo):
    # Budgeted analogue of escalation, not the original full-target fallback.
    xt,yt=training
    for action in ('quantile','mixed','target'):
        if action=='quantile':
            s=src
        else:
            key=(action,tuple(u))
            if key not in memo:
                a,b=x[u],y[u]
                if action=='mixed':
                    a,b=np.vstack([xt,a]),np.r_[yt,b]
                memo[key]=classifier(kind,seed).fit(a,b).predict_proba(x)[:,1]
            s=memo[key]
        tau=np.quantile(s[u][y[u]==0],.90)
        z=evaluate(y[v],s[v]>=tau)
        if z['recall']>=.90 and z['fpr']<=.10:
            eligible=action=='target' or len(np.unique(x[v][y[v]==1],axis=0))>=20
            return s,tau,action,eligible
    return s,tau,action,False

def choose(pool,half,s,tau,fit,method):
    # Reserve random verification rows before scoring the remaining candidates.
    v=pool[:2*half][1::2]
    u=pool[:2*half][::2]
    rest=np.r_[u,pool[2*half:]]
    if method=='P6':
        u=rest[np.argsort(abs(s[rest]-tau),kind='stable')[:half]]
    if method=='P3plus':
        # Half random. Reserve up to one quarter for the deficient predicted class.
        random=half//2
        u=list(u[:random])
        left=rest[random:]
        if fit[0]!=fit[1]:
            k=int(fit[1]>fit[0])
            group=left[(s[left]>=tau)==k]
            selected=group[:half//4]
            u.extend(selected)
            left=left[~np.isin(left,selected)]
        u.extend(left[np.argsort(abs(s[left]-tau),kind='stable')[:half-len(u)]])
    return list(u),list(v)

def simulate(x,y,end,src,events,pct,kind,seed,day,method,memo,training):
    limit=len(y)*pct//100
    pred=src>=.5
    active,cut=src,.5
    u,v=[],[]
    spent=ready=0
    used=set()
    logs=[]
    for t in events:
        if t+DELAY>=len(y) or spent==limit:break
        assert t>=ready
        ready=int(np.searchsorted(end,end[t+DELAY-1],side='right'))
        if ready==len(y):break
        fit=[max(0,10-int((y[u]==k).sum())) for k in (0,1)]
        check=[max(0,35-int((y[v]==0).sum())),max(0,10-int((y[v]==1).sum()))]
        left=limit-spent
        row=dict(t=t,ready=ready,requested=0,accepted=0,action='wait',left=left,minimum=need(fit,check))
        logs.append(row)
        if left<row['minimum']:
            row['action']='stop'
            break
        size=min(left,90 if not u else min(120,max(20,4*max(fit+check))))
        pool=np.random.default_rng([seed,day,t]).permutation(np.arange(t-1000,t))
        a,b=choose(pool,size//2,active,cut,fit,method)
        assert len(set(a+b))==size and max(a+b)<t and not used.intersection(a+b)
        used.update(a+b)
        u+=a;v+=b
        spent+=size
        row['requested']=size
        if both(y[u])<10 or y[v].sum()<10 or (y[v]==0).sum()<35:continue
        if method=='P9':
            s,tau,action,ok=stages(x,y,src,u,v,kind,seed,training,memo)
        else:
            rank=auc(y[u],src[u])
            if .4<=rank<=.6:
                if tuple(u) not in memo:
                    memo[tuple(u)]=classifier(kind,seed).fit(x[u],y[u]).predict_proba(x)[:,1].astype(float)
                s,tau,action=memo[tuple(u)],.5,'refit'
            else:
                s=1-src if rank<.4 else src
                tau=best(y[u],s[u])
                action='reverse' if rank<.4 else 'threshold'
            z=evaluate(y[v],s[v]>=tau)
            old=evaluate(y[v],pred[v])
            ok=(z['mcc0']>old['mcc0'] and wilson(z['fp'],z['fp']+z['tn'])[1]<=.10
                and wilson(z['tp'],z['tp']+z['fn'])[0]>=.50)
            if method=='P3plus':
                ok=ok and z['recall']>=old['recall']
        if ok:
            active,cut=s,tau
            pred[ready:]=s[ready:]>=tau
        row.update(action=action,accepted=int(ok))
        u,v=[],[]
    assert len(used)==spent<=limit
    return pred,logs

def quantile_policy(src,end,q):
    p=src>=.5
    for t in range(1000,len(src),250):
        # Update only after completion-time ties have passed.
        at=np.searchsorted(end,end[t-1],side='right')
        p[at:]=src[at:]>=np.quantile(src[t-1000:t],1-q)
    return p

def run(plus=False,random_only=False):
    original=pd.read_csv(R/'original.csv').set_index(KEY+['method'])
    with np.load(OUT/'c14.npz') as a:X,Y=a['x'],a['y'].astype(int)
    for d in ALL:
        with np.load(CACHE/f'{d}.npz') as a:DATA[d]=(a['x'],a['y'].astype(int),a['end'])
    rows=[];trace=[]
    for seed in SEEDS:
        print('seed',seed,flush=True)
        tr,ref,cal=np.split(np.random.default_rng(seed).choice(len(Y),71000,replace=False),[30000,35000,47000])[:3]
        base=windows(X[cal],X[ref]).mean(1)
        norm=lambda z:np.searchsorted(np.sort(base),z,side='right')/len(base)
        plans={}
        for d,(x,y,end) in DATA.items():
            dist=windows(x,X[ref])
            e=monitor(dist,base.mean(),base.std(ddof=1),DELAY,False)[0]
            plans[d]={'P3':e,'P6':e,'P9':e,'P3plus':e,
                'P4':alarms('ADWIN',.002,norm(base),norm(dist.mean(1)),seed),
                'P5':alarms('PH',4.,norm(base),norm(dist.mean(1)),seed)}
            rng=np.random.default_rng([seed,d,7])
            # Random phase chosen without looking at future alarm counts.
            plans[d]['P7']=range(1000+250*int(rng.integers(5)),17750,1250)
        for kind in ['XGB','RF','LR']:
            model=classifier(kind,seed).fit(X[tr],Y[tr])
            for d,(x,y,end) in DATA.items():
                src=model.predict_proba(x)[:,1].astype(float)
                memo={}
                for pct in [1,5]:
                    key=dict(day=d,model=kind,seed=seed,budget=pct)
                    for name in (['P7'] if random_only else ['P3plus'] if plus else ['P3','P4','P5','P6','P7','P8_1','P8_5','P8_10','P9']):
                        if name.startswith('P8'):
                            pred=quantile_policy(src,end,int(name.split('_')[1])/100)
                            logs=[]
                        else:
                            pred,logs=simulate(x,y,end,src,plans[d][name],pct,kind,seed,d,name,memo,(X[tr],Y[tr]))
                        row=dict(**key,method=name,**evaluate(y,pred),labels=sum(a['requested'] for a in logs),
                                 candidates=sum(a['action'] not in ['stop','wait'] for a in logs),
                                 updates=sum(a['accepted'] for a in logs),stops=sum(a['action']=='stop' for a in logs))
                        if name=='P3':
                            refrow=original.loc[(d,kind,seed,pct,name)]
                            assert all(row[k]==refrow[k] for k in ['tn','fp','fn','tp','labels','updates','candidates'])
                        rows.append(row)
                        trace.extend(dict(**key,method=name,**a) for a in logs)
        prefix='random' if random_only else 'plus' if plus else 'baseline'
        pd.DataFrame(rows).to_csv(DEST/f'{prefix}.csv',index=False)
        pd.DataFrame(trace).to_csv(DEST/f'{prefix}_trace.csv',index=False)
if __name__=='__main__':
    run('--plus' in sys.argv,'--random' in sys.argv)
