"""Fixed-score prequential threshold experiment. End indices are exclusive."""
import numpy as np
import pandas as pd
from scipy.stats import wasserstein_distance
from xgboost import XGBClassifier
from p01_data import OUT,F

SEEDS=[13,42,101,202,303]
W,STEP=1000,250
GRID=np.arange(1,100)/100
def metrics(y,p):
    a,b,c,d=np.bincount(2*y+p,minlength=4).astype(float)
    den=np.sqrt((a+b)*(c+d)*(a+c)*(b+d))
    return dict(tn=a,fp=b,fn=c,tp=d,mcc=(a*d-b*c)/den if den else np.nan,
                recall=d/(c+d) if c+d else np.nan,fpr=b/(a+b) if a+b else np.nan)

def fit_tau(y,s,old):
    grid=np.unique(np.append(GRID,old))
    z=s[:,None]>=grid
    tp=y@z.astype(float)
    n=float(len(y)); pos=float(y.sum()); pred=z.sum(0).astype(float)
    den=np.sqrt(pos*(n-pos)*pred*(n-pred))
    vals=np.divide(n*tp-pos*pred,den,out=np.full(len(grid),-np.inf),where=den>0)
    return grid[np.lexsort((grid,np.abs(grid-old).round(10),-vals))[0]] if np.isfinite(vals).any() else old

def windows(x,ref):
    mu=ref.mean(0); sd=ref.std(0,ddof=1)
    sd[sd==0]=1
    return np.array([[wasserstein_distance(a,b)/scale for a,b,scale in zip(
        x[t-W:t].T,ref.T,sd)] for t in range(W,len(x)+1,STEP)])

def monitor(dist,mu,sd,delay,single):
    events=[]; rows=[]; acc=0.; next_at=0
    for t,v in zip(range(W,W+STEP*len(dist),STEP),dist):
        score=v.mean()
        eligible=t>=next_at
        acc=max(0.,acc+score-mu-.5*sd) if eligible else 0.
        hit=eligible and (score>mu+3*sd if single else acc>5*sd)
        rows.append([t,score,acc,hit,eligible,*v])
        if hit:
            events.append(t)
            next_at=t+delay+W
            acc=0.
    return events,rows

def simulate(s,y,events,active,budget,delay,seed,tau,time,retrain=None):
    n=len(y); used=np.zeros(n,bool); thresholds=np.full(n,tau)
    log=[]; requests=[]; train_ids=[]
    past=s.copy()
    for t in events:
        if used.sum()+40>budget or t+delay>=n: break
        rng=np.random.default_rng([seed,t])
        pool=np.flatnonzero(~used[t-W:t])+t-W
        if len(pool)<40: continue
        a=rng.permutation(pool)
        v=a[:20]; rest=a[20:]
        u=rest[np.argsort(abs(s[rest]-tau),kind='stable')[:20]] if active else rest[:20]
        used[np.r_[v,u]]=True
        stop=t+delay
        if time.size:
            stop=int(np.searchsorted(time,time[stop-1],side='right'))
        assert max(v.max(),u.max())<t<=stop and not set(u)&set(v)
        requests.extend((t,stop,int(i),role) for role,idx in [('verify',v),('fit',u)] for i in idx)
        # Labels become available at stop. Decisions cannot affect earlier scores.
        new=tau; status='single_class'
        candidate=s
        train_ids.extend(u)
        if retrain is not None and np.unique(y[v]).size==2 and np.unique(y[u]).size==2:
            candidate=retrain(np.asarray(train_ids))
        if np.unique(y[u]).size==2:
            new=fit_tau(y[u],candidate[u],tau)
        if np.unique(y[v]).size==2 and np.unique(y[u]).size==2:
            before=metrics(y[v],s[v]>=tau); after=metrics(y[v],candidate[v]>=new)
            if not np.isfinite(before['mcc']+after['mcc']): status='undefined'
            elif after['mcc']>before['mcc'] and after['fpr']<=before['fpr']:status='accept'
            else: status='reject'
        log.append((t,stop,tau,new,status,int(y[u].sum()),int(y[v].sum())))
        if status=='accept':
            tau=new
            s=candidate
            past[stop:]=candidate[stop:]
            thresholds[stop:]=tau
    assert used.sum()==len(requests)<=budget
    return thresholds,log,requests,past

def data():
    sets={}
    for key in ['c14','c15','c16','uns','a0','a1']:
        with np.load(OUT/(key+'.npz')) as f:
            sets[key]=(f['x'],f['y'],f['end'])
    return sets

