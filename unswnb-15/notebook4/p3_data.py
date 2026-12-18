"""Build local Paper 4 cache. No external connections."""
from pathlib import Path
import hashlib,json
import pandas as pd
import numpy as np

BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'out_p4'
FIG=BASE/'figure-p4'
F='duration fwd_pkts bwd_pkts fwd_bytes bwd_bytes fwd_mean bwd_mean src_load dst_load'.split()
C=['Flow Duration','Tot Fwd Pkts','Tot Bwd Pkts','TotLen Fwd Pkts','TotLen Bwd Pkts','Fwd Pkt Len Mean','Bwd Pkt Len Mean']
U='dur spkts dpkts sbytes dbytes smean dmean'.split()

def prepare():
    OUT.mkdir(exist_ok=True)
    files=[next((BASE.parent/'CICDDoS2018/data').glob(f'*-{day}-02-2018_*csv')) for day in [14,15,16]]
    files+=[BASE/'data/UNSW_NB15_training-set.csv',*sorted((BASE/'notebooks/aws_labeled').glob('detect_*_flows.csv'))]
    assert len(files)==6
    meta={}
    seen=set()
    for i,p in enumerate(files):
        with p.open('rb') as h:
            sha=hashlib.file_digest(h,'sha256').hexdigest()
        if i<3:
            d=pd.read_csv(p,usecols=C+['Label','Timestamp'],low_memory=False)
            lab=d.pop('Label')
            times=pd.to_datetime(d.pop('Timestamp'),format='%d/%m/%Y %H:%M:%S',errors='coerce')
            d=d[C].rename(columns=dict(zip(C,F)))
            d['y']=lab.ne('Benign').where(lab.notna()).astype(float)
        elif i==3:
            d=pd.read_csv(p,usecols=U+['label']).rename(columns=dict(zip(U,F))|{'label':'y'})
            d.duration*=1e6
        else:
            d=pd.read_csv(p,usecols=F[:7]+['ground_truth']).rename(columns={'ground_truth':'y'})
        raw=len(d)
        d=d.apply(pd.to_numeric,errors='coerce')
        # Recompute rates consistently (forward bytes/s, backward packets/s).
        sec=d.duration.where(d.duration>0)/1e6
        d['src_load']=d.fwd_bytes/sec
        d['dst_load']=d.bwd_pkts/sec
        if i<3:
            d['end']=times+pd.to_timedelta(d.duration,unit='us',errors='coerce')
        d=d.replace([np.inf,-np.inf],np.nan).dropna()
        if i<3:
            print(p.name, times.dt.hour.value_counts().sort_index().to_dict(),flush=True)
            d=d.sort_values('end',kind='stable')
        # Exclude ambiguous label collisions and repeated feature vectors.
        ids=pd.util.hash_pandas_object(d[F],index=False)
        d['id']=ids
        conflict=d.groupby('id').y.transform('nunique')>1
        d=d[~conflict & ~ids.isin(seen)].drop_duplicates('id')
        assert set(d.y.unique())<={0,1}
        seen.update(d.id.tolist())
        key=['c14','c15','c16','uns','a0','a1'][i]
        meta[key]=dict(file=p.name,sha256=sha,raw=raw,unique=len(d),positive=int(d.y.sum()))
        print(key,meta[key],flush=True)
        np.savez_compressed(OUT/(key+'.npz'),x=d[F].to_numpy(float),y=d.y.to_numpy(int),
            ids=d.id.to_numpy(),end=d.end.to_numpy() if i<3 else np.array([]))
    (OUT/'inputs.json').write_text(json.dumps(meta,indent=2))
if __name__=='__main__':
    prepare()
