"""Prequential evaluation from archived predictions; latest known label at t is t-1."""
from prepare import np,pd,OUT,SCEN,SEEDS
from threadpoolctl import threadpool_limits
def read(name,scens=SCEN,seeds=SEEDS):
    return pd.concat([pd.read_csv(OUT/f'{s}_{i}'/(name+'.csv')) for s in scens for i in seeds],ignore_index=True)
def design(sg,perf):
    z=perf.pivot(index=['c','phase'],columns='model',values='brier')
    obs=[]
    for d in sg.to_dict('records'):
        c=d['c'];t=d['t']
        if t<5:continue
        history=[z.loc[(c,t-j),2] for j in [1,2,3]]
        d.update(last=history[0],mean=np.mean(history),trend=history[0]-history[2],
            client1=int(c==1),client2=int(c==2),phase=t+1,last_label=t-1,
            previous=z.loc[(c,t-1),2]-z.loc[(c,t-1),5],
            actual=z.loc[(c,t+1),2],delta=z.loc[(c,t+1),2]-z.loc[(c,t+1),5])
        obs.append(d)
    return pd.DataFrame(obs)
hist=['last','mean','trend']
scores=hist+['change','flip','disagree','localgap']
drift=scores+['drift']
ig=['distance','tail','jaccard','sign']
sets=[[],hist,scores,drift,drift+ig,drift+['perm_'+k for k in ig]]
def ridge(train,test,columns,alpha):
    x=train[columns].to_numpy(float);z=test[columns].to_numpy(float)
    assert np.isfinite(x).all() and np.isfinite(z).all()
    scale=x.std(0);scale[scale<1e-7]=1
    mu=x.mean(0);x=(x-mu)/scale;z=(z-mu)/scale
    y=train[['actual','delta']].to_numpy()
    w=np.linalg.solve(x.T@x+alpha*np.eye(x.shape[1]),x.T@(y-y.mean(0)))
    return z@w+y.mean(0)
def evaluate(scens=SCEN,seeds=SEEDS,alphas=(10,1,100)):
    rows=[];choices=[];logs=[]
    for sc in scens:
        for seed in seeds:
            path=OUT/f'{sc}_{seed}'
            frame=design(pd.read_csv(path/'signals.csv'),pd.read_csv(path/'performance.csv'))
            logs.append(frame)
            for t in range(10,20):
                tr=frame[frame.phase<=t-1]
                te=frame[frame.t==t].sort_values('c')
                assert tr.phase.max()==te.last_label.min()==t-1 and len(te)==3
                assert len(tr)==3*(t-5-1)
                for alpha in alphas:
                    for j,cols in enumerate(sets):
                        if alpha!=10 and j not in [3,4]:continue
                        values=ridge(tr,te,cols+['client1','client2'],alpha) if j else te[['last','previous']].to_numpy()
                        pred=np.clip(values[:,0],0,1);diff=np.clip(values[:,1],-1,1)
                        key=dict(sc=sc,seed=seed,t=t,phase=t+1,alpha=alpha,method='B'+str(j))
                        for k,v in enumerate(te.itertuples()):
                            rows.append(dict(**key,c=v.c,train_n=len(tr),actual=v.actual,forecast=pred[k],
                                     ae=abs(pred[k]-v.actual),delta=v.delta,pred_delta=diff[k]))
                        if alpha==10 and j in [0,3,4]:
                            for threshold in [0,.01,.02]:
                                actual=te.delta.values>threshold
                                chosen=np.argmax(diff)
                                choices.append(dict(**key,threshold=threshold,c=chosen+1,hits=int(actual[chosen]),
                                    harm=int(actual.sum()),random=actual.mean(),oracle=int(actual.any())))
    return pd.DataFrame(rows),pd.DataFrame(choices),pd.concat(logs)
def paired(df):
    # Same calendar positions resampled together across scenarios, clients and seeds
    main=df.query('alpha==10')
    d=main.pivot(index=['sc','seed','c','phase'],columns='method',values='ae')
    rng=np.random.default_rng(2026)
    out=[]
    for ref in ['B0','B1','B2','B3','B5']:
        delta=(d.B4-d[ref]).rename('delta').reset_index()
        for key,g in [('all',delta),*list(delta.groupby('sc')),*[(f'K{c}',v) for c,v in delta.groupby('c')],
                      *[(f'withoutK{c}',delta[delta.c!=c]) for c in [1,2,3]]]:
            arr=g.groupby('phase').delta.mean().values
            for size in [2,3,4]:
                begin=rng.integers(0,10,(2000,int(np.ceil(10/size))))
                ix=((begin[:,:,None]+np.arange(size))%10).reshape(2000,-1)[:,:10]
                ci=np.quantile(arr[ix].mean(1),[.025,.975])
                out.append([ref,key,size,arr.mean(),g.groupby('seed').delta.mean().std(),*ci])
    return pd.DataFrame(out,columns='reference scope length delta seed_sd lo hi'.split())
def run():
    with threadpool_limits(limits=1):
        scores,review,signals=evaluate()
        assert len(scores)==25*10*3*10
        for f,d in [('forecast',scores),('review',review),('design',signals),('paired',paired(scores))]:
            d.to_csv(OUT/(f+'.csv'),index=False)
        print(scores.query('alpha==10').pivot_table(index='sc',columns='method',values='ae').round(5))
if __name__=='__main__':run()
