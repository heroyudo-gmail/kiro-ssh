from audit import *
from sklearn.ensemble import HistGradientBoostingClassifier
from threadpoolctl import threadpool_limits
import joblib
features=cols[3:4]+cols[5:-1]
def load(day):
    path=next(data.glob(f'*-{day}-02-2018_Traffic*.csv'))
    x=pd.read_csv(path,usecols=features+['Label'],low_memory=False)
    x=x.loc[x.Label!='Label'].dropna()
    return x[features].astype(float),x.Label.ne('Benign').astype(int)
if __name__=='__main__':
    with threadpool_limits(1):
        X=[];Y=[]
        for day in [14,15]:
            x,y=load(day)
            ix=x.sample(80000,random_state=42).index
            X.append(x.loc[ix]);Y.append(y.loc[ix])
        m=HistGradientBoostingClassifier(max_iter=80,max_leaf_nodes=15,random_state=42).fit(pd.concat(X),pd.concat(Y))
        x,y=load(16)
        p=m.predict_proba(x)[:,1]
        table=[]
        for h in [.5,.7,.8,.9,.95,.99,.995,.999]:
            a=p>=h
            table.append((h,a.sum(),a[y==0].mean(),a[y==1].mean()))
        v=pd.DataFrame(table,columns=['threshold','alerts','fpr','recall'])
        print(v)
        ok=v[v.fpr<=.002]
        threshold=ok.threshold.min() if len(ok) else .999
        print('threshold',threshold,'training',len(pd.concat(Y)),pd.concat(Y).sum())
        v.to_csv(out/'validation.csv',index=False)
        joblib.dump((m,threshold),out/'detector.joblib')
