"""Paper 4, stage two. Local prequential replay with delayed labels."""
from pathlib import Path
import json, time
import numpy as np
import pandas as pd
from p14_march import ROOT
from p09_prepare import OUT, DAYS, CACHE, hashes, digest
from p10_revision import SEEDS, classifier, best, evaluate, verify, auc
from p02_stream import monitor, windows

METHODS=('static','full','periodic','fixed','no_gate','no_reverse','no_refit','threshold_only')
ALL=(*DAYS,301,302)
DELAY=250

def both(y):
    return min(np.count_nonzero(y),len(y)-np.count_nonzero(y))

def replay(x,y,end,s,events,pct,kind,seed,day,method,memo):
    n=len(y)
    limit=n*pct//100
    issued=0
    pred=(s>=.5).copy()
    used=set()
    u,v=[],[]
    logs=[]
    if method=='static':
        return pred,logs
    if method=='periodic':
        events=range(1000,n,1250)
    previous=0
    for t in events:
        if t+DELAY>=n or issued>=limit:
            break
        # Finish predicting all ties at the label availability boundary.
        ready=int(np.searchsorted(end,end[t+DELAY-1],side='right'))
        if ready>=n:
            break
        assert t>=previous
        previous=ready
        # A first batch gives 45 examples per role. Request additional
        # labels based only on past class counts, never on future outcomes.
        size=90
        if u and method!='fixed':
            deficit=max(10-both(y[u]),10-sum(y[v]),35-(len(v)-sum(y[v])))
            size=min(120,max(20,4*int(deficit)))
        size=min(size,limit-issued)
        assert size%2==0
        rng=np.random.default_rng([seed,day,t])
        ids=rng.permutation(np.arange(t-1000,t))[:size]
        assert not used.intersection(ids) and max(ids)<t
        used.update(ids)
        issued+=size
        u.extend(ids[::2])
        v.extend(ids[1::2])
        yu,yv=y[u],y[v]
        eligible=both(yu)>=10 and both(yv)>=10 and len(v)-sum(yv)>=35
        log=dict(request=t,ready=ready,requested=size,total=issued,fit=len(u),fit_pos=int(yu.sum()),
                 check=len(v),check_pos=int(yv.sum()),action='wait',gate='coverage',
                 ids=' '.join(map(str,ids)))
        logs.append(log)
        if not eligible:
            continue
        # Candidates are always built from the frozen source score or from
        # target-only fitting. Compare to the currently deployed prediction.
        a=auc(yu,s[u])
        if .4<=a<=.6 and method not in ('no_refit','threshold_only'):
            key=tuple(u)
            if key not in memo:
                fitted=classifier(kind,seed).fit(x[u],yu)
                memo[key]=fitted.predict_proba(x)[:,1]>=.5
            candidate=memo[key]
            action='refit'
        else:
            reverse=a<.4 and method not in ('no_reverse','threshold_only')
            score=1-s if reverse else s
            candidate=score>=best(yu,score[u])
            action='reverse' if reverse else 'threshold'
        verdict=verify(yv,pred[v],candidate[v])
        deploy=method=='no_gate' or verdict=='pass'
        if deploy:
            pred[ready:]=candidate[ready:]
        log.update(action=action,gate=verdict,deploy=int(deploy),fit_auc=a)
        # Never reuse fit or verification examples after a decision.
        u,v=[],[]
    return pred,logs

def run():
    ROOT.mkdir(exist_ok=True)
    start=time.perf_counter()
    rows,logs=[],[]
    with np.load(OUT/'c14.npz') as src:
        X,Y=src['x'],src['y'].astype(int)
    data={}
    seen=np.unique(hashes(X))
    for day in ALL:
        with np.load(CACHE/f'{day}.npz') as a:
            x,y,end=a['x'],a['y'].astype(int),a['end']
        ids=hashes(x)
        assert len(np.unique(ids))==len(y)==18000 and not np.intersect1d(ids,seen).size
        assert (end[1:]>=end[:-1]).all()
        seen=np.union1d(seen,ids)
        data[day]=(x,y,end)
    for seed in SEEDS:
        print('seed',seed,flush=True)
        parts=np.split(np.random.default_rng(seed).choice(len(Y),71000,replace=False),[30000,35000,47000,53000])
        tr,ref,cal=parts[:3]
        base=windows(X[cal],X[ref]).mean(axis=1)
        events={day:monitor(windows(x,X[ref]),base.mean(),base.std(ddof=1),DELAY,False)[0]
                for day,(x,_,_) in data.items()}
        for kind in ('XGB','RF','LR'):
            model=classifier(kind,seed).fit(X[tr],Y[tr])
            for day,(x,y,end) in data.items():
                s=model.predict_proba(x)[:,1].astype(float)
                memo={}
                for pct in (1,5):
                    for method in METHODS:
                        key=dict(seed=seed,model=kind,day=day,budget=pct,method=method)
                        pred,trace=replay(x,y,end,s,events[day],pct,kind,seed,day,method,memo)
                        logs.extend(dict(**key,**r) for r in trace)
                        rows.append(dict(**key,**evaluate(y,pred),alarms=len(events[day]),
                            labels=sum(r['requested'] for r in trace),
                            candidates=sum(r['action']!='wait' for r in trace),
                            updates=sum(r.get('deploy',0) for r in trace)))
    pd.DataFrame(rows).to_csv(ROOT/'runs.csv',index=False)
    pd.DataFrame(logs).to_csv(ROOT/'events.csv',index=False)
    paths=[Path(__file__).with_name(f+'.py') for f in ['p15_stage2','p10_revision','p14_march','p09_prepare','p02_stream']]
    paths+=[CACHE/f'{day}.npz' for day in ALL]+[OUT/'c14.npz']
    (ROOT/'manifest.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,
        hashes={p.name:digest(p) for p in paths}),indent=2))

if __name__=='__main__':
    run()
