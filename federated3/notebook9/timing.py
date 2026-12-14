from experiment import *
with threadpool_limits(1):
    d=panel('S0')
    a=d[2,'anchor'];b=d[2,'base']
    def load(t,m):
        with np.load(OUT/f'S0_42/phase_{t}.npz') as f:
            return [f[f'{2 if m==1 else 1}_{m}_{i}'] for i in range(6)]
    w=load(10,2);old=load(9,2);local=load(10,1)
    h=ig(old,a,b)[0]
    rows=[]
    for i in range(32):
        for use in (i%2,1-i%2):
            start=time.perf_counter()
            p,l,u=[prob(m,a) for m in (w,old,local)]
            scores=abs(p-l).mean(),((p>=.5)!=(l>=.5)).mean(),abs(p-u).mean(),((p>=.5)!=(u>=.5)).mean()
            drift=np.median(abs(np.sort(d[2,'test'][9],axis=0)-np.sort(d[2,'fit'][0],axis=0)).mean(0))
            if use:compare(h,ig(w,a,b)[0])
            if i>=2:rows.append([use,(time.perf_counter()-start)*1000])
    r=pd.DataFrame(rows,columns=['IG','ms'])
    r.to_csv(OUT/'timing.csv',index=False)
    print(r.groupby('IG').median())
