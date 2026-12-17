from l11_07_audit import HERE,datasets,count,np,pd,train_test_split,matthews_corrcoef,LogisticRegression,XGBClassifier,RandomForestClassifier
OUT=HERE/'out_l11_13'
OUT.mkdir(exist_ok=True)
rows=[]
for name,a,b in datasets():
    if name=='UNSW_filename':continue
    for seed in [42]:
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
        d=pd.read_csv(HERE/'out_l11_10/evaluation.csv')
        d=d[d.dataset==name]
        assert np.array_equal(y[d.row],d.y) and np.allclose(z[d.row,0],d.xgb) and np.allclose(stack.predict_proba(z[d.row])[:,1],d['stack'])
        for model,p in [('X',v[:,0]),('S',stack.predict_proba(v)[:,1])]:
            for r in [1,5,10,20]:
                grid=np.arange(1,100)/100
                loss=[((p>=h)&(vy==0)).sum()+r*((p<h)&(vy==1)).sum() for h in grid]
                rows.append([name,model,r,grid[np.argmin(loss)],min(loss),len(vy)])
pd.DataFrame(rows,columns='dataset model r threshold loss n'.split()).to_csv(OUT/'thresholds.csv',index=False)
