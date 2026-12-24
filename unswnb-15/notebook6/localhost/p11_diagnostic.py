"""Labels are joined for evaluation only. Oracle is retrospective."""
from p09_cross import *
from sklearn.metrics import roc_auc_score,average_precision_score
def frac(a,b):return a/b if b else np.nan
def select(score,tie,k):
    ix=np.lexsort((tie,-score))[:k]
    d=np.zeros(len(score),bool);d[ix]=True
    return d
def stats(y,h,d):
    fp=(~y&h&~d).sum();fn=(y&~h&~d).sum()
    return dict(coverage=1-d.mean(),risk=frac(fp+fn,(~d).sum()),fp=fp,fn=fn,drift=d.mean()-.1)
def panels(s):
    return ['17test','18test','18test','17test','19test','19test','extra21','extra21','extra02','extra02'][int(s[1:])-1]
def load(s,seed):
    tag=panels(s)
    with np.load((R if tag.startswith('extra') else DATA)/f'{tag}.npz') as f:y=f['y'].astype(bool)
    md=pd.read_csv(R/f'{tag}.csv',dtype={'id':'uint64'})
    with np.load(R/f'pred_{s}_{seed}.npz') as f:
        assert np.array_equal(f['ids'],md.id)
        d={k:f[k] for k in f.files}
    assert np.array_equal(md.family!='benign',y)
    return d,md,y
def run():
    tables={k:[] for k in ['revision_metrics','family','scores','diagnosis','fixed','weighted','windows','separation']}
    for j in range(1,11):
        s='S'+str(j)
        print(s,flush=True)
        for seed in SEEDS:
            z,md,y=load(s,seed);p,q,b=z['w'][:,6:].T
            n=len(y);k=n//10
            tie=np.random.default_rng(2026).random(n)
            h=p>=.5;err=h!=y;fn=y&~h;hc=p<=.05
            base=dict(s=s,seed=seed)
            for name,g in [('TP',y&h),('TN',~y&~h),('FP',~y&h),('FN',fn)]:
                v=np.quantile(p[g],[.1,.5,.9]) if g.any() else [np.nan]*3
                tables['scores'].append(dict(**base,group=name,n=g.sum(),p10=v[0],median=v[1],p90=v[2]))
            tables['diagnosis'].append(dict(**base,n=n,attacks=y.sum(),fn=fn.sum(),hcfn=(fn&hc).sum(),
                       shared=(fn&hc&(b<=.05)).sum(),rf_wrong=(fn&hc&(b<.5)).sum(),hctn=(~y&hc).sum()))
            z['P0']=np.random.default_rng(seed).random(n)
            z['P15']=err.astype(float)
            if j<=6:
                with np.load(CACHE/f'{s}_{seed}.npz') as old:
                    for i in [3,9]:z[f'P{i}']=old['scores'][i]
            times=pd.to_datetime(md.stamp,dayfirst=panels(s)!='19test',errors='coerce') if md.stamp.notna().all() else None
            windows=[]
            if times is not None and times.notna().all() and md.stamp.astype(str).str.contains(':').all():
                windows=list(md.groupby(times.dt.floor('30min')).indices.values())
            for pol,score in z.items():
                if pol in ['ids','w','fixed']:continue
                key=dict(**base,policy=pol)
                d=select(score,tie,k)
                rec=stats(y,h,d)
                if pol=='P15':assert rec['fp']+rec['fn']==max(0,err.sum()-k)
                tables['revision_metrics'].append(dict(**key,**rec,hc_captured=(fn&hc&d).sum()))
                if pol in ['P1','P2','P4','P10','P11','P13','dayP6','dayP8','dayP12','dayP14','oofP8','oofP12','baseP8','baseP12']:
                    for typ,mask in [('all',np.ones(n,bool)),('confident_normal',hc)]:
                        yy=err[mask];ss=score[mask]
                        if len(np.unique(yy))==2:
                            overlap=np.nan
                            if pol in ('P10','P13'):
                                bins=np.linspace(0,2.00001,41)
                                g1=np.histogram(ss[yy],bins=bins)[0]/yy.sum()
                                g0=np.histogram(ss[~yy],bins=bins)[0]/(~yy).sum()
                                overlap=np.minimum(g1,g0).sum()
                            tables['separation'].append(dict(**key,subset=typ,auc=roc_auc_score(yy,ss),
                                ap=average_precision_score(yy,ss),baseline=yy.mean(),overlap=overlap))
                if pol in ['P0','P1','P2','P4','dayP8','dayP12','dayP14','baseP8']:
                    for fam,ii in md[y].groupby('family').groups.items():
                        tables['family'].append(dict(**key,family=fam,n=len(ii),fn=fn[ii].sum(),
                            hcfn=(fn[ii]&hc[ii]).sum(),captured=(fn[ii]&hc[ii]&d[ii]).sum()))
                    if windows:
                        delayed=np.zeros(n,bool)
                        for ii in windows:delayed[ii]=select(score[ii],tie[ii],len(ii)//10)
                        tables['windows'].append(dict(**key,blocks=len(windows),**stats(y,h,delayed)))
                if pol in ['P1','P2','P4']:
                    tau=z['fixed'][['P1','P2','P4'].index(pol)]
                    tables['fixed'].append(dict(**key,tau=tau,**stats(y,h,score>=tau)))
            for r in [1,5,10,20]:
                for pol,sc in [('P0',z['P0']),('P2',z['P2']),('P4',z['P4']),('P16',np.where(h,1-q,r*q))]:
                    d=select(sc,tie,k)
                    if r==1 and pol=='P16':assert np.array_equal(d,select(z['P2'],tie,k))
                    v=stats(y,h,d)
                    tables['weighted'].append(dict(**base,policy=pol,r=r,**v,J=(v['fp']+r*v['fn']+.1*k)/n))
    for k,rows in tables.items():pd.DataFrame(rows).to_csv(R/f'{k}.csv',index=False)
if __name__=='__main__':run()
