"""Additional XGB controls for Paper 5, run after p02_experiment.py and p04_audit.py."""
from p02_experiment import CACHE, OUT, SEEDS, fit, fill, use, score, threshold, phi, np, pd, json
from sklearn.base import clone
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

DEST=OUT.parent/'paper5_results'
DEST.mkdir(exist_ok=True)
names=np.array(json.loads((OUT/'schema.json').read_text()))
meta=pd.read_csv(OUT/'audit_metadata.csv',dtype={'id':'uint64'}).set_index('id')
old=pd.read_csv(OUT/'metrics.csv')
rank=pd.read_csv(OUT/'features.csv')

def data(tag):
    with np.load(CACHE/(tag+'.npz')) as a:
        x,y,ids=a['x'],a['y'],a['ids']
    assert len(names)==x.shape[1]==76
    assert np.array_equal(pd.util.hash_pandas_object(pd.DataFrame(x),index=False).values,ids)
    if tag.startswith('18'):
        assert np.array_equal(y,meta.loc[ids].family.ne('benign').values)
    return x,y,ids

def prob(m,x):
    assert list(m.classes_)==[0,1]
    return m.predict_proba(x)[:,1]

def models(src,seed):
    tgt=35-src
    raw,y,_=data(str(src)+'train')
    ta,ty,_=data(str(tgt)+'train')
    med=fill(raw)
    x,pool=use(raw,med),use(ta,med)
    u=np.random.default_rng(seed).permutation(len(ty))[:500]
    a,v=u[:400],u[400:]
    tm=fill(ta[u])
    base=fit(x,y,'XGB',seed)
    joint=np.vstack([x,pool[u]])
    labels=np.r_[y,ty[u]]
    b4=fit(np.vstack([x,pool[a]]),np.r_[y,ty[a]],'XGB',seed)
    ms={'B0':(base,med,.5),'B1':(base,med,threshold(ty[u],prob(base,pool[u]))),
        'B2':(fit(use(ta[u],tm),ty[u],'XGB',seed),tm,.5),
        'B3':(fit(joint,labels,'XGB',seed),med,.5),
        'B4':(b4,med,threshold(ty[v],prob(b4,pool[v])))}
    for lam in [.25,.5,.75]:
        weights=len(labels)*np.repeat([(1-lam)/len(y),lam/len(u)],[len(y),len(u)])
        ms[f'B6-{lam}']=(clone(base).fit(joint,labels,sample_weight=weights),med,.5)
    return ms,x,y

def run():
    metrics=[]; transitions=[]; drops=[]; audit=[]
    for src in (17,18):
        test,t,ids=data(str(35-src)+'test')
        for seed in SEEDS:
            print(src,seed,flush=True)
            ms,x,y=models(src,seed)
            for k,(m,med,tau) in ms.items():
                s=prob(m,use(test,med))
                r=score(t,s,tau)
                if k[:2]!='B6':
                    ref=old.query("model=='XGB' and source_year==@src and seed==@seed and method==@k and budget in [0,500]")
                    assert np.allclose(ref[['mcc','auc','tp','fp']].values[0],[r[i] for i in ('mcc','auc','tp','fp')])
                metrics.append(dict(src=src,seed=seed,k=k,**r))
                if src==17:
                    for group,ii in meta.loc[ids].reset_index().groupby('family').groups.items():
                        audit.append(dict(seed=seed,k=k,group=group,n=len(ii),positive=(s[ii]>=tau).mean(),median=np.median(s[ii])))
                    assert np.isclose(roc_auc_score(t,-s),1-r['auc'])
                if k=='B0':
                    pre=s>=.5
                    hold=use(test,med)
                if k in ('B2','B3'):
                    for z in [0,1]:
                        for p in [0,1]:
                            for q in [0,1]:
                                ii=np.flatnonzero((t==z)&(pre==p)&((s>=tau)==q))
                                row=dict(src=src,seed=seed,k=k,truth=z,before=p,after=q,n=len(ii))
                                if len(ii):
                                    jj=np.random.default_rng(seed).choice(ii,min(256,len(ii)),False)
                                    f,b=phi(ms['B0'][0],hold[jj])
                                    g,c=phi(m,use(test[jj],med))
                                    delta=(g-f).mean(0)
                                    j=abs(delta).argmax()
                                    row.update(sample=len(jj),bias=(c-b).mean(),features=delta.sum(),
                                               margin=(g.sum(1)+c-f.sum(1)-b).mean(),top=names[j],change=delta[j])
                                transitions.append(row)
            if src==17:
                tr,te=train_test_split(np.arange(len(t)),test_size=.2,stratify=t,random_state=seed)
                med=fill(test[tr])
                model=fit(use(test[tr],med),t[tr],'XGB',seed)
                metrics.append(dict(src=src,seed=seed,k='same16',**score(t[te],prob(model,use(test[te],med)))))
            pd.DataFrame(metrics).to_csv(DEST/'controls.csv',index=False)
            pd.DataFrame(transitions).to_csv(DEST/'transitions.csv',index=False)
            pd.DataFrame(audit).to_csv(DEST/'family.csv',index=False)
            d=rank.query('source_year==@src and seed==@seed')
            assert np.array_equal(d.feature,names)
            f=d.F2.to_numpy()
            rng=np.random.default_rng(5000+seed)
            controls=[('A1',np.argsort(f)[:5]),('A2',np.argsort(-f)[:5]),
                      ('A4',np.argsort(-d.w.values)[:5]),('A5',np.argsort(d.F1.values)[:5])]
            controls.extend(('A3',rng.choice(76,5,replace=False)) for _ in range(20))
            for k,omit in controls:
                keep=np.setdiff1d(np.arange(76),omit)
                m=fit(x[:,keep],y,'XGB',seed)
                drops.append(dict(src=src,seed=seed,k=k,omitted='|'.join(names[omit]),**score(t,prob(m,hold[:,keep]))))
            pd.DataFrame(drops).to_csv(DEST/'removal.csv',index=False)
if __name__=='__main__':
    run()
