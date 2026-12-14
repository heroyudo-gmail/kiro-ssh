import sys,time
from prepare import OUT,SEEDS,SCEN,np,pd
from models import init,train,avg,prob,compare,ig,threadpool_limits
def logscale(x):return np.sign(x)*np.log1p(np.abs(x))
def panel(sc):
    parts={}
    for c in range(1,4):
        anchor=np.load(OUT/f'K{c}_anchor.npz')
        sel=np.random.default_rng(800+c).permutation(len(anchor['x']))[:256]
        if c==2 and sc in ('S3','S4'):
            custom=np.load(OUT/f'{sc}_panel.npz')
            sel=custom['anchor']
        parts[c,'anchor']=logscale(anchor['x'][sel])
        for role in ['fit','test']:
            with np.load(OUT/f'K{c}_{role}.npz') as d:
                y=d['y'];rng=np.random.default_rng(700+c+10*(role=='test'))
                pool=[rng.permutation(np.where(y==k)[0]) for k in [0,1]]
                if sc=='S5' and c==2:
                    for k,n in enumerate([750,250]):
                        v=pool[k][:20*n]
                        order=v[np.argsort(d['x'][v,6],kind='stable')]
                        pool[k]=np.r_[rng.permutation(order[:10*n]),rng.permutation(order[10*n:])]
                used=[0,0];ix=[]
                for t in range(1,21):
                    change=0
                    if sc=='S1':change=np.linspace(-100,100,20)[t-1]
                    if sc=='S2K'+str(c):change=100 if 6<=t<=13 else -100
                    positives=[150,250,780][c-1]+round(change)
                    take=[]
                    for i,n in enumerate([1000-positives,positives]):
                        take.extend(pool[i][used[i]:used[i]+n]);used[i]+=n
                    assert len(take)==1000
                    ix.append(rng.permutation(take))
                ix=np.array(ix)
                if c==2 and sc in ('S3','S4'):ix=custom[role]
                assert len(np.unique(ix))==20000
                parts[c,role]=logscale(d['x'][ix])
                parts[c,role,'y']=y[ix].astype('f')
                parts[c,role,'ids']=d['ids'][ix]
    first=np.vstack([parts[c,'fit'][0] for c in range(1,4)])
    mu=first.mean(0);sd=first.std(0);sd[sd<1e-6]=1
    norm=lambda a:np.clip((a-mu)/sd,-8,8).astype('f')
    for c in range(1,4):
        for role in ['anchor','fit','test']:parts[c,role]=norm(parts[c,role])
        parts[c,'base']=np.median(parts[c,'fit'][0],0,keepdims=True)
    parts['common']=np.median(norm(first),0,keepdims=True)
    return parts
def metrics(p,y):
    h=p>=.5;pos=y==1;fp=(h&~pos).sum();fn=(~h&pos).sum()
    tp=(h&pos).sum();tn=(~h&~pos).sum()
    den=np.sqrt(float((tp+fp)*(tp+fn)*(tn+fp)*(tn+fn)))
    ece=np.abs(np.bincount(np.minimum((p*10).astype(int),9),weights=p-y)).sum()/len(y)
    return dict(brier=np.mean((p-y)**2),ece=ece,fp=fp,fn=fn,recall=tp/pos.sum(),fpr=fp/(~pos).sum(),mcc=(tp*tn-fp*fn)/den if den else 0.)
