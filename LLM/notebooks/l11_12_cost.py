from l11_07_audit import HERE,datasets,count,np,pd,train_test_split,matthews_corrcoef,LogisticRegression,XGBClassifier,RandomForestClassifier
OUT=HERE/'out_l11_12'
OUT.mkdir(exist_ok=True)
rows=[];bins=[];calibration=[]
for name,a,b in datasets():
    if name=='UNSW_filename':continue
    for seed in range(42,47):
        print(name,seed,flush=True)
        cols=[c for c in a if c not in ['id','label','attack_cat']]
        A,B=[pd.util.hash_pandas_object(d[cols],index=False) for d in (a,b)]
        overlap=B.isin(A)
        train=a[~A.duplicated()].reset_index(drop=True)
        test=b[~B.duplicated()&~overlap].reset_index(drop=True)


        fit,rest=train_test_split(train,test_size=.30,random_state=seed,stratify=train.label)
        cal,val=train_test_split(rest,test_size=.5,random_state=seed,stratify=rest.label)
        def encode(d):
            return pd.get_dummies(d[cols],dtype='float32').replace([np.inf,-np.inf],np.nan)
        x=encode(fit);med=x.median().fillna(0)
        x=x.fillna(med).to_numpy(dtype='float32')
        def features(d):
            return encode(d).reindex(columns=med.index,fill_value=0).fillna(med).to_numpy(dtype='float32')
        models=[XGBClassifier(n_estimators=80,max_depth=5,learning_rate=.1,n_jobs=4,random_state=seed,tree_method='hist'),RandomForestClassifier(n_estimators=60,max_depth=14,min_samples_leaf=2,random_state=seed,n_jobs=4)]
        for m in models:m.fit(x,fit.label)
        def probs(d):
            z=features(d)
            return np.column_stack([m.predict_proba(z)[:,1] for m in models])
        c,v,z=map(probs,(cal,val,test))
        stack=LogisticRegression().fit(c,cal.label)
        y=test.label.to_numpy();vy=val.label.to_numpy()
        grid=np.arange(1,100)/100
        t=grid[np.argmax([matthews_corrcoef(vy,v[:,0]>=h) for h in grid])]

        # Independent calibration subset estimates conditional attack risk.
        def risk(q):
            return stack.predict_proba(q)[:,1]
        def scores(q,r):
            p=risk(q)
            return {'C2':1-abs(q[:,0]-.7)+.5*q.std(axis=1),'uncertainty':1-abs(q[:,0]-.5),'D':np.where(q[:,0]>=.5,1-p,r*p)}
        def top(score):
            # Fixed-capacity batch ranking, randomized tie order independent of labels.
            tie=np.random.default_rng(seed).random(len(score))
            return np.lexsort((tie,-score))[:int(.15*len(score))]

        q=risk(z)
        for model,p in [('XGB',z[:,0]),('Stack',q)]:
            ece=0
            for i in range(10):
                mask=np.minimum((10*p).astype(int),9)==i
                if mask.any():
                    obs=y[mask].mean();avg=p[mask].mean()
                    bins.append([name,seed,model,i,mask.sum(),avg,obs])
                    ece+=mask.mean()*abs(obs-avg)
            calibration.append([name,seed,model,((p-y)**2).mean(),ece])
        if seed==42:
            d=pd.read_csv(HERE/'out_l11_10/evaluation.csv')
            d=d[d.dataset==name]
            assert np.allclose(z[d.row,0],d.xgb) and np.allclose(q[d.row],d['stack'])
        for r in [1,5,10,20]:
            h=1/(1+r)
            preds={'B0':z[:,0]>=.5,'Xcost':z[:,0]>=h,'Scost':q>=h}
            for k,s in scores(z,r).items():
                ii=top(s)
                pred=preds['B0'].copy()
                pred[ii]=q[ii]>=h
                preds[k]=pred
            for k,pred in preds.items():
                m=count(y,pred)
                rows.append(dict(dataset=name,seed=seed,method=k,r=r,B1=t,J=m['fp']+r*m['fn'],**m))
        pd.DataFrame(rows).to_csv(OUT/'cost.csv',index=False)
        pd.DataFrame(calibration,columns='dataset seed model brier ece'.split()).to_csv(OUT/'cal.csv',index=False)
        pd.DataFrame(bins,columns='dataset seed model bin n score rate'.split()).to_csv(OUT/'bins.csv',index=False)
