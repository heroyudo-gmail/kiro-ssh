"""Generate paper tables, seed-level supplements and figures from completed runs."""
from p02_experiment import OUT,SEEDS,BUDGET
from p01_prepare import FIG
from itertools import combinations
import pandas as pd
import numpy as np
from scipy.stats import t
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json
FIG.mkdir(exist_ok=True)
def read(name):
    df=pd.concat([pd.read_csv(OUT/f'{name}_{s}_{i}.csv',dtype={'id':str}) for s in [17,18] for i in SEEDS],ignore_index=True)
    df.to_csv(OUT/(name+'.csv'),index=False)
    return df
m,f,a,g,l,o=map(read,['metrics','features','ablation','attr','local','other'])
assert len(m)==480 and len(a)==170 and len(f)==760
tables={}
def table(key,head,rows):
    def line(r):
        assert len(r)==len(head)
        return '| '+' | '.join(f'{v:.3f}' if isinstance(v,float) else str(v) for v in r)+' |'
    tables[key]='\n'.join(map(line,[head,['---']*len(head)]+rows))
def ci(x):
    assert len(x)==5
    return f'{x.mean():.3f} ± {t.ppf(.975,4)*x.sem():.3f}'
main=[];adapt=[];stats=[];abl=[];shift=[];top=[];groups=[];examples=[];trans=[];pairs=[]
def contrast(family,s,k,p,q,d):
    sd=d.std()
    dz=d.mean()/sd if sd>1e-12 else np.nan
    stats.append([family,s,k,p,q,d.mean(),ci(d),dz,2*t.sf(abs(dz)*np.sqrt(5),4) if np.isfinite(dz) else 1.])
fig,axes=plt.subplots(2,2,figsize=(10,6),sharex=True,sharey=True,layout='constrained')
for i,s in enumerate([17,18]):
    direction=f'{s}→{35-s}'
    for j,k in enumerate(['XGB','RF']):
        r=m[(m.model==k)&(m.source_year==s)].set_index('seed').sort_index()
        def sel(method,b=None):
            v=r[r.method==method]
            return v if b is None else v[v.budget==b]
        for h in ['within','B0','B5','external','B1','B2','B3','B4']:
            v=sel(h,500 if h in ['B1','B2','B3','B4'] else None)
            main.append([direction,k,h,ci(v.mcc),*v[['auc','ap','f1','recall','fpr','tau']].mean().tolist()])
        for n in BUDGET:
            adapt.append([direction,k,n]+[ci(sel(h,n).mcc) for h in ['B1','B2','B3','B4']])
        for p,q in [('B1','B0'),('B3','B2'),('B4','B3')]:
            contrast('budget',direction,k,p,q,sel(p,500).mcc-sel(q,None if q=='B0' else 500).mcc)
        ax=axes[i,j]
        for h,c in zip(['B1','B2','B3','B4'],['#ae3f13','#00685b','#2b5291','#77237c']):
            ax.plot(range(5),[sel(h,n).mcc.mean() for n in BUDGET],marker='o',label=h,color=c)
        ax.axhline(sel('B0').mcc.mean(),ls='--',color='0.4',label='B0')
        ax.set(xticks=range(5),xticklabels=BUDGET,title=f'{direction}   {k}')
        ax.grid(alpha=.2)
        if not j:ax.set_ylabel('MCC')
        if i:ax.set_xlabel('Label target')
    b=a[a.source_year==s].set_index('seed').sort_index()
    for n in [5,10,20]:
        z=b[b['size']==n]
        abl.append([direction,n]+[ci(z[z.strategy==h].mcc) for h in ['F1','F2','F3','F4','F5']])
        for p,q in [('F2','F1'),('F4','F5')]:
            contrast('features',direction,n,p,q,z[z.strategy==p].mcc-z[z.strategy==q].mcc)
    v=f[f.source_year==s];u=o[o.source_year==s]
    def stability(key):
        c=v.pivot(index='feature',columns='seed',values=key).corr('spearman')
        for p,q in combinations(c.columns,2):
            pairs.append([s,key,p,q,c.loc[p,q]])
        values=c.values[np.triu_indices(5,1)]
        return f'{values.mean():.3f} ({values.min():.3f}–{values.max():.3f})'
    shift.append([direction,*u[['domain_auc','importance_w','before_after']].mean().tolist(),*[stability(h) for h in ['source','target','adapted']],ci(b[b.strategy=='F0'].mcc),ci(b[b.strategy=='drop5'].mcc)])
    avg=v.groupby('feature').mean()
    for name,row in avg.nlargest(5,'source').iterrows():
        top.append([direction,name,*row[['source','target','adapted','w','ks','shap_w']].tolist()])
    for group in ['normal','attack','TP','TN','FP','FN','recovered']:
        z=g[(g.source_year==s)&(g.group==group)]
        if z.empty:continue
        def best(key):
            d=z[z.model==key].groupby('feature').mean(numeric_only=True).nlargest(1,'magnitude')
            return f'{d.index[0]} ({d.magnitude.iloc[0]:.2f}, {d.signed.iloc[0]:+.2f})'
        d=z.drop_duplicates('seed')
        groups.append([direction,group,len(d),int(d.total.min()),int(d.total.max()),best('B0'),best('B3')])
    for seed in SEEDS:
        v0=m[(m.source_year==s)&(m.seed==seed)&(m.model=='XGB')]
        lost=int(v0[v0.method=='B0'].tp.iloc[0]+u[u.seed==seed].corrected.iloc[0]-v0[(v0.method=='B3')&(v0.budget==500)].tp.iloc[0])
        trans.append([direction,seed,int(v0[v0.method=='B0'].fn.iloc[0]),int(u[u.seed==seed].corrected.iloc[0]),lost])
    z=l[(l.source_year==s)&(l.group=='recovered')]
    if not z.empty:
        for h in ['B0','B3']:
            d=z[(z.seed==z.seed.iloc[0])&(z.model==h)]
            row=d.iloc[0]
            examples.append([direction,row.seed,row.id,h,f'{row.prob:.5f}',row.bias,', '.join(f'{r.feature} {r.phi:+.2f}' for _,r in d.loc[d.phi.abs().nlargest(3).index].iterrows())])
