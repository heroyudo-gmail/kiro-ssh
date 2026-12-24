"""Follow-up 33: frozen scores, separate retrospective diagnostics and online policies."""
import numpy as np
import pandas as pd
from scipy.stats import t
from scipy.special import logit
from sklearn.metrics import roc_auc_score, average_precision_score
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from p01_data import OUT,FIG
from p02_stream import SEEDS,data,metrics,fit_tau

DEST=OUT/'revision'
def diagnostic(domain,seed,y,s,tau):
    # All distinct nonconstant thresholds. Ties cannot be split.
    order=np.argsort(-s,kind='stable')
    cut=np.flatnonzero(np.diff(s[order])!=0)
    pred=cut+1
    pos=float(y.sum()); n=float(len(y))
    tp=y[order].cumsum()[cut]
    m=(tp*n-pos*pred)/np.sqrt(pos*(n-pos)*pred*(n-pred))
    best=np.argmax(m) if len(m) else None
    result=dict(domain=domain,seed=seed,prev=y.mean(),auc=roc_auc_score(y,s),
                ap=average_precision_score(y,s),tau=tau,**metrics(y,s>=tau),
                oracle=m[best] if best is not None else np.nan,
                threshold=s[order[cut[best]]] if best is not None else np.nan)
    for label in (0,1):
        for q in (10,50,90):
            result[f'q{q}_{label}']=np.percentile(s[y==label],q)
    if best is not None:
        assert np.isclose(metrics(y,s>=result['threshold'])['mcc'],m[best])
    return result

def select(pool,x,s,tau,kind):
    # Pool already shuffled. No target labels enter selection.
    close=pool[np.argsort(abs(s[pool]-tau),kind='stable')]
    if kind=='random':return pool[:20]
    if kind=='uncertainty':return close[:20]
    if kind=='stratified':
        bins=np.array_split(pool[np.argsort(s[pool],kind='stable')],5)
        return np.concatenate([pool[np.isin(pool,g)][:4] for g in bins])
    chosen=list(close[:8]) if kind=='hybrid' else [pool[0]]
    dist=np.full(len(pool),np.inf)
    def update(i):
        np.minimum(dist,((x[pool]-x[i])**2).sum(1),out=dist)
        dist[pool==i]=-1
    for i in chosen:update(i)
    while len(chosen)<(16 if kind=='hybrid' else 20):
        i=pool[dist.argmax()]
        chosen.append(i);update(i)
    if kind=='hybrid':chosen.extend(pool[~np.isin(pool,chosen)][:4])
    return np.array(chosen)

def replay(seed,x,s,y,tau,events,budget,kind,mode):
    used=set(); reserve=[]; log=[]; queries=[]
    pred=s>=tau
    free=0
    for start in events:
        if start<free or start+250>=len(y) or budget-len(used)<40:continue
        rng=np.random.default_rng([seed,int(start)])
        pool=rng.permutation([i for i in range(start-1000,start) if i not in used])
        if len(pool)<40:continue
        v=list(pool[:20]); u=select(pool[20:],x,s,tau,kind)
        end=start+250
        def request(indices,role,now):
            for i in indices:
                assert i<now and i not in used
                used.add(i);queries.append((now,now+250,i,role))
        request(v,'verify',start);request(u,'fit',start)
        fitok=np.unique(y[u]).size==2
        if mode=='V2':
            v=reserve+v
            reserve=[]
        def coverage():
            return np.bincount(y[v],minlength=2).min()>=(3 if mode=='V4' else 1)
        # Extra requests are made only after previously requested labels arrive.
        while (mode in ('V3','V4') and fitok and not coverage() and len(v)<60
               and end+250<len(y) and budget-len(used)>=20):
            extra=rng.permutation([i for i in range(end-1000,end) if i not in used])[:20]
            if len(extra)<20:break
            request(extra,'verify',end);v.extend(extra);end+=250
        status='fit_missing';candidate=tau
        if mode=='V2' and (not fitok or not coverage()):reserve=v.copy()
        if fitok:
            status='verify_missing'
            if coverage():
                candidate=fit_tau(y[u],s[u],tau)
                old=metrics(y[v],s[v]>=tau); new=metrics(y[v],s[v]>=candidate)
                if not np.isfinite(old['mcc']+new['mcc']):status='undefined'
                elif new['mcc']>old['mcc'] and new['fpr']<=old['fpr']:status='accepted'
                else:status='rejected'
        log.append((start,end,status,len(v),sum(y[u]),sum(y[v]),tau,candidate))
        if status=='accepted':
            tau=candidate
            pred[end:]=s[end:]>=tau
        free=end
    assert len(used)==len(queries)<=budget
    return metrics(y,pred)|dict(labels=len(queries),checks=len(log),
        valid=sum(z[2] in ('accepted','rejected') for z in log),
        accepts=sum(z[2]=='accepted' for z in log)),log,queries

