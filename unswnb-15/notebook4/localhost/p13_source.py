"""Source temporal sensitivity, first observed vector, no class-based filtering."""
import numpy as np
import pandas as pd
from p09_prepare import D, BASE, C, F, hashes, digest
from p10_revision import classifier, evaluate, auc, SEEDS

def run():
    p=next((BASE.parent/'CICDDoS2018/data').glob('*-14-02-2018_*csv'))
    a=pd.read_csv(p,usecols=C+['Timestamp','Label'],low_memory=False)
    stamp=pd.to_datetime(a.Timestamp,format='%d/%m/%Y %H:%M:%S',errors='coerce')
    z=a[C].rename(columns=dict(zip(C,F))).apply(pd.to_numeric,errors='coerce').astype(float)
    sec=z.duration.where(z.duration>0)/1e6
    z['src_load']=z.fwd_bytes/sec
    z['dst_load']=z.bwd_pkts/sec
    z['end']=stamp+pd.to_timedelta(z.duration,unit='us',errors='coerce')
    z['y']=a.Label.ne('Benign').where(a.Label.notna()).astype(float)
    z=z.loc[stamp.dt.normalize().eq(pd.Timestamp(2018,2,14))]
    z=z.replace([np.inf,-np.inf],np.nan).dropna().sort_values('end',kind='stable')
    z['id']=hashes(z[F].values)
    duplicate=z.duplicated('id')
    z=z.loc[~duplicate]
    x,y=z[F].values,z.y.values.astype(int)
    rows=[]
    sha=digest(p)
    for fraction in (.30,.50,.70):
        cut=z.end.iloc[int(fraction*len(z))]
        split=int((z.end<cut).sum())
        assert z.end.iloc[split-1]<z.end.iloc[split]
        if len(np.unique(y[:split]))<2:
            print("single-class training prefix",fraction)
            continue
        for seed in SEEDS:
            idx=np.random.default_rng(seed).choice(split,30000,replace=False)
            for name in ['XGB','RF','LR']:
                model=classifier(name,seed).fit(x[idx],y[idx])
                scores=model.predict_proba(x[split:])[:,1]
                rows.append(dict(fraction=fraction,seed=seed,model=name,sha256=sha,split=cut,train_pool=split,
                            train_positive=y[idx].sum(),test=len(scores),auc=auc(y[split:],scores),
                            **evaluate(y[split:],scores>=.5)))
    df=pd.DataFrame(rows)
    df.to_csv(D/'source.csv',index=False)
    print(df.groupby(['fraction','model'])[['train_pool','test','tp','fn','auc','mcc0','recall','fpr']].mean().to_string())

if __name__=='__main__':
    run()