axes[0,0].legend(ncol=3,fontsize=8)
pd.DataFrame(pairs,columns='source_year condition seed1 seed2 rho'.split()).to_csv(OUT/'stability.csv',index=False)
fig.savefig(FIG/'p4_budget_day.png',dpi=220)
fig,axes=plt.subplots(1,2,figsize=(11,4.2),layout='constrained',sharey=True)
for s,ax in zip([17,18],axes):
    data=f[f.source_year==s].groupby('feature').mean()
    points=ax.scatter(np.log1p(data.w),data.source,c=data.shap_w,cmap='viridis',s=42,vmin=0,vmax=f.groupby(['source_year','feature']).shap_w.mean().max(),alpha=.9)
    for name,r in data.nlargest(1,'source').iterrows():
        ax.annotate(name,(np.log1p(r.w),r.source),xytext=(4,4),textcoords='offset points',fontsize=8)
    ax.set(title=f'{s} → {35-s}',xlabel='ln(1 + W)')
    ax.margins(x=.22,y=.16)
    ax.set_xlim(left=-.04)
axes[0].set_ylabel('Mean absolute SHAP (source)')
fig.colorbar(points,ax=axes,label='W SHAP')
fig.savefig(FIG/'p4_shift_day.png',dpi=200)
table('main',['Arah','Model','Uji','MCC ± h','AUC','AP','F1w','TPR','FPR','τ'],main)
table('adapt',['Arah','Model','n','B1','B2','B3','B4'],adapt)
table('abl',['Arah','k','F1','F2','F3','F4','F5'],abl)
table('shift',['Arah','AUC domain','ρ(I,W)','ρ(B0,B3)','S sumber','S B0','S B3','F0','Tanpa 5 teratas'],shift)
table('top',['Arah','Fitur','I sumber','I B0','I B3','W','KS','W SHAP'],top)
table('groups',['Arah','Kelompok','Seed aktif','Min N','Maks N','B0','B3'],groups)
table('examples',['Arah','Seed','ID','Model','Skor','Bias','Tiga kontribusi terbesar'],examples)
table('trans',['Arah','Seed','FN awal','FN → TP','TP → FN'],trans)
st=pd.DataFrame(stats,columns='family direction model_or_k A B delta CI dz p'.split())
for _,d in st.groupby('family'):
    p=d.p.sort_values()
    st.loc[p.index,'holm']=(p*np.arange(len(p),0,-1)).cummax().clip(upper=1)
st.to_csv(OUT/'paired.csv',index=False)
for h,d in st.groupby('family'):
    table(h,['Arah','Model/k','Kontras','Δ MCC ± h','dz','p Holm'],[[r.direction,r.model_or_k,r.A+' − '+r.B,r.CI,f'{r.dz:.2f}' if np.isfinite(r.dz) else '—',f'{r.holm:.4g}'] for r in d.itertuples()])
(OUT/'tables.json').write_text(json.dumps(tables,ensure_ascii=False),encoding='utf8')
