"""Independent audit of normalized feature overlap and reporting conventions."""
from p07_holdout import D,OUT,SEEDS,hashes,windows,monitor,simulate,evaluate,metrics,diagnostic
import numpy as np
import pandas as pd
from scipy.stats import t
from xgboost import XGBClassifier

def run():
    with np.load(OUT/'c14.npz') as f:x=f['x'];y=f['y'];h=hashes(x)
    with np.load(OUT/'c15.npz') as f:h15=hashes(f['x'])
    with np.load(OUT/'c16.npz') as f:
        ids=np.flatnonzero(f['end'].astype('datetime64[h]').astype(int)%24==1)
        rng=np.random.default_rng(310)
        sel=rng.choice(ids,18000,replace=False)
        hh=hashes(f['x'])
        keep=~np.isin(hh,np.r_[h,h15])
        other=ids[keep[ids]&~np.isin(ids,sel)]
        newids=np.sort(np.r_[sel[keep[sel]],rng.choice(other,(~keep[sel]).sum(),replace=False)])
        assert len(np.unique(hh[newids]))==18000 and keep[newids].all()
        xx,yy,tt=f['x'][newids],f['y'][newids],f['end'][newids]
    init=pd.read_csv(OUT/'baseline.csv',float_precision='round_trip').set_index('seed')
    audit=[];runs=[];diags=[]
    for seed in SEEDS:
        ix=np.random.default_rng(seed).choice(len(y),71000,replace=False)
        tr,ref,cal,src,control=np.split(ix,[30000,35000,47000,53000])
        audit.append([seed,*[np.isin(hh[sel],a).sum() for a in [h,h15,h[tr],h[ref],h[cal],h[src],h[control]]]])
        b=init.loc[seed]
        model=XGBClassifier(n_estimators=100,max_depth=5,learning_rate=.1,n_jobs=4,random_state=seed,tree_method='hist').fit(x[tr],y[tr])
        s=model.predict_proba(xx)[:,1].astype(float)
        diags.append(diagnostic('c16_clean',seed,yy,s,b.tau))
        events=monitor(windows(xx,x[ref]),b.mu,b.sd,250,False)[0]
        for pct in (1,5):
            for m,schedule in [('M0',[]),('M1',np.linspace(1000,17500,180*pct//40,dtype=int)),('M4',events)]:
                req=simulate(s,np.zeros_like(yy),schedule,False,pct*180,250,seed,b.tau,tt)[2]
                q=pd.DataFrame(req,columns=['request','available','index','role'])
                r,_,_=evaluate('c16_clean',seed,pct,m,s,yy,b.tau,q,b.cal_mcc)
                runs.append(r)
    a=pd.DataFrame(audit,columns=['seed','day14','day15','training','reference','calibration','source_test','control'])
    a.to_csv(D/'c16_overlap.csv',index=False)
    print(a.to_string(index=False))
    c=pd.DataFrame(runs)
    c.to_csv(D/'c16_clean.csv',index=False)
    pd.DataFrame(diags).to_csv(D/'c16_clean_diagnosis.csv',index=False)
    print(c.groupby(['pct','method'])[['mcc','recall','fpr','labels','accepted']].mean())
    base=pd.read_csv(D/'runs.csv')
    old=pd.read_csv(OUT/'revision/thresholds.csv').query("stream=='c16' and rule=='constant_zero' and search=='observed'")
    z=base.query("stream=='c16' and method!='M0'").merge(old,on=['seed','pct','method'],validate='one_to_one')
    assert len(z)==20
    for col in ['tp','tn','fp','fn','labels','accepted']:assert (z[col+'_x']==z[col+'_y']).all()
    allruns=pd.concat([base,c],ignore_index=True)
    allruns['zero']=allruns.mcc.fillna(0)
    pairs=[]
    for (name,pct),g in allruns.groupby(['stream','pct']):
        for metric in ('mcc','zero','recall','fpr'):
            mat=g.pivot(index='seed',columns='method',values=metric)
            for method,refm in [('M4','M1'),('M1','M0'),('M4','M0')]:
                d=(mat[method]-mat[refm]).dropna()
                size=len(d);avg=d.mean();h=t.ppf(.975,size-1)*d.sem() if size>1 else np.nan
                pairs.append([name,pct,metric,method,refm,size,avg,avg-h,avg+h])
    pd.DataFrame(pairs,columns=['stream','pct','metric','method','ref','n','delta','lo','hi']).to_csv(D/'paired.csv',index=False)
    for name in ('runs','refit_runs'):
        tab=pd.read_csv(OUT/(name+'.csv'))
        tab['zero']=tab.mcc.fillna(0)
        tab.groupby(['stream','pct','delay','method']).agg(valid=('mcc','count'),mcc=('mcc','mean'),zero=('zero','mean'),recall=('recall','mean'),fpr=('fpr','mean')).to_csv(D/(name+'_sensitivity.csv'))
if __name__=='__main__':run()
