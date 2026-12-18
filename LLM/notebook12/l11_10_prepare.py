"""Prepare blinded Gate D inputs. Refit only the frozen audit models."""
import json
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from l11_07_audit import datasets,HERE,OUT

DEST=HERE/'out_l11_10'
def prepare():
    DEST.mkdir(exist_ok=True)
    cases=[];labels=[]
    for name,a,b in datasets():
        if name=='UNSW_filename': continue
        cols=[k for k in a if k not in ['label','attack_cat','id']]
        h1,h2=[pd.util.hash_pandas_object(d[cols],index=False) for d in (a,b)]
        train=a[~h1.duplicated()].reset_index(drop=True)
        test=b[~h2.duplicated()&~h2.isin(h1)].reset_index(drop=True)
        manifest=pd.read_csv(OUT/f'{name}_sample.csv',dtype={'hash':'uint64'})
        draw=manifest.row.to_numpy()
        assert np.array_equal(pd.util.hash_pandas_object(test.iloc[draw][cols],index=False).values,manifest['hash'].values)
        fit,rest=train_test_split(train,test_size=.30,random_state=42,stratify=train.label)
        cal,_=train_test_split(rest,test_size=.5,random_state=42,stratify=rest.label)
        def encode(d):
            return pd.get_dummies(d[cols],dtype='float32').replace([np.inf,-np.inf],np.nan)
        med=encode(fit).median().fillna(0)
        def features(d):
            return encode(d).reindex(columns=med.index,fill_value=0).fillna(med).to_numpy(dtype='float32')
        models=[xgb.XGBClassifier(n_estimators=80,max_depth=5,learning_rate=.1,n_jobs=4,random_state=42,tree_method='hist'),RandomForestClassifier(n_estimators=60,max_depth=14,min_samples_leaf=2,random_state=42,n_jobs=4)]
        x=features(fit)
        for m in models:m.fit(x,fit.label)
        def probs(d):return np.column_stack([m.predict_proba(d)[:,1] for m in models])
        stack=LogisticRegression().fit(probs(features(cal)),cal.label)
        z=features(test)
        p=probs(z); q=stack.predict_proba(p)[:,1]
        risk=np.where(p[:,0]>=.5,1-q,5*q)
        ii=np.lexsort((np.random.default_rng(42).random(len(risk)),-risk))[:int(.15*len(risk))]
        assert set(draw)<=set(ii)
        mat=xgb.DMatrix(z[draw]);booster=models[0].get_booster()
        values=booster.predict(mat,pred_contribs=True)
        assert np.allclose(values.sum(axis=1),booster.predict(mat,output_margin=True),atol=.0001)
        main=np.argsort(-models[0].feature_importances_)[:10]
        for j,row in enumerate(draw):
            idx=f'{name}-{j:04d}'
            top=np.argsort(-abs(values[j,:-1]))[:5]
            cases.append(dict(key=idx,dataset=name,scores=dict(XGB=round(float(p[row,0]),5),RF=round(float(p[row,1]),5)),features={med.index[i]:float(z[row,i]) for i in main},shap=[[med.index[i],float(z[row,i]),round(float(values[j,i]),4)] for i in top]))
            labels.append(dict(key=idx,dataset=name,row=row,y=int(test.label.iloc[row]),stack=q[row],xgb=p[row,0],rf=p[row,1]))
        print(name,len(draw),flush=True)
    (DEST/'inputs.jsonl').write_text(''.join(json.dumps(c,allow_nan=False)+'\n' for c in cases),encoding='utf8')
    pd.DataFrame(labels).to_csv(DEST/'evaluation.csv',index=False)
if __name__=='__main__':prepare()
