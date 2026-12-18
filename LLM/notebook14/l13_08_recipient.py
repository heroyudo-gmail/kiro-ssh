"""Recipient-specific validation, exact cost replay and conditional risk checks."""
import numpy as np
import pandas as pd
from itertools import permutations
from scipy.stats import beta
from sklearn.metrics import roc_auc_score,average_precision_score,matthews_corrcoef,f1_score
from threadpoolctl import threadpool_limits
from l13_07_models import OUT,CACHE,arrays,split
from l13_04_factorial import calibrate,ledger,reports,evaluate,COST,SEEDS,HERE

def action(p,c):
    return (.5*p+2.2*c*(1-p)<5*p).astype(int)

def metric(y,p):
    g=np.minimum(9,(p*10).astype(int))
    return dict(F1=f1_score(y,p>=.5),MCC=matthews_corrcoef(y,p>=.5),
        AUC=roc_auc_score(y,p),AP=average_precision_score(y,p),
        ECE=np.abs(np.bincount(g,weights=p-y)).sum()/len(p),Brier=np.mean((p-y)**2))

def cell(q,s,c):
    # Direction of the change and near/far from recipient's decision threshold.
    return 2*action(s,c)+(np.abs(q-2.2*c/(4.5+2.2*c))>.1)

def learn(q,s,c,y,h):
    diff=action(s,c)-action(q,c)
    delta=diff*np.where(y==1,4.5,-2.2*c)
    lower=np.full(4,-np.inf)
    for b in range(4):
        m=(cell(q,s,c)==b)&(diff!=0)
        u,idx=np.unique(h[m],return_inverse=True)
        if len(u)<20:
            continue
        v=delta[m]
        z=np.bincount(idx,weights=v-v.mean())
        lower[b]=v.mean()-1.645*np.linalg.norm(z)/len(v)*np.sqrt(len(u)/(len(u)-1))
    return lower

def trial(seed,A,B,rows,det,perms,risks,weights=None):
    X,Y,H,K=A
    rng,ids=split(A,seed)
    full=weights is None
    if full:
        weights=np.load(CACHE/f"weights{seed}.npz")
    sources,models=[],[]
    for j,(_,ca,h,_) in enumerate(ids):
        params=[weights["local"][j],weights["fed"][j]]
        if full:
            params.append(weights["central"])
        m=[calibrate(X[ca],Y[ca],w) for w in params]
        models.append(m)
        prob=m[0](X[h])
        sources.append((*ledger(K[h],prob),max(.05,1-4*np.mean((prob-Y[h])**2))))
    bounds={}
    for domain,data in [("validation",A),("UNSW",A),("CIC",B)]:
        benefits={}
        for j,c in enumerate(COST):
            aux=np.random.default_rng(100*seed+j)
            if domain=="validation":
                i=ids[j][2]
                distinct,ix=np.unique(H[i],return_inverse=True)
                fit=(aux.random(len(distinct))<.5)[ix]
                r=aux
            else:
                i=ids[j][3] if domain=="UNSW" else rng.choice(len(B[1]),10000,replace=False)
                r=rng
            x,y,h,k=[a[i] for a in data]
            p,q=[m(x) for m in models[j][:2]]
            e,count=reports(k,sources,j,r)
            v,w=e["full"]
            s=(q+v)/(1+w)
            delays=(np.where(r.random(len(y))<.05,3.,1.),np.where(r.random(len(y))<.2,15.,5.))
            if domain=="validation":
                bounds[j]=learn(q[fit],s[fit],c,y[fit],h[fit])
            scores={"F1":q,"F3":s}
            for name,margin in [("mean_gate",0.),("strict",.5)]:
                scores[name]=np.where(bounds[j][cell(q,s,c)]>margin,s,q)
            if domain!="validation":
                scores.update(F0=p,F2=(p+v)/(1+w))
            if domain!="validation" and full:
                t=models[j][2](x)
                scores.update(central=t,central_share=(t+v)/(1+w))
                for name,z in [("local",p),("fed",q),("central",t)]:
                    det.append(dict(seed=seed,client=j,domain=domain,model=name,**metric(y,z)))
                for cost in COST:
                    losses={n:evaluate(y,scores[n],cost,delays)["loss"] for n in ("F0","F1","F2","F3")}
                    perms.append(dict(seed=seed,domain=domain,client=j,cost=cost,**losses))
            use=~fit if domain=="validation" else np.ones(len(y),bool)
            d=tuple(z[use] for z in delays)
            label=y[use]
            ref=action(q[use],c)
            draw=np.random.default_rng(900000+seed*10+j+1000000*["validation","UNSW","CIC"].index(domain))
            samples=draw.integers(len(label),size=(200,1000))
            for name,z in scores.items():
                z=z[use]
                diff=action(z,c)-ref
                benefit=diff*np.where(label==1,4.5,-2*c*d[0])
                if name in ("F1","F3","mean_gate","strict"):
                    benefits.setdefault(name,[]).append(benefit[samples].sum(1))
                out=evaluate(label,z,c,d)
                rows.append(dict(seed=seed,domain=domain,client=j,policy=name,n=len(z),
                         change=1000*np.mean(diff!=0),gain=1000*benefit.mean(),**out))
        for name,a in benefits.items():
            harm=-np.min(a,axis=0)
            for eps in (0,10,25,50):
                k=int((harm>eps).sum())
                risks.append(dict(seed=seed,domain=domain,policy=name,eps=eps,
                    violations=k,upper=beta.ppf(.95,k+1,200-k) if k<200 else 1.,
                    cvar=np.sort(harm)[-10:].mean(),gain=np.mean(a)))

