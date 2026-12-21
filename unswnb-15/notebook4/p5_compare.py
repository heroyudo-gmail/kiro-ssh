"""Paper 5 paired comparisons from saved predictions' metrics. No refitting."""
from pathlib import Path
from itertools import product
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
dest = root / "paper5_results"
groups = [
    (["A0","A3","A2","A4","A5","A1"],
     ["A0\nAll features","A3\nRandom","A2\nLowest SHAP","A4\nHighest shift","A5\nHighest gain","A1\nHighest SHAP"]),
    (["B0","B1","B2","B3","B4","B6-0.25","B6-0.5","B6-0.75"],
     ["B0\nSource","B1\nThreshold","B2\nTarget","B3\nJoint","B4\nHybrid","B6\n25%","B6\n50%","B6\n75%"])]

def summarize():
    key = ["src","seed","k"]
    metrics = ["mcc","auc","recall","fpr"]
    r = pd.read_csv(dest/"removal.csv")
    c = pd.read_csv(dest/"controls.csv").query("k != 'same16'")
    assert len(r)==240 and len(c)==80 and not c.duplicated(key).any()
    assert r.query("k=='A3'").groupby(key).size().eq(20).all()
    assert not r.query("k!='A3'").duplicated(key).any()
    for frame in (r,c):
        tp,tn,fp,fn = (frame[x].astype(float) for x in ["tp","tn","fp","fn"])
        denom = np.sqrt((tp+fp)*(tp+fn)*(tn+fp)*(tn+fn))
        np.testing.assert_allclose(frame.mcc, ((tp*tn-fp*fn)/denom).fillna(0),atol=1e-12)
    # Collapse the twenty random removals within each seed before pairing.
    data = pd.concat([r.groupby(key)[metrics].mean().reset_index(),
                      c.query("k=='B0'").assign(k="A0"),c],ignore_index=True)
    expected = set(product([17,18],[1,7,42,123,2024],groups[0][0]+groups[1][0]))
    assert set(map(tuple,data[key].values))==expected and len(data)==len(expected)
    means = data.groupby(["src","k"])[metrics].mean()
    means.to_csv(dest/"baseline_means.csv")
    rows=[]
    signs=np.array(list(product([-1,1],repeat=5)))
    for year in (17,18):
        wide=data[data.src==year].pivot(index="seed",columns="k",values="mcc")
        for focus,refs in [("A1",groups[0][0][:-1])]+[(b,groups[1][0][:5]) for b in groups[1][0][-3:]]:
            for ref in refs:
                diff=wide[focus]-wide[ref]
                p=(abs(signs@diff.values)>=abs(diff.sum())-1e-12).mean()
                rows.append(dict(src=year,method=focus,baseline=ref,delta=diff.mean(),
                                 higher=(diff>0).sum(),equal=(diff==0).sum(),lower=(diff<0).sum(),
                                 min_delta=diff.min(),max_delta=diff.max(),p_two_sided=p))
    pairs=pd.DataFrame(rows)
    assert len(pairs)==40 and pairs.p_two_sided.min()>=.0625
    pairs.to_csv(dest/"baseline_pairs.csv",index=False)
    return means

def chart(means):
    fig,axs=plt.subplots(2,1,figsize=(11.5,8))
    fig.subplots_adjust(left=.08,right=.985,top=.88,bottom=.09,hspace=.52)
    titles=["(a) Removing five features without target labels",
            "(b) Adaptation with 500 target labels and the source reference (B0)"]
    for i,(keys,labels) in enumerate(groups):
        ax=axs[i]
        x=np.arange(len(keys))
        boundary=4.5
        ax.axvspan(boundary,len(keys)-.5,color="#EDF5F2",zorder=-2)
        ax.axvline(boundary,color="#7C9598",ls=":",lw=1)
        for year,offset,color in [(17,-.2,"#315B93"),(18,.2,"#AD4617")]:
            vals=means.loc[year].loc[keys,"mcc"]
            bars=ax.bar(x+offset,vals,width=.37,color=color,label=f"20{year} → 20{35-year}")
            ax.bar_label(bars,fmt="%.3f",padding=3,fontsize=9,color=color)
        ax.set_xlim(-.5,len(keys)-.5)
        ax.set_ylim(*[(-.28,.18),(-1.10,.86)][i])
        ax.set_xticks(x,labels,fontsize=10)
        ax.set_title(titles[i],loc="left",fontsize=12,weight="bold",color="#162F47",pad=10)
        ax.set_ylabel("Mean MCC",fontsize=11)
        ax.set_axisbelow(True)
        ax.grid(axis="y",color="#D9E1E8",lw=.7)
        ax.axhline(0,color="#314862",lw=1)
        ax.tick_params(length=0,pad=6)
        ax.spines[:].set_visible(False)
    fig.legend(*axs[0].get_legend_handles_labels(),loc="upper center",ncol=2,frameon=False,fontsize=12)
    fig.savefig(root/"figure-p5-method/fig7_baselines.png",dpi=180)
    plt.close(fig)

if __name__=="__main__":
    chart(summarize())
