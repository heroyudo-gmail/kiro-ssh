"""Offline experiments. Freeze selection before new random streams and transfer."""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
from scipy.stats import beta
from numba import njit
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import f1_score, matthews_corrcoef, brier_score_loss
from xgboost import XGBClassifier
from l12_06_boundary import ROOT, HERE, FEATURES, LIMIT

OUT = HERE/"out_l12_10"
GRID = np.arange(101)/100
N = 200
KEYS = ["coverage","active","L","D","H","wait","set_hit"]
BASE = np.array(list(LIMIT.values()))
FAMILIES = {"B4":0,"B5":1,"B9":2,"U2":3,"B6":4}
START = {"search":2000,"check":3000,"UNSW":4000,"CIC":5000,"novel":6000}


@njit(cache=True)
def replay(p, sd, raw, y, clock, duration, v, service, err, analysts, acc, family, tau, q,
           service_value=None):
    # Only realized losses and diagnostics can observe outcomes.
    count = len(p)
    free = np.zeros(analysts)
    arrivals = np.empty(count)
    starts = np.empty(count)
    begun = 0
    weighted = 0.
    left = nr = na = peak = hits = 0
    loss = downtime = wait = 0.
    for i in range(count):
        z = clock[i]
        prob = p[i]
        monitor = 5.*v[i]*prob
        sv = 1. if service_value is None else service_value[i]
        active = .5*v[i]*prob + 2.2*sv*(1.-prob)
        act = active < monitor
        review = 1.-abs(2.*prob-1.) > tau
        if family == 1:
            act = prob >= .5
        elif family == 2 or family == 5:
            # Commission a review only if expected savings exceed a shadow price.
            j = np.argmin(free)
            t = max(0.,free[j]-z)+1.
            threat = acc*min(5.,.5+.2*t)+(1.-acc)*5.
            rc = .1 + prob*v[i]*threat + (1.-prob)*(1.-acc)*2.2*sv
            threshold = tau
            if family == 5:
                while begun < nr and starts[begun] <= z:
                    begun += 1
                while left < nr and arrivals[left] <= z-60.:
                    left += 1
                # No extra active intervention or high-impact release due to pressure.
                if not act and monitor < 1. and v[i] <= 1. and sv <= 1.:
                    threshold += .1*min(1.,(nr-begun)/20.) + .1*min(1.,(nr-left)/200.)
            review = min(monitor,active)-rc > threshold
        elif family == 3:
            review = 2.*sd[i] > tau
        elif family == 4:
            benign = raw[i] <= q
            attack = 1.-raw[i] <= q
            hits += int(attack if y[i] else benign)
            review = benign == attack
            act = attack
        if review:
            j = np.argmin(free)
            w = max(free[j]-z,0.)
            wait += w
            t = w+service[i]
            free[j] = z+t
            arrivals[nr] = z
            starts[nr] = z+w
            nr += 1
            while left < nr and arrivals[left] <= z-60.:
                left += 1
            peak = max(peak,nr-left)
            loss += .1
            if y[i]:
                loss += v[i]*(5. if err[i] >= acc else min(5.,.5+.2*t))
            elif err[i] >= acc:
                downtime += duration[i]
                weighted += duration[i]*sv
        elif act:
            na += 1
            if y[i]:
                loss += .5*v[i]
            else:
                downtime += duration[i]
                weighted += duration[i]*sv
        elif y[i]:
            loss += 5.*v[i]
    return (100.*(count-nr)/count,100.*na/count,1000.*(loss+2.*weighted)/count,
            downtime,peak,wait/max(nr,1),hits/count)


def stream(data, seed, scenario="base", size=10000):
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(data),size,replace=False)
    clock = np.sort(rng.uniform(0,600,size))
    duration = np.where(rng.random(size)<.05,3.,1.)
    assets = rng.choice(np.array([.5,1.,2.,4.]),size)
    times = rng.choice(np.array([.5,1.,2.]),size,p=[.4,.4,.2])
    errors = rng.random(size)
    if scenario in ("burst","combined"):
        clock = np.where(clock < 180,clock/3.,60.+(clock-180)*540/420)
    if scenario not in ("asset","combined"):
        assets.fill(1.)
    if scenario not in ("analyst","combined"):
        times.fill(1.)
        acc = 1.
    else:
        acc = .95
    return (*data[idx].T.copy(),clock,duration,assets,times,errors,4,acc)


def mapped(d, mode):
    x = d[FEATURES].copy()
    if mode == "D2":
        x["tcp"] = (d.proto=="tcp").astype(int)
        x["udp"] = (d.proto=="udp").astype(int)
        total = x.spkts+x.dpkts
        x["share"] = x.dpkts/total.clip(lower=1)
        x["pps"] = total/x.dur.clip(lower=1e-6)
    return x


