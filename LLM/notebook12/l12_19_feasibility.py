"""Summarize the paired D1-B9 stress runs, without refitting or selecting policies."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

HERE = Path(__file__).resolve().parent
OUT = HERE/"out_l12_10"
SCENARIOS = {
    "base": "Baseline", "asset": "Attack impact", "analyst": "Analyst variability",
    "burst": "Arrival burst", "combined": "Combined stress"
}


def main():
    fixed = pd.read_csv(OUT/"D1_fixed.csv")
    source = np.load(OUT/"D1_fixed.npz")
    rows = []
    for name in SCENARIOS:
        x = source[f"check_{name}_B9"]
        assert x.shape == (200,7) and np.isfinite(x).all()
        ref = fixed.query("domain=='check' and policy=='B9' and scenario==@name").iloc[0]
        np.testing.assert_allclose(x.mean(axis=0),ref.iloc[4:11].astype(float))
        fail = x[:,2:5] > [650,500,200]
        assert fail.any(axis=1).sum()==ref.violations and ref.i==31
        rows.append(dict(scenario=name, coverage=x[:,0].mean(), active=x[:,1].mean(),
                         loss=fail[:,0].sum(), disruption=fail[:,1].sum(),
                         reviews=fail[:,2].sum(), any_limit=fail.any(axis=1).sum()))
    df = pd.DataFrame(rows)
    df.to_csv(OUT/"stress_limits.csv",index=False)
    delta = source["check_combined_B9"][:,0]-source["check_base_B9"][:,0]
    boot = np.random.default_rng(42).choice(delta,(10000,len(delta))).mean(axis=1)
    print("Coverage change (pp), 95% interval, positive pairs:",
          delta.mean(),np.quantile(boot,[.025,.975]),sum(delta>0))
    print(df.to_string(index=False))
    fig,(ax,h) = plt.subplots(1,2,figsize=(10,4.4),gridspec_kw={"width_ratios":[1.25,1]})
    fig.subplots_adjust(left=.20,right=.97,bottom=.20,top=.77,wspace=.12)
    ink = "#17324d"
    y = np.arange(5)
    ax.set(yticks=y,yticklabels=list(SCENARIOS.values()),ylim=(4.5,-.5),
           xlim=(88,98.8),xticks=[88,90,92,94,96,98])
    ax.grid(axis="x",color="#dbe5ed",lw=.8)
    ax.scatter(df.coverage,y,s=72,color="#006e79",zorder=3)
    for j,v in enumerate(df.coverage):
        ax.text(v+.35,j,f"{v:.2f}%",va="center",color=ink,weight="bold")
    vals=df[["loss","disruption","reviews","any_limit"]].to_numpy()
    colors=LinearSegmentedColormap.from_list("risk",["#edf3f6","#ffd2a1","#9b3924"])
    h.imshow(vals,cmap=colors,vmin=0,vmax=200,aspect="auto")
    h.set(yticks=[],xticks=range(4),xticklabels=["Loss","Disruption","Reviews","Any"])
    for (j,k),value in np.ndenumerate(vals):
        h.text(k,j,str(value),ha="center",va="center",weight="bold",
               color="white" if value>140 else ink)
    h.set_xticks(np.arange(-.5,4),minor=True)
    h.set_yticks(np.arange(-.5,5),minor=True)
    h.grid(which="minor",color="white",lw=2)
    for axis,title in [(ax,"Mean automatic coverage (%)"),(h,"Runs exceeding limits (out of 200)")]:
        axis.set_title(title,loc="left",color=ink,fontsize=11,weight="bold",pad=12)
        axis.tick_params(which="both",length=0,pad=7,labelsize=9,colors=ink)
        for edge in axis.spines.values():
            edge.set_visible(False)
    fig.text(.035,.915,"Automatic coverage and operational feasibility",fontsize=16,weight="bold",color=ink)
    fig.text(.035,.045,"D1 / B9   •   Fixed threshold 0.31   •   Four analysts   •   Each run counts once in the Any column.",fontsize=9,color=ink)
    fig.savefig(HERE.parent/"figure12/l12_19_feasibility.png",dpi=200)


if __name__=="__main__":
    main()
