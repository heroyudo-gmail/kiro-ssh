"""Paired flow-level bootstrap for pilot or complete frozen run."""
import sys,json
import pandas as pd
import numpy as np
from l11_11_final import DEST,ctrl,rt
pilot='--pilot' in sys.argv
root=ctrl.ROOT
folder=root/'extractive' if pilot else DEST
n,reps=(25,1) if pilot else (500,3)
rt.OFFSET=0 if pilot else 25
ctrl.DEST=folder
rt.main=lambda:None
sys.argv=['report']
ctrl.main()
raw=[json.loads(l) for l in (folder/'qwen3b.jsonl').read_text().splitlines()]
assert len(raw)==6*n*reps,'Incomplete inference'
checks={(k,a,r,h) for k,a,r,h,_ in rt.tasks(n,reps)}
assert checks=={(d['key'],d['arm'],d['rep'],d['prompt_hash']) for d in raw}
assert all(d['model_sha256']==rt.SHA for d in raw)
labels=pd.read_csv(root/'evaluation.csv').set_index('key')
cost=pd.read_csv(DEST.parent/'out_l11_12/cost.csv')
result=[]
for ds in labels.dataset.unique():
    data=[d for d in raw if d['key'].startswith(ds+'-')]
    keys=sorted(set(d['key'] for d in data))
    assert len(keys)==n
    z=labels.loc[keys]
    y=z.y.to_numpy()
    t=cost.query('dataset==@ds and seed==42').B1.iloc[0]
    x=z.xgb.to_numpy()
    preds=[np.tile(p,(reps,1)) for p in [x>=.5,x>=t,.6*x+.4*z.rf.to_numpy()>=.5,z['stack'].to_numpy()>=.5]]
    for arm in ['B4','B5','B6']:
        entries=sorted([d for d in data if d['arm']==arm],key=lambda d:(d['rep'],d['key']))
        scores=np.array([d['output']['attack_pct']/100 if d['valid'] else labels.loc[d['key'],'xgb'] for d in entries]).reshape(reps,n)
        preds.append(scores>=.5)
    preds.append((scores+x)/2>=.5)
    idx=np.vstack([np.arange(n),np.random.default_rng(2026).integers(n,size=(2000,n))])
    def stats(p):
        tp,fp,fn,tn=[q[:,idx].sum(2).astype(float) for q in [p&(y==1),p&(y==0),~p&(y==1),~p&(y==0)]]
        den=np.sqrt((tp+fp)*(tp+fn)*(tn+fp)*(tn+fn))
        m=(tp*tn-fp*fn)/np.where(den==0,1,den)
        return np.array([m,fp,fn,tp/np.maximum(1,tp+fn),fp+5*fn]).mean(1)
    allstats=list(map(stats,preds))
    for i,s in enumerate(allstats):
        ref=[0,0,0,0,0,4,5,6][i]
        a=[d for d in data if d['arm']=='B'+str(min(i,6))]
        row=dict(dataset=ds,method='B'+str(i),ref='B'+str(ref),median_request_s=np.median([d['latency'] for d in a]) if a else None)
        for j,k in enumerate(['MCC','FP','FN','recall','J5']):
            row[k]=s[j,0]
            diff=s[j]-allstats[ref][j]
            row[k+'_diff']=diff[0]
            row[k+'_low'],row[k+'_high']=np.quantile(diff[1:],[.025,.975])
        result.append(row)
out=pd.DataFrame(result)
out.to_csv(folder/'paired.csv',index=False)
print(out[['dataset','method','MCC','FP','FN','recall','J5','median_request_s','MCC_low','MCC_high']].round(3).to_string(index=False))
