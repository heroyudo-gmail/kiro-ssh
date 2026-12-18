"""Exploratory map. No cell is tuned on external data."""
import numpy as np
import pandas as pd
from l12_10_joint import OUT, HERE, N, stream, replay, FAMILIES, GRID, summarize
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

def main():
    grid = pd.read_csv(OUT/"D1_grid.csv")
    search = np.load(OUT/"D1_search.npy")
    pool = np.load(OUT/"D1_arrays.npz")["check"]
    checks = [stream(pool,j) for j in range(8000,8000+N)]
    ds = [350,400,450,500,550,600,650]
    hs = [100,125,150,175,200,225,250]
    entries = []
    fig,axes = plt.subplots(1,2,figsize=(12,6))
    fig.subplots_adjust(top=.77,bottom=.2,left=.08,right=.97,wspace=.22)
    palette = LinearSegmentedColormap.from_list("sea",["#d4f3ed","#007870","#123253"])
    for ax,policy,title in zip(axes,["B4","B9"],["B4   |   Probability margin","B9   |   Expected review benefit"]):
        g = grid[grid.policy==policy]
        arr = search[g.index]
        cache = {}
        values = np.full((len(hs),len(ds)),np.nan)
        ax.set_facecolor("#edf0f5")
        for row,h in enumerate(hs):
            for col,d in enumerate(ds):
                limits = np.array([650,d,h])
                valid = (arr[:,:,2:5]>limits).any(axis=2).sum(axis=1)<=10
                choice = g[valid].sort_values(["coverage","L","i"],ascending=[False,True,True])
                line = dict(policy=policy,Hmax=h,Dmax=d)
                label = "—"
                if not choice.empty:
                    i = int(choice.iloc[0].i)
                    if i not in cache:
                        cache[i] = np.array([replay(*e,FAMILIES[policy],GRID[i],0.) for e in checks])
                    result = summarize(cache[i],limits)
                    line.update(i=i,**result)
                    if result["upper"]<=.05:
                        values[row,col] = result["coverage"]
                        label = f'{result["coverage"]:.1f}'
                    else:
                        label = "×"
                entries.append(line)
                ax.text(col,row,label,ha="center",va="center",weight="bold",fontsize=10,
                        color="white" if values[row,col]>=91 else "#183448" if label!="×" else "#b13720")
        ax.imshow(values,origin="lower",vmin=86,vmax=96,cmap=palette,aspect="auto")
        ax.set_xticks(range(len(ds)),ds)
        ax.set_yticks(range(len(hs)),hs)
        ax.set_xticks(np.arange(-.5,len(ds)),minor=True)
        ax.set_yticks(np.arange(-.5,len(hs)),minor=True)
        ax.grid(which="minor",color="white",linewidth=2)
        ax.tick_params(length=0,which="both")
        for edge in ax.spines.values():
            edge.set_visible(False)
        ax.set_xlabel("Disruption limit (flow-minutes)",labelpad=8)
        ax.set_title(title,loc="left",pad=10,weight="bold",color="#12435b")
    axes[0].set_ylabel("Review limit per rolling hour")
    fig.text(.08,.92,"Autonomy feasibility on UNSW development traffic",fontsize=19,weight="bold",color="#123253")
    fig.text(.08,.855,"Mean automatic coverage (%)   /   4 analysts   /   loss limit 650 per 1,000 flows   /   detector D1",fontsize=11)
    fig.text(.08,.065,"—  No candidate passed selection      ×  Risk bound above 5% on new seeds      Values use pointwise 95% bounds",fontsize=10)
    fig.savefig(HERE.parent/"figure13/l12_12_map.png",dpi=180)
    t = pd.DataFrame(entries)
    t.to_csv(OUT/"map.csv",index=False)
    print(t.groupby("policy").upper.agg(["count",lambda x:(x<=.05).sum()]))
    print(t.query("Hmax==200 and Dmax==500").to_string(index=False))

if __name__=="__main__":
    main()
