from l11_10_local import OUT,HERE
import pandas as pd,numpy as np,json,re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
dest=HERE/'out_l11_12'
cost=pd.read_csv(dest/'cost.csv')
assert len(cost)==240
print(cost.query('r==5').groupby(['dataset','method']).J.agg(['mean','std']).round(2))
print(pd.read_csv(dest/'cal.csv').groupby(['dataset','model'])[['brier','ece']].mean().round(5))
bins=pd.read_csv(dest/'bins.csv')
fig,axes=plt.subplots(1,2,figsize=(8,4),layout='constrained')
for ax,(ds,g) in zip(axes,bins.groupby('dataset')):
    ax.plot([0,1],[0,1],'--',color='grey',lw=1)
    for model,v in g.groupby('model'):
        vals=np.array([np.average(b[['score','rate']],weights=b.n,axis=0) for _,b in v.groupby('bin')])
        ax.plot(*vals.T,'o-',label=model,ms=4)
    ax.set(title=ds,xlabel='Mean predicted probability',ylabel='Observed attack fraction',xlim=(0,1),ylim=(0,1))
    ax.legend()
fig.savefig(HERE.parent/'figure12/l11_12_reliability.png',dpi=200)
cases={c['key']:c for c in map(json.loads,(OUT/'inputs.jsonl').read_text().splitlines())}
rows=[]
for d in map(json.loads,(OUT/'qwen3b.jsonl').read_text().splitlines()):
    if not d['valid'] or d['rep'] or int(d['key'].split('-')[-1])>=25:continue
    c=cases[d['key']]
    sd={k.lower():s for k,v,s in c['shap']} if d['arm']!='B4' else {}
    fields={k.lower():v for k,v in c['features'].items()}
    if sd:fields.update({k.lower():v for k,v,s in c['shap']})
    reason=d['output']['reason'].lower()
    for m in re.finditer(r"""(?:feature|for)\s+['"\x60]([^'"\x60]+)['"\x60]""",reason):
        k=m[1];after=reason[m.end():]
        val=re.match(r'\s+(?:has a value of|is|=)\s+([+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?)',after)
        sign=re.match(r'(?:\s+has a value of [\d.+-]+ and)?\s+(?:has a|a|is)\s+(negative|positive)\b',after)
        rows.append([d['key'],d['arm'],k,k in fields,int(np.isclose(float(val[1]),fields[k],rtol=1e-4)) if val and k in fields else None,int(np.sign(sd[k])==(1 if sign[1]=='positive' else -1)) if sign and k in sd else None])
df=pd.DataFrame(rows,columns=['key','arm','name','citation','value','direction'])
df.to_csv(dest/'claims.csv',index=False)
print(df[['citation','value','direction']].agg(['sum','count']))
mapping=pd.read_csv(HERE/'out_l11_07/mapping.csv')
for key,d in mapping.groupby('method'):
    abstain=d.in_candidates==0
    print(key,len(d),abstain.sum(),(abstain&(d.hit3==0)).sum(),(d.hit3==0).sum(),d.technique[~abstain].sum(),d.technique[abstain].sum())
