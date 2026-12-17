"""Reproduce aggregate checks and temporal block summaries for revision 3."""
from l13_15_certify import OUT,HERE
import numpy as np
import pandas as pd
from scipy.stats import t
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def interval(x):
    half=t.ppf(.975,len(x)-1)*x.sem()
    return x.mean(),x.mean()-half,x.mean()+half

f=pd.read_csv(HERE/"out_l13_12/cicmulti_families.csv")
for label,a in f.groupby("family"):
    z=a.groupby("seed").mean(numeric_only=True)
    print(label,a.attack_rate.mean(),a.loss_F2.mean(),interval(z.loss_F1-z.loss_F3-z.loss_F0+z.loss_F2))
p=pd.read_csv(OUT/"policies.csv")
d=pd.read_csv(OUT/"risk.csv")
assert len(p)==4320//2 and len(d)==540
np.testing.assert_allclose(p.change,p.good+p.bad)
assert (p.accept<=p.available).all()
a=p.groupby(["domain","policy"]).mean(numeric_only=True)
a["per100"]=100*a.gain/a.change
flag=p.groupby(["domain","policy","seed"]).change.max().gt(0)
risk=d.set_index(["domain","policy","seed"]).sort_index()
assert flag.equals(risk.active.rename('change'))
a["active_pass"]=(flag&(risk.upper<=.05)).groupby(level=[0,1]).sum()
a["active"]=flag.groupby(level=[0,1]).sum()
a["tail"]=risk.cvar.groupby(level=[0,1]).mean()
a.to_csv(OUT/"benchmarks.csv")
print(a[['active','active_pass']])
for key,g in d[d.policy.isin(['G0','adaptive'])].groupby(["domain","policy"]):
    print(key,interval(g.cvar))
m=pd.read_csv(OUT/"mechanism.csv")
np.testing.assert_allclose(m.toward+m.away,m.gain,atol=1e-8)
z=pd.read_csv(OUT/"sfm.csv").pivot(index=['domain','seed','client'],columns='model',values='loss')
for dom,v in z.groupby(level=0):
    print('SFM',dom,interval((v.fed-v.fed_share-v.local+v.local_share).groupby(level=1).mean()))
h=pd.read_csv(OUT/"hour.csv").groupby(["policy","hour"])[["gain","n"]].sum()
rng=np.random.default_rng(1213)
for key,g in h.groupby(level=0):
    idx=rng.integers(len(g),size=(5000,len(g)))
    x=1000*g.gain.values[idx].sum(axis=1)/g.n.values[idx].sum(axis=1)
    print(key,1000*g.gain.sum()/g.n.sum(),np.quantile(x,[.025,.975]))
h.to_csv(OUT/"clock_blocks.csv")
fig,axs=plt.subplots(1,2,figsize=(10,4),layout="constrained")
for ax,col,title in zip(axs,["gain","tail"],["Benefit relative to F1","Worst-recipient CVaR (95%)"]):
    for j,(policy,label,color) in enumerate([("G0","RACE","#155e75"),("adaptive","Adaptive","#bd5016"),("hard","Hard stop","#60558a")]):
        v=a.loc[[(k,policy) for k in ("test","day","multi")],col].values
        ax.bar(np.arange(3)+(j-1)*.23,v,.22,label=label,color=color)
    ax.set_xticks(np.arange(3),["UNSW","CIC one day","CIC pooled"])
    ax.set_title(title,loc="left",weight="bold")
    ax.set_ylabel("Loss units per 1,000 flows")
    ax.spines[["right","top"]].set_visible(False)
    ax.axhline(0,color="#263747",lw=1)
fig.legend(*axs[0].get_legend_handles_labels(),loc="outside upper center",ncol=3,frameon=False)
fig.savefig(HERE.parent/"figure13/l13_adaptive.png",dpi=200)
