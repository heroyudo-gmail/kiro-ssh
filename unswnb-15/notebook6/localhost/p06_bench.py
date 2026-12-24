"""S3 CPU benchmark, seed 42. Process peak includes model fitting."""
from p03_fit import *
import platform,psutil,sklearn,os
from threadpoolctl import threadpool_limits
def run():
    med,_,features,models=fit(17,42)
    raw,ids,_=read('18test')
    rows=[]
    tie=np.random.default_rng(2026).random(len(ids))
    for n in [1,1024]:
        for rep in range(-1,5):
            idx=np.random.default_rng(123+rep).permutation(len(ids))[:(32 if n==1 else 19)*n]
            for chunk,ii in enumerate(idx.reshape(-1,n)):
                x=raw[ii]
                for arm in np.roll([5,6,7,8],rep+chunk):
                    t={}
                    start=time.perf_counter()
                    z=np.where(np.isnan(x),med,x)
                    t['impute']=time.perf_counter()-start
                    _,_,w=features(z,arm,t)
                    t0=time.perf_counter()
                    score=models[arm-5].predict_proba(w)[:,1]
                    t['selector']=time.perf_counter()-t0
                    t['total']=time.perf_counter()-start
                    if rep>=0:rows.append(dict(batch=n,policy=f'P{arm}',rep=rep,chunk=chunk,**t))
    times=pd.DataFrame(rows)
    times.to_csv(OUT/'timing.csv',index=False)
    summary=times.groupby(['batch','policy']).total.agg(['size','median',lambda x:x.quantile(.95),'mean'])
    summary.columns=['groups','median_s','p95_s','mean_s']
    summary['flows_s']=summary.index.get_level_values(0)/summary.mean_s
    summary.to_csv(OUT/'bench.csv')
    with np.load(CACHE/'S3_42.npz') as d:sc=d['scores'][8]
    tt=[]
    for i in range(6):
        t0=time.perf_counter();np.lexsort((tie,-sc));tt.append(time.perf_counter()-t0)
    info=dict(cpu=os.environ.get('PROCESSOR_IDENTIFIER',platform.processor()),platform=platform.platform(),
              peak_MiB=getattr(psutil.Process().memory_info(),'peak_wset',psutil.Process().memory_info().rss)/2**20,
              ranking_ms=np.median(tt[1:])*1000,python=platform.python_version(),xgb=xgb.__version__,
              sklearn=sklearn.__version__,numpy=np.__version__,pandas=pd.__version__)
    pd.DataFrame([info]).to_csv(OUT/'runtime.csv',index=False)
    print(summary,info)
if __name__=='__main__':
    with threadpool_limits(limits=1,user_api='blas'):run()
