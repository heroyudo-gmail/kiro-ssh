"""Offline split sensitivity, baselines and risk ranking. No external calls."""
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import matthews_corrcoef
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier
HERE=Path(__file__).resolve().parent
OUT=HERE/'out_l11_07'
OUT.mkdir(exist_ok=True)
U=HERE.parents[1]/'unswnb-15/data'
def datasets():
    train,test=[pd.read_csv(U/f'UNSW_NB15_{k}-set.csv') for k in ('training','testing')]
    yield 'UNSW_size',test,train
    yield 'UNSW_filename',train,test
    yield 'CIC',*[pd.read_csv(HERE/'out_l11_05'/f'cic2018_{k}.csv.gz') for k in ('train_val','test')]
def errors(y,p):
    fp=(y==0)&(p==1);fn=(y==1)&(p==0)
    return fp,fn
def count(y,p):
    fp,fn=errors(y,p)
    return dict(mcc=matthews_corrcoef(y,p),fp=int(fp.sum()),fn=int(fn.sum()))
def run():
    audit=[];metrics=[];gates=[]
    for name,a,b in datasets():
        cols=[c for c in a if c not in ['id','label','attack_cat']]
        A,B=[pd.util.hash_pandas_object(d[cols],index=False) for d in (a,b)]
        overlap=B.isin(A)
        train=a[~A.duplicated()].reset_index(drop=True)
        test=b[~B.duplicated()&~overlap].reset_index(drop=True)
        audit.append(dict(dataset=name,features=len(cols),raw_train=len(a),raw_test=len(b),overlap_rows=overlap.sum(),overlap_unique=B[overlap].nunique(),train=len(train),test=len(test),attacks=test.label.sum()))
        print(audit[-1],flush=True)
        fit,rest=train_test_split(train,test_size=.30,random_state=42,stratify=train.label)
        cal,val=train_test_split(rest,test_size=.5,random_state=42,stratify=rest.label)
        def encode(d):
            return pd.get_dummies(d[cols],dtype='float32').replace([np.inf,-np.inf],np.nan)
        x=encode(fit);med=x.median().fillna(0)
        x=x.fillna(med).to_numpy(dtype='float32')
        def features(d):
            return encode(d).reindex(columns=med.index,fill_value=0).fillna(med).to_numpy(dtype='float32')
        models=[XGBClassifier(n_estimators=80,max_depth=5,learning_rate=.1,n_jobs=4,random_state=42,tree_method='hist'),RandomForestClassifier(n_estimators=60,max_depth=14,min_samples_leaf=2,random_state=42,n_jobs=4)]
        for m in models:m.fit(x,fit.label)
        def probs(d):
            z=features(d)
            return np.column_stack([m.predict_proba(z)[:,1] for m in models])
        c,v,z=map(probs,(cal,val,test))
        stack=LogisticRegression().fit(c,cal.label)
        y=test.label.to_numpy();vy=val.label.to_numpy()
        grid=np.arange(1,100)/100
        t=grid[np.argmax([matthews_corrcoef(vy,v[:,0]>=h) for h in grid])]
        for method,p,h in [('B0',z[:,0],.5),('B1',z[:,0],t),('B2',z@[.6,.4],.5),('B3',stack.predict_proba(z)[:,1],.5)]:
            metrics.append(dict(dataset=name,method=method,threshold=h,**count(y,p>=h)))
        # Independent calibration subset estimates conditional attack risk.
        def risk(q):
            return stack.predict_proba(q)[:,1]
        def scores(q,r):
            p=risk(q)
            return {'C2':1-abs(q[:,0]-.7)+.5*q.std(axis=1),'uncertainty':1-abs(q[:,0]-.5),'D':np.where(q[:,0]>=.5,1-p,r*p)}
        def top(score):
            # Fixed-capacity batch ranking, randomized tie order independent of labels.
            tie=np.random.default_rng(42).random(len(score))
            return np.lexsort((tie,-score))[:int(.15*len(score))]
        fp,fn=errors(y,z[:,0]>=.5)
        for r in [1,5,10,20]:
            for key,s in scores(z,r).items():
                ii=top(s)
                pred=z[:,0]>=.5
                pred[ii]=risk(z[ii])>=1/(1+r)
                result=count(y,pred)
                gates.append(dict(dataset=name,ratio=r,gate=key,n=len(ii),captured_fp=fp[ii].sum(),captured_fn=fn[ii].sum(),fp_rate=fp[ii].sum()/max(1,fp.sum()),fn_rate=fn[ii].sum()/max(1,fn.sum()),cost=result['fp']+r*result['fn'],**result))
                if key=='D' and r==5:
                    # No labels exported in evaluation manifest.
                    draw=np.random.default_rng(2026).choice(ii,min(1000,len(ii)),replace=False)
                    pd.DataFrame({'row':draw,'hash':pd.util.hash_pandas_object(test.iloc[draw][cols],index=False).values}).to_csv(OUT/f'{name}_sample.csv',index=False)
        for k,rows in [('split',audit),('baseline',metrics),('gate',gates)]:
            pd.DataFrame(rows).to_csv(OUT/(k+'.csv'),index=False)
if __name__=='__main__':run()
