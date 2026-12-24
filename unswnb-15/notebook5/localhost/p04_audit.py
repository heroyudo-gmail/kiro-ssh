"""Post-hoc diagnostics only. Never feed oracle thresholds to the main experiment."""
from p01_prepare import ROOT, HERE
from p02_experiment import *
import ast

def panel(name):
    with np.load(CACHE/(name+'.npz')) as z:
        return z['x'],z['y'],z['ids']

names=json.loads((OUT/'schema.json').read_text())

def metadata():
    code=next(''.join(c['source']) for c in json.loads((HERE.parent/'notebook_xai/01_preprocessing.ipynb').read_text('utf8'))['cells'] if 'ALIAS =' in ''.join(c['source']))
    aliases=ast.literal_eval(code.split('ALIAS =',1)[1].split('def norm_colname')[0].strip())
    def norm(s):
        s=' '.join(s.replace('\ufeff','').lower().split())
        return aliases.get(s,s)
    rng=np.random.default_rng(2404)
    chunks=[]
    for r in pd.read_csv(OUT/'files.csv').itertuples():
        if r.split.startswith('17'):
            rng.random(r.raw)
        elif r.split.startswith('18'):
            path=ROOT/'CICDDoS2018/data'/r.file
            day=int(r.file.split('-')[1])
            for frame in pd.read_csv(path,chunksize=40000,encoding='latin1',low_memory=False):
                frame.columns=[norm(c) for c in frame.columns]
                label=frame.label.str.strip().str.lower()
                ok=label.notna() & ~label.isin(['label',''])
                x=frame.loc[ok,names].apply(pd.to_numeric,errors='coerce').astype('float32').replace([np.inf,-np.inf],np.nan)
                ids=pd.util.hash_pandas_object(x,index=False)
                chunks.append(pd.DataFrame(dict(id=ids,day=day,family=label[ok],priority=rng.random(len(ids)))))
    df=pd.concat(chunks,ignore_index=True)
    df.groupby(['day','family']).size().to_csv(OUT/'audit_raw_counts.csv')
    allmeta=[]
    for split in ['18train','18test']:
        x,y,ids=panel(split)
        pool=df[df.day.eq(16) == (split=='18test')].sort_values('priority').drop_duplicates('id').set_index('id')
        m=pool.loc[ids].reset_index()
        assert np.array_equal(y,m.family.ne('benign').astype(int))
        m['split']=split
        allmeta.append(m)
    meta=pd.concat(allmeta)
    meta.groupby(['day','family']).size().to_csv(OUT/'audit_day_counts.csv')
    meta.to_csv(OUT/'audit_metadata.csv',index=False)
    return allmeta[0]

def audit(rebuild=True):
    meta=metadata() if rebuild else pd.read_csv(OUT/'audit_metadata.csv').query("split=='18train'").reset_index(drop=True)
    x,y,_=panel('18train');z,v,_=panel('18test')
    med=fill(x);x=use(x,med);z=use(z,med)
    shift=[]
    for d in [14,15,'pool']:
        u=x if d=='pool' else x[meta.day==d]
        for j,f in enumerate(names):
            a,b=u[:,j],z[:,j]
            shift.append([d,f,ks_2samp(a,b,method='asymp').statistic,wasserstein_distance(a,b)/(a.std(dtype=float) or 1)])
    pd.DataFrame(shift,columns=['day','feature','ks','w']).to_csv(OUT/'audit_day_shift.csv',index=False)
    records=[];cal=[]
    ref=pd.read_csv(OUT/'metrics.csv')
    for seed in SEEDS:
        for k in ['XGB','RF']:
            m=fit(x,y,k,seed)
            assert list(m.classes_)==[0,1]
            s=m.predict_proba(z)[:,1].astype(float)
            r=ref.query("source_year==18 and model==@k and method=='within' and seed==@seed").iloc[0]
            assert abs(r.auc-roc_auc_score(v,s))<0.0005
            assert np.isclose(r.mcc,score(v,s)['mcc'])
            for orient,p in [('original',s),('reversed',1-s)]:
                tau=threshold(v,p)
                row=dict(seed=seed,model=k,orientation=orient,original_run_auc=r.auc,**score(v,p,tau))
                for a in [0,1]:
                    q=p[v==a]
                    row.update({f'class{a}_mean':q.mean(),f'class{a}_median':np.median(q)})
                records.append(row)
        idx=np.random.default_rng(seed).permutation(len(y))
        for n in BUDGET:
            for part,ii in [('fit',idx[:4*n//5]),('cal',idx[4*n//5:n])]:
                r=ref.query("source_year==17 and model=='XGB' and method=='B4' and seed==@seed and budget==@n").iloc[0]
                cal.append(dict(seed=seed,budget=n,part=part,tau=r.tau,mcc=r.mcc,auc=r.auc,recall=r.recall,fpr=r.fpr,**meta.iloc[ii].family.value_counts().to_dict()))
    pd.DataFrame(records).to_csv(OUT/'audit_scores.csv',index=False)
    pd.DataFrame(cal).fillna(0).to_csv(OUT/'audit_b4.csv',index=False)

def deletion():
    rows=[]
    for src in [17,18]:
        x,y,_=panel(str(src)+'train');z,v,_=panel(str(35-src)+'test')
        med=fill(x);x=use(x,med);z=use(z,med)
        for seed in SEEDS:
            print(src,seed,flush=True)
            ranks=pd.read_csv(OUT/f'features_{src}_{seed}.csv')
            assert ranks.feature.tolist()==names
            rng=np.random.default_rng([src,seed,204])
            orders=[('gain',np.argsort(ranks.F1.to_numpy())),('shap',np.argsort(ranks.F2.to_numpy()))]
            orders += [('random',rng.permutation(len(names))) for _ in range(10)]
            for i,(method,order) in enumerate(orders):
                cols=np.sort(order[5:])
                p=fit(x[:,cols],y,'XGB',seed).predict_proba(z[:,cols])[:,1]
                rows.append(dict(src=src,seed=seed,method=method,draw=i,removed='|'.join(names[j] for j in order[:5]),**score(v,p)))
    pd.DataFrame(rows).to_csv(OUT/'audit_deletion.csv',index=False)

if __name__=='__main__':
    audit()
    deletion()
