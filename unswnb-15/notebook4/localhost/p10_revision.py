"""Run from notebook3 after p09_prepare.py. Offline, delayed one-update experiment."""
import json, platform, time
import numpy as np
import pandas as pd
import sklearn, xgboost
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score
from xgboost import XGBClassifier
from p02_stream import metrics, SEEDS
from p09_prepare import D, CACHE, DAYS, OUT, digest
from pathlib import Path

def classifier(kind, seed):
    if kind == 'XGB':
        return XGBClassifier(n_estimators=100,max_depth=5,learning_rate=.1,
                             n_jobs=3,random_state=seed,tree_method='hist')
    if kind == 'RF':
        return RandomForestClassifier(n_estimators=100,n_jobs=3,random_state=seed)
    return make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000))

def auc(y,s):
    return roc_auc_score(y,s) if np.unique(y).size==2 else np.nan

def best(y,s,mode='T5'):
    # Counts for >= cut, preserving tied scores. Undefined MCC scores zero.
    order=np.argsort(s)
    grid={'T2':lambda:np.arange(1,100)/100,
          'T3':lambda:np.geomspace(1e-9,1,99),
          'T4':lambda:np.quantile(s,np.arange(1,100)/100),
          'T5':lambda:np.unique(s)}[mode]()
    k=np.searchsorted(s[order],grid)
    n=len(y)
    fn=np.r_[0,y[order].cumsum()][k].astype(float)
    tn=k-fn
    tp=y.sum()-fn
    fp=n-k-tp
    den=np.sqrt((tn+fp)*(tn+fn)*(tp+fp)*(tp+fn))
    m=np.divide(tn*tp-fp*fn,den,out=np.zeros_like(fn),where=den>0)
    return grid[np.argmax(m)]

def wilson(k,n):
    if not n:
        return 0.,1.
    z=1.96
    p=k/n
    a=p+z*z/(2*n)
    b=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return (a-b)/(1+z*z/n),(a+b)/(1+z*z/n)

def evaluate(y,p):
    r=metrics(y,p)
    r['mcc0']=np.nan_to_num(r['mcc'])
    return r

def verify(y,old,new):
    a,b=evaluate(y,old),evaluate(y,new)
    if min(y.sum(),len(y)-y.sum())<10:
        return 'coverage'
    if b['mcc0']<=a['mcc0']:
        return 'gain'
    if wilson(b['fp'],b['fp']+b['tn'])[1]>.10:
        return 'fpr'
    if wilson(b['tp'],b['tp']+b['fn'])[0]<.50:
        return 'recall'
    return 'pass'

def policy(x,s,u,yu,v,yv,test,kind,seed):
    # No access to evaluation labels. u and v arrive before deployment.
    pred={'T1':s>=.5,'O2':1-s>=.5}
    a=auc(yu,s[u])
    for method in ['T2','T3','T4','T5']:
        pred[method]=s>=best(yu,s[u],method) if np.isfinite(a) else pred['T1']
    if min(yu.sum(),len(u)-yu.sum())>=10:
        model=classifier(kind,seed).fit(x[u],yu)
        pred['refit']=model.predict_proba(x)[:,1]>=.5
        reverse=a<.4
        z=1-s if reverse else s
        pred['O3raw']=z>=best(yu,z[u])
        candidate='refit' if .4<=a<=.6 else 'O3raw'
        action='refit' if candidate=='refit' else ('reverse' if reverse else 'threshold')
    else:
        pred['refit']=pred['O3raw']=pred['T1']
        candidate='T1'
        action='retain'
    def check(m):
        return verify(yv,pred['T1'][v],pred[m][v])
    reason=check(candidate) if action!='retain' else 'fit_coverage'
    pred['O3']=pred['O3raw'] if check('O3raw')=='pass' else pred['T1']
    pred['policy']=pred[candidate] if reason=='pass' else pred['T1']
    return {m:p[test] for m,p in pred.items()},dict(fit_auc=a,action=action,gate=reason,
           fit_pos=int(yu.sum()),verify_pos=int(yv.sum()))

