"""Paired analysis. No inference or threshold search on test labels."""
from pathlib import Path
import numpy as np,pandas as pd,json
from sklearn.metrics import matthews_corrcoef
here=Path(__file__).resolve().parent
src=here/'out_l11_11'
out=here/'out_l11_13'
th=pd.read_csv(out/'thresholds.csv').set_index(['dataset','model','r']).threshold
labels=pd.read_csv(here/'out_l11_10/evaluation.csv').set_index('key')
ids=(src/'ids.txt').read_text().splitlines()
raw=[json.loads(l) for l in (src/'qwen3b.jsonl').read_text().splitlines()]
assert len(raw)==9000 and all(d['valid'] for d in raw)
assert len(set(ids))==1000 and not set(ids)&set(pd.read_csv(here/'out_l11_10/predictions_25x1.csv').key)
score={(d['key'],d['arm'],d['rep']):d['output']['attack_pct']/100 for d in raw}
assert len(score)==9000
run=json.loads((src/'runs.jsonl').read_text().splitlines()[-1])
assert run['requests']==9000
print([sum(d['usage'][k] for d in raw) for k in ('prompt_tokens','completion_tokens')],9000/run['wall_s'])
metrics=[];events=[];ci=[]
prev=pd.read_csv(src/'paired.csv').set_index(['dataset','method'])
for ds,z in labels.loc[ids].groupby('dataset'):
    y=z.y.values.astype(bool);x=z.xgb.values;s=z['stack'].values
    assert len(y)==500
    boot=np.random.default_rng(2026).integers(500,size=(2000,500))
    probs={b:np.array([[score[k,b,i] for k in z.index] for i in range(3)]) for b in ['B4','B5','B6']}
    probs['B7']=(probs['B6']+x)/2
    base=x>=.5
    b1=pd.read_csv(here/'out_l11_12/cost.csv').query('dataset==@ds and seed==42').B1.iloc[0]
    for r in [1,5,10,20]:
        preds={k:p>=.5 for k,p in probs.items()}
        for k,p in [('B1',x>=b1),('B2',.6*x+.4*z.rf.values>=.5),('B3',s>=.5)]:
            preds[k]=np.tile(p,(3,1))
        for k,p in [('B0',base),('ST',s>=1/(1+r)),('SV',s>=th[ds,'S',r]),('XV',x>=th[ds,'X',r])]:
            preds[k]=np.tile(p,(3,1))
        loss={}
        for k,p in preds.items():
            fp=p&~y;fn=~p&y
            per=fp+r*fn
            loss[k]=per.mean(0)
            metrics.append([ds,r,k,fp.sum(1).mean(),fn.sum(1).mean(),loss[k].sum(),per.sum(1).std(ddof=1),int((p!=p[0]).any(0).sum()),np.mean([matthews_corrcoef(y,v) for v in p])])
            if r!=5:continue
            if k.startswith('B'):assert np.isclose(loss[k].sum(),prev.loc[(ds,k),'J5'])
            for i,v in enumerate(p):
                events.append(pd.DataFrame(dict(ds=ds,key=z.index,rep=i,method=k,label=y.astype(int),prediction=v.astype(int),fixFP=base&~v&~y,fixFN=~base&v&y,newFP=~base&v&~y,newFN=base&~v&y)))
        for k in preds:
            for ref in ['B0','ST','SV','XV','B4','B5','B6']:
                diff=loss[k]-loss[ref]
                ci.append([ds,r,k,ref,diff.sum(),*np.quantile(diff[boot].sum(1),[.025,.975])])
m=pd.DataFrame(metrics,columns='ds r method FP FN J SD flips MCC'.split())
c=pd.DataFrame(ci,columns='ds r method ref delta lo hi'.split())
e=pd.concat(events)
e.to_csv(out/'events.csv',index=False)
c.to_csv(out/'paired_cost.csv',index=False)
m.to_csv(out/'sensitivity.csv',index=False)
a=e.groupby(['ds','method'])[['fixFP','fixFN','newFP','newFN']].sum()/3
assert len(e)==33000 and not e.duplicated(['key','rep','method']).any()
def f(v):return f'{v:.1f}'.replace('.',',')
def interval(ds,k,ref):
    v=c.query('ds==@ds and r==5 and method==@k and ref==@ref').iloc[0]
    return f'{f(v.delta)} [{f(v.lo)}, {f(v.hi)}]'.replace(', ', ' hingga ')
lines=[]
for ds,tag in [('UNSW_size','U'),('CIC','K')]:
    for k in ['B0','B1','B2','B3','B4','B5','B6','B7','ST','SV','XV']:
        v=m.query('ds==@ds and method==@k').set_index('r')
        row=[tag,k,*map(f,v.J),interval(ds,k,'B0') if k!='B0' else '—',interval(ds,k,'SV') if k!='SV' else '—']
        lines.append('| '+' | '.join(row)+' |')
(out/'rows.md').write_text('\n'.join(lines),encoding='utf8')
print(m.query('r==5').join(a,on=['ds','method']).round(2).to_string(index=False))
print(c.query("r==5 and ref=='SV'").round(1).to_string(index=False))
print(m.pivot(index=['ds','method'],columns='r',values='J').round(1))