def summarize(rows,det,perms,risks):
    df=pd.DataFrame(rows)
    ref=pd.read_csv(HERE/"out_l13_04/outcomes.csv").query("mode=='shift' and profile=='varied'")
    ix=["seed","domain","client","policy"]
    x=df[df.policy.isin(["F0","F1","F2","F3"]) & (df.domain!="validation")].set_index(ix).sort_index()
    np.testing.assert_allclose(x.loss,ref.set_index(ix).loc[x.index,"loss"],atol=1e-8)
    np.testing.assert_allclose(df.gain,df.groupby(ix[:-1]).loss.transform("first")-df.loss,atol=1e-8)
    df.to_csv(OUT/"policies.csv",index=False)
    pd.DataFrame(det).to_csv(OUT/"metrics.csv",index=False)
    costs=pd.DataFrame(perms)
    costs.to_csv(OUT/"cost_cells.csv",index=False)
    cp=[]
    for i,order in enumerate(permutations(COST)):
        a=costs[costs.cost==costs.client.map(dict(enumerate(order)))].copy()
        assert len(a)==160
        a["joint"]=a.F0-a.F3
        a["interaction"]=a.F1-a.F3-a.F0+a.F2
        for domain,b in a.groupby("domain"):
            cp.append(dict(profile=i,domain=domain,order=str(order),joint=b.joint.mean(),
                interaction=b.interaction.mean(),**dict(zip("ABCD",b.groupby("client").joint.mean()))))
    pd.DataFrame(cp).to_csv(OUT/"permutations.csv",index=False)
    risk=pd.DataFrame(risks)
    risk.to_csv(OUT/"risk.csv",index=False)
    m=df.groupby(["seed","domain","policy"])[["change","gain","minutes","loss","unresolved"]].mean().reset_index()
    merged=risk.rename(columns={"gain":"batch_gain"}).merge(m)
    valid=merged.query("domain=='validation' and upper<=.05 and gain>=0").sort_values(
        ["change","gain","policy"],ascending=[False,False,True])
    chosen=valid.drop_duplicates(["seed","eps"])[["seed","eps","policy"]]
    assert len(chosen)==80
    final=merged.merge(chosen,on=["seed","eps","policy"])
    assert len(final)==240
    final.to_csv(OUT/"frozen.csv",index=False)
    print(final.query("eps==25").groupby(["domain","policy"])[["upper","change","gain","cvar"]].mean())
    print("Original loss replay and paired checks passed.")

if __name__=="__main__":
    with threadpool_limits(limits=1):
        A,B=arrays("A"),arrays("B")
        tables=[[],[],[],[]]
        for seed in SEEDS:
            trial(seed,A,B,*tables)
            print(seed,flush=True)
        summarize(*tables)
