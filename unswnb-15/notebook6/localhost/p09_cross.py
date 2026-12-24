"""Paper 5 revision. Cross-fitted selectors with separate fold calibration."""
from p03_fit import *
from sklearn.model_selection import StratifiedKFold,LeaveOneGroupOut
R=OUT/'revision'
targets=['17test','18test','19test','extra21','extra02']
def panel(tag):
    with np.load((R if tag.startswith('extra') else DATA)/f'{tag}.npz') as z:
        meta=pd.read_csv(R/f'{tag}.csv',dtype={'id':'uint64'})
        assert np.array_equal(meta.id,z['ids'])
        return z['x'],meta
def detector(x,y,f,c,seed):
    med=np.nan_to_num(np.nanmedian(x[f],axis=0))
    fill=lambda v:np.where(np.isnan(v),med,v)
    z=fill(x[f]);cal=fill(x[c])
    assert len(set(f)&set(c))==0 and np.unique(y[f]).size==np.unique(y[c]).size==2
    gb=xgb.XGBClassifier(n_estimators=60,max_depth=5,learning_rate=.1,subsample=.85,colsample_bytree=.85,tree_method='hist',random_state=seed,n_jobs=5).fit(z,y[f])
    rf=RandomForestClassifier(n_estimators=60,max_depth=14,min_samples_leaf=2,random_state=seed,n_jobs=5).fit(z,y[f])
    pc=gb.predict_proba(cal)[:,1].astype(float)
    pl=LogisticRegression(C=1e6).fit(odds(pc),y[c])
    scaler=StandardScaler().fit(z)
    def vectors(a):
        dm=xgb.DMatrix(a,nthread=5)
        phi=gb.get_booster().predict(dm,pred_contribs=True)
        np.testing.assert_allclose(phi.sum(1),gb.predict(a,output_margin=True),atol=.0001)
        v=phi[:,:-1];v=v/np.maximum(abs(v).sum(1,keepdims=True),1e-20)
        return [abs(v),scaler.transform(a),v]
    assert np.unique(pc>=.5).size==2
    refs=[np.stack([v[(pc>=.5)==i].mean(0) for i in (0,1)]) for v in vectors(cal)]
    def predict(a):
        a=fill(a);p=gb.predict_proba(a)[:,1].astype(float)
        h=(p>=.5).astype(int);q=pl.predict_proba(odds(p))[:,1]
        b=rf.predict_proba(a)[:,1]
        distances=[np.abs(v-u[h]).sum(1) for v,u in zip(vectors(a),refs)]
        return np.column_stack([np.where(h,1-q,q),h,abs(p-b),*distances,p,q,b])
    return predict
cols={5:[0,1],6:[0,1,2],7:[0,1,3],8:[0,1,2,3],12:[0,1,2,4],14:[0,1,2,5]}
def train(w,e,weight=None):
    if np.unique(e).size!=2:return {}
    return {k:make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000,class_weight=weight)).fit(w[:,v],e) for k,v in cols.items()}
def run(seeds):
    for src in [17,18]:
        tag=f'{src}train'
        x,meta=panel(tag)
        y=read(tag,True)[2];_,_,_,f,c,m=split(src)
        pool=np.sort(np.r_[f,m]);days=meta.day.to_numpy()
        for seed in seeds:
            print(src,seed,flush=True)
            audit=[];models={}
            final=detector(x,y,f,c,seed)
            wm=final(x[m])
            models['base']=train(wm,wm[:,1]!=y[m])
            for name,cv in [('day',LeaveOneGroupOut().split(pool,y[pool],days[pool])),
                            ('oof',StratifiedKFold(5,shuffle=True,random_state=42).split(pool,y[pool]))]:
                ws=[];es=[];held=[]
                for i,(tr,te) in enumerate(cv):
                    idx=pool[te];fitidx=pool[tr]
                    ca=c[~np.isin(days[c],days[idx])] if name=='day' else c
                    assert not set(idx)&set(np.r_[fitidx,ca])
                    if name=='day':assert not set(days[idx])&set(days[np.r_[fitidx,ca]])
                    pred=detector(x,y,fitidx,ca,seed)
                    w=pred(x[idx]);e=w[:,1]!=y[idx]
                    ws.append(w);es.append(e);held.extend(idx)
                    audit.append([src,seed,name,i,days[idx[0]] if name=='day' else '-',len(fitidx),len(ca),len(idx),e.sum()])
                assert np.array_equal(np.sort(held),pool)
                w=np.vstack(ws);e=np.concatenate(es)
                models[name]=train(w,e)
                if e.sum()>=10:models[name+'W']=train(w,e,'balanced')
                perm=np.random.default_rng(42).permutation(len(e))
                for n in [10000,20000]:
                    ii=perm[:n]
                    models[name+str(n)]=train(w[ii],e[ii])
                    audit.append([src,seed,name+str(n),-1,'-',0,0,n,e[ii].sum()])
            pd.DataFrame(audit,columns='src seed mode fold day train cal held errors'.split()).to_csv(R/f'fold_{src}_{seed}.csv',index=False)
            for tgt,tag2 in enumerate(targets):
                z,md=panel(tag2)
                s=SCEN[src,17+tgt] if tgt<3 else 'S'+str(7+2*(tgt-3)+src-17)
                w=final(z)
                scores={'P1':1-2*abs(w[:,6]-.5),'P2':w[:,0],'P4':w[:,2],'P10':w[:,3],'P11':w[:,4],'P13':w[:,5]}
                for mode,mm in models.items():
                    for k,model in mm.items():
                        scores[mode+'P'+str(k)]=model.predict_proba(w[:,cols[k]])[:,1]
                if tgt<3:
                    with np.load(CACHE/f'{s}_{seed}.npz') as d:
                        np.testing.assert_array_equal(w[:,6],d['p'])
                        if 'baseP8' in scores:np.testing.assert_allclose(scores['baseP8'],d['scores'][8],atol=.00001)
                fixed=np.quantile(np.column_stack([1-2*abs(wm[:,6]-.5),wm[:,0],wm[:,2]]),.9,axis=0,method='higher')
                np.savez(R/f'pred_{s}_{seed}.npz',ids=md.id.values,w=w,fixed=fixed,**scores)
if __name__=='__main__':run([int(k) for k in sys.argv[1:]] or SEEDS)
