"""Review audit. Read existing splits, leave manuscript and old outputs unchanged."""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score, f1_score
from sklearn.isotonic import IsotonicRegression
from xgboost import XGBClassifier
from l12_14_transfer import OUT as OLD, PREV, ROOT, HERE, sfm
from l12_10_joint import GRID,stream,replay,summarize

OUT = HERE/"out_l12_20"


def audit():
    grid = pd.read_csv(OLD/"panel_grid.csv")
    assert len(grid)==404 and (grid.violations==200).all()
    panel = pd.DataFrame({
        "min_mean_D_at_mean_H_le_200":grid[grid.H<=200].groupby("policy").D.min(),
        "min_mean_H_at_mean_D_le_500":grid[grid.D<=500].groupby("policy").H.min()})
    assert not ((grid.H<=200)&(grid.D<=500)).any()
    panel.to_csv(OUT/"panel.csv")
    runs = np.load(PREV/"D1_fixed.npz")
    rows = []
    for key in runs.files:
        x = runs[key]
        r = 1-x[:,2:5]/[650,500,200]
        margin = 100*r.min(axis=1)
        rows.append(dict(key=key,coverage=x[:,0].mean(),mean=margin.mean(),
                         p05=np.quantile(margin,.05),median=np.median(margin),
                         negative=(margin<0).sum(),zero=(margin==0).sum(),
                         positive=(margin>0).sum()))
    pd.DataFrame(rows).to_csv(OUT/"margin.csv",index=False)
    print(pd.DataFrame(rows).query("key.str.endswith('B9')",engine="python").round(3))


def calibration():
    a = pd.read_csv(ROOT/"unswnb-15/data/UNSW_NB15_testing-set.csv")
    cols=["Flow Duration","Tot Fwd Pkts","Tot Bwd Pkts","TotLen Fwd Pkts","TotLen Bwd Pkts","Label"]
    c=pd.read_csv(ROOT/"Wednesday-14-02-2018_TrafficForML_CICFlowMeter.csv",usecols=cols)[cols]
    c.columns=["dur","spkts","dpkts","sbytes","dbytes","label"]
    c.dur/=1e6
    c=c[c.dur>=0].reset_index(drop=True)
    y=(c.label!="Benign").astype(int).to_numpy()
    split=np.load(OLD/"target_indices.npz")
    ca,te=split["cal"],split["test"]
    np.testing.assert_array_equal(np.sort(np.r_[ca,te]),np.arange(len(c)))
    fit,cal,_=np.split(np.random.default_rng(42).permutation(len(a)),[-40000,-20000])
    model=XGBClassifier(n_estimators=100,max_depth=5,learning_rate=.1,n_jobs=2,random_state=42)
    model.fit(sfm(a.iloc[fit]),a.label.iloc[fit])
    raw=lambda x:model.predict_proba(sfm(x))[:,1].astype(float)
    iso=IsotonicRegression(out_of_bounds="clip").fit(raw(a.iloc[cal]),a.label.iloc[cal])
    p=raw(c)
    target=IsotonicRegression(out_of_bounds="clip").fit(p[ca],y[ca])
    yt=y[te]
    scores={"D3":iso.predict(p[te]),"D4":target.predict(p[te]),
            "constant":np.full(len(te),y[ca].mean())}
    old=pd.read_csv(OLD/"transfer.csv").query("domain=='CIC'").set_index("model")
    metrics=[]
    bins=[]
    for name,s in scores.items():
        group=np.minimum((10*s).astype(int),9)
        ece=np.abs(np.bincount(group,weights=yt-s)).sum()/len(s)
        bs=np.mean((yt-s)**2)
        if name in old.index:
            np.testing.assert_allclose([ece,bs,f1_score(yt,s>=.5)],old.loc[name,["ECE","Brier","F1"]].astype(float))
        metrics.append(dict(model=name,ROC_AUC=roc_auc_score(yt,s),AP=average_precision_score(yt,s),
                            ECE=ece,Brier=bs,mean=s.mean(),max=s.max(),unique=len(np.unique(s)),
                            positive_predictions=(s>=.5).sum()))
        for j in np.unique(group):
            mask=group==j
            bins.append(dict(model=name,bin=j,count=mask.sum(),prediction=s[mask].mean(),actual=yt[mask].mean()))
    table=pd.DataFrame(metrics)
    print(table.to_string(index=False))
    table.to_csv(OUT/"calibration.csv",index=False)
    pd.DataFrame(bins).to_csv(OUT/"bins.csv",index=False)
    for name in ("D1","D2"):
        z=np.load(PREV/f"{name}_arrays.npz")["CIC"]
        np.testing.assert_array_equal(z[:,3],y)
        scores[name]=z[te,0]
    target_search(scores,yt,te)


def target_search(scores,y,te):
    # Exploratory re-analysis of a previously examined day, no fresh traffic.
    pick,check,hold=np.split(np.random.default_rng(20261).permutation(len(y)),[20000,40000])
    np.savez(OUT/"indices.npz",pick=te[pick],check=te[check],hold=te[hold])
    table=[]
    for name in ["D1","D2","D3","D4"]:
        p=scores[name]
        def pool(idx):
            return np.column_stack([p[idx],p[idx],p[idx],y[idx]])
        search=pool(pick)
        runs=np.empty((101,200,7))
        for j in range(200):
            e=stream(search,14000+j)
            for i,t in enumerate(GRID):
                runs[i,j]=replay(*e,2,t,0.)
        g=pd.DataFrame([dict(model=name,tau=t,**summarize(runs[i])) for i,t in enumerate(GRID)])
        table.append(g)
        valid=g[g.upper<=.05].sort_values(["coverage","L","tau"],ascending=[False,True,True])
        print(name,len(valid),g.violations.min(),g.L.min(),g.D.min(),g.H.min(),flush=True)
        if len(valid):
            tau=valid.iloc[0].tau
            for part,idx,start in [("check",check,15000),("hold",hold,16000)]:
                data=pool(idx)
                r=np.array([replay(*stream(data,start+j),2,tau,0.) for j in range(200)])
                print(part,name,tau,summarize(r))
                np.save(OUT/f"{part}_{name}.npy",r)
    pd.concat(table).to_csv(OUT/"target_b9.csv",index=False)


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    audit()
    calibration()
