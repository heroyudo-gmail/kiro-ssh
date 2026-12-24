"""Post-hoc sensitivity on previously logged random queries, with labels delayed."""
import numpy as np
import pandas as pd
from p04_revision import DEST, OUT, metrics, fit_tau
from scipy.stats import t

def observed(y,s,old):
    thresholds=np.unique(np.r_[s,old])
    def rank(h):
        m=metrics(y,s>=h)['mcc']
        return (m if np.isfinite(m) else -np.inf,-abs(h-old),-h)
    best=max(thresholds,key=rank)
    return best if np.isfinite(rank(best)[0]) else old

def run():
    q=pd.read_csv(OUT/'queries.csv').query("method in ['M1','M4'] and delay==250")
    base=pd.read_csv(OUT/'baseline.csv',float_precision='round_trip').set_index('seed')
    runs=[]; logs=[]
    keys=['stream','seed','method','pct']
    original=pd.read_csv(OUT/'runs.csv').query("delay==250 and method in ['M1','M4']")
    groups=dict(tuple(q.groupby(keys)))
    for key in original[keys].itertuples(index=False,name=None):
        g=groups.get(key,q.iloc[:0])
        name,seed,method,pct=key
        with np.load(OUT/f'scores_{name}_{seed}.npz') as f:s=f['scores'];y=f['y']
        assert g['index'].is_unique and len(g)<=180*pct
        for search in ('grid','observed'):
            for rule in ('strict','constant_zero'):
                tau=base.loc[seed,'tau']
                pred=s>=tau
                accepted=0
                for end,group in g.groupby('available'):
                    assert (group['index']<group.request).all() and end>=group.request.max()+250
                    u=group[group.role=='fit']['index'].values
                    v=group[group.role=='verify']['index'].values
                    assert len(v)==len(u)==20
                    if np.unique(y[u]).size<2 or np.unique(y[v]).size<2:continue
                    new=(observed if search=='observed' else fit_tau)(y[u],s[u],tau)
                    a=metrics(y[v],s[v]>=tau); b=metrics(y[v],s[v]>=new)
                    score=a['mcc']
                    if rule=='constant_zero' and np.isnan(score):score=0.
                    if b['mcc']>score and b['fpr']<=a['fpr']:
                        accepted+=1
                        logs.append([*key,search,rule,end,tau,new,a['fpr'],b['fpr']])
                        tau=new
                        pred[end:]=s[end:]>=tau
                runs.append(dict(zip(keys,key))|dict(search=search,rule=rule,labels=len(g),accepted=accepted,**metrics(y,pred)))
    a=pd.DataFrame(runs)
    assert len(a)==4*len(original)==320
    check=a.query("search=='grid' and rule=='strict'").merge(original,on=keys,validate='one_to_one')
    for col in ('tn','tp','fp','fn','labels','accepted'):
        assert (check[col+'_x']==check[col+'_y']).all()
    a.to_csv(DEST/'thresholds.csv',index=False)
    pairs=[]
    for key,g in a.groupby(['stream','pct','search','rule']):
        mat=g.pivot(index='seed',columns='method',values='mcc')
        diff=(mat.M4-mat.M1).dropna()
        avg=diff.mean(); sd=diff.std()
        half=t.ppf(.975,len(diff)-1)*diff.sem() if len(diff)>1 else np.nan
        pairs.append([*key,len(diff),avg,avg-half,avg+half,avg/sd if sd>0 else np.nan])
    pd.DataFrame(pairs,columns=['stream','pct','search','rule','n','delta','lo','hi','dz']).to_csv(DEST/'threshold_pairs.csv',index=False)
    a.groupby(['stream','method','pct','search','rule']).agg(mcc=('mcc','mean'),valid=('mcc','count'),accepted=('accepted','sum'),recall=('recall','mean'),fpr=('fpr','mean')).to_csv(DEST/'threshold_summary.csv')
    pd.DataFrame(logs,columns=keys+['search','rule','available','old','new','old_fpr','new_fpr']).to_csv(DEST/'threshold_changes.csv',index=False)
if __name__=='__main__':run()
