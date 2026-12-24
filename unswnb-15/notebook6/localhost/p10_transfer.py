"""Separate three-feature control. No scores imported from 76-feature models."""
from p09_cross import *
from p11_diagnostic import select,stats
from threadpoolctl import threadpool_limits
import json
def common(tag):
    if tag=='UNSW':
        d=pd.read_csv(ROOT/'data/UNSW_NB15_testing-set.csv')
        x=d[['dur','spkts','dpkts']].to_numpy(dtype=float)
        x[:,0]=np.rint(x[:,0]*1e6)
        y=d.label.to_numpy()
        days=None
    else:
        schema=json.loads((R/'schema.json').read_text())
        z,md=panel(tag)
        x=z[:,[schema.index(k) for k in ['flow duration','total fwd packets','total backward packets']]].astype(float)
        y=read(tag,True)[2]
        days=md.day.values
    ok=np.isfinite(x).all(1)&(x>=0).all(1)
    key=pd.util.hash_pandas_object(pd.DataFrame(x),index=False)
    idx=ok&~key.duplicated().values
    return x[idx].astype('float32'),y[idx].astype(bool),key[idx].values,days[idx] if days is not None else None
def run():
    data={t:common(t) for t in ['17train','18train','17test','18test','UNSW']}
    blocked=np.union1d(data['17train'][2],data['18train'][2])
    results=[]
    for src in [17,18]:
        x,y,ids,days=data[f'{src}train']
        f,rem=train_test_split(np.arange(len(y)),test_size=.4,random_state=42,stratify=y)
        c,m=train_test_split(rem,test_size=.5,random_state=42,stratify=y[rem])
        pool=np.sort(np.r_[f,m])
        for seed in SEEDS:
            print(src,seed,len(y),flush=True)
            model=detector(x,y,f,c,seed)
            wc=model(x[c]);wm=model(x[m])
            iso=IsotonicRegression(out_of_bounds='clip').fit(wc[:,6],y[c])
            conf=np.sort(np.where(y[c],1-wc[:,6],wc[:,6]))
            weights=[];errors=[]
            for tr,te in LeaveOneGroupOut().split(pool,y[pool],days[pool]):
                a=pool[te];ca=c[~np.isin(days[c],days[a])]
                assert not set(days[a])&set(days[np.r_[pool[tr],ca]])
                oof=detector(x,y,pool[tr],ca,seed)(x[a])
                weights.append(oof);errors.append(oof[:,1]!=y[a])
            selectors=train(np.vstack(weights),np.concatenate(errors))
            assert len(selectors)==6
            for tag in ['17test','18test','UNSW']:
                z,labels,ix,_=data[tag]
                use=~np.isin(ix,blocked)
                w=model(z[use]);p,q,b=w[:,6:].T
                truth=labels[use];h=p>=.5;n=len(p)
                u=iso.predict(p)
                pi=(1+len(conf)-np.searchsorted(conf,np.column_stack([p,1-p])))/(1+len(conf))
                size=(pi>.10).sum(1)
                scores={0:np.random.default_rng(seed).random(n),1:1-2*abs(p-.5),2:w[:,0],3:np.where(h,1-u,u),
                    4:w[:,2],9:np.array([4,0,2])[size]-abs(pi[:,0]-pi[:,1]),10:w[:,3],11:w[:,4],13:w[:,5],
                    15:(truth!=h).astype(float),16:np.where(h,1-q,5*q)}
                for k,v in selectors.items():scores[k]=v.predict_proba(w[:,cols[k]])[:,1]
                assert sorted(scores)==list(range(17))
                tie=np.random.default_rng(2026).random(n)
                for k,score in scores.items():
                    d=select(score,tie,n//10)
                    rec=stats(truth,h,d)
                    results.append(dict(src=src,target=tag,seed=seed,policy='P'+str(k),train=len(f),n=n,attacks=truth.sum(),
                            hcfn=(truth&(p<=.05)).sum(),captured=(truth&(p<=.05)&d).sum(),**rec))
            pd.DataFrame(results).to_csv(R/'harmonized.csv',index=False)
if __name__=='__main__':
    with threadpool_limits(limits=1,user_api='blas'):run()
