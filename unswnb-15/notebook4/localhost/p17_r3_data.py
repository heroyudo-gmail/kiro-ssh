"""Compare independent within-day sampling against the original cross-day filter."""
import numpy as np
import pandas as pd
from p09_prepare import BASE, OUT, D, CACHE, hashes, digest, C, F
from p15_stage2 import ALL

R=D/'focused'
def run():
    (R/'cache').mkdir(parents=True,exist_ok=True)
    seen=np.unique(np.concatenate([hashes(np.load(OUT/f'{k}.npz')['x'])
                                    for k in ('c14','c15','uns','a0','a1')]))
    info=[]
    for code in ALL:
        day,month=(code,2) if code<100 else (code-300,3)
        path=next((BASE.parent/'CICDDoS2018/data').glob(f'*-{day:02d}-{month:02d}-2018_*csv'))
        a=pd.read_csv(path,usecols=C+['Timestamp','Label'],low_memory=False)
        stamp=pd.to_datetime(a.Timestamp,format='mixed' if month==3 else '%d/%m/%Y %H:%M:%S',
                             dayfirst=True,errors='coerce')
        z=a[C].rename(columns=dict(zip(C,F))).apply(pd.to_numeric,errors='coerce').astype(float)
        sec=z.duration.where(z.duration>0)/1e6
        z['src_load']=z.fwd_bytes/sec
        z['dst_load']=z.bwd_pkts/sec
        z['end']=stamp+pd.to_timedelta(z.duration,unit='us',errors='coerce')
        z['label']=a.Label
        z=z.loc[stamp.dt.normalize()==pd.Timestamp(2018,month,day)]
        z=z.replace([np.inf,-np.inf],np.nan).dropna().sort_values('end',kind='stable')
        z['id']=hashes(z[F].values)
        z=z.drop_duplicates('id').set_index('id')
        with np.load(CACHE/f'{code}.npz') as original:
            old=z.loc[hashes(original['x'])]
            assert np.array_equal(old.label.ne('Benign'),original['y'])
        pool=z[~z.index.isin(seen)]
        alt=pool.iloc[np.sort(np.random.default_rng(310).choice(len(pool),18000,replace=False))]
        digest_file=digest(path)
        for name,g in [('original',old),('within',alt)]:
            for label,n in g.label.value_counts().items():
                info.append(dict(day=code,filter=name,label=label,n=n,file=path.name,sha=digest_file))
        np.savez_compressed(R/'cache'/f'{code}.npz',x=alt[F].values,y=alt.label.ne('Benign').values.astype(int),end=alt.end.values)
        print(code,len(pool),flush=True)
    pd.DataFrame(info).to_csv(R/'traffic.csv',index=False)

if __name__=='__main__':
    run()