def run(sc,seed,data):
    start=time.perf_counter()
    dest=OUT/f'{sc}_{seed}';dest.mkdir(exist_ok=True)
    rows=[];effects=[];quality=[];memory={};history={};predictions={};idx={}
    glob=replay=init(seed)
    local={c:glob for c in range(1,4)}
    for t in range(1,21):
        def batch(c):return data[c,'fit'][t-1],data[c,'fit','y'][t-1]
        def rng(c,r):return np.random.default_rng([seed,t,c,r])
        for c in local:
            for r in range(5):local[c]=train(local[c],*batch(c),rng(c,r))
        for r in range(5):
            updates=[];r_updates=[]
            for c in local:
                x,y=batch(c)
                updates.append(train(glob,x,y,rng(c,r)))
                if c in memory:
                    old=memory[c]
                    x=np.vstack([x,data[c,'fit'].reshape(-1,76)[old]])
                    y=np.r_[y,data[c,'fit','y'].ravel()[old]]
                r_updates.append(train(replay,x,y,rng(c,r)))
            glob=avg(updates);replay=avg(r_updates)
        if t==1:frozen=glob
        ckpt={}
        for c in local:
            # Uniform fixed-size reservoir via permanent random keys
            keys=np.random.default_rng([seed,c,991]).random(t*1000)
            memory[c]=np.argpartition(keys,499)[:500]
            personal=train(glob,*batch(c),rng(c,6))
            models=[frozen,local[c],glob,personal,replay]
            for j,w in enumerate(models):
                if c==1 or j in [1,3]:
                    for i,v in enumerate(w):ckpt[f'{c}_{j}_{i}']=v
            a=data[c,'anchor'];base=data[c,'base']
            key=dict(sc=sc,seed=seed,c=c,t=t)
            pr=[prob(w,a) for w in models]
            at={}
            for j in [1,2,3]:
                tick=time.perf_counter()
                at[j],error=ig(models[j],a,base)
                quality.append(dict(**key,model=j,mae=error.mean(),p95=np.quantile(error,.95),seconds=time.perf_counter()-tick))
            for j in [1,3]:
                effects.append(dict(**key,pair=f'M{j}-M2',gap=np.mean(abs(pr[j]-pr[2])),
                                    flip=np.mean((pr[j]>=.5)!=(pr[2]>=.5)),**compare(at[j],at[2])))
            if t<=19:
                # Uses only features and labels of the *current* training batch, never target labels
                xnow=data[c,'test'][t-1]
                predstate=dict(**key,disagree=np.mean((pr[1]>=.5)!=(pr[2]>=.5)),
                               localgap=np.mean(abs(pr[1]-pr[2])),
                               drift=np.median(abs(np.sort(xnow,axis=0)-np.sort(data[c,'fit'][0],axis=0)).mean(0)))
                if c in history:
                    last,attr,prev=history[c]
                    same=(last>=.5)==(pr[2]>=.5)
                    predstate.update(change=abs(last-pr[2]).mean(),flip=1-same.mean(),**compare(attr,at[2]))
                    for lab,mask in [('same',same),('changed',~same)]:
                        if mask.any():effects.append(dict(**key,pair=lab,**compare(attr[mask],at[2][mask])))
                    shuffled=compare(attr,at[2][rng(c,77).permutation(len(a))])
                    predstate.update({'perm_'+k:v for k,v in shuffled.items()})
                    if seed==42:
                        for label,k in [('k3',3),('k10',10)]:
                            effects.append(dict(**key,pair=label,**compare(attr,at[2],k)))
                        for label,origin,steps in [('common',data['common'],32),('steps64',base,64)]:
                            aa,_=ig(prev,a,origin,steps);bb,_=ig(glob,a,origin,steps)
                            effects.append(dict(**key,pair=label,**compare(aa,bb)))
                    rows.append(predstate)
                # New traffic is scored only after freezing the current predictors
                z=data[c,'test'][t]
                for j,w in enumerate(models):predictions[c,t+1,j]=prob(w,z)
                if c in history:predictions[c,t+1,5]=prob(history[c][2],z)
                history[c]=(pr[2],at[2],glob)
        np.savez(dest/f'phase_{t}.npz',**ckpt)
    pd.DataFrame(rows).to_csv(dest/'signals.csv',index=False)
    pd.DataFrame(effects).to_csv(dest/'pairs.csv',index=False)
    pd.DataFrame(quality).to_csv(dest/'ig.csv',index=False)
    np.savez(dest/'predictions.npz',**{'_'.join(map(str,k)):v for k,v in predictions.items()})
    results=[]
    for (c,phase,j),p in predictions.items():
        y=data[c,'test','y'][phase-1]
        results.append(dict(sc=sc,seed=seed,c=c,phase=phase,model=j,**metrics(p,y)))
    pd.DataFrame(results).to_csv(dest/'performance.csv',index=False)
    print(sc,seed,round(time.perf_counter()-start,1),flush=True)
if __name__=='__main__':
    with threadpool_limits(limits=1):
        for sc in SCEN:
            data=panel(sc)
            np.savez(OUT/f'{sc}_ids.npz',**{f'{c}_{r}':data[c,r,'ids'] for c in range(1,4) for r in ['fit','test']})
            for seed in SEEDS:
                if '--resume' in sys.argv and (OUT/f'{sc}_{seed}/performance.csv').exists():continue
                run(sc,seed,data)
                if '--pilot' in sys.argv:sys.exit(0)
