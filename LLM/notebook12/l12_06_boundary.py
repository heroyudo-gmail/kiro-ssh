"""Offline exploratory replay. No network actions or API calls."""
from pathlib import Path
import json
import heapq
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import (precision_score, recall_score, f1_score, matthews_corrcoef,
                             average_precision_score, brier_score_loss, log_loss)
from xgboost import XGBClassifier

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "out_l12_06"
FEATURES = ["dur", "spkts", "dpkts"]
LIMIT = dict(L=650, D=500, H=200)
SEV = dict(Normal=0, Reconnaissance=1, Analysis=1, DoS=2, Fuzzers=2,
           Generic=2, Exploits=3, Shellcode=3, Backdoor=4, Worms=4)


def ranking(train, test):
    rows = pd.DataFrame(map(json.loads, (HERE/"out_l12_03/results_366_gemini.jsonl")
                            .read_text(encoding="utf8").splitlines()))
    assert rows.flow_idx.nunique() == len(rows) == 366
    match = test.iloc[rows.flow_idx].reset_index(drop=True)
    assert (match.attack_cat == rows.true_attack_cat).all()
    assert (match.service == rows.service).all()
    attacks = train[train.label == 1]
    severity = attacks.attack_cat.map(SEV) / 4
    s = rows.service.map(severity.groupby(attacks.service).mean()).fillna(severity.mean())
    c = rows.service.map({"dns":.9, "http":.9, "smtp":.85, "ftp":.8, "-":.45})
    assert c.notna().all() and s.notna().all()
    p = .5 * rows.p_xgb
    scores = dict(E1=p, E2=p+.3*s, E3=p+.2*c, E4=p+.3*s+.2*c,
                  E5=.5*rows.p_hyb+.3*s+.2*c, original=rows.risk_score)
    rel = match.attack_cat.map(SEV).to_numpy()
    result = []
    for name, score in scores.items():
        # Historical panel order is stratified. Average across tied ranks.
        gain = pd.DataFrame(dict(score=score, g=2.**rel-1, hit=rel>0))
        mean = gain.groupby("score")[["g","hit"]].transform("mean")
        ranked = mean.iloc[np.argsort(-score.to_numpy(), kind="stable")]
        for k in (5,10,20,50):
            w = 1/np.log2(np.arange(k)+2)
            ideal = 2.**np.sort(rel)[::-1][:k]-1
            result.append([name,k,w@ranked.g[:k]/(w@ideal),ranked.hit[:k].mean()])
    df = pd.DataFrame(result, columns=["model","k","ndcg","precision"])
    df.to_csv(OUT/"ranking.csv",index=False)
    print(df.pivot(index="model",columns="k").round(4))


def replay(p, y, review, active, clock, duration, servers=4, cost=2.):
    # Only the simulator sees outcomes. Reviews are perfect, with finite delay.
    ix = np.flatnonzero(review)
    free = [0.] * servers
    delay = np.empty(len(ix))
    for j,i in enumerate(ix):
        end = max(free[0], clock[i])+1
        heapq.heapreplace(free,end)
        delay[j] = end-clock[i]
    t = clock[ix]
    peak = (np.arange(1,len(t)+1)-np.searchsorted(t,t-60,side="right")).max(initial=0)
    auto = active & ~review
    downtime = duration[auto & ~y].sum()
    scale = 1000/len(p)
    threat = scale*(5*(y & ~auto & ~review).sum()+.5*(y & auto).sum()
                    +np.dot(y[ix],np.minimum(5,.5+.2*delay)))
    disruption = scale*cost*downtime
    labor = scale*.1*len(ix)
    loss = threat+disruption+labor
    return dict(C=100*(1-review.mean()), CA=100*auto.mean(), L=loss,
                threat=threat, disruption=disruption, labor=labor,
                D=downtime, H=peak, wait=(delay-1).mean() if len(ix) else 0)


def trial(p,y,seed,servers=4,frozen=None,cost=2.):
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(y),10000,replace=False)
    p,y = p[idx],y[idx].astype(bool)
    clock = np.sort(rng.uniform(0,600,len(idx)))
    duration = np.where(rng.random(len(idx)) < .05,3.,1.)
    none = np.zeros_like(y)
    active = 1.1*cost*(1-p) < 4.5*p
    policies = [(b,1.,r,a) for b,r,a in [
        ("monitor",none,none),("B0",none,p>=.5),("B1",none,active),
        ("B7",none,y),("B8",~none,none)]]
    for tau in np.arange(21)/20:
        policies.extend([("B4",tau,1-np.abs(2*p-1)>tau,active),
                         ("B5",tau,1-np.abs(2*p-1)>tau,p>=.5)])
    if frozen is not None:
        policies = [(b,t,r,a) for b,t,r,a in policies if (b,t) in frozen]
    return pd.DataFrame([dict(model=b,tau=t,seed=seed,
        **replay(p,y,r,a,clock,duration,servers,cost)) for b,t,r,a in policies])


