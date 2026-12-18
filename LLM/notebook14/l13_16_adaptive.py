"""Matched recipient controls. Test labels only enter outcome accounting and oracle."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
from l13_15_certify import prepare,OUT,populations,fitted,history,draw_delta,upper
from l13_04_factorial import COST,SEEDS,reports
from l13_08_recipient import action,cell,metric

def hist(z):
    h=np.bincount(np.minimum((10*z).astype(int),9),minlength=10)+1e-6
    return h/h.sum()

def js(a,b):
    m=(a+b)/2
    return .5*(a@np.log(a/m)+b@np.log(b/m))

def features(q,v,w):
    return np.column_stack([q,(q+v)/(1+w),v,w])

def fit_controls(A,ids,models,sources,j,c,seed):
    b,use=history(A,seed,j,ids,models,sources)
    i=ids[j][2]
    x,y,h,k=[a[i] for a in A]
    r=np.random.default_rng(seed*100+j)
    r.random(len(np.unique(h)))
    q=models[j][1](x)
    v,w=reports(k,sources,j,r)[0]["full"]
    z=features(q,v,w)
    d=action(z[:,1],c)-action(q,c)
    choose=use&(d!=0)
    target=(d*np.where(y,4.5,-2.2*c)>0)
    gate=None
    if len(np.unique(target[choose]))==2:
        gate=LogisticRegression(max_iter=500).fit(z[choose],target[choose],
                     sample_weight=np.where(y[choose],4.5,2.2*c))
    stack=LogisticRegression(max_iter=500).fit(z[use],y[use])
    ref=hist(q[use])
    threshold=max(1e-6,1.25*np.quantile([js(hist(a),ref) for a in r.choice(q[~use],(200,1000))],.99))
    return b,stack,gate,ref,threshold

def cmi(q,s,y,r):
    # Discretized conditional MI in bits with within-score permutation reference.
    g=np.minimum(9,(q*10).astype(int))
    t=np.minimum(9,(s*10).astype(int))
    def estimate(v):
        a=np.bincount(20*g+2*v+y,minlength=200).reshape(10,10,2).astype(float)
        ratio=a*a.sum((1,2),keepdims=True)/np.maximum(1,a.sum(1,keepdims=True)*a.sum(2,keepdims=True))
        return (a*np.log2(np.maximum(1e-20,ratio))).sum()/len(y)
    order=np.argsort(g)
    starts=np.cumsum(np.bincount(g,minlength=10))
    parts=np.split(order,starts[:-1])
    null=[]
    for _ in range(20):
        v=t.copy()
        for ix in parts: v[ix]=r.permutation(v[ix])
        null.append(estimate(v))
    return estimate(t)-np.mean(null)

def run():
    OUT.mkdir(exist_ok=True)
    A,B,C,hr=prepare()
    rows,checks,time,mech=[],[],[],[]
    for seed in SEEDS:
        ids,models,sources=fitted(A,seed)
        blocks={}
        for j,c in enumerate(COST):
            b,stack,gate,ref,threshold=fit_controls(A,ids,models,sources,j,c,seed)
            for domain,(x,y,h,k),hour in populations(A,B,C,hr,ids,seed,j):
                if domain=="cert": continue
                r=np.random.default_rng(seed*1000+j*10+['cert','test','day','multi'].index(domain))
                p,q=[m(x) for m in models[j][:2]]
                e,count=reports(k,sources,j,r)
                v,w=e["full"]
                f=(q+v)/(1+w)
                z=features(q,v,w)
                cost=np.where(y==1,4.5,-2*c*np.where(r.random(len(y))<.05,3.,1.))
                # Each recipient gets a batch score histogram; no outcome information.
                shift=js(hist(q),ref)
                scale=min(1.,np.sqrt(threshold/max(shift,1e-12)))
                a=(q+scale*v)/(1+scale*w)
                accept=b[cell(q,f,c)]>0
                use=b[cell(q,a,c)]>0
                base=action(q,c)
                full=action(f,c)
                peer=[(j+t)%4 for t in (1,2,3)]
                mat=[np.where(sources[l][1][k]>=5,sources[l][0][k],np.nan) for l in peer]
                med=np.nanmedian(np.vstack([q,*mat]),axis=0)
                ok=w>0
                pred=stack.predict_proba(z)[:,1]
                learnt=gate.predict(z).astype(bool) if gate is not None else np.zeros(len(q),bool)
                policies={"F1":(q,~np.ones(len(q),bool)),"F3":(f,ok),"G0":(f,accept),
                    "hard":(f,accept&(shift<=threshold)),"adaptive":(a,use),
                    "median":(med,ok),"stack":(pred,ok),"learned":(f,learnt),
                    "oracle":(f,(full-base)*cost>0)}
                for name,(s,mask) in policies.items():
                    mask=mask&ok
                    d=(action(np.where(mask,s,q),c)-base)*cost
                    assert not np.any((d!=0)&~ok)
                    blocks.setdefault((domain,name),[]).append(draw_delta(d,r))
                    rows.append(dict(seed=seed,client=j,domain=domain,policy=name,
                         available=ok.mean(),accept=mask.mean(),abstain=(ok&~mask).sum()/max(1,ok.sum()),
                         change=1000*(d!=0).mean(),good=1000*(d>0).mean(),bad=1000*(d<0).mean(),
                         gain=1000*d.mean(),scale=scale,shift=shift))
                    if hour is not None and name in ("F3","G0","adaptive"):
                        for t in np.unique(hour):
                            m=hour==t
                            time.append(dict(seed=seed,client=j,policy=name,hour=t,n=m.sum(),
                                gain=d[m].sum(),attacks=y[m].sum(),changes=(d[m]!=0).sum()))
                for model,z0 in [('local',p),('fed',q)]:
                    z1=(z0+v)/(1+w)
                    delta=action(z1,c)-action(z0,c)
                    g=delta*cost
                    m=metric(y,z0)
                    n=metric(y,z1)
                    mech.append(dict(seed=seed,client=j,domain=domain,model=model,
                        auc=m["AUC"],brier=m["Brier"],ece=m["ECE"],fused_bs=n["Brier"],fused_ece=n["ECE"],
                        cmi=cmi(z0[ok],(v[ok]/w[ok]),y[ok],r),
                        toward=1000*g[delta>0].sum()/len(y),away=1000*g[delta<0].sum()/len(y),
                        gain=1000*g.mean()))
        for (dom,name),a in blocks.items():
            harm=-np.min(a,axis=0)
            k=(harm>25).sum()
            checks.append(dict(seed=seed,domain=dom,policy=name,upper=upper(k,len(harm)),
                cvar=np.sort(harm)[-100:].mean(),active=np.any(np.array(a)!=0),rate=k/len(harm)))
        print(seed,flush=True)
    for file,data in [('policies',rows),('risk',checks),('mechanism',mech),('hour',time)]:
        pd.DataFrame(data).to_csv(OUT/(file+".csv"),index=False)
if __name__=="__main__":
    with threadpool_limits(limits=1): run()