def load_data():
    def load(split):
        return pd.read_csv(ROOT/f"unswnb-15/data/UNSW_NB15_{split}-set.csv",
                           usecols=FEATURES+["proto","label"])
    a,b = load("testing"),load("training")
    path = ROOT/"Wednesday-14-02-2018_TrafficForML_CICFlowMeter.csv"
    with path.open("rb") as f:
        (OUT/"cic_sha256.txt").write_text(hashlib.file_digest(f,"sha256").hexdigest())
    cols = ["Flow Duration","Tot Fwd Pkts","Tot Bwd Pkts","Protocol","Label"]
    c = pd.read_csv(path,usecols=cols)[cols]
    c.columns = FEATURES+["proto","label"]
    assert set(c.label)=={"Benign","FTP-BruteForce","SSH-Bruteforce"}
    c.label = (c.label!="Benign").astype(int)
    c.dur /= 1e6
    c.proto = c.proto.map({6:"tcp",17:"udp"}).fillna("other")
    c = c.loc[(np.isfinite(c[FEATURES]) & (c[FEATURES]>=0)).all(axis=1)]
    assert len(c)==1048570
    return a,b,c


def prepare(source,mode):
    a,b,c = source
    x = mapped(a,mode)
    fit,cal,val = np.split(np.random.default_rng(42).permutation(len(a)),[-40000,-20000])
    models = []
    for seed in range(42,47):
        rows = fit if seed==42 else np.random.default_rng(seed).choice(fit,len(fit))
        model = XGBClassifier(n_estimators=100,max_depth=5,learning_rate=.1,n_jobs=2,random_state=seed)
        model.fit(x.iloc[rows],a.label.iloc[rows])
        models.append(model)
    ca = models[0].predict_proba(x.iloc[cal])[:,1].astype(float)
    iso = IsotonicRegression(out_of_bounds="clip").fit(ca,a.label.iloc[cal])
    # Conformal scores are computed from the uncalibrated frozen model only.
    scores = np.sort(np.where(a.label.iloc[cal].values==1,1-ca,ca))
    rank = np.ceil((1.-GRID)*(len(scores)+1)).astype(int)
    q = np.r_[-np.inf,scores,np.inf][rank]
    ref = x.drop_duplicates()
    novel = mapped(b,mode).merge(ref,how="left",indicator=True,sort=False)._merge.eq("left_only")
    domains = {"search":a.iloc[val],"UNSW":b,"CIC":c,"novel":b.loc[novel.values]}
    metrics = []
    sets = {}
    for name,d in domains.items():
        z = mapped(d,mode)
        y = d.label.to_numpy()
        ensemble = np.stack([m.predict_proba(z)[:,1].astype(float) for m in models])
        raw = ensemble[0]
        p = iso.predict(raw)
        sets[name] = np.column_stack([p,ensemble.std(axis=0),raw,y])
        g = np.minimum((10*p).astype(int),9)
        metrics.append(dict(domain=name,n=len(y),F1=f1_score(y,p>=.5),
             MCC=matthews_corrcoef(y,p>=.5),Brier=brier_score_loss(y,p),
             ECE=np.abs(np.bincount(g,weights=y-p)).sum()/len(y)))
    sets["check"] = sets["search"]
    pd.DataFrame(metrics).to_csv(OUT/f"{mode}_metrics.csv",index=False)
    np.savez(OUT/f"{mode}_arrays.npz",**sets,q=q)
    return sets,q


def upper(k,n=N):
    return 1. if k==n else beta.ppf(.95,k+1,n-k)


def summarize(a,limits=BASE):
    k = int((a[:,2:5]>limits).any(axis=1).sum())
    return {**dict(zip(KEYS,a.mean(axis=0))),"violations":k,"upper":upper(k,len(a))}


def evaluate(mode,sets,q):
    candidates = [(name,i) for name in FAMILIES for i in range(len(GRID))]
    results = np.empty((len(candidates),N,len(KEYS)))
    for j in range(N):
        e = stream(sets["search"],START["search"]+j)
        for k,(name,i) in enumerate(candidates):
            results[k,j] = replay(*e,FAMILIES[name],GRID[i],q[i])
    np.save(OUT/f"{mode}_search.npy",results)
    summary = pd.DataFrame([dict(policy=name,i=i,**summarize(r))
                            for (name,i),r in zip(candidates,results)])
    summary.to_csv(OUT/f"{mode}_grid.csv",index=False)
    # Prespecified selection: empirical joint violation <=5%, then independent check.
    chosen = summary[summary.violations<=10].sort_values(
        ["coverage","L","i"],ascending=[False,True,True]).drop_duplicates("policy")
    chosen.to_csv(OUT/f"{mode}_chosen.csv",index=False)
    print(mode,chosen.round(3).to_string(index=False),flush=True)
    fixed = dict(zip(chosen.policy,chosen.i))
    fixed["legacy"] = 55
    fixed["conformal05"] = 5
    rows = []
    saved = {}
    for domain in ["check","UNSW","CIC","novel"]:
        for scenario in (["base","asset","analyst","burst","combined"] if domain=="check" else ["base"]):
            for name,i in fixed.items():
                family = {"legacy":0,"conformal05":4}.get(name,FAMILIES.get(name))
                a = np.array([replay(*stream(sets[domain],START[domain]+j,scenario),
                             family,GRID[i],q[i]) for j in range(N)])
                saved[f"{domain}_{scenario}_{name}"] = a
                rows.append(dict(domain=domain,scenario=scenario,policy=name,i=i,**summarize(a)))
    np.savez(OUT/f"{mode}_fixed.npz",**saved)
    pd.DataFrame(rows).to_csv(OUT/f"{mode}_fixed.csv",index=False)


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    source = load_data()
    for m in ("D1","D2"):
        print("start",m,flush=True)
        evaluate(m,*prepare(source,m))