def summarize(raw):
    g = raw.groupby(["model","tau"])
    df = g.mean().drop(columns="seed")
    for k in LIMIT:
        df[k+"95"] = g[k].quantile(.95)
        df[k+"05"] = g[k].quantile(.05)
    df["ok"] = np.logical_and.reduce([df[k+"95"]<=v for k,v in LIMIT.items()])
    return df.reset_index()


def external():
    file = ROOT/"Wednesday-14-02-2018_TrafficForML_CICFlowMeter.csv"
    cols = ["Flow Duration","Tot Fwd Pkts","Tot Bwd Pkts","Label"]
    d = pd.read_csv(file,usecols=cols)[cols]
    d.columns = FEATURES+["label"]
    print(d.label.value_counts())
    assert set(d.label)=={"Benign","FTP-BruteForce","SSH-Bruteforce"}
    d.label = (d.label!="Benign").astype(int)
    d.dur /= 1e6
    valid = (np.isfinite(d[FEATURES]) & (d[FEATURES]>=0)).all(axis=1)
    print("Invalid CIC", (~valid).sum(), d.loc[~valid, FEATURES].min())
    return d.loc[valid]


def evaluate(name, data, score, servers=4, frozen=None):
    p = score(data)
    y = data.label.to_numpy()
    pred = p>=.5
    group = np.minimum((10*p).astype(int),9)
    ece = np.abs(np.bincount(group,weights=y-p)).sum()/len(y)
    print(name,len(p),np.round([precision_score(y,pred),recall_score(y,pred),
          f1_score(y,pred),matthews_corrcoef(y,pred),average_precision_score(y,p),
          brier_score_loss(y,p),ece,log_loss(y,p)],5))
    raw = pd.concat([trial(p,y,i,servers,frozen) for i in range(42,62)])
    raw.to_csv(OUT/f"{name}_runs.csv",index=False)
    df = summarize(raw)
    df.to_csv(OUT/f"{name}.csv",index=False)
    return df


def prepare():
    def load(split):
        return pd.read_csv(ROOT/f"unswnb-15/data/UNSW_NB15_{split}-set.csv",
                           usecols=FEATURES+["label","service","attack_cat"])
    train,test = load("testing"),load("training")
    fit,cal,val = np.split(np.random.default_rng(42).permutation(len(train)),[-40000,-20000])
    x,y = train[FEATURES],train.label
    model = XGBClassifier(n_estimators=100,max_depth=5,learning_rate=.1,n_jobs=2,random_state=42)
    model.fit(x.iloc[fit],y.iloc[fit])
    def raw(d):
        return model.predict_proba(d[FEATURES])[:,1].astype(float)
    iso = IsotonicRegression(out_of_bounds="clip").fit(raw(train.iloc[cal]),y.iloc[cal])
    def score(d):
        return iso.predict(raw(d))
    return train, test, train.iloc[val], score


def main():
    OUT.mkdir(exist_ok=True)
    train, test, validation, score = prepare()
    ranking(train,test)
    v = evaluate("selection",validation,score)
    selected = v[v.ok].sort_values(["C","L","tau"],ascending=[False,True,True]).drop_duplicates("model")
    selected.to_csv(OUT/"selected.csv",index=False)
    print(selected.round(2).to_string(index=False))
    for name,data,n in [("UNSW",test,4),("two",test,2),("CIC",external(),4)]:
        result = evaluate(name,data,score,n,set(zip(selected.model,selected.tau)))
        print(result.merge(selected[["model","tau"]]).round(2).to_string(index=False))
    def losses(name):
        d = pd.read_csv(OUT/f"{name}_runs.csv")
        return d[d.model=="B4"].set_index("seed").L
    delta = (losses("two")-losses("UNSW")).to_numpy()
    sample = np.random.default_rng(42).choice(delta,(10000,len(delta))).mean(axis=1)
    print("Paired Monte Carlo difference",delta.mean(),np.quantile(sample,[.025,.975]))
    fig,axes = plt.subplots(2,2,figsize=(10,6),layout="constrained")
    b = v[v.model=="B4"]
    for ax,k,title in zip(axes.flat,["C","L","D","H"],["Automatic decisions (%)",
        "Loss per 1,000 flows","Cumulative flow-disruption minutes","Peak reviews per rolling hour"]):
        ax.plot(b.tau,b[k],".-",color="#006b80",label="Mean")
        if k in LIMIT:
            ax.fill_between(b.tau,b[k+"05"],b[k+"95"],color="#89cfcc",alpha=.45,label="P05–P95")
            ax.axhline(LIMIT[k],color="#bc4324",ls="--",label="Limit")
        ax.scatter(b.tau[b.ok],b[k][b.ok],facecolors="none",edgecolors="#087439",s=76,label="Feasible")
        ax.set(title=title,xlabel="Uncertainty threshold")
        ax.grid(alpha=.2)
    axes[0,1].legend(fontsize=8)
    fig.savefig(HERE.parent/"figure12/l12_06_boundary.png",dpi=180)


if __name__ == "__main__":
    main()