def run():
    rows=[]
    controls=[]
    start=time.perf_counter()
    src=np.load(OUT/'c14.npz')
    X,Y=src['x'],src['y'].astype(int)
    datasets={}
    for d in DAYS:
        with np.load(CACHE/f'{d}.npz') as f:
            datasets[d]=(f['x'],f['y'].astype(int))
    for seed in SEEDS:
        tr=np.random.default_rng(seed).choice(len(Y),71000,replace=False)[:30000]
        for kind in ['XGB','RF','LR']:
            print(seed,kind,flush=True)
            model=classifier(kind,seed).fit(X[tr],Y[tr])
            for d,(x,y) in datasets.items():
                s=model.predict_proba(x)[:,1].astype(float)
                idx=np.random.default_rng(seed+d).permutation(9000)
                test=np.arange(9250,len(y))
                yt,st=y[test],s[test]
                a=auc(yt,st)
                for pct in [1,5]:
                    n=90*pct
                    u,v=np.split(idx[:n],2)
                    assert len(np.unique(np.r_[u,v]))==n and max(idx)+250<min(test)
                    preds,log=policy(x,s,u,y[u],v,y[v],test,kind,seed)
                    # Test-only diagnostics; never passed back to policy.
                    preds['T6']=st>=best(yt,st)
                    z=1-st if a<.5 else st
                    preds['O4']=z>=best(yt,z)
                    for m,p in preds.items():
                        rows.append(dict(day=d,model=kind,seed=seed,budget=pct,method=m,
                            labels=0 if m in ['T1','O2'] else (len(yt) if m in ['T6','O4'] else n),
                            auc=a,auc_reversed=1-a,**log,**evaluate(yt,p)))
                if d==21:
                    # Controlled label mix; fixed disjoint test pool, no replacement.
                    for rate in [.01,.10,.25,.50,.90,.9977]:
                        rng=np.random.default_rng(seed)
                        pair=[rng.permutation(np.flatnonzero(y==c)) for c in (0,1)]
                        hold=np.r_[pair[0][:3000],pair[1][:3000]]
                        pool=[p[3000:] for p in pair]
                        for n in (40,450):
                            for rep in range(50):
                                k=rng.binomial(n,rate)
                                sample=rng.permutation(np.r_[rng.choice(pool[0],n-k,False),
                                                            rng.choice(pool[1],k,False)])
                                u,v=np.split(sample,2)
                                ok=min(y[u].sum(),len(u)-y[u].sum(),y[v].sum(),len(v)-y[v].sum())>=10
                                t=best(y[u],s[u]) if np.unique(y[u]).size==2 else .5
                                gate=verify(y[v],s[v]>=.5,s[v]>=t) if ok else 'coverage'
                                controls.append(dict(seed=seed,model=kind,rate=rate,n=n,rep=rep,
                                    both_classes=np.unique(y[v]).size==2,coverage=ok,accepted=gate=='pass',
                                    mcc0=evaluate(y[hold],s[hold]>=(t if gate=='pass' else .5))['mcc0']))
    df=pd.DataFrame(rows)
    df.to_csv(D/'runs.csv',index=False)
    df.groupby(['day','model','budget','method'])[['mcc0','recall','fpr','auc','labels']].mean().to_csv(D/'means.csv')
    c=pd.DataFrame(controls)
    c.to_csv(D/'sensitivity.csv',index=False)
    c.groupby(['model','n','rate'])[['both_classes','coverage','accepted','mcc0']].mean().to_csv(D/'prevalence.csv')
    (D/'run.json').write_text(json.dumps(dict(python=platform.python_version(),numpy=np.__version__,
        sklearn=sklearn.__version__,xgboost=xgboost.__version__,pandas=pd.__version__,seeds=SEEDS,
        seconds=time.perf_counter()-start,hashes={p.name:digest(p) for p in
        [Path(__file__),Path(__file__).with_name('p09_prepare.py'),D/'inputs.csv']}),indent=2))

if __name__=='__main__':
    run()
