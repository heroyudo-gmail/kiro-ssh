"""Paper 3: lock rules before inspecting new sessions. Run --freeze, then run without arguments."""
import sys,json,hashlib
from pathlib import Path
import pandas as pd
import numpy as np
from xgboost import XGBClassifier
from p01_data import BASE,OUT,C,F
from p02_stream import SEEDS,metrics,monitor,windows,simulate,fit_tau
from p05_thresholds import observed
from p04_revision import diagnostic
from itertools import combinations

D=OUT/'validation'
D.mkdir(exist_ok=True)
LOCK=D/'protocol.json'
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def config():
    return dict(days=[21,28],month='2018-02',n=18000,sample_seed=310,methods=['M0','M1','M4'],
                budgets=[1,5],delay=250,seeds=SEEDS,fit=20,verify=20,grid='observed',
                verification='constant_zero',order='recorded end time, stable ties',
                exclusion='all prior feature rows and duplicates; first occurrence without target labels',
                code={p.name:digest(p) for p in sorted(Path(__file__).parent.glob('p0[1-7]_*.py'))},
                inputs={f:digest(OUT/f) for f in ['inputs.json','baseline.csv','queries.csv','runs.csv']})
def hashes(x):
    return pd.util.hash_pandas_object(pd.DataFrame(x,dtype='float64'),index=False).values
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
    assert stamp.dropna().dt.day.eq(day).all()
    z['id']=hashes(z[F].values)
    z=z.drop_duplicates('id')
    before=len(z)
    z=z[~z.id.isin(seen)]
    assert len(z)>=18000
    idx=np.sort(np.random.default_rng(310).choice(len(z),18000,replace=False))
    test=z.iloc[idx]
    assert not test.id.isin(seen).any()
    meta=dict(day=day,file=p.name,sha256=digest(p),raw=raw,unique=before,removed=before-len(z),
              retained=len(z),positive=int(z.y.sum()),test=len(test),test_pos=int(test.y.sum()),overlap=0)
    print(meta,flush=True)
    return test[F].values,test.y.values.astype(int),test.end.values,z.id.values,meta

def evaluate(name,seed,pct,method,s,y,tau,queries,cal):
    pred=s>=tau;accepted=valid=0;log=[];used=set()
    for end,g in queries.groupby('available'):
        u=g[g.role=='fit']['index'].to_numpy(int)
        v=g[g.role=='verify']['index'].to_numpy(int)
        assert len(u)==len(v)==20 and len(set(u)|set(v))==40
        assert not used.intersection(g['index']) and (g['index']<g.request).all() and (end>=g.request+250).all()
        used.update(g['index'])
        new=tau;status='single_class'
        if len(np.unique(y[u]))==len(np.unique(y[v]))==2:
            new=observed(y[u],s[u],tau)
            old=metrics(y[v],s[v]>=tau);cand=metrics(y[v],s[v]>=new)
            status='undefined'
            if np.isfinite(cand['mcc']):
                valid+=1
                ref=old['mcc'] if np.isfinite(old['mcc']) else 0.
                status='reject'
                if cand['mcc']>ref and cand['fpr']<=old['fpr']:
                    accepted+=1;status='accept'
                    pred[end:]=s[end:]>=new
        log.append([name,seed,pct,method,end,tau,new,status])
        if status=='accept':tau=new
    assert len(used)<=pct*180
    blocks=[metrics(y[i:i+1000],pred[i:i+1000])['mcc'] for i in range(0,len(y),1000)]
    return dict(stream=name,seed=seed,pct=pct,method=method,labels=len(used),valid=valid,accepted=accepted,
                checks=len(log),**metrics(y,pred)),log,blocks

