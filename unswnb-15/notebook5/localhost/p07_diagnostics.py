"""Aggregate audit outputs at seed level. No fitting or tuning."""
from p01_prepare import OUT, FIG
from scipy.stats import t
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

a=pd.read_csv(OUT/'audit_deletion.csv')
assert len(a)==120
assert a.query("method=='random'").groupby(['src','seed']).removed.nunique().eq(10).all()
m=a.groupby(['src','seed','method']).mcc.mean().unstack()
for k in ['random','gain']:
    m['shap_minus_'+k]=m.shap-m[k]
m.to_csv(OUT/'audit_seed_deletion.csv')
summary=m.groupby(level=0).mean().join((m.groupby(level=0).sem()*t.ppf(.975,4)).add_suffix('_half'))
summary.to_csv(OUT/'audit_summary.csv')
d=pd.read_csv(OUT/'audit_scores.csv')
assert len(d)==20 and (d.query("orientation=='original'").auc-d.query("orientation=='original'").original_run_auc).abs().max()<.0005
d.groupby(['model','orientation']).mean(numeric_only=True).to_csv(OUT/'audit_score_summary.csv')
b=pd.read_csv(OUT/'audit_b4.csv').query("part=='cal' and budget in [500,2500]")
fig,axes=plt.subplots(1,2,figsize=(10,3.6),layout='constrained')
for ax,key,title in zip(axes,['tau','mcc'],['Calibration threshold','Test MCC']):
    v=b.pivot(index='seed',columns='budget',values=key).reindex([42,1,7,123,2024])
    v.plot.bar(ax=ax,rot=0,color=['#166980','#c45320'],width=.72)
    ax.set(title=title,xlabel='Seed')
    ax.axhline(0,color='#333333',lw=.6)
    ax.legend(title='Target labels',ncol=2,fontsize=8)
    ax.set_ylim((0,.85) if key=='tau' else (-1,1.55))
fig.savefig(FIG/'p4_calibration.png',dpi=200)
plt.close(fig)
