"""Audit matched panels, compute exact paired tests and plot the Paper 4 comparison."""
from pathlib import Path
from itertools import product
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'paper4_results'
key=['day','model','seed','budget']
def read(name):return pd.read_csv(D/(name+'.csv'))
a=pd.concat([read('baseline'),read('plus')],ignore_index=True)
orig=pd.read_csv(ROOT/'revision4/focused/original.csv')
cols=key+['tn','fp','fn','tp','labels','updates','candidates']
def p3(d):return d[d.method=='P3'][cols].sort_values(key).reset_index(drop=True)
pd.testing.assert_frame_equal(p3(a),p3(orig),check_dtype=False)
assert len(a)==2100 and not a.duplicated(key+['method']).any()
assert a.groupby(key).method.nunique().eq(10).all()
assert (a.labels<=a.budget*180).all()
assert (a.tn+a.fp+a.fn+a.tp==18000).all()
assert (a.groupby(key).apply(lambda z:(z.fn+z.tp).nunique())==1).all()
assert a[['mcc0','recall','fpr']].notna().all().all()
for prefix in ['baseline','plus']:
    log=read(prefix+'_trace')
    assert (log.ready>log.t).all() and (log.requested<=log.left).all()
    assert (log.loc[log.minimum>log.left,'requested']==0).all()
    sums=log.groupby(key+['method']).requested.sum()
    z=read(prefix).set_index(key+['method'])
    assert z.labels.eq(sums.reindex(z.index,fill_value=0)).all()
group=a.groupby(['budget','method'])
out=group[['mcc0','recall','fpr','labels']].mean().join(group[['candidates','updates','stops']].sum())
out.to_csv(D/'summary.csv')
print(out.round(4).to_string())
days=a.groupby(['budget','method','day'])[['mcc0','recall','fpr','labels']].mean()
days.to_csv(D/'days.csv')
signs=np.array(list(product([-1,1],repeat=7)))
rows=[]
for budget in [1,5]:
    for other in sorted(set(a.method)-{'P3'}):
        diff=days.loc[(budget,'P3')]-days.loc[(budget,other)]
        z=diff.mcc0.values
        prob=np.mean(abs(signs@z)>=abs(z.sum())-1e-12)
        rows.append(dict(budget=budget,other=other,**diff.mean().to_dict(),without16=diff.drop(16).mcc0.mean(),p=prob))
tests=pd.DataFrame(rows).sort_values('p')
tests['holm']=np.minimum(1,np.maximum.accumulate(tests.p.values*np.arange(len(tests),0,-1)))
tests.sort_values(['budget','other']).to_csv(D/'paired.csv',index=False)
print(tests.head(3),tests[tests.other=='P3plus'])
# Add historical controls to the display only. Keep the 18-test family unchanged.
controls=orig[orig.method.isin(['P1','P2'])]
assert len(controls)==420 and not controls.duplicated(key+['method']).any()
assert set(map(tuple,controls[key].values))==set(map(tuple,a[key].values))
g=controls.groupby(['budget','method'])
out=pd.concat([out,g[['mcc0','recall','fpr','labels']].mean().join(g[['candidates','updates','stops']].sum())])
out.to_csv(D/'figure11.csv')
order=['P1','P2','P7','P4','P5','P6','P8_1','P8_5','P8_10','P9','P3plus','P3']
fig,axs=plt.subplots(2,1,figsize=(13,8))
fig.subplots_adjust(left=.075,right=.985,top=.88,bottom=.08,hspace=.43)
names=['P1\nFixed','P2\nAdaptive','P7\nRandom phase','P4\nADWIN','P5\nPage-Hinkley','P6\nUncertainty','P8\nQuantile 1%','P8\nQuantile 5%','P8\nQuantile 10%','P9\nStaged','P3+\nVariant','P3\nProposed']
idx=np.arange(len(order))
for ax,metric,title in zip(axs,['mcc0','labels'],[r'(a)  Mean $\mathrm{MCC}_0$  (higher is better)','(b)  Mean labels per session']):
    for b,offset,color in [(1,-.197,'#175A83'),(5,.197,'#AA4C16')]:
        v=out.loc[b].loc[order,metric]
        bars=ax.bar(idx+offset,v,width=.36,color=color,label=f'{b}% label budget')
        ax.bar_label(bars,labels=[f'{x:.4f}' if metric=='mcc0' else f'{x:.1f}' if x else '0' for x in v],
                     fontsize=9,rotation=90,color=color,padding=3)
    ax.set_title(title,loc='left',fontsize=13,fontweight='bold',color='#183550',pad=8)
    ax.axvspan(10.5,11.5,color="#E5F2ED",zorder=-2)
    for split in [2.5,9.5]:ax.axvline(split,color="#96A6AF",linestyle=":",linewidth=.9)
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#D9E1E8',linewidth=.7)
    ax.axhline(0,color='#445569',lw=.9)
    ax.set_xlim(-.53,len(order)-.47)
    ax.set_ylim(*((-.067,.22) if metric=='mcc0' else (0,1050)))
    ax.set_xticks(idx,names,fontsize=9)
    ax.get_xticklabels()[-1].set_fontweight('bold')
    ax.tick_params(axis='both',length=0,pad=6)
    ax.spines[:].set_visible(False)
fig.legend(*axs[0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.5,.995),ncol=2,frameon=False,fontsize=12)
fig.savefig(ROOT/'figure-p4-focused/fig7_comparison.png',dpi=200)
