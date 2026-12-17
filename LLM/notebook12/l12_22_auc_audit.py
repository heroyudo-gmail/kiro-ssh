"""Reproduce the CIC ranking audit on the frozen l12_14 split."""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression
from xgboost import XGBClassifier
from l12_14_transfer import OUT as OLD, ROOT, HERE, sfm

OUT = HERE / "out_l12_22"


def pairs(s, y):
    u, idx = np.unique(s, return_inverse=True)
    pos, neg = [np.bincount(idx[y == k], minlength=len(u)).astype(np.int64)
                for k in (1, 0)]
    total = int(pos.sum()) * int(neg.sum())
    wins = int(pos @ (np.cumsum(neg) - neg))
    ties = int(pos @ neg)
    return len(u), total, wins, ties, total - wins - ties


def audit():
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
    logistic = LogisticRegression(C=1., tol=1e-10).fit(p[ca,None], y[ca])
    scores = {"raw":p[te], "D3":iso.predict(p[te]), "D4":target.predict(p[te]),
              "logistic":logistic.predict_proba(p[te,None])[:,1],
              "constant":np.full(len(te),y[ca].mean())}
    old = pd.read_csv(HERE/"out_l12_20/calibration.csv").set_index("model")
    order = np.argsort(p[te])
    rows, classes = [], []
    for name, s in scores.items():
        n, total, w, t, l = pairs(s, yt)
        auc = (w + .5*t)/total
        np.testing.assert_allclose(auc, roc_auc_score(yt,s), atol=1e-12, rtol=0)
        bins = np.minimum((10*s).astype(int),9)
        ece = np.abs(np.bincount(bins,weights=yt-s)).sum()/len(s)
        bs = np.mean((yt-s)**2)
        ap = average_precision_score(yt,s)
        if name in old.index:
            np.testing.assert_allclose([auc,ap,ece,bs,n],old.loc[name,["ROC_AUC","AP","ECE","Brier","unique"]])
        if name == "raw":
            w0, l0, auc0 = w, l, auc
        row = dict(model=name, unique=n, pairs=total, wins=w, ties=t, losses=l,
                   tie_fraction=t/total, ROC_AUC=auc, AP=ap, ECE=ece, Brier=bs)
        if name in ("D3","D4"):
            delta = np.diff(s[order])
            assert (delta>=0).all() and (delta[np.diff(scores["raw"][order])==0]==0).all()
            effect = ((l0-l)-(w0-w))/(2*total)
            np.testing.assert_allclose(auc-auc0,effect,atol=1e-12)
            row.update(correct_to_tie=(w0-w)/total,wrong_to_tie=(l0-l)/total,auc_delta=effect)
        if name == "logistic":
            row.update(slope=logistic.coef_[0,0],intercept=logistic.intercept_[0])
        rows.append(row)
        for label in (0,1):
            z = s[yt==label]
            q = np.quantile(z,[.05,.25,.5,.75,.95])
            classes.append(dict(model=name,label=label,n=len(z),mean=z.mean(),
                                p05=q[0],p25=q[1],median=q[2],p75=q[3],p95=q[4]))
    OUT.mkdir(exist_ok=True)
    result = pd.DataFrame(rows)
    result.to_csv(OUT/"ranking.csv",index=False)
    pd.DataFrame(classes).to_csv(OUT/"classes.csv",index=False)
    print(result.to_string(index=False))
    return p, y, ca, te, scores


if __name__ == "__main__":
    audit()
