"""Paper 8: Re-Fed adaptation (07) and order sensitivity (08). No network calls."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from scipy.stats import t
from threadpoolctl import threadpool_limits
import p8_followup as p

ORDERS={'original':(0,1,2,3),'swap12':(1,0,2,3),'reverse123':(2,1,0,3)}
RF='Re-Fed-MLP'
ROOT=Path(__file__).resolve().parent


def simulate(parts, seed, order, method):
    personal=method==p.FULL
    cal_name={p.REPLAY:p.CAL, RF:RF+'+Cal'}
    variants=[method] if personal else [method,cal_name[method]]
    models=[p.init_w([77,128,64,1],seed)]*3
    buffers=[[] for _ in models]
    ewc=[[] for _ in models]
    rows=[]
    for stage,d in enumerate(order):
        clients=parts[d]
        batches=[p.combine([c['tr']]+buffers[k]) for k,c in enumerate(clients)]
        for rd in range(p.ROUNDS):
            local=[p.local_train(models[k],x,y,1,np.random.RandomState(seed+100000*stage+100*rd+k),ewc[k])
                   for k,(x,y) in enumerate(batches)]
            global_w=p.avg_weights(local,[len(y) for _,y in batches])
            models=([[.7*w[l]+.3*global_w[l] for l in (0,1)]+global_w[2:] for w in local]
                    if personal else [global_w]*3)
        for k,W in enumerate(models):
            assert all(np.isfinite(w).all() for w in W)
            for j in order[:stage+1]:
                for name in variants:
                    score=p.evaluate(W,parts[j][k],name not in (RF,p.REPLAY))
                    rows.append(dict(seed=seed,method=name,stage=stage+1,domain=p.PHASES[j],client=k,**score))
            if stage==3:
                continue
            x,y=clients[k]['tr']
            if personal:
                fisher=p.compute_fisher(W,x,y)
                for arr in fisher[:2]:
                    arr.fill(0)
                ewc[k].append((fisher,[w.copy() for w in W],5.))
            n=(167,167,166)[k]
            if method==RF:
                from p8_refed import select
                idx=select(x,y,local[k],global_w,n)
            else:
                idx=p.pick(y,n,np.random.RandomState(seed+5000+d*10+k))
            assert len(np.unique(idx))==n
            buffers[k].append((x[idx],y[idx]))
    return pd.DataFrame(rows)


def scores(matrix):
    rows=[]
    for (order,seed,m),g in matrix.groupby(['order','seed','method']):
        assert len(g)==30 and g.mcc.between(-1,1).all()
        mat=g.pivot(index='stage',columns=['domain','client'],values='mcc')
        names=[p.PHASES[j] for j in ORDERS[order]]
        end=np.array([mat.loc[4,c].to_numpy() for c in names])
        start=np.array([mat.loc[j+1,c].to_numpy() for j,c in enumerate(names[:-1])])
        rows.append(dict(order=order,seed=seed,method=m,avg_mcc=end.mean(),
                         worst_phase_mcc=end.mean(1).min(),worst_client_mcc=end.mean(0).min(),
                         bwt_mcc=(end[:-1]-start).mean(),retention=end[:-1].mean(),new_mcc=end[-1].mean()))
    return pd.DataFrame(rows)


def run(study):
    assert study in (7,8)
    prefix=f'p8_{study:02d}'
    folder=ROOT/('out_'+prefix)
    folder.mkdir(exist_ok=True)
    old=ROOT/'out_p8_05'
    manifest=json.loads((old/'manifest.json').read_text())
    def sha(f):
        return hashlib.sha256(f.read_bytes()).hexdigest()
    for name,h in manifest['sha256'].items():
        if sha(p.CACHE/name)!=h:
            raise ValueError(name)
    files=[Path(__file__),Path(p.__file__)]
    if study==7:
        files.append(ROOT/'p8_refed.py')
    ref=pd.read_csv(old/'p8_05_matrix.csv')
    ref=ref[(ref.scenario=='local_iid') & (ref.method.isin([p.FULL,p.REPLAY,p.CAL]))]
    cols=['seed','method','stage','domain','client','threshold','mcc','tp','tn','fp','fn']
    frames=[ref[cols].assign(order='original')]
    config=dict(data=manifest['sha256'],source={f.name:sha(f) for f in files},study=study,
                orders=ORDERS if study==8 else {'original':ORDERS['original']},
                base=sha(old/'p8_05_matrix.csv'),seeds=p.SEEDS,rounds=p.ROUNDS)
    meta=folder/'manifest.json'
    info=json.dumps(config,indent=2)
    if meta.exists() and meta.read_text()!=info:
        raise ValueError('Archive prior outputs before changing inputs or code')
    meta.write_text(info)
    raw=p.load()
    todo=['original'] if study==7 else ['swap12','reverse123']
    with threadpool_limits(limits=1):
        for seed in p.SEEDS:
            parts=p.prepare(raw,seed,1.,'local_iid')
            for name in todo:
                for m in ([RF] if study==7 else [p.REPLAY,p.FULL]):
                    target=folder/f'{name}_{seed}_{m}.csv'
                    if not target.exists():
                        df=simulate(parts,seed,ORDERS[name],m)
                        tmp=target.with_suffix('.tmp')
                        df.to_csv(tmp,index=False)
                        tmp.replace(target)
                        print(prefix,seed,name,m,flush=True)
                    frames.append(pd.read_csv(target)[cols].assign(order=name))
    matrix=pd.concat(frames,ignore_index=True)
    per=scores(matrix)
    assert len(per)==(25 if study==7 else 45)
    stats=per.groupby(['order','method'])[list(per.columns[3:])]
    mean=stats.mean()
    summary=mean.join((stats.sem()*t.ppf(.975,4)).add_suffix('_ci_half')).reset_index()
    pairs=[]
    for name,g in per.groupby('order'):
        for key in per.columns[3:]:
            z=g.pivot(index='seed',columns='method',values=key)
            for first,second in [(p.FULL,x) for x in z if x!=p.FULL]+(
                [(RF+'+Cal',p.CAL),(RF,p.REPLAY)] if study==7 else []):
                diff=z[first]-z[second]
                assert diff.count()==5
                b=diff.mean()
                h=diff.sem()*t.ppf(.975,4)
                pairs.append([name,key,first,second,b,b-h,b+h])
    contrasts=pd.DataFrame(pairs,columns=['order','metric','first','second','delta','low95','high95'])
    for suffix,df in [('matrix',matrix),('per_seed',per),('summary',summary),('contrasts',contrasts)]:
        df.to_csv(folder/f'{prefix}_{suffix}.csv',index=False)
    return mean.round(4)
