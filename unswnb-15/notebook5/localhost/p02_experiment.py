"""Paper 4 local replication. Only fitted statistics from permitted training rows."""
from p01_prepare import OUT,CACHE
import numpy as np
import pandas as pd
import xgboost as xgb
import json, warnings
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score,average_precision_score,f1_score
from scipy.stats import ks_2samp,wasserstein_distance,rankdata,spearmanr

SEEDS=[42,1,7,123,2024]
BUDGET=[50,250,500,2500,5000]
def fit(x,y,k,seed):
    if k=='XGB':
        m=xgb.XGBClassifier(n_estimators=60,max_depth=5,learning_rate=.1,subsample=.85,
            colsample_bytree=.85,tree_method='hist',random_state=seed,n_jobs=5)
    else:
        m=RandomForestClassifier(n_estimators=60,max_depth=14,min_samples_leaf=2,random_state=seed,n_jobs=5)
    assert len(np.unique(y))==2
    return m.fit(x,y)
def score(y,s,t=.5):
    z=s>=t
    tn,fp,fn,tp=np.bincount(2*y+z,minlength=4).astype(float)
    den=np.sqrt((tp+fp)*(tp+fn)*(tn+fp)*(tn+fn))
    return dict(mcc=(tp*tn-fp*fn)/den if den else 0.,auc=roc_auc_score(y,s),ap=average_precision_score(y,s),
                f1=f1_score(y,z,average='weighted'),recall=tp/(tp+fn),fpr=fp/(tn+fp),tn=tn,fp=fp,fn=fn,tp=tp,tau=t)
def threshold(y,s):
    order=np.argsort(-s,kind='stable')
    j=np.flatnonzero(np.diff(s[order])!=0)
    n=len(y);p=float(y.sum())
    if not len(j) or p in (0,n):return .5
    k=j+1.
    m=(n*y[order].cumsum()[j]-k*p)/np.sqrt(p*(n-p)*k*(n-k))
    return float(s[order[j[m.argmax()]]])
def phi(model,x):
    d=xgb.DMatrix(x,nthread=4)
    b=model.get_booster()
    v=b.predict(d,pred_contribs=True)
    assert np.allclose(v.sum(1),b.predict(d,output_margin=True),atol=3e-5)
    return v[:,:-1],v[:,-1]
