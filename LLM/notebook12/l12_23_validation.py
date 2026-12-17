"""Local revision 5. Run after stages 10, 14 and 20."""
import numpy as np
import pandas as pd
from l12_22_auc_audit import audit, HERE
from l12_10_joint import OUT as PREV
from l12_10_joint import GRID, stream, replay, summarize, BASE

OUT = HERE/"out_l12_23"
V4 = HERE/"out_l12_20"


def target():
    p,y,ca,te,scores = audit()
    idx = np.load(V4/"indices.npz")
    pick = idx["pick"]
    np.testing.assert_array_equal(np.sort(np.concatenate([idx[k] for k in idx.files])),np.sort(te))
    b9 = pd.read_csv(V4/"target_b9.csv").assign(policy="B9")
    rows, runs = [], {}
    for name in ("D1","D2","D3","D4"):
        if name in ("D1","D2"):
            a = np.load(PREV/f"{name}_arrays.npz")["CIC"]
            np.testing.assert_array_equal(y,a[:,3])
            raw, prob = a[:,2],a[pick,0]
        else:
            raw = p
            prob = scores[name][np.argsort(te)[np.searchsorted(np.sort(te),pick)]]
        data = np.column_stack([prob,prob,raw[pick],y[pick]])
        nc = np.sort(np.where(y[ca]==1,1-raw[ca],raw[ca]))
        q = np.r_[-np.inf,nc,np.inf][np.ceil((1-GRID)*(len(ca)+1)).astype(int)]
        events = [stream(data,14000+j) for j in range(200)]
        control = summarize(np.array([replay(*e,2,0.,0.) for e in events]))
        ref = b9[(b9.model==name)&(b9.tau==0)].iloc[0]
        np.testing.assert_allclose(list(control.values()),ref[list(control)].to_numpy(float))
        if name=="D1":
            for label in ("monitor","oracle"):
                r = []
                for e in events:
                    score = e[3] if label=="oracle" else np.zeros_like(e[0])
                    r.append(replay(score,*e[1:],0,1.,0.))
                runs[label] = np.array(r)
                rows.append(dict(model="all",policy=label,**summarize(runs[label])))
        for policy,f in [("B4",0),("B6",4)]:
            key = name+policy
            if key=="D4B6":
                runs[key] = runs["D3B6"]
            else:
                runs[key] = np.array([[replay(*e,f,t,q[i]) for e in events]
                                      for i,t in enumerate(GRID)])
            for i,t in enumerate(GRID):
                rows.append(dict(model=name,policy=policy,tau=t,
                                 quantile=q[i] if f==4 else None,**summarize(runs[key][i])))
            print(key,flush=True)
        del events
    df = pd.concat([b9,pd.DataFrame(rows)],ignore_index=True)
    df.to_csv(OUT/"target.csv",index=False)
    np.savez_compressed(OUT/"target_runs.npz",**runs)
    print(df.groupby(["model","policy"])[["D","H","L","violations"]].min())
    assert (df[df.model!="all"].upper>.05).all(), "Continue eligible candidates on check split"


def local():
    data = np.load(PREV/"D1_arrays.npz")["check"]
    limits = {"strict":([500,350,150],.01),"base":(BASE,.05),"relaxed":([800,650,250],.1)}
    rows, runs = [], {}
    for name,f,t in [("B4",0,.46),("B9",2,.31)]:
        for start,n in [(9000,200),(23000,500)]:
            a = np.array([replay(*stream(data,j),f,t,0.) for j in range(start,start+n)])
            runs[f"{name}_{start}"] = a
            for scenario,(lim,risk) in limits.items():
                if start==9000 and scenario!="base":
                    continue
                m = 100*(1-a[:,2:5]/lim).min(axis=1)
                stats = summarize(a,lim)
                assert (m<0).sum()==stats["violations"]
                rows.append(dict(policy=name,start=start,n=n,scenario=scenario,risk=risk,
                                 margin=m.mean(),p05=np.quantile(m,.05),**stats))
    for kind in ("flat1","var1","flat1875","var1875"):
        vals = []
        for seed in range(3000,3200):
            e = list(stream(data,seed,"asset"))
            v = e[6]
            mean = 1. if kind.endswith("1") else 1.875
            e[6] = v*mean/v.mean() if kind.startswith("var") else np.full_like(v,mean)
            vals.append(replay(*e,2,.31,0.))
        runs[kind] = np.array(vals)
        rows.append(dict(policy="B9",start=3000,n=200,scenario=kind,**summarize(runs[kind])))
    np.savez_compressed(OUT/"local_runs.npz",**runs)
    df = pd.DataFrame(rows)
    df.to_csv(OUT/"local.csv",index=False)
    print(df.round(5).to_string(index=False),flush=True)


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    local()
    target()
