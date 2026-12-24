"""Run with Python, numpy, pandas and matplotlib to rebuild Paper 4 figures 5–10."""
from pathlib import Path
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "figure-p4-focused"
OUT.mkdir(exist_ok=True)
section = (ROOT / "paper4.md").read_text(encoding="utf8").split("## 5. Results")[1].split("## 6.")[0]
tables = [[[v.strip() for v in line.strip("|").split("|")] for line in block.splitlines()[2:]]
          for block in re.findall(r"(?m)(?:^\|.*\|\n)+", section)]
daily, costs, usage, days, sensitivity, ablation = tables

def read(name, index):
    return pd.read_csv(ROOT / "revision4" / (name + ".csv")).set_index(index)

def check(value, printed):
    tolerance = 0.5 * 10 ** -len(printed.partition(",")[2])
    if abs(value - float(printed.replace(",", "."))) > tolerance + 1e-10 or not np.isfinite(value):
        raise ValueError((value, printed))

audit = read("decision_audit", ["day","budget","model"])
for day, model, _, *values in daily:
    row = audit.loc[int(day), 5, model]
    for key, val in zip(["static","ungated","policy"], values, strict=True):
        check(row[key], val)
timing = read("focused/timing", ["model","action"])
for model, *values in costs:
    for action, pair in zip(["threshold","target","joint","weighted"], values, strict=True):
        row = timing.loc[model, action]
        score, ms = pair.split(" / ")
        check(row.mcc0, score)
        check(row.median_ms, ms)
summary = read("focused/summary", ["budget","method"])
for b, method, *values in usage:
    row = summary.loc[int(b[0]), method]
    for key, val in zip("mcc0 recall fpr labels impossible candidates updates".split(), values, strict=True):
        check(row[key], val)
lodo = read("focused/lodo", ["budget","excluded"])
for d, values in zip([0,16,21,22,23,28,301,302], days, strict=True):
    for i, b in enumerate([1,5], 1):
        check(lodo.loc[(b,d),"delta"], values[i])
for method, values in zip("P3 A30 A35 A45 F05 F20 R30 R70 K2 K6 active within".split(), sensitivity, strict=True):
    for i, b in enumerate([1,5], 1):
        check(summary.loc[(b,method),"mcc0"], values[i])
runs = read("stage2/runs", ["budget","method"]).groupby(level=[0,1]).mean(numeric_only=True)
methods = "static periodic fixed full no_gate no_refit no_reverse threshold_only".split()
for method, (b, _, *values) in zip(methods * 2, ablation, strict=True):
    for key, val in zip(["mcc0","recall","fpr","labels"], values, strict=True):
        check(runs.loc[(int(b[0]),method), key], val)

ink, blue, orange, teal = "#192F43", "#305B9C", "#C14E12", "#007B72"
plt.rcParams.update({"font.size":11, "text.color":ink, "axes.titleweight":"bold",
                     "xtick.color":ink, "ytick.color":ink, "axes.edgecolor":"none",
                     "axes.unicode_minus":True, "axes.titlepad":10})

def numbers(rows, column):
    return np.array([float(r[column].replace(",", ".")) for r in rows])

def layout(labels, titles, ticks, h, left=.23, highlight=()):
    fig, axes = plt.subplots(1,len(titles),figsize=(9,h),squeeze=False)
    fig.subplots_adjust(left=left,right=.965,top=1-.82/h,bottom=.39/h,wspace=.16)
    for i, (ax,title,scale) in enumerate(zip(axes[0],titles,ticks)):
        ax.set_title(title,fontsize=12)
        ax.set_yticks(range(len(labels)),labels if i==0 else [])
        ax.set_ylim(len(labels)-.5,-.5)
        ax.set_xticks(scale,[f"{v:g}" for v in scale],fontsize=10)
        ax.tick_params(length=0,pad=6)
        ax.grid(axis="x",color="#D6E0E6",linewidth=.75)
        ax.set_axisbelow(True)
        for j in range(len(labels)):
            if j in highlight or j%2==0:
                ax.axhspan(j-.5,j+.5,color="#DFEEEF" if j in highlight else "#F3F6F9",zorder=-2)
    return fig, axes[0]

def dots(ax, groups, names=("1% budget","5% budget")):
    for vals, offset, name, color, marker in zip(groups,np.linspace(-.26,.26,3) if len(groups)==3 else [-.15,.15],names,
                                                [blue,orange,teal],["o","D","s"]):
        ax.scatter(vals,np.arange(len(vals))+offset,label=name,s=44,c=color,marker=marker,zorder=3)

def save(fig, name):
    handles, labels = fig.axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc="upper center",frameon=False,ncol=len(labels),handletextpad=.35)
    fig.savefig(OUT / (name+".png"),dpi=260,facecolor="white")
    plt.close(fig)

