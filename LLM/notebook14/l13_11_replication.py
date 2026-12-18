"""Additional 100 partition draws. Same datasets, gates, and test protocol."""
from concurrent.futures import ThreadPoolExecutor
from threadpoolctl import threadpool_limits
import numpy as np
import pandas as pd
from scipy.stats import t,ttest_1samp
from l13_07_models import OUT,arrays,split,CACHE
from l13_04_factorial import train
from l13_08_recipient import trial

def replicate(seed):
    path=OUT/"replications"/f"{seed}.csv"
    if path.exists():
        return pd.read_csv(path)
    A,B=arrays("A"),arrays("B")
    _,ids=split(A,seed)
    pools=[(A[0][s[0]],A[1][s[0]]) for s in ids]
    local,fed=train(pools)
    rows,risk=[],[]
    trial(seed,A,B,rows,[],[],risk,weights=dict(local=local,fed=fed))
    d=pd.DataFrame(rows).groupby(["seed","domain","policy"])[["gain","change","loss","minutes","unresolved"]].mean().reset_index()
    checks=pd.DataFrame(risk).query("eps==25")
    candidates=d.merge(checks, on=["seed","domain","policy"],suffixes=("","_draw"))
    chosen=candidates.query("domain=='validation' and upper<=.05 and gain>=0").sort_values(
        ["change","gain","policy"],ascending=[False,False,True]).iloc[0].policy
    z=d.merge(checks[["domain","policy","upper","cvar"]],how="left")
    z["chosen"]=z.policy==chosen
    assert z.chosen.sum()==3
    z.to_csv(path,index=False)
    return z

if __name__=="__main__":
    (OUT/"replications").mkdir(exist_ok=True)
    with threadpool_limits(limits=1),ThreadPoolExecutor(4) as pool:
        rep=[]
        for z in pool.map(replicate,range(1500,1600)):
            rep.append(z)
            if len(rep)%10==0: print(len(rep),flush=True)
    df=pd.concat(rep,ignore_index=True)
    df.to_csv(OUT/"replication.csv",index=False)
    test=[]
    for domain in ["UNSW","CIC"]:
        d=df[df.domain==domain]
        a=d[d.chosen]
        print(domain,"mean",a[["gain","change","minutes","unresolved","cvar"]].mean())
        print("active/pass",sum(a.change>0),sum((a.change>0)&(a.upper<=.05)),sum(a.upper<=.05))
        x=d.pivot(index="seed",columns="policy",values="loss")
        for name,z in [("interaction",x.F1-x.F3-x.F0+x.F2),("gate_vs_F3",x.F3-x.mean_gate),
                       ("gate_vs_F1",x.F1-x.mean_gate)]:
            half=t.ppf(.975,99)*z.sem()
            test.append(dict(domain=domain,contrast=name,mean=z.mean(),lower=z.mean()-half,
                         upper=z.mean()+half,p=ttest_1samp(z,0).pvalue))
    a=pd.DataFrame(test).sort_values("p")
    a["holm"]=np.minimum(1,np.maximum.accumulate(a.p.values*np.arange(len(a),0,-1)))
    a.to_csv(OUT/"replication_holm.csv",index=False)
    print(a)