def fill(x):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        return np.nan_to_num(np.nanmedian(x,axis=0))
def use(x,median):return np.where(np.isnan(x),median,x)
def run():
    names=np.array(json.loads((OUT/'schema.json').read_text()))
    sets={};seen=set()
    for key in ['17train','17test','18train','18test','19test']:
        with np.load(CACHE/(key+'.npz')) as a:
            assert not seen.intersection(a['ids'])
            seen.update(a['ids'])
            sets[key]=(a['x'],a['y'],a['ids'])
    for src,tgt in [('17','18'),('18','17')]:
        raw,y,_=sets[src+'train'];ta,ty,_=sets[tgt+'train'];test,truth,ids=sets[tgt+'test']
        assert len(ty)==50000
        med=fill(raw);x=use(raw,med);pool=use(ta,med);hold=use(test,med)
        within,wy,_=sets[src+'test'];ex,ey,_=sets['19test']
        within=use(within,med);ex=use(ex,med)
        fullmed=fill(ta)
        for seed in SEEDS:
            tag=src+'_'+str(seed)
            print('start',tag,flush=True)
            rng=np.random.default_rng(seed);idx=rng.permutation(len(ty))
            ss=rng.choice(len(x),4000,False);ts=idx[:4000]
            scale=x.std(0,dtype=float);scale[scale==0]=1
            w=np.array([wasserstein_distance(a,b)/sd for a,b,sd in zip(x[ss].T,pool[ts].T,scale)])
            ks=np.array([ks_2samp(a,b,method='asymp').statistic for a,b in zip(x[ss].T,pool[ts].T)])
            dom=np.vstack([x[ss],pool[ts]])
            dy=np.repeat([0,1],4000);perm=rng.permutation(len(dom))
            di,dt=perm[:6000],perm[6000:]
            dm=fit(dom[di],dy[di],'XGB',seed)
            domain_auc=roc_auc_score(dy[dt],dm.predict_proba(dom[dt])[:,1])
            rows=[];features=[];ab=[];local=[];attr=[];summ=[]
            for kind in ['XGB','RF']:
                print(tag,kind,flush=True)
                base=fit(x,y,kind,seed)
                b0=base.predict_proba(hold)[:,1]
                def add(key,n,s,t=.5,labels=truth):
                    rows.append(dict(model=kind,method=key,budget=n,**score(labels,s,t)))
                add('within',0,base.predict_proba(within)[:,1],labels=wy)
                add('external',0,base.predict_proba(ex)[:,1],labels=ey)
                add('B0',0,b0)
                add('B5',len(ty),fit(use(ta,fullmed),ty,kind,seed).predict_proba(use(test,fullmed))[:,1])
                for n in BUDGET:
                    u=idx[:n];a=u[:4*n//5];v=u[4*n//5:]
                    assert not set(a)&set(v)
                    add('B1',n,b0,threshold(ty[u],base.predict_proba(pool[u])[:,1]))
                    tm=fill(ta[u])
                    target=fit(use(ta[u],tm),ty[u],kind,seed)
                    add('B2',n,target.predict_proba(use(test,tm))[:,1])
                    def joint(z):return fit(np.vstack([x,pool[z]]),np.r_[y,ty[z]],kind,seed)
                    plus=joint(u);prob=plus.predict_proba(hold)[:,1]
                    add('B3',n,prob)
                    if n==500:after=plus;post=prob
                    calibrated=joint(a)
                    add('B4',n,calibrated.predict_proba(hold)[:,1],
                        threshold(ty[v],calibrated.predict_proba(pool[v])[:,1]))
                if kind!='XGB':continue
                source_phi,_=phi(base,x[ss[:1000]])
                imp=abs(source_phi).mean(0)
                importance=base.feature_importances_
                order={'F1':np.argsort(-importance),'F2':np.argsort(-imp),'F3':np.argsort(w),
                       'F4':np.argsort(rankdata(-imp)+rankdata(w)),'F5':rng.permutation(len(w))}
                ab.append(dict(strategy='F0',size=len(w),**score(truth,b0)))
                for label,o in order.items():
                    for size in [5,10,20]:
                        cols=o[:size]
                        z=fit(x[:,cols],y,'XGB',seed)
                        ab.append(dict(strategy=label,size=size,**score(truth,z.predict_proba(hold[:,cols])[:,1])))
                cols=order['F2'][5:]
                z=fit(x[:,cols],y,'XGB',seed)
                ab.append(dict(strategy='drop5',size=len(cols),**score(truth,z.predict_proba(hold[:,cols])[:,1])))
                ix=rng.choice(len(hold),1000,False)
                p0,bias=phi(base,hold[ix]);p3,_=phi(after,hold[ix])
                t0=np.abs(p0).mean(0);t3=np.abs(p3).mean(0)
                for j,f in enumerate(names):
                    features.append(dict(feature=f,w=w[j],ks=ks[j],gain=importance[j],source=imp[j],
                        target=t0[j],adapted=t3[j],shap_w=wasserstein_distance(source_phi[:,j],p0[:,j]),
                        **{k:int(np.where(o==j)[0][0]+1) for k,o in order.items()}))
                summ.append(dict(domain_auc=domain_auc,importance_w=spearmanr(imp,w).statistic,
                        before_after=spearmanr(t0,t3).statistic,corrected=int(sum((truth==1)&(b0<.5)&(post>=.5)))))
                groups={'normal':truth==0,'attack':truth==1,'TP':(truth==1)&(b0>=.5),'TN':(truth==0)&(b0<.5),
                        'FP':(truth==0)&(b0>=.5),'FN':(truth==1)&(b0<.5),'recovered':(truth==1)&(b0<.5)&(post>=.5)}
                for group,mask in groups.items():
                    candidates=np.flatnonzero(mask)
                    if not len(candidates):continue
                    ii=rng.choice(candidates,min(256,len(candidates)),False)
                    for state,model,probs in [('B0',base,b0),('B3',after,post)]:
                        vec,b=phi(model,hold[ii])
                        for j,f in enumerate(names):
                            attr.append(dict(group=group,model=state,n=len(ii),total=len(candidates),
                                     feature=f,signed=vec[:,j].mean(),magnitude=abs(vec[:,j]).mean()))
                        for j,f in enumerate(names):
                            local.append(dict(group=group,model=state,id=str(ids[ii[0]]),label=truth[ii[0]],
                                prob=probs[ii[0]],bias=b[0],feature=f,value=hold[ii[0],j],phi=vec[0,j]))
            for k,r in [('metrics',rows),('features',features),('ablation',ab),('local',local),('attr',attr),('other',summ)]:
                pd.DataFrame(r).assign(source_year=src,seed=seed).to_csv(OUT/f'{k}_{tag}.csv',index=False)
if __name__=='__main__':run()
