"""Paper 6: fixed-detector comparisons. Run after p09_cross.py and p11_diagnostic.py."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"
import numpy as np
import pandas as pd
from scipy.special import expit, entr
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
from p03_fit import ROOT, OUT, DATA, SEEDS, xgb
from p11_diagnostic import R, panels, select, stats

DEST=ROOT/'paper6_results'
DEST.mkdir(exist_ok=True)

def net(x,y,key,drop):
    """Two ReLU layers, binary cross-entropy, inverted dropout and Adam."""
    rng=np.random.default_rng(key)
    params=[]
    for i,j in [(x.shape[1],64),(64,32),(32,1)]:
        params.extend([(rng.standard_normal((i,j))*np.sqrt(2/i)).astype('f'),np.zeros(j,'f')])
    m,v=([np.zeros_like(a) for a in params] for _ in range(2))
    def forward(z):
        cache=[]
        for w,b in (params[:2],params[2:4]):
            pre=z@w+b
            mask=(pre>0).astype('f')
            if drop:
                mask*=(rng.random(pre.shape,dtype=np.float32)>=drop)/(1-drop)
            cache.append((z,mask))
            z=pre*mask
        return expit(z@params[4]+params[5]),z,cache
    t=0
    for _ in range(15):
        order=rng.permutation(len(y))
        for i in range(0,len(y),256):
            ix=order[i:i+256]
            p,z,cache=forward(x[ix])
            g=(p-y[ix,None])/len(ix)
            grads=[z.T@g,g.sum(0)]
            for layer in (1,0):
                z,mask=cache[layer]
                g=(g@params[2*layer+2].T)*mask
                grads=[z.T@g,g.sum(0)]+grads
            t+=1
            for j,a in enumerate(params):
                m[j]=.9*m[j]+.1*grads[j]
                v[j]=.999*v[j]+.001*grads[j]**2
                a-=.001*(m[j]/(1-.9**t))/(np.sqrt(v[j]/(1-.999**t))+1e-8)
    return lambda z:forward(z)[0].ravel().astype(float)

def entropy(p):
    return entr(p)+entr(1-p)

def train(src,seed):
    with np.load(DATA/f'{src}train.npz') as file:
        x,ids,y=file['x'],file['ids'],file['y']
    split=pd.read_csv(OUT/f'split{src}.csv',dtype={'id':'uint64'})
    index=pd.Index(ids).get_indexer(split.id)
    assert np.array_equal(np.sort(index),np.arange(len(ids)))
    f,c=[index[split.part==k] for k in ['fit','cal']]
    assert (len(f),len(c))==(30000,10000)
    med=np.nan_to_num(np.nanmedian(x[f],axis=0))
    def fill(a):return np.where(np.isnan(a),med,a)
    xf=fill(x[f])
    gb=xgb.XGBClassifier(n_estimators=60,max_depth=5,learning_rate=.1,subsample=.85,
        colsample_bytree=.85,tree_method='hist',random_state=seed,n_jobs=5).fit(xf,y[f])
    pc=gb.predict_proba(fill(x[c]))[:,1].astype(float)
    nc=np.where(y[c]==1,1-pc,pc)
    limits=[]
    for k in [0,1]:
        vals=np.sort(nc[y[c]==k])
        limits.append(vals[min(len(vals),int(np.ceil(.9*(len(vals)+1))))-1])
    scaler=StandardScaler().fit(xf)
    z=scaler.transform(xf).astype('f')
    models=[net(z,y[f].astype('f'),[src,seed,j],0.) for j in range(5)]
    mc=net(z,y[f].astype('f'),[src,seed,0],.2)
    def predict(x,old):
        a=fill(x)
        p=gb.predict_proba(a)[:,1].astype(float)
        np.testing.assert_array_equal(p,old['w'][:,6])
        z=scaler.transform(a).astype('f')
        e=np.mean([model(z) for model in models],axis=0)
        d=np.mean([mc(z) for _ in range(30)],axis=0)
        sets=np.column_stack([p,1-p])<=limits
        auto=(sets.sum(1)==1)&sets[np.arange(len(p)),(p>=.5).astype(int)]
        # P20Q keeps Rule B escalation first, then uses P1 within each tier.
        scores={'P1':old['P1'],'P4':old['P4'],'P8':old['dayP8'],'P12':old['dayP12'],
                'P17':entropy(p),'P18':entropy(e),'P19':entropy(d),
                'P20Q':2*(~auto)+old['P1'],'P22':-abs(gb.predict(a,output_margin=True).astype(float))}
        assert np.isfinite(list(scores.values())).all()
        tie=np.random.default_rng(2026).random(len(p))
        masks={k:select(v,tie,len(p)//10) for k,v in scores.items()}
        assert all(mask.sum()==len(p)//10 for mask in masks.values())
        masks['P20B']=~auto
        return p,masks,sets
    return predict

def run():
    rows=[]
    original=pd.read_csv(R/'revision_metrics.csv').set_index(['s','seed','policy'])
    for src,indices in [(17,[1,3,5,7,9]),(18,[2,4,6,8,10])]:
        for seed in SEEDS:
            print(src,seed,flush=True)
            predict=train(src,seed)
            for i in indices:
                s=f'S{i}'
                tag=panels(s)
                path=(R if tag.startswith('extra') else DATA)/f'{tag}.npz'
                with np.load(path) as target,np.load(R/f'pred_{s}_{seed}.npz') as old:
                    np.testing.assert_array_equal(old['ids'],target['ids'])
                    p,masks,sets=predict(target['x'],old)
                    y=target['y'].astype(bool)
                h=p>=.5
                hc=y&(p<=.05)
                for name,mask in masks.items():
                    rec=stats(y,h,mask)
                    count=(mask&hc).sum()
                    if name in ['P1','P4','P8','P12']:
                        key='day'+name if name in ['P8','P12'] else name
                        ref=original.loc[(s,seed,key)]
                        assert ref.fp==rec['fp'] and ref.fn==rec['fn'] and ref.hc_captured==count
                    rows.append(dict(s=s,seed=seed,policy=name,n=len(y),review=mask.sum(),**rec,
                        hc_total=hc.sum(),hc_captured=count,changed_vs_P1=(mask!=masks['P1']).sum(),
                        set_coverage=sets[np.arange(len(y)),y.astype(int)].mean() if name=='P20B' else np.nan))
    df=pd.DataFrame(rows)
    assert len(df)==500 and df.groupby(['s','policy']).size().eq(5).all()
    df.to_csv(DEST/'comparisons.csv',index=False)
    df.groupby(['s','policy'])[['coverage','risk','hc_total','hc_captured','changed_vs_P1','set_coverage']].mean().to_csv(DEST/'means.csv')

if __name__=='__main__':
    with threadpool_limits(limits=1,user_api='blas'):
        run()
