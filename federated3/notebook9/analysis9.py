from forecast import *
from prepare import json
from sklearn.metrics import roc_auc_score,average_precision_score
targets=['brier','mcc','fnr','hc','delta']
features=['f'+str(i) for i in range(76)]
def frame(scens):
    r=read('extended',scens)
    groups=['seed','sc','m','tag','c']
    r=r.sort_values(groups+['t'])
    g=r.groupby(groups)
    for i in [2,3,4]:
        r[['h'+str(i)+x for x in targets]]=g[targets].shift(i)
    for j in (1,2):r[['lag'+str(j)+x for x in ig]]=g[ig].shift(j)
    r['client1']=(r.c==1)*1;r['client2']=(r.c==2)*1
    perf=read('performance',scens)
    early=perf[perf.phase==2].set_index(['sc','seed','model','c'])
    for (s,seed),sub in r[r.t==5].groupby(['sc','seed']):
        with np.load(OUT/f'{s}_{seed}/predictions.npz') as p:
            for i,row in sub.iterrows():
                a=early.loc[s,seed,row.m,row.c]
                r.loc[i,['h4brier','h4mcc','h4fnr']]=a.brier,a.mcc,1-a.recall
                r.loc[i,'h4hc']=np.mean(p[f'{row.c}_2_{row.m}'][positive[s,row.c]]<=.1)
    return r[r.t>=5].copy()
def assess(r):
    out=[]
    modes={'B0':[],'B1':[],'B2':scores[3:],'B3':drift[3:],'B4':drift[3:]+ig,
           'B5':sets[5][3:],'IG':ig,'Noise':drift[3:]+['noise'+str(i) for i in range(4)],
           'Lag1':drift[3:]+['lag1'+x for x in ig],'Lag2':drift[3:]+['lag2'+x for x in ig],
           'Feat':drift[3:]+features,'Geo':drift[3:]+['cos','rank']}
    for (seed,m,tag),z in r.groupby(['seed','m','tag']):
        z=z.sort_values(['sc','t','c']).reset_index(drop=True)
        y=z[targets].values
        last,mid,first=[z[['h'+str(i)+x for x in targets]].values for i in (2,3,4)]
        assert np.isfinite(last).all()
        sc=z.sc.values;t=z.t.values;c=z.c.values
        original=np.isin(sc,SCEN)
        scidx=np.array([SCEN.index(s) if s in SCEN else len(SCEN) for s in sc])
        for name,cols in modes.items():
            if tag!='main' and name not in ['B3','B4']:continue
            base=z[cols].to_numpy(float)
            assert np.isfinite(base).all()
            for j,target in enumerate(targets):
                # Separate regression for each quality target. Delta uses Brier history.
                h=min(j,3) if j!=4 else 0
                x=base if name=='IG' else np.c_[last[:,h],(last[:,h]+mid[:,h]+first[:,h])/3,last[:,h]-first[:,h],base]
                def predict(train,test,mode):
                    if name=='B0':return last[test,j]
                    assert t[train].max()+1<=t[test].min()-1
                    a=x if mode in ['client'] or name=='IG' else np.c_[x,c==1,c==2]
                    u=a[train];v=a[test];b=y[train,j]
                    sd=u.std(0);sd[sd<1e-7]=1
                    mu=u.mean(0);u=(u-mu)/sd;v=(v-mu)/sd
                    return v@np.linalg.solve(u.T@u+10*np.eye(u.shape[1]),u.T@(b-b.mean()))+b.mean()
                for mode in (['separate','pool','scenario','client'] if tag=='main' and name in ['B3','B4'] and target=='brier' else ['separate']):
                    pred=np.full(len(t),np.nan)
                    for origin in range(10,20):
                        tr=t<=origin-2;te=t==origin
                        if mode=='client':
                            for k in [1,2,3]:
                                test=te&original&(c==k)
                                pred[test]=predict(tr&original&(c!=k),test,mode)
                        else:
                            for s in np.unique(sc):
                                if mode!='separate' and s not in SCEN:continue
                                test=te&(sc==s)
                                train=tr&(sc==s) if mode=='separate' else tr&original&(t<=cutoff[s,origin][scidx])
                                if mode=='scenario':train &= sc!=s
                                pred[test]=predict(train,test,mode)
                    keep=np.isfinite(pred)
                    p=np.clip(pred[keep],-1 if j in (1,4) else 0,1)
                    out.append(pd.DataFrame(dict(seed=seed,m=m,tag=tag,sc=sc[keep],t=t[keep],c=c[keep],
                        method=name,target=target,mode=mode,p=p,y=y[keep,j],ae=abs(p-y[keep,j]))))
    return pd.concat(out,ignore_index=True)
