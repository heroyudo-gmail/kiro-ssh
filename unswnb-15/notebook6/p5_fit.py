"""Source-only fitting and blind prioritization. Run from any directory."""
from pathlib import Path
import numpy as np, pandas as pd, xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import matthews_corrcoef
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from scipy.special import logit
import time,sys,hashlib

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'notebook_xai/local_data'
OUT=ROOT/'out_p6'
CACHE=OUT/'blind'
FIG=ROOT/'figure-p6'
SEEDS=[42,1,7,123,2024]
SCEN={(17,17):'S1',(18,18):'S2',(17,18):'S3',(18,17):'S4',(17,19):'S5',(18,19):'S6'}
def read(key,train=False):
    with np.load(DATA/(key+'.npz')) as d:
        return (d['x'],d['ids'],d['y'] if train else None)
def odds(p):return logit(np.clip(p,1e-7,1-1e-7))[:,None]
def profile(model,x):
    dm=xgb.DMatrix(x,nthread=5)
    b=model.get_booster()
    phi=b.predict(dm,pred_contribs=True)
    np.testing.assert_allclose(phi.sum(1),b.predict(dm,output_margin=True),atol=1e-4)
    v=np.abs(phi[:,:-1])
    return v/np.maximum(v.sum(1,keepdims=True),1e-20)
def split(src):
    x,ids,y=read(str(src)+'train',True)
    f,r=train_test_split(np.arange(len(y)),test_size=.4,stratify=y,random_state=42)
    c,m=train_test_split(r,test_size=.5,stratify=y[r],random_state=42)
    assert len(set(ids))==len(ids)
    pd.DataFrame(dict(id=ids[np.r_[f,c,m]],part=np.repeat(['fit','cal','meta'],[len(f),len(c),len(m)]))).to_csv(OUT/f'split{src}.csv',index=False)
    med=np.nan_to_num(np.nanmedian(x[f],axis=0))
    return np.where(np.isnan(x),med,x),y,med,f,c,m
def fit(src,seed):
    x,y,med,f,c,m=split(src)
    gb=xgb.XGBClassifier(n_estimators=60,max_depth=5,learning_rate=.1,subsample=.85,colsample_bytree=.85,tree_method='hist',random_state=seed,n_jobs=5).fit(x[f],y[f])
    rf=RandomForestClassifier(n_estimators=60,max_depth=14,min_samples_leaf=2,random_state=seed,n_jobs=5).fit(x[f],y[f])
    pc=gb.predict_proba(x[c])[:,1].astype(float)
    pl=LogisticRegression(C=1e6).fit(odds(pc),y[c])
    iso=IsotonicRegression(out_of_bounds='clip').fit(pc,y[c])
    ref=profile(gb,x[c])
    assert np.unique(pc>=.5).size==2
    mu=np.stack([ref[(pc>=.5)==k].mean(0) for k in (0,1)])
    conf=np.sort(np.where(y[c]==1,1-pc,pc))
    def features(z,arm=8,timer=None):
        start=time.perf_counter()
        p=gb.predict_proba(z)[:,1].astype(float)
        end=time.perf_counter()
        if timer is not None:timer['xgb']=end-start
        h=(p>=.5).astype(int)
        q=pl.predict_proba(odds(p))[:,1]
        a=[np.where(h,1-q,q),h]
        if timer is not None:timer['platt']=time.perf_counter()-end
        if arm in (6,8):
            start=time.perf_counter()
            a.append(np.abs(p-rf.predict_proba(z)[:,1]))
            if timer is not None:timer['rf']=time.perf_counter()-start
        if arm in (7,8):
            start=time.perf_counter()
            a.append(np.abs(profile(gb,z)-mu[h]).sum(1))
            if timer is not None:timer['shap']=time.perf_counter()-start
        return p,q,np.column_stack(a)
    pm,qm,w=features(x[m])
    err=(pm>=.5)!=y[m]
    trainable=np.unique(err).size==2
    subsets=[[0,1],[0,1,2],[0,1,3],[0,1,2,3]]
    models=[make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=1000)).fit(w[:,cols],err) for cols in subsets] if trainable else []
    grid=np.arange(1,100)/100
    thresholds=[grid[np.argmax([matthews_corrcoef(y[m],v>=t) for t in grid])] for v in [pm,qm,iso.predict(pm)]]
    def infer(z,ids):
        p,q,w=features(z)
        u=iso.predict(p)
        pi=(1+len(conf)-np.searchsorted(conf,np.column_stack([p,1-p]),side='left'))/(1+len(conf))
        size=(pi>.10).sum(1)
        scores=[np.random.default_rng(seed).random(len(p)),1-2*abs(p-.5),w[:,0],np.where(p>=.5,1-u,u),w[:,2]]
        scores.extend(model.predict_proba(w[:,cols])[:,1] for model,cols in zip(models,subsets))
        if not trainable:scores.extend([np.zeros(len(p))]*4)
        scores.append(np.array([4,0,2])[size]-abs(pi[:,0]-pi[:,1]))
        scores.append(w[:,3])
        tie=np.random.default_rng(2026).random(len(ids))
        ranks=np.array([np.argsort(np.lexsort((tie,-s))) for s in scores],dtype=np.int32)
        assert np.isfinite(scores).all() and np.array_equal(np.sort(ranks,axis=1),np.tile(np.arange(len(p)),(11,1)))
        scores=np.array(scores)
        if not trainable:
            ranks[5:9]=-1
            scores[5:9]=np.nan
        return dict(ids=ids,p=p,q=q,u=u,pi=pi,scores=scores,ranks=ranks,thresholds=thresholds,n_errors=err.sum())
    return med,infer,features,models
def run(seeds):
    CACHE.mkdir(parents=True,exist_ok=True)
    seen=set();audit=[]
    for k in ['17train','18train','17test','18test','19test']:
        x,ids,_=read(k)
        assert len(set(ids))==len(ids) and not seen.intersection(ids) and x.shape[1]==76
        seen.update(ids)
        audit.append([k,len(ids),hashlib.sha256((DATA/(k+'.npz')).read_bytes()).hexdigest()])
    pd.DataFrame(audit,columns=['panel','n','sha256']).to_csv(OUT/'inputs.csv',index=False)
    for src in (17,18):
        for seed in seeds:
            start=time.perf_counter()
            med,infer,_,_=fit(src,seed)
            for tgt in (17,18,19):
                x,ids,_=read(str(tgt)+'test')
                result=infer(np.where(np.isnan(x),med,x),ids)
                np.savez(CACHE/f'{SCEN[src,tgt]}_{seed}.npz',**result)
            print(src,seed,round(time.perf_counter()-start,2),flush=True)
if __name__=='__main__':run([int(i) for i in sys.argv[1:]] or SEEDS)