def run():
    DEST.mkdir(exist_ok=True);FIG.mkdir(exist_ok=True)
    base=pd.read_csv(OUT/'baseline.csv',float_precision='round_trip').set_index('seed')
    signals=pd.read_csv(OUT/'windows.csv').query("stream=='mixed' and monitor=='CUSUM' and delay==250 and signal")
    sets=data();diag=[];runs=[];logs=[];queries=[];plot={}
    for seed in SEEDS:
        rng=np.random.default_rng(seed)
        x,y,_=sets['c14']
        tr,ref,cal,src,control=np.split(rng.choice(len(y),71000,replace=False),[30000,35000,47000,53000])
        def draw(names):
            a,b=[np.concatenate([sets[k][j] for k in names]) for j in (0,1)]
            idx=rng.choice(len(b),6000,replace=False)
            return a[idx],b[idx]
        ux,uy=draw(['uns']);ax,ay=draw(['a0','a1'])
        xx=np.vstack([x[src],ux,ax]);yy=np.r_[y[src],uy,ay]
        sd=x[ref].std(0,ddof=1);sd[sd==0]=1
        xx=(xx-x[ref].mean(0))/sd
        tau=base.loc[seed,'tau']
        for tag in ('stable','c15','c16','mixed'):
            with np.load(OUT/f'scores_{tag}_{seed}.npz') as cache:
                s=cache['scores'];labels=cache['y']
            if tag=='mixed':
                assert np.array_equal(labels,yy)
            domains=['CIC','UNSW','AWS'] if tag=='mixed' else [tag]
            for name,y0,s0 in zip(domains,np.split(labels,len(domains)),np.split(s,len(domains))):
                diag.append(diagnostic(name,seed,y0,s0,tau))
                plot.setdefault(name,[]).append((y0,s0))
        events=signals[signals.seed==seed].end.tolist()
        for pct in (1,5):
            for kind in ('random','uncertainty','diversity','hybrid','stratified'):
                for mode in ['V1','V2','V3','V4']:
                    key=(seed,pct,kind,mode)
                    r,l,q=replay(seed,xx,s,yy,tau,events,pct*180,kind,mode)
                    runs.append(dict(zip(KEY,key))|r)
                    logs.extend((*key,*row) for row in l)
                    queries.extend((*key,*row) for row in q)
    d=pd.DataFrame(diag); a=pd.DataFrame(runs)
    orig=pd.read_csv(OUT/'runs.csv').query("stream=='mixed' and delay==250")
    for kind,method in [('uncertainty','M5'),('random','M4')]:
        cols=['tp','tn','fp','fn','labels']
        r=a[(a.policy==kind)&(a.mode_name=='V1')].sort_values(['seed','pct'])
        assert np.array_equal(r[cols].values,orig[orig.method==method].sort_values(['seed','pct'])[cols].values)
    d.to_csv(DEST/'diagnostics.csv',index=False)
    d.groupby('domain').mean().drop(columns='seed').to_csv(DEST/'domains.csv')
    a.to_csv(DEST/'runs.csv',index=False)
    pd.DataFrame(logs,columns=KEY+['start','end','status','verification_n','fit_pos','verify_pos','old','candidate']).to_csv(DEST/'decisions.csv',index=False)
    pd.DataFrame(queries,columns=KEY+['start','end','index','role']).to_csv(DEST/'queries.csv',index=False)
    a.groupby(KEY[1:]).agg(mcc=('mcc','mean'),labels=('labels','mean'),checks=('checks','sum'),valid=('valid','sum'),accepted=('accepts','sum')).to_csv(DEST/'summary.csv')
    stats=[]
    for (pct,policy,mode),g in a.groupby(KEY[1:]):
        for baseline,other in [('uncertainty_V1',a.query("policy=='uncertainty' and mode_name=='V1'")),('same_policy_V1',a[(a.policy==policy)&(a.mode_name=='V1')])]:
            for metric in ('mcc','valid','labels'):
                delta=g.set_index('seed')[metric]-other[other.pct==pct].set_index('seed')[metric]
                sd=delta.std();mean=delta.mean();h=t.ppf(.975,4)*sd/np.sqrt(5)
                stats.append([pct,policy,mode,baseline,metric,mean,mean-h,mean+h,mean/sd if sd else np.nan])
    pd.DataFrame(stats,columns=KEY[1:]+['base','metric','delta','lo','hi','dz']).to_csv(DEST/'paired.csv',index=False)
    fig,axes=plt.subplots(2,3,figsize=(11,5.6),layout='constrained',sharex=True,sharey=True)
    for ax,name in zip(axes.flat,['CIC','UNSW','AWS','stable','c15','c16']):
        for label,color in [(0,'#13658a'),(1,'#bd4d21')]:
            v=np.concatenate([s0[y0==label] for y0,s0 in plot[name]])
            z=np.sort(logit(np.clip(v,1e-12,1-1e-12)))
            ax.step(z,np.arange(1,len(z)+1)/len(z),color=color,label=['Normal','Serangan'][label])
        ax.set_title(name);ax.grid(alpha=.2)
    axes[0,0].legend();fig.supxlabel('Logit skor serangan');fig.supylabel('Proporsi kumulatif per kelas')
    fig.savefig(FIG/'p3_scores.png',dpi=180);plt.close(fig)
KEY=['seed','pct','policy','mode_name']
if __name__=='__main__':run()
