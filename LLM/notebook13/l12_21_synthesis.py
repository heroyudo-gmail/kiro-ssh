"""Reproduce the manuscript's paired interaction and reliability plot offline."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = HERE/"out_l12_20"


def main():
    p = pd.read_csv(HERE/"out_l12_14/paired_panel.csv").pivot(
        index="seed", columns="policy", values="L")
    assert p.shape == (200, 4) and p.notna().all().all()
    effect = (p.B10-p.B9)-(p.B3-p.B4)
    boot = np.random.default_rng(42).choice(effect.to_numpy(), (10000,len(p))).mean(1)
    lo,hi = np.quantile(boot,[.025,.975])
    print(effect.mean(),lo,hi)
    effect.to_csv(OUT/"interaction.csv",header=["difference_of_differences"])
    bins = pd.read_csv(OUT/"bins.csv")
    metrics = pd.read_csv(OUT/"calibration.csv").set_index("model")
    fig,axes = plt.subplots(1,3,figsize=(11,4.4))
    fig.subplots_adjust(left=.07,right=.98,top=.78,bottom=.24,wspace=.22)
    for ax,name,title,color in zip(axes,["D3","D4","constant"],
            ["D3 · Source calibration","D4 · Target calibration","Constant prevalence"],
            ["#a13f28","#096c77","#344f82"]):
        d = bins[bins.model==name]
        assert d["count"].sum()==1038084
        ece = np.average(abs(d.actual-d.prediction),weights=d["count"])
        np.testing.assert_allclose(ece,metrics.loc[name,"ECE"])
        ax.plot([0,1],[0,1],ls="--",color="#8491a3",lw=1)
        ax.scatter(d.prediction,d.actual,s=28+235*d["count"]/1038084,
                   facecolor=color,edgecolor="white",linewidth=.7,zorder=3)
        ax.set(xlim=(-.055,1.055),ylim=(-.055,1.055),aspect="equal",
               xticks=np.arange(0,1.1,.25),yticks=np.arange(0,1.1,.25))
        ax.grid(color="#e1e8ec",lw=.6)
        ax.set_title(title+f"\nECE = {ece:.4f}",fontsize=11,color=color,weight="bold")
        ax.tick_params(length=0,labelsize=8)
        for s in ax.spines.values():
            s.set_visible(False)
        if name=="D4":
            ax.annotate("70 flows",(.287,.9),(.42,.86),fontsize=9,
                        arrowprops=dict(arrowstyle="-",color=color))
    axes[0].set_ylabel("Observed attack fraction")
    fig.text(.52,.125,"Mean predicted probability",ha="center",fontsize=10)
    fig.text(.52,.035,"CIC, 14 February 2018   /   1,038,084 flows   /   10 equal-width bins   /   Dashed line: perfect calibration",ha="center",fontsize=9)
    fig.savefig(HERE.parent/"figure13/l12_21_reliability.png",dpi=180)


if __name__=="__main__":
    main()
