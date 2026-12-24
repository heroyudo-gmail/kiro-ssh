"""Local cache for the Paper 4 revision. Never modify the historical data."""
from pathlib import Path
import numpy as np
import pandas as pd
from p01_data import OUT, BASE
from p07_holdout import hashes, digest, C, F

D = BASE / 'revision4'
CACHE = D / 'cache'
DAYS = (16, 21, 28, 22, 23)

def session(day,seen):
    p=next((BASE.parent/'CICDDoS2018/data').glob(f'*-{day}-02-2018_*csv'))
    a=pd.read_csv(p,usecols=C+['Timestamp','Label'],low_memory=False)
    raw=len(a)
    z=a[C].rename(columns=dict(zip(C,F))).apply(pd.to_numeric,errors='coerce').astype(float)
    sec=z.duration.where(z.duration>0)/1e6
    z['src_load']=z.fwd_bytes/sec
    z['dst_load']=z.bwd_pkts/sec
    stamp=pd.to_datetime(a.Timestamp,format='%d/%m/%Y %H:%M:%S',errors='coerce')
    z['end']=stamp+pd.to_timedelta(z.duration,unit='us',errors='coerce')
    z['y']=a.Label.ne('Benign').where(a.Label.notna()).astype(float)
    z=z.replace([np.inf,-np.inf],np.nan).dropna().sort_values('end',kind='stable')
    same=stamp.dt.normalize().eq(pd.Timestamp(2018,2,day))
    outside=int((~same & stamp.notna()).sum())
    z=z.loc[same.loc[z.index]]
    z['id']=hashes(z[F].values)
    z=z.drop_duplicates('id')
    before=len(z)
    z=z[~z.id.isin(seen)]
    assert len(z)>=18000
    idx=np.sort(np.random.default_rng(310).choice(len(z),18000,replace=False))
    test=z.iloc[idx]
    assert not test.id.isin(seen).any()
    meta=dict(day=day,file=p.name,sha256=digest(p),raw=raw,off_date=outside,unique=before,removed=before-len(z),
              retained=len(z),positive=int(z.y.sum()),test=len(test),test_pos=int(test.y.sum()),overlap=0)
    print(meta,flush=True)
    return test[F].values,test.y.values.astype(int),test.end.values,z.id.values,meta

def prepare():
    CACHE.mkdir(parents=True, exist_ok=True)
    seen = np.array([], dtype=np.uint64)
    meta = []
    for name in ('c14','c15','uns','a0','a1'):
        p = OUT / (name+'.npz')
        with np.load(p) as a:
            seen = np.union1d(seen, hashes(a['x']))
        meta.append(dict(file=p.name, sha256=digest(p)))
    for day in DAYS:
        x,y,end,ids,info = session(day, seen)
        assert np.all(end[1:] >= end[:-1])
        seen = np.union1d(seen, ids)
        meta.append(info)
        np.savez_compressed(CACHE/f'{day}.npz', x=x,y=y,end=end)
    pd.DataFrame(meta).to_csv(D/'inputs.csv',index=False)

if __name__ == '__main__':
    prepare()