def run():
    assert json.loads(LOCK.read_text())==config(),'Frozen protocol mismatch'
    seen=np.array([],dtype=np.uint64);audits=[];hist={}
    for key in ['c14','c15','c16','uns','a0','a1']:
        with np.load(OUT/(key+'.npz')) as f:
            ids=hashes(f['x'])
            audits.append([key,len(ids),len(ids)-len(np.unique(ids)),len(np.intersect1d(ids,seen))])
            seen=np.union1d(seen,ids)
            if key=='c14':x=f['x'];y=f['y'];cids=ids
    sets={};info=[]
    for day in [21,28]:
        xx,yy,tt,ids,m=session(day,seen)
        seen=np.union1d(seen,ids);info.append(m)
        sets['c'+str(day)]=(xx,yy,tt)
    pd.DataFrame(info).to_csv(D/'sessions.csv',index=False)
    pd.DataFrame(audits,columns=['source','n','within','prior']).to_csv(D/'overlap.csv',index=False)
    init=pd.read_csv(OUT/'baseline.csv',float_precision='round_trip').set_index('seed')
    orig=pd.read_csv(OUT/'queries.csv').query("stream=='c16' and method in ['M1','M4'] and delay==250")
    rows=[];logs=[];diags=[];checks=[];blockrows=[];querylog=[]
    for seed in SEEDS:
        ix=np.random.default_rng(seed).choice(len(y),71000,replace=False)
        parts=np.split(ix,[30000,35000,47000,53000])
        tr,ref,cal,src,control=parts
        for (ka,a),(kb,b) in combinations(zip(['train','ref','cal','source_test','control'],parts),2):
            checks.append([seed,ka,kb,len(np.intersect1d(cids[a],cids[b]))])
        model=XGBClassifier(n_estimators=100,max_depth=5,learning_rate=.1,n_jobs=4,random_state=seed,tree_method='hist').fit(x[tr],y[tr])
        b=init.loc[seed]
        assert np.isclose(fit_tau(y[cal],model.predict_proba(x[cal])[:,1].astype(float),.5),b.tau)
        for tag in ['mixed','stable','c15','c16','c21','c28']:
            if tag in sets:
                xx,yy,tt=sets[tag]
                s=model.predict_proba(xx)[:,1].astype(float)
                ev=monitor(windows(xx,x[ref]),b.mu,b.sd,250,False)[0]
                np.savez_compressed(D/f'{tag}_{seed}.npz',y=yy,scores=s,end=tt)
            else:
                with np.load(OUT/f'scores_{tag}_{seed}.npz') as f:s=f['scores'];yy=f['y']
                if tag=='mixed':
                    assert np.array_equal(s[:6000],model.predict_proba(x[src])[:,1])
            names=['CIC','UNSW','AWS'] if tag=='mixed' else [tag]
            for domain,yt,st in zip(names,np.split(yy,len(names)),np.split(s,len(names))):
                r=diagnostic(domain,seed,yt,st,b.tau)
                rev=diagnostic(domain,seed,yt,1-st,1-b.tau)
                assert np.isclose(r['auc']+rev['auc'],1)
                diags.append(dict(domain=domain,seed=seed,auc=r['auc'],rev_auc=rev['auc'],oracle=r['oracle'],rev_oracle=rev['oracle']))
            if tag not in ['c16','c21','c28']:continue
            for pct in [1,5]:
                for method in ['M0','M1','M4']:
                    if tag=='c16':
                        q=orig[(orig.seed==seed)&(orig.pct==pct)&(orig.method==method)]
                    else:
                        schedule={'M0':[],'M1':np.linspace(1000,17500,180*pct//40,dtype=int),'M4':ev}[method]
                        # Random query indices do not depend on labels or scores.
                        req=simulate(s,np.zeros_like(yy),schedule,False,180*pct,250,seed,b.tau,tt)[2]
                        q=pd.DataFrame(req,columns=['request','available','index','role'])
                        querylog.extend([[tag,seed,pct,method,*z] for z in req])
                    r,l,blocks=evaluate(tag,seed,pct,method,s,yy,b.tau,q,b.cal_mcc)
                    rows.append(r);logs.extend(l)
                    blockrows.extend([[tag,seed,pct,method,k,v,b.cal_mcc] for k,v in enumerate(blocks)])
    keys=['stream','seed','pct','method']
    pd.DataFrame(blockrows,columns=keys+['block','mcc','cal_mcc']).to_csv(D/'blocks.csv',index=False)
    pd.DataFrame(querylog,columns=keys+['request','available','index','role']).to_csv(D/'queries.csv',index=False)
    pd.DataFrame(logs,columns=keys+['available','old','candidate','status']).to_csv(D/'decisions.csv',index=False)
    pd.DataFrame(checks,columns=['seed','a','b','common']).to_csv(D/'splits.csv',index=False)
    diag=pd.DataFrame(diags);diag.to_csv(D/'orientation.csv',index=False)
    diag.groupby('domain').mean().drop(columns='seed').to_csv(D/'orientation_mean.csv')
    a=pd.DataFrame(rows)
    a['zero']=a.mcc.fillna(0)
    a['gain_zero']=a.zero-a.groupby(keys[:3]).zero.transform('first')
    a.to_csv(D/'runs.csv',index=False)
    g=a.groupby(['stream','pct','method']).agg(mcc=('mcc','mean'),defined=('mcc','count'),zero=('zero','mean'),
       gain=('gain_zero','mean'),recall=('recall','mean'),fpr=('fpr','mean'),labels=('labels','mean'),
       valid=('valid','sum'),accepted=('accepted','sum'),checks=('checks','sum'))
    g['cost']=g.labels*5/g.accepted.replace(0,np.nan)
    g.to_csv(D/'summary.csv')
    print(g.round(4).to_string())
if __name__=='__main__':
    if '--freeze' in sys.argv:
        with LOCK.open('x') as f:json.dump(config(),f,indent=2)
    else:run()
