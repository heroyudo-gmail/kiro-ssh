"""Local-only comparison. No target fitting except the explicitly marked D4."""
import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, matthews_corrcoef, brier_score_loss
from sklearn.isotonic import IsotonicRegression
from xgboost import XGBClassifier
from l12_10_joint import (OUT as PREV, HERE, ROOT, FEATURES, N, stream, replay,
                          GRID, FAMILIES, summarize)

OUT = HERE/"out_l12_14"


def audit_selection():
    rows = []
    for mode in ("D1","D2"):
        grid = pd.read_csv(PREV/f"{mode}_grid.csv")
        data = np.load(PREV/f"{mode}_arrays.npz")
        for name,f in FAMILIES.items():
            g = grid[grid.policy==name].sort_values(["coverage","L","i"],ascending=[False,True,True])
            for criterion,ok in [("rate",g.violations<=10),("bound",g.upper<=.05)]:
                info = dict(detector=mode,policy=name,criterion=criterion)
                if ok.any():
                    i = int(g[ok].iloc[0].i)
                    pool = data["check"]
                    q = data["q"][i]
                    runs = np.array([replay(*stream(pool,s),f,GRID[i],q)
                                     for s in range(9000,9200)])
                    info.update(i=i,**summarize(runs))
                rows.append(info)
    df = pd.DataFrame(rows)
    df.to_csv(OUT/"selection.csv",index=False)
    print(df[["detector","policy","criterion","i","coverage","violations","upper"]].round(4))


def sfm(d):
    x = d[FEATURES+["sbytes","dbytes"]].copy()
    for direction in "sd":
        b = x[direction+"bytes"]
        x[direction+"mean"] = b/x[direction+"pkts"].clip(lower=1)
        x[direction+"bps"] = 8*b/x.dur.clip(lower=1e-6)
    assert np.isfinite(x.values).all() and (x.values>=0).all()
    return x


def transfer():
    a = pd.read_csv(ROOT/"unswnb-15/data/UNSW_NB15_testing-set.csv")
    b = pd.read_csv(ROOT/"unswnb-15/data/UNSW_NB15_training-set.csv")
    cols = ["Flow Duration","Tot Fwd Pkts","Tot Bwd Pkts","TotLen Fwd Pkts","TotLen Bwd Pkts","Label"]
    c = pd.read_csv(ROOT/"Wednesday-14-02-2018_TrafficForML_CICFlowMeter.csv",usecols=cols)[cols]
    c.columns = FEATURES+["sbytes","dbytes","label"]
    c.dur /= 1e6
    c.label = (c.label!="Benign").astype(int)
    c = c[c.dur>=0].reset_index(drop=True)
    assert len(c)==1048570
    pd.concat({name:sfm(d).quantile([.5,.99]) for name,d in [("source",a),("target",c)]}).to_csv(OUT/"scales.csv")
    fit,cal,val = np.split(np.random.default_rng(42).permutation(len(a)),[-40000,-20000])
    model = XGBClassifier(n_estimators=100,max_depth=5,learning_rate=.1,n_jobs=2,random_state=42)
    model.fit(sfm(a.iloc[fit]),a.label.iloc[fit])
    def raw(d):
        return model.predict_proba(sfm(d))[:,1].astype(float)
    iso = IsotonicRegression(out_of_bounds="clip").fit(raw(a.iloc[cal]),a.label.iloc[cal])
    def pack(p,y):
        return np.column_stack([p,p,p,y])
    source = pack(iso.predict(raw(a.iloc[val])),a.label.iloc[val])
    # B9 chosen exclusively on the source pool.
    result = np.empty((101,N,7))
    for j in range(N):
        e = stream(source,2000+j)
        for i,tau in enumerate(GRID):
            result[i,j] = replay(*e,2,tau,0.)
    g = pd.DataFrame([dict(i=i,**summarize(r)) for i,r in enumerate(result)])
    g.to_csv(OUT/"D3_search.csv",index=False)
    feasible = g[g.upper<=.05].sort_values(["coverage","L","i"],ascending=[False,True,True])
    print("eligible",len(feasible))
    tau = GRID[int(feasible.iloc[0].i)] if len(feasible) else None
    idx = np.random.default_rng(145).permutation(len(c))
    ca,te = idx[:10486],idx[10486:]
    scores = raw(c)
    truth = c.label.to_numpy()
    adapted = IsotonicRegression(out_of_bounds="clip").fit(scores[ca],truth[ca])
    np.savez(OUT/"target_indices.npz",cal=ca,test=te)
    sets = {("D3","check"):(source,tau),("D3","UNSW"):(pack(iso.predict(raw(b)),b.label),tau)}
    for m in ("D1","D2"):
        x = np.load(PREV/f"{m}_arrays.npz")["CIC"]
        assert np.array_equal(x[:,3],truth)
        choice = pd.read_csv(OUT/"selection.csv").query("detector==@m and policy=='B9' and criterion=='bound'").iloc[0]
        sets[m,"CIC"] = (x[te],choice.i/100 if np.isfinite(choice.i) else None)
    for m,fn in [("D3",iso),("D4",adapted)]:
        sets[m,"CIC"] = (pack(fn.predict(scores[te]),truth[te]),tau)
    rows = []
    for (name,domain),(x,t) in sets.items():
        p,y = x[:,0],x[:,3]
        info = dict(model=name,domain=domain,n=len(x),F1=f1_score(y,p>=.5),
                    MCC=matthews_corrcoef(y,p>=.5),Brier=brier_score_loss(y,p),
                    ECE=np.abs(np.bincount(np.minimum((10*p).astype(int),9),weights=y-p)).sum()/len(y))
        if t is not None:
            start = {"check":9000,"UNSW":10000,"CIC":11000}[domain]
            r = np.array([replay(*stream(x,s),2,t,0.) for s in range(start,start+N)])
            info.update(tau=t,**summarize(r))
            np.save(OUT/f"{name}_{domain}.npy",r)
        rows.append(info)
    df = pd.DataFrame(rows)
    df.to_csv(OUT/"transfer.csv",index=False)
    print(df.round(4).to_string(index=False))


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    audit_selection()
    transfer()
