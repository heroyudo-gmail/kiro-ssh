"""Compact EC-SHAP workflow diagram and paired diagnostic counts for Paper 5."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

root=Path(__file__).resolve().parents[1]
dest=root/'paper5_results'
def paired():
    t=pd.read_csv(dest/'transitions.csv')
    c=pd.read_csv(dest/'controls.csv').set_index(['src','seed','k'])
    rows=[]
    for (src,seed,k),g in t.groupby(['src','seed','k']):
        a=g.set_index(['truth','before','after']).n
        assert len(a)==8 and a.sum()==20000
        base=c.loc[src,seed,'B0']
        new=c.loc[src,seed,k]
        for z in [0,1]:
            for i in [0,1]:
                col=[['tn','fp'],['fn','tp']][z][i]
                assert a[z,i,0]+a[z,i,1]==base[col]
                assert a[z,0,i]+a[z,1,i]==new[col]
        rows.append(dict(src=src,seed=seed,k=k,net=new.tp-base.tp,recovered=a[1,0,1],
                         lost=a[1,1,0],persistent=a[1,0,0],retained=a[1,1,1],
                         cleared=a[0,1,0],new_fp=a[0,0,1]))
    d=pd.DataFrame(rows)
    assert (d.recovered-d.lost==d.net).all() and len(d)==20
    d.to_csv(dest/'diagnostic_pairs.csv',index=False)
    print(d.groupby(['src','k']).mean().to_string())

def draw():
    fig,ax=plt.subplots(figsize=(12,2.65))
    fig.subplots_adjust(left=0,right=1,top=1,bottom=0)
    ax.set(xlim=(0,12),ylim=(0,2.65))
    ax.axis('off')
    ax.text(6,2.32,'Proposed  |  EC-SHAP',ha='center',va='center',fontsize=16,weight='bold',color='#162F47')
    for i,(title,lines) in enumerate([
            ('1. Compare scores','Ranking and threshold\nFeature and SHAP shifts'),
            ('2. Match flows','Same IDs before and\nafter adaptation'),
            ('3. Group outcomes','Recovered, lost, retained\nand missed attacks'),
            ('4. Explain changes','Signed contributions\nand baseline shifts')]):
        x=1.5+3*i
        color='#315B93' if i<2 else '#006C64'
        ax.add_patch(FancyBboxPatch((x-1.29,.66),2.58,1.22,boxstyle="round,pad=0.03,rounding_size=0.06",
            edgecolor=color,facecolor='#EFF5FA' if i<2 else '#EDF6F4',lw=1.3))
        ax.text(x,1.57,title,ha='center',va='center',color=color,fontsize=12,weight='bold')
        ax.text(x,1.06,lines,ha='center',va='center',fontsize=10.8,color='#162F47')
        if i<3:
            ax.annotate('',(x+1.68,1.27),(x+1.32,1.27),arrowprops={'arrowstyle':'-|>','color':'#162F47','lw':1.5})
    ax.text(6,.265,'Use test labels only after predictions are fixed. Track false alarms separately.',
            ha='center',va='center',fontsize=11,color='#162F47')
    fig.savefig(root/'figure-p5-method/fig1_proposed.png',dpi=200)
    plt.close(fig)
if __name__=='__main__':
    paired()
    draw()