fig, (ax,) = layout([f"{r[0]} Feb   {r[1]:>3}" for r in daily],["MCC₀ at a 5% label budget"],
                    [[0,.2,.4,.6,.8,1]],6.1,.17)
ax.set_xlim(-.035,1.035)
ax.axvline(0,c=ink,lw=.8)
dots(ax,[numbers(daily,i) for i in (3,4,5)],["Static model","Without verification","Verified policy"])
for y in (2.5,5.5):
    ax.axhline(y,c="#94ACBD",lw=1)
save(fig,"fig1_daily")

fig, (a,b) = layout(["Threshold only","Target only","Combined","Weighted"],
                    ["Mean MCC₀","Median runtime (ms, log scale)"],
                    [[0,.2,.4,.6],[.1,1,10,100,1000]],3.9,.20)
a.set_xlim(-.035,.69)
b.set_xscale("log")
b.set_xlim(.08,1350)
b.minorticks_off()
b.set_xticks([.1,1,10,100,1000],["0.1","1","10","100","1000"])
for i, ax in enumerate([a,b]):
    dots(ax,[[float(v.split(" / ")[i].replace(",",".")) for v in r[1:]] for r in costs],
         [r[0] for r in costs])
save(fig,"fig2_cost")

fig, axes = layout(["P1","P2","P3"],["Mean labels per session","Total infeasible requests"],
                   [[0,200,400,600,800],[0,20,40,60]],3.55,.08)
for ax,col,limit in zip(axes,[5,6],[1010,80]):
    ax.set_xlim(0,limit)
    for k, color in enumerate([blue,orange]):
        rows = usage[k*3:k*3+3]
        bars = ax.barh(np.arange(3)+(k-.5)*.36,numbers(rows,col),.3,color=color,label=rows[0][0]+" budget")
        ax.bar_label(bars,labels=[r[col].replace(",",".") for r in rows],padding=4,fontsize=10)
save(fig,"fig3_labels")

fig,(ax,) = layout(["All days"]+["Excluding "+r[0].replace("Februari","Feb").replace("Maret","Mar") for r in days[1:]],["MCC₀ difference (P2 − static model)"],
                    [[0,.02,.04,.06,.08,.10,.12]],4.65,.25,[1])
ax.set_xlim(-.009,.124)
ax.axvline(0,c=ink,lw=1)
dots(ax,[numbers(days,i) for i in (1,2)])
save(fig,"fig4_days")

variants = {
    "Acuan": "Reference",
    "AUC 0,30 dan 0,70": "AUC 0.30 and 0.70",
    "AUC 0,35 dan 0,65": "AUC 0.35 and 0.65",
    "AUC 0,45 dan 0,55": "AUC 0.45 and 0.55",
    "Batas FPR 5%": "FPR ceiling 5%",
    "Batas FPR 20%": "FPR ceiling 20%",
    "Batas recall 30%": "Recall floor 30%",
    "Batas recall 70%": "Recall floor 70%",
    "Faktor 2": "Request factor 2",
    "Faktor 6": "Request factor 6",
    "Skor aktif": "Active model scores",
    "Deduplikasi per hari": "Daily deduplication",
}
fig,(ax,) = layout([variants[r[0]] for r in sensitivity],["MCC₀ by P3 variant"],
                    [[.04,.06,.08,.10,.12,.14,.16]],6,.28,[0])
ax.set_xlim(.035,.164)
dots(ax,[numbers(sensitivity,i) for i in (1,2)])
for i,c in [(1,blue),(2,orange)]:
    ax.axvline(numbers(sensitivity,i)[0],color=c,ls="--",lw=1)
save(fig,"fig5_sensitivity")

ablation_labels = {
    "Statis": "Static model",
    "Berkala": "Periodic updates",
    "Permintaan tetap": "Fixed request size",
    "P2": "P2",
    "Tanpa uji akhir": "No final verification",
    "Tanpa latih ulang": "No retraining",
    "Tanpa pembalikan": "No score reversal",
    "Ambang saja": "Threshold only",
}
fig,axes = layout([ablation_labels[r[1]] for r in ablation[:8]],["MCC₀","Recall (%)","FPR (%)"],
                  [[0,.05,.1,.15],[0,5,10,15],[0,1,2,3,4]],4.8,.26,[3,4])
for col,ax,limit,factor in zip([2,3,4],axes,[.17,18.5,4.5],[1,100,100]):
    ax.set_xlim(-limit*.05,limit)
    dots(ax,[numbers(ablation[k:k+8],col)*factor for k in (0,8)])
save(fig,"fig6_ablation")
