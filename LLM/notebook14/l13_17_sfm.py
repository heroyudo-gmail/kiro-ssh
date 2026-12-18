"""Separate semantic mapping sensitivity with calibrated FedAvg and local XGBoost."""
from concurrent.futures import ThreadPoolExecutor
from threadpoolctl import threadpool_limits
from xgboost import XGBClassifier
import numpy as np
import pandas as pd
from l13_15_certify import prepare,OUT,populations
from l13_04_factorial import train,calibrate,ledger,reports,COST,SEEDS,evaluate
from l13_07_models import split
from l13_08_recipient import metric,action,learn,cell

def sfm(x):
    dur,f,b,u,v=np.rint(np.expm1(x[:,1:6]*[15,4,4,9,9])).T
    sec=np.maximum(dur/1e6,1e-6)
    extra=np.column_stack([np.log1p(u/np.maximum(1,f))/8,np.log1p(v/np.maximum(1,b))/8,
        np.log1p(8*u/sec)/20,np.log1p(8*v/sec)/20,np.log1p((f+b)/sec)/15,
        b/np.maximum(1,f+b),v/np.maximum(1,u+v)])
    assert np.isfinite(extra).all()
    return np.column_stack([x,extra])

def trial(seed):
    _,ids=split(A,seed)
    X,Y,H,K=A
    local,fed=train([(Z[s[0]],Y[s[0]]) for s in ids])
    models,sources=[],[]
    for j,(tr,ca,h,_) in enumerate(ids):
        m=[calibrate(Z[ca],Y[ca],w[j]) for w in [local,fed]]
        tree=XGBClassifier(n_estimators=100,max_depth=5,learning_rate=.1,n_jobs=1,random_state=seed)
        tree.fit(Z[tr],Y[tr])
        def margin(x,tree=tree):
            return tree.predict(x,output_margin=True)[:,None]
        cal=calibrate(margin(Z[ca]),Y[ca],np.ones(1))
        models.append(m+[lambda z,margin=margin,cal=cal:cal(margin(z))])
        pred=m[0](Z[h])
        sources.append((*ledger(K[h],pred),max(.05,1-4*np.mean((pred-Y[h])**2))))
    rows=[]
    for j,c in enumerate(COST):
        h=ids[j][2]
        rng=np.random.default_rng(seed*100+j)
        unique,ix=np.unique(H[h],return_inverse=True)
        fit=(rng.random(len(unique))<.5)[ix]
        q=models[j][1](Z[h])
        e,_=reports(K[h],sources,j,rng)
        v,w=e["full"]
        bounds=learn(q[fit],((q+v)/(1+w))[fit],c,Y[h][fit],H[h][fit])
        for domain,(x,y,_,k),_ in populations(A,B,C,hr,ids,seed,j):
            if domain=="cert": continue
            rng=np.random.default_rng(seed*1000+j*10+['cert','test','day','multi'].index(domain))
            z=sfm(x)
            p,q,t=[m(z) for m in models[j]]
            e,_=reports(k,sources,j,rng)
            v,w=e["full"]
            s=(q+v)/(1+w)
            delay=(np.where(rng.random(len(y))<.05,3.,1.),np.where(rng.random(len(y))<.2,15.,5.))
            for model,score in dict(local=p,fed=q,tree=t,local_share=(p+v)/(1+w),fed_share=s,
                    gate=np.where(bounds[cell(q,s,c)]>0,s,q)).items():
                rows.append(dict(seed=seed,domain=domain,client=j,model=model,
                    **metric(y,score),**evaluate(y,score,c,delay)))
    return rows

if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    A,B,C,hr=prepare()
    Z=sfm(A[0])
    rows=[]
    with threadpool_limits(limits=1),ThreadPoolExecutor(3) as pool:
        for block in pool.map(trial,SEEDS):
            rows.extend(block)
            print(len(rows),flush=True)
    df=pd.DataFrame(rows)
    df.to_csv(OUT/"sfm.csv",index=False)
    print(df.groupby(["domain","model"])[["AUC","AP","Brier","ECE","loss"]].mean().round(4))
