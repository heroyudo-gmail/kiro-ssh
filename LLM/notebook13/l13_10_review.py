"""Summaries for the first promotor review. No selection on test outcomes."""
import numpy as np
import pandas as pd
from scipy.stats import t,ttest_1samp
from l13_07_models import HERE,OUT
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def read(name):
    return pd.read_csv(OUT/(name+".csv"))

p=read("policies")
risk=read("risk")
f=read("frozen")
mlp=read("mlp")
cost=read("permutations")
assert len(f)==240 and len(mlp)==960 and len(risk)==960 and len(cost)==48
assert (f.query("domain=='validation'").upper<=.05).all()
assert (f.groupby(["seed","eps"]).policy.nunique()==1).all()
assert (p.query("policy=='F1'").change==0).all()
print(f.query("eps==25").groupby(["domain","policy"]).size())
print(f.query("eps==25").groupby("domain")[["minutes","unresolved","loss","gain"]].mean())
print(read("metrics").groupby(["domain","model","seed"]).MCC.min().groupby(level=[0,1]).mean())
print(cost.assign(neg=cost.interaction<0).groupby('domain').neg.sum())
tests=[]
for domain in ("UNSW","CIC"):
    x=p[p.domain==domain].groupby(["seed","policy"]).loss.mean().unstack()
    for name,z in [("interaction",x.F1-x.F3-x.F0+x.F2),("gate_vs_F3",x.F3-x.mean_gate),
                   ("gate_vs_F1",x.F1-x.mean_gate)]:
        half=t.ppf(.975,19)*z.sem()
        tests.append(dict(domain=domain,contrast=name,mean=z.mean(),lower=z.mean()-half,
                          upper=z.mean()+half,p=ttest_1samp(z,0).pvalue))
a=pd.DataFrame(tests).sort_values("p")
a["holm"]=np.minimum(1,np.maximum.accumulate(a.p.values*np.arange(len(a),0,-1)))
a.to_csv(OUT/"holm.csv",index=False)
print(a.round(5))
x=mlp.groupby(["mode","seed","model","share"]).loss.mean().unstack(["model","share"])
for model in ["fedavg","prox"]:
    z=x[model][0]-x[model][1]-x.local[0]+x.local[1]
    print(model,z.groupby(level=0).mean(),z.groupby(level=0).sem()*t.ppf(.975,19))
print(mlp.groupby(["mode","domain"]).rate.agg(["min","max"]))
fig,axes=plt.subplots(1,2,figsize=(10,4.2),layout="constrained")
for ax,domain in zip(axes,["UNSW","CIC"]):
    a=f[f.domain==domain]
    active=a.change>0
    ok=a.upper<=.05
    bottom=np.zeros(4)
    for flag,label,col in [(active&ok,"Active, passed","#117568"),(active&~ok,"Active, failed","#B54826"),(~active,"Detector only","#CFD9E4")]:
        height=flag.groupby(a.eps).sum().to_numpy()
        ax.bar(range(4),height,bottom=bottom,label=label,color=col,width=.66)
        for j,n in enumerate(height):
            if n: ax.text(j,bottom[j]+n/2,str(n),ha="center",va="center",color="#182839" if col=="#CFD9E4" else "white",weight="bold")
        bottom+=height
    assert (bottom==20).all()
    ax.set(xticks=range(4),xticklabels=[0,10,25,50],yticks=range(0,21,5),xlabel="Loss tolerance per 1,000 flows")
    ax.set_title(domain,loc="left",weight="bold")
    ax.spines[["top","right"]].set_visible(False)
axes[0].set_ylabel("Partitions out of 20")
fig.legend(*axes[0].get_legend_handles_labels(),loc="outside upper center",ncol=3,frameon=False)
fig.savefig(HERE.parent/"figure13/l13_boundary.png",dpi=210)
