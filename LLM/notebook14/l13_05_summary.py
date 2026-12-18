"""Aggregate paired simulation outcomes by partition before computing intervals."""
import numpy as np
import pandas as pd
from scipy.stats import t
from l13_04_factorial import OUT,HERE

df=pd.read_csv(OUT/"outcomes.csv")
group=["mode","domain","profile"]
unit=group+["seed","client"]
assert len(df)==6720 and not df.duplicated(unit+["policy"]).any()
assert (df.groupby(unit)[["rate","n","available","reports"]].nunique()==1).all().all()
assert np.allclose(df.episodes,df.fp+df.miss)
assert (df.unresolved<=df.miss).all()
assert np.allclose(df.minutes,df.episodes*df.restricted_mean)
assert (df.groupby(unit).size()==14).all()
metrics=["loss","fp","miss","minutes","unresolved","active","brier","available","reports","rate","episodes"]
summary=df.groupby(group+["policy"])[metrics].mean()
summary.to_csv(OUT/"summary.csv")
contrasts=[]
for metric in ["loss","minutes","unresolved","fp","miss"]:
    x=df.pivot(index=unit,columns="policy",values=metric)
    v=pd.DataFrame(dict(training=(x.F0-x.F1+x.F2-x.F3)/2,
        sharing=(x.F0-x.F2+x.F1-x.F3)/2,
        interaction=(x.F1-x.F3)-(x.F0-x.F2),joint=x.F0-x.F3,
        local_share=x.F0-x.F2,fed_share=x.F1-x.F3,
        weights=x.F4-x.F3,binary=x.F1-x.F5,quant=x.F1-x.F6,
        conflict_weight=x.F11-x.F7,dedup=x.F8-x.F7,combined=x.F9-x.F7,
        aged=x.F1-x.F10),index=x.index)
    assert np.allclose(v.training+v.sharing,v.joint)
    v.to_csv(OUT/f"paired_{metric}.csv")
    for key,d in v.groupby(level=group):
        mu=d.groupby(level="seed").mean()
        lo=d.groupby(level="seed").min()
        for label in mu:
            z=mu[label]
            hw=t.ppf(.975,len(z)-1)*z.sem()
            contrasts.append(dict(zip(group,key),metric=metric,contrast=label,mean=z.mean(),
                lower=z.mean()-hw,upper=z.mean()+hw,worst=lo[label].mean(),
                harmed=(d[label]<0).mean(),all_positive=(lo[label]>0).sum(),
                masked=((z>0)&(lo[label]<0)).sum(),positive=(z>0).sum()))
stats=pd.DataFrame(contrasts)
stats.to_csv(OUT/"contrasts.csv",index=False)
print(summary.loc["shift","UNSW","varied"].round(3).to_string())
print(stats.query("mode=='shift' and profile=='varied' and metric=='loss'").round(2).to_string(index=False))
print(stats.query("domain=='UNSW' and contrast=='joint' and metric in ['minutes','loss','unresolved']").round(2).to_string(index=False))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
figdir=HERE.parent/"figure14"
figdir.mkdir(exist_ok=True)
colors=["#155E75","#B45309","#6D4A93","#177B57"]
def axes(ax):
    ax.spines[["top","right","left"]].set_visible(False)
    ax.grid(axis="x",color="#D4DBE3",lw=.65)
    ax.set_axisbelow(True)
    ax.axvline(0,color="#263747",lw=1)
fig,axs=plt.subplots(1,2,figsize=(10,4.2),layout="constrained")
for ax,domain in zip(axs,["UNSW","CIC"]):
    axes(ax)
    z=stats.query("mode=='shift' and domain==@domain and profile=='varied' and metric=='loss'").set_index("contrast")
    for i,key in enumerate(["training","sharing","interaction","joint"]):
        r=z.loc[key]
        ax.errorbar(r["mean"],3-i,xerr=r.upper-r["mean"],fmt="o",color=colors[i],capsize=5,lw=2.5)
    ax.set_yticks([3,2,1,0],["Training","Sharing","Interaction","Joint"])
    ax.set_title({"UNSW":"UNSW-NB15","CIC":"CIC transfer"}[domain],loc="left",weight="bold")
    ax.set_xlabel("Loss reduction per 1,000 flows")
    ax.margins(y=.2,x=.15)
fig.savefig(figdir/"l13_effects.png",dpi=220)
plt.close(fig)
v=pd.read_csv(OUT/"paired_loss.csv").query("mode=='shift' and domain=='UNSW' and profile=='varied'")
fig,axs=plt.subplots(1,2,figsize=(10,4.2),layout="constrained")
for ax,label,title in zip(axs,["joint","fed_share"],["Joint benefit vs. local","Sharing benefit after federation"]):
    axes(ax)
    for i in range(4):
        r=v.loc[v.client==i,label].to_numpy()
        ax.scatter(r,i+np.linspace(-.16,.16,len(r)),color=colors[i],s=16,alpha=.65)
        ax.scatter(r.mean(),i,marker="D",s=62,color="#17273B",edgecolor="white")
    ax.set_yticks(range(4),["A","B","C","D"])
    ax.invert_yaxis()
    ax.set_title(title,loc="left",weight="bold")
    ax.set_xlabel("Loss reduction per 1,000 flows")
    ax.margins(y=.15)
fig.savefig(figdir/"l13_clients.png",dpi=220)
plt.close(fig)
