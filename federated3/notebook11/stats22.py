from audit import *
x=pd.read_csv(out/'context.csv')
assert len(x)==1260 and not x.duplicated(['sc','policy','seed']).any()
rng=np.random.default_rng(1022)
ix=rng.integers(30,size=(10000,30))
sign=rng.choice([-1,1],size=(100000,30))
rows=[]
for sc in range(7):
    for target in ['coverage','weighted']:
        v=x[x.sc==sc].pivot(index='seed',columns='policy',values=target)
        assert v.shape==(30,6) and v.notna().all().all()
        for p,q in [(19,8),(20,18),(20,19),(20,26)]:
            d=100*(v[p]-v[q]).values
            raw=(1+np.count_nonzero(abs((sign*d).mean(1))>=abs(d.mean())-1e-12))/100001
            rows.append([sc,target,p,q,d.mean(),*np.quantile(d[ix].mean(1),[.025,.975]),raw])
r=pd.DataFrame(rows,columns='sc target p q diff lo hi raw'.split())
idx=r.raw.sort_values().index
r.loc[idx,'holm']=np.minimum(1,np.maximum.accumulate(r.loc[idx,'raw'].values*np.arange(len(idx),0,-1)))
r.to_csv(out/'stats22.csv',index=False)
print(r[r.sc==2].round(5).to_string(index=False))
print(r.query("(p==19 and target=='coverage') or (q==18 and target=='weighted')")[['sc','p','diff','holm']].round(4).to_string(index=False))
print(x.groupby(['sc','policy']).weighted.mean().unstack().round(4))
