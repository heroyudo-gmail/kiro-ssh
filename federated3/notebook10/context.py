from factor import *
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
def example(seed,sc):
    data,truth=generate(seed,sc)
    groups,_=cluster(data,5)
    flat=[g for batch in groups for g in batch]
    x=np.array([[score,n,a,err,prev,prec,score*prec,a*score] for _,score,n,_,a,err,prev,prec,_ in flat])
    y=np.array([truth[e][1] if e else 0 for _,_,_,e,*_ in flat])
    return groups,truth,x,y
if __name__=='__main__':
    with threadpool_limits(1):
        learn=[example(seed,seed%7)[2:] for seed in range(1000,1035)]
        model=make_pipeline(StandardScaler(),LogisticRegression(max_iter=500))
        model.fit(np.vstack([a for a,b in learn]),np.concatenate([b for a,b in learn]))
        rows=[]
        for sc in range(7):
            for seed in range(30):
                b,truth,x,y=example(seed,sc)
                score=iter(model.predict_proba(x)@model.classes_)
                scored=[[(g[0],next(score),*g[2:]) for g in batch] for batch in b]
                for pol in [8,10,18,19,20,26]:
                    v=evaluate(scored if pol==26 else b,truth,8 if pol==26 else pol)
                    rows.append([seed,sc,pol,v['coverage'],v['weighted']])
        df=pd.DataFrame(rows,columns=['seed','sc','policy','coverage','weighted'])
        print(df.groupby(['sc','policy']).mean())
        df.to_csv(out/'context.csv',index=False)
