"""Leave one feature out of the drift monitor only. Retain all nine classifier inputs."""
import numpy as np
import pandas as pd
from p01_data import F, OUT
from p19_r3_policy import ALL, CACHE, R, SEEDS, DELAY, windows, monitor, replay, CASES, classifier, evaluate

dest = R.parents[1] / 'paper4_results'
dest.mkdir(exist_ok=True)
keys = ['day', 'model', 'seed', 'budget']
original = pd.read_csv(R / 'original.csv').set_index(keys + ['method'])
metrics = ['tn','fp','fn','tp','mcc0','recall','fpr','labels','updates']
with np.load(OUT / 'c14.npz') as data:
    X,Y = data['x'],data['y'].astype(int)
rows=[]
for seed in SEEDS:
    print(seed,flush=True)
    tr,ref,cal=np.split(np.random.default_rng(seed).choice(len(Y),71000,replace=False),[30000,35000,47000])[:3]
    base=windows(X[cal],X[ref])
    assert base.shape[1]==len(F)==9
    models={k:classifier(k,seed).fit(X[tr],Y[tr]) for k in ['XGB','RF','LR']}
    for day in ALL:
        with np.load(CACHE/f'{day}.npz') as data:
            x,y,end=data['x'],data['y'].astype(int),data['end']
        dist=windows(x,X[ref])
        schedules={}
        for j,f in enumerate(['all']+F):
            cal_scores=(np.delete(base,j-1,axis=1) if j else base).mean(1)
            target=np.delete(dist,j-1,axis=1) if j else dist
            schedules[f]=tuple(monitor(target,cal_scores.mean(),cal_scores.std(ddof=1),DELAY,False)[0])
        for kind,model in models.items():
            src=model.predict_proba(x)[:,1].astype(float)
            memo={}
            for budget in [1,5]:
                results={}
                for f,events in schedules.items():
                    if events not in results:
                        results[events]={}
                        for k in ['P1','P2','P3']:
                            pred,log=replay(x,y,end,src,events,budget,kind,seed,day,CASES[k],memo)
                            result=dict(**evaluate(y,pred),labels=sum(r['requested'] for r in log),
                                        updates=sum(r['accepted'] for r in log))
                            if f=='all':
                                refrow=original.loc[(day,kind,seed,budget,k)]
                                np.testing.assert_allclose([result[t] for t in metrics],refrow[metrics].values)
                            results[events][k]=result
                    for k,result in results[events].items():
                        rows.append(dict(day=day,model=kind,seed=seed,budget=budget,method=k,
                                    excluded=f,schedule_changed=int(events!=schedules['all']),**result))
df=pd.DataFrame(rows)
assert len(df)==6300 and not df.duplicated(keys+['excluded','method']).any()
wide=df.set_index(keys+['excluded','method']).unstack('method')
for t in ['tn','fp','fn','tp','updates']:
    assert wide[t].P2.equals(wide[t].P3)
assert (wide.labels.P2>=wide.labels.P3).all()
df.to_csv(dest/'monitor_ablation.csv',index=False)
res=pd.DataFrame(dict(changed=wide.schedule_changed.P3,mcc3=wide.mcc0.P3,
                      delta_mcc31=wide.mcc0.P3-wide.mcc0.P1,
                      saved31=wide.labels.P1-wide.labels.P3,saved32=wide.labels.P2-wide.labels.P3))
summary=res.groupby(level=['budget','excluded']).mean()
summary.to_csv(dest/'monitor_summary.csv')
print(summary.round(5))
base=df[df.excluded=='all'].set_index(keys+['method'])
rows=[]
for k in ['P1','P2']:
    b=base.xs(k,level='method')
    p=base.xs('P3',level='method')
    for budget in [1,5]:
        d=(p.xs(budget,level='budget')[metrics]-b.xs(budget,level='budget')[metrics]).mean()
        rows.append(dict(budget=budget,baseline=k,saved=-d.labels,
                    percent=-100*d.labels/b.xs(budget,level='budget').labels.mean(),mcc=d.mcc0,
                    recall_pp=100*d.recall,fpr_pp=100*d.fpr))
pd.DataFrame(rows).sort_values(['budget','baseline']).to_csv(dest/'baseline_deltas.csv',index=False)
