"""Prepare two supplementary sessions without modifying earlier caches."""
import numpy as np
import pandas as pd
from p09_prepare import BASE, OUT, D, CACHE, DAYS, hashes, digest, C, F

ROOT=D/'stage2'
def run():
    ROOT.mkdir(exist_ok=True)
    prior=[]
    for path in [OUT/f'{k}.npz' for k in ('c14','c15','uns','a0','a1')]+[CACHE/f'{k}.npz' for k in DAYS]:
        with np.load(path) as a:
            prior.append(hashes(a['x']))
    seen=np.unique(np.concatenate(prior))
    logs=[]
    for d in (1,2):
        path=next((BASE.parent/'CICDDoS2018/data').glob(f'*-0{d}-03-2018_*csv'))
        a=pd.read_csv(path,usecols=C+['Timestamp','Label'],low_memory=False)
        stamp=pd.to_datetime(a.Timestamp,format='mixed',dayfirst=True,errors='coerce')
        z=a[C].rename(columns=dict(zip(C,F))).apply(pd.to_numeric,errors='coerce').astype(float)
        sec=z.duration.where(z.duration>0)/1e6
        z['src_load']=z.fwd_bytes/sec
        z['dst_load']=z.bwd_pkts/sec
        z['end']=stamp+pd.to_timedelta(z.duration,unit='us',errors='coerce')
        z['y']=a.Label.ne('Benign').where(a.Label.notna()).astype(float)
        z=z.loc[stamp.dt.normalize()==pd.Timestamp(2018,3,d)]
        z=z.replace([np.inf,-np.inf],np.nan).dropna().sort_values('end',kind='stable')
        z['id']=hashes(z[F].values)
        z=z.drop_duplicates('id')
        n=len(z)
        z=z[~z.id.isin(seen)]
        assert len(z)>=18000
        seen=np.union1d(seen,z.id.values)
        test=z.iloc[np.sort(np.random.default_rng(310).choice(len(z),18000,replace=False))]
        np.savez_compressed(CACHE/f'30{d}.npz',x=test[F].values,y=test.y.values.astype(int),end=test.end.values)
        logs.append(dict(day=300+d,file=path.name,sha256=digest(path),raw=len(a),unique=n,retained=len(z)))
    pd.DataFrame(logs).to_csv(ROOT/'march.csv',index=False)

if __name__=='__main__':
    run()