def blocks(x):
    rng=np.random.default_rng(2026)
    ix=((rng.integers(10,size=(2000,4,1))+np.arange(3))%10).reshape(2000,12)[:,:10]
    return np.quantile(x[ix].mean(1),[.025,.975])
def summarize(df):
    df.to_csv(OUT/'new_predictions.csv',index=False)
    df['group']=np.where(df.sc.isin(SCEN),'initial',df.sc)
    tab=df.pivot_table(index=['group','m','tag','mode','target','t'],columns='method',values='ae')
    rows=[]
    for key,v in tab.groupby(level=[0,1,2,3,4]):
        d=(v.B4-v.B3).values
        lo,hi=blocks(d)
        rows.append(dict(zip(['group','m','tag','mode','target'],key),**v.mean().to_dict(),diff=d.mean(),lo=lo,hi=hi))
    pd.DataFrame(rows).to_csv(OUT/'new_summary.csv',index=False)
    g=df.query("group=='initial' and m==2 and tag=='main' and target=='delta' and mode=='separate'")
    res=[];hits={}
    for method in ['B0','B2','B3','B4','random','oracle']:
        d=g[g.method==(method if method.startswith('B') else 'B0')].sort_values(['t','sc','seed','c'])
        y=d.y.values.reshape(-1,3);p=d.p.values.reshape(-1,3)
        if method=='oracle':p=y
        for k in [1,2]:
            pick=np.argsort(np.argsort(-p,axis=1,kind='stable'),axis=1,kind='stable')<k
            if method=='random':pick=np.full_like(p,k/3)
            for threshold in [0,.001,.005,.01,.02]:
                h=y>threshold;tot=h.sum();w=y*h
                a=(pick*h).sum(1).reshape(10,-1).sum(1)
                hits[method,k,threshold]=a
                lo,hi=blocks(a-hits['B3',k,threshold]) if method=='B4' else (np.nan,np.nan)
                res.append(dict(method=method,k=k,threshold=threshold,n=tot,hits=a.sum(),recall=a.sum()/tot if tot else np.nan,
                    weighted=(w*pick).sum()/w.sum() if tot else np.nan,lo=10*lo,hi=10*hi,
                    auc=(.5 if method=='random' else roc_auc_score(h.ravel(),p.ravel())) if tot else np.nan,
                    ap=(h.mean() if method=='random' else average_precision_score(h.ravel(),p.ravel())) if tot else np.nan))
    pd.DataFrame(res).to_csv(OUT/'review2.csv',index=False)
if __name__=='__main__':
    with threadpool_limits(1):
        names=SCEN+['S5']+[s for s in ['S3','S4'] if (OUT/f'{s}_303/extended.csv').exists()]
        from experiment import panel
        import sys
        if '--pilot' in sys.argv:
            SEEDS[:]=[42]
            names=SCEN[:2]
        positive={}
        for s in names:
            d=panel(s)
            for c in (1,2,3):positive[s,c]=d[c,'test','y'][1]==1
            del d
        panels={s:np.stack([np.load(OUT/f'{s}_ids.npz')[f'{c}_test'] for c in (1,2,3)],1) for s in SCEN}
        cutoff={}
        for s,a in panels.items():
            for t in range(10,20):
                cutoff[s,t]=np.array([next((i-1 for i,row in enumerate(b[:t-1]) if np.isin(row,a[t]).any()),t-2) for b in panels.values()]+[0])
        r=frame(names)
        summarize(assess(r))
        q=read('quality2',names)
        q=q[(q.m==2)&(q.seed==42)].groupby('tag')[['err','scale','sec']].mean()
        q['relative']=q.err/q.scale
        q.to_csv(OUT/'ig2.csv')
        a=r[(r.m==2)&(r.tag=='main')&r.sc.isin(SCEN)]
        print(a[['change','distance','cos','rank','delta']].corr(method='spearman'))
        print(a[a.t>=10].ece.mean())
