"""Cost of one candidate update. Fit time excludes prediction and data assembly."""
from time import perf_counter_ns
import platform
import numpy as np
import pandas as pd
from p10_revision import classifier, SEEDS, best, evaluate, OUT, CACHE, DAYS
from p17_r3_data import R

def run():
    R.mkdir(exist_ok=True)
    src=np.load(OUT/'c14.npz')
    X,Y=src['x'],src['y'].astype(int)
    rows=[]
    for seed in SEEDS:
        tr=np.random.default_rng(seed).choice(len(Y),71000,replace=False)[:30000]
        for kind in ['LR','XGB','RF']:
            print(seed,kind,flush=True)
            source=classifier(kind,seed).fit(X[tr],Y[tr])
            for day in DAYS:
                f=np.load(CACHE/f'{day}.npz')
                x,y=f['x'],f['y'].astype(int)
                s=source.predict_proba(x)[:,1].astype(float)
                test=np.arange(9250,len(y))
                for pct in [1,5]:
                    u=np.random.default_rng(seed+day).permutation(9000)[:45*pct]
                    # Match the target-only eligibility rule for all three fits.
                    ok=min(y[u].sum(),len(u)-y[u].sum())>=10
                    for action in ('threshold','target','joint','weighted'):
                        pred=s[test]>=.5
                        cost=np.nan
                        if ok and action=='threshold':
                            start=perf_counter_ns()
                            tau=best(y[u],s[u])
                            cost=(perf_counter_ns()-start)/1e6
                            pred=s[test]>=tau
                        elif ok:
                            a,b=x[u],y[u]
                            kw={}
                            if action!='target':
                                a,b=np.vstack([X[tr],a]),np.r_[Y[tr],b]
                            if action=='weighted':
                                w=np.r_[np.full(len(tr),len(b)/(2*len(tr))),np.full(len(u),len(b)/(2*len(u)))]
                                kw={'standardscaler__sample_weight':w,'logisticregression__sample_weight':w} if kind=='LR' else {'sample_weight':w}
                            model=classifier(kind,seed)
                            start=perf_counter_ns()
                            model.fit(a,b,**kw)
                            cost=(perf_counter_ns()-start)/1e6
                            pred=model.predict_proba(x[test])[:,1]>=.5
                        rows.append(dict(day=day,model=kind,seed=seed,budget=pct,action=action,
                            fit_labels=len(u),eligible=ok,ms=cost,**evaluate(y[test],pred)))
    pd.DataFrame(rows).to_csv(R/'cost.csv',index=False)
    (R/'cpu.txt').write_text(platform.processor()+' / '+platform.platform())

if __name__=='__main__':
    run()