def run(refit=False):
    sets=data()
    results=[]; windows_log=[]; decisions=[]; requests=[]; shadow=[]; blocks=[]; initial=[]
    for seed in SEEDS:
        print('seed',seed,flush=True)
        rng=np.random.default_rng(seed)
        x,y,_=sets['c14']
        tr,ref,cal,src,control=np.split(rng.choice(len(y),71000,replace=False),[30000,35000,47000,53000])
        model=XGBClassifier(n_estimators=100,max_depth=5,learning_rate=.1,n_jobs=4,
                            random_state=seed,tree_method='hist').fit(x[tr],y[tr])
        predict=lambda z:model.predict_proba(z)[:,1].astype(float)
        base=windows(x[cal],x[ref]).mean(1)
        mu,sd=base.mean(),base.std(ddof=1)
        assert sd>0
        cs=predict(x[cal]); tau=fit_tau(y[cal],cs,.5)
        initial.append((seed,mu,sd,tau,metrics(y[cal],cs>=tau)['mcc']))
        def draw(names):
            xx,yy=[np.concatenate([sets[k][j] for k in names]) for j in (0,1)]
            idx=rng.choice(len(yy),6000,replace=False)
            return xx[idx],yy[idx]
        ux,uy=draw(['uns']); ax,ay=draw(['a0','a1'])
        streams={'mixed':(np.vstack([x[src],ux,ax]),np.r_[y[src],uy,ay],np.array([])),
                 'stable':(x[control],y[control],np.array([]))}
        for key in ['c15','c16']:
            xx,yy,tt=sets[key]
            hour=tt.astype('datetime64[h]').astype(int)%24
            eligible=np.flatnonzero(((hour>=8)&(hour<=12)) if key=='c15' else hour==1)
            ids=np.sort(np.random.default_rng(310).choice(eligible,18000,replace=False))
            assert (tt[ids][1:]>=tt[ids][:-1]).all()
            streams[key]=(xx[ids],yy[ids],tt[ids])
        for name,(xx,yy,tt) in streams.items():
            s=predict(xx); n=len(yy)
            if refit:
                from sklearn.base import clone
                def train(ids):
                    new=clone(model).fit(np.vstack([x[tr],xx[ids]]),np.r_[y[tr],yy[ids]])
                    return new.predict_proba(xx)[:,1].astype(float)
                with np.load(OUT/f'scores_{name}_{seed}.npz') as cache:
                    assert np.array_equal(s,cache['scores']) and np.array_equal(yy,cache['y'])
                for m in [1,2,4,5]:
                    events=np.linspace(W,n-500,4,dtype=int) if m<3 else monitor(windows(xx,x[ref]),mu,sd,250,False)[0]
                    th,log,req,past=simulate(s,yy,events,m in (2,5),180,250,seed,tau,tt,train)
                    key=(name,seed,250,1,'M'+str(m))
                    decisions.extend((*key,*r) for r in log)
                    requests.extend((*key,*r) for r in req)
                    results.append(dict(zip(KEY,key))|metrics(yy,past>=th)|dict(labels=len(req),accepted=sum(r[4]=='accept' for r in log)))
                continue
            dist=windows(xx,x[ref])
            np.savez_compressed(OUT/f'scores_{name}_{seed}.npz',scores=s,y=yy,end=tt)
            for delay in [250,1000]:
                triggers=[]
                for single in [False,True]:
                    events,rows=monitor(dist,mu,sd,delay,single)
                    triggers.append(events)
                    windows_log.extend((name,seed,delay,'W1' if single else 'CUSUM',*row) for row in rows)
                for pct in [1,5]:
                    budget=n*pct//100
                    # Space periodic requests between the first complete window and last usable delay.
                    periodic=np.linspace(W,n-delay-STEP,budget//40,dtype=int)
                    for m in range(6):
                        events=[[],periodic,periodic,triggers[1],triggers[0],triggers[0]][m]
                        th,log,req,past=simulate(s,yy,events,m in (2,3,5),budget,delay,seed,tau,tt)
                        assert np.array_equal(past,s)
                        key=(name,seed,delay,pct,'M'+str(m))
                        decisions.extend((*key,*r) for r in log)
                        requests.extend((*key,*r) for r in req)
                        pred=(s>=th).astype(int)
                        result=metrics(yy,pred)
                        results.append(dict(zip(KEY,key))|result|dict(labels=len(req),accepted=sum(r[4]=='accept' for r in log),
                            deferred=sum(r[4] in ('undefined','single_class') for r in log)))
                        for j in range(0,n,W):
                            blocks.append(dict(zip(KEY,key))|dict(start=j,segment=['CIC','UNSW','AWS'][j//6000] if name=='mixed' else name)|metrics(yy[j:j+W],pred[j:j+W]))
                        if m==5:
                            for t,end,old,new,status,nu,nv in log:
                                if end+W>n or nu in [0,20]: continue
                                ix=slice(end,end+W)
                                for arm,a in [('M5',new if status=='accept' else old),('M6',new),('frozen',old)]:
                                    shadow.append(dict(zip(KEY,key[:-1]+(arm,)))|dict(start=end,status=status)|metrics(yy[ix],s[ix]>=a))
    for file,records,columns in [
        ('runs',results,None),('blocks',blocks,None),('shadow',shadow,None),
        ('baseline',initial,['seed','mu','sd','tau','cal_mcc']),
        ('windows',windows_log,['stream','seed','delay','monitor','end','score','acc','signal','eligible',*F]),
        ('decisions',decisions,KEY+['request','available','old','candidate','status','fit_positive','verify_positive']),
        ('queries',requests,KEY+['request','available','index','role'])]:
        if refit and file not in ('runs','decisions','queries'): continue
        pd.DataFrame(records,columns=columns).to_csv(OUT/(('refit_' if refit else '')+file+'.csv'),index=False)
KEY=['stream','seed','delay','pct','method']
if __name__=='__main__':
    run()
