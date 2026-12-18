"""Exploratory only: stored, selected panel. No new inference."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from l12_10_joint import HERE, GRID, N, stream, replay, summarize, KEYS
from l12_14_transfer import OUT

POL = {"B4":(0,0,.55),"B3":(1,0,.55),"B9":(0,2,.31),"B10":(1,2,.31)}


def inputs(e,which):
    return (e[which],*e[1:])


def draw(x,seed):
    indices = np.random.default_rng(seed+100000).integers(0,len(x),10000)
    return stream(x[indices],seed)


def main():
    OUT.mkdir(exist_ok=True)
    d = pd.read_json(HERE/"out_l12_03/results_366_gemini.jsonl",lines=True,precise_float=True)
    assert len(d)==d.flow_idx.nunique()==366 and d.parse_ok.all()
    gate = d.p_xgb.between(.45,.9)
    assert gate.sum()==200
    x = np.column_stack([d.p_xgb,np.where(gate,d.p_hyb,d.p_xgb),gate,d.true_label])
    rows = []
    for seed in range(7000,7200):
        e = list(stream(x,seed,size=len(d)))
        e[4] *= len(d)/10000
        for m,(col,f,t) in POL.items():
            r = replay(*inputs(e,col),f,t,0.)
            rows.append(dict(policy=m,seed=seed,**dict(zip(KEYS[:-1],r[:-1]))))
    df = pd.DataFrame(rows)
    df.to_csv(OUT/"paired_panel.csv",index=False)
    print(df.groupby("policy").mean().round(4))
    effects = []
    for a,b in [("B3","B4"),("B9","B4"),("B10","B9"),("B10","B3")]:
        for metric in ["coverage","L","H","D","wait"]:
            values = df.pivot(index="seed",columns="policy",values=metric)
            delta = (values[a]-values[b]).values
            boot = np.random.default_rng(42).choice(delta,(10000,N)).mean(axis=1)
            lo,hi = np.quantile(boot,[.025,.975])
            effects.append(dict(pair=a+"-"+b,metric=metric,mean=delta.mean(),low=lo,high=hi))
    pd.DataFrame(effects).to_csv(OUT/"paired_effects.csv",index=False)
    # Reference labels determine strata only. Calibrators are fitted on the first fold.
    strata = d.true_label.astype(str)+"_"+gate.astype(str)
    ca,search,test = [idx for _,idx in StratifiedKFold(3,shuffle=True,random_state=151).split(x,strata)]
    np.savez(OUT/"panel_split.npz",cal=ca,search=search,test=test)
    assert len(set(np.r_[ca,search,test]))==366
    for j in (0,1):
        raw = x[:,[j]]
        model = LogisticRegression(C=1.).fit(raw[ca],x[ca,3])
        x[:,j] = model.predict_proba(raw)[:,1]
    # Hypothetical stress replay from small pools, not population estimates.
    runs = np.empty((len(POL),101,N,len(KEYS)))
    for k in range(N):
        e = draw(x[search],12000+k)
        for j,(col,f,_) in enumerate(POL.values()):
            for i,t in enumerate(GRID):
                runs[j,i,k] = replay(*inputs(e,col),f,t,0.)
    grid = pd.DataFrame([dict(policy=m,i=i,**summarize(runs[j,i]))
                         for j,m in enumerate(POL) for i in range(101)])
    grid.to_csv(OUT/"panel_grid.csv",index=False)
    results = []
    for m,(col,f,_) in POL.items():
        g = grid[grid.policy==m].sort_values(["coverage","L","i"],ascending=[False,True,True])
        ok = g[g.upper<=.05]
        row = dict(policy=m,min_fail=g.violations.min())
        if len(ok):
            i = int(ok.iloc[0].i)
            r = np.array([replay(*inputs(draw(x[test],13000+k),col),f,GRID[i],0.) for k in range(N)])
            row.update(i=i,search_coverage=ok.iloc[0].coverage,**summarize(r))
        results.append(row)
    summary = pd.DataFrame(results)
    summary.to_csv(OUT/"panel_selected.csv",index=False)
    print(summary.to_string(index=False))


if __name__=="__main__":
    main()
