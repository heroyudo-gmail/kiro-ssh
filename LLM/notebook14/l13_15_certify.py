"""Post-selection checks on disjoint fingerprints. Offline only."""
from pathlib import Path
import json,hashlib,platform
import numpy as np
import pandas as pd
from scipy.stats import beta
from threadpoolctl import threadpool_limits
from l13_04_factorial import FILES,SEEDS,HERE,COST,calibrate,ledger,reports
from l13_07_models import OUT as OLD,CACHE,arrays,split
from l13_08_recipient import action,learn,cell
from l13_12_frontier_multiday import CIC_MULTI_PATH,load_cic_multiday

OUT=HERE/"out_l13_15"
def prepare():
    A,B=arrays('A'),arrays('B')
    C,_=load_cic_multiday(A[2])
    d=pd.read_csv(FILES[2],usecols=[2,3,4,5,6,7])
    d=d[d['Flow Duration']>=0]
    h=pd.util.hash_pandas_object(pd.DataFrame(d.iloc[:,1:].to_numpy(np.int64)),index=False).to_numpy()
    ok=~np.isin(h,A[2])
    np.testing.assert_array_equal(h[ok],B[2])
    dt=d.Timestamp.to_numpy()[ok]
    hr=np.array([int(v[11:13]) if v.startswith('14/02/2018 ') else -1 for v in dt])
    return A,B,C,hr

def fitted(A,seed):
    X,Y,H,K=A
    rng,ids=split(A,seed)
    w=np.load(CACHE/f"weights{seed}.npz")
    models,sources=[],[]
    for j,(_,ca,h,_) in enumerate(ids):
        m=[calibrate(X[ca],Y[ca],w[name][j]) for name in ["local","fed"]]
        models.append(m)
        p=m[0](X[h])
        sources.append((*ledger(K[h],p),max(.05,1-4*np.mean((p-Y[h])**2))))
    return ids,models,sources

def history(A,seed,j,ids,models,sources):
    i=ids[j][2]
    x,y,h,k=[a[i] for a in A]
    rng=np.random.default_rng(100*seed+j)
    distinct,ix=np.unique(h,return_inverse=True)
    fit=(rng.random(len(distinct))<.5)[ix]
    q=models[j][1](x)
    e,_=reports(k,sources,j,rng)
    v,w=e["full"]
    s=(q+v)/(1+w)
    return learn(q[fit],s[fit],COST[j],y[fit],h[fit]),fit

def populations(A,B,C,hr,ids,seed,j):
    i=ids[j][3]
    # One common hash predicate across recipients so overlaps stay on one side.
    mask=(A[2][i]%2)==0
    for name,t in [('cert',i[mask]),('test',i[~mask])]:
        yield name,tuple(z[t] for z in A),None
    rng=np.random.default_rng(seed*100+60+j)
    for name,data in [('day',B),('multi',C)]:
        i=rng.choice(len(data[1]),10000,replace=False)
        yield name,tuple(z[i] for z in data),hr[i] if name=='day' else None

def draw_delta(d,rng,n=2000):
    # Exact multinomial representation of iid resampling from fixed paired deltas.
    vals,counts=np.unique(d,return_counts=True)
    return rng.multinomial(1000,counts/len(d),size=n)@vals

def upper(k,n,delta=.025):
    return 1. if k==n else beta.ppf(1-delta,k+1,n-k)

def run():
    OUT.mkdir(exist_ok=True)
    A,B,C,hr=prepare()
    frozen=pd.read_csv(OLD/"frozen.csv").query("domain=='validation'").set_index(["seed","eps"])
    rows=[]
    for seed in SEEDS:
        ids,models,sources=fitted(A,seed)
        blocks={}
        for j,c in enumerate(COST):
            b,_=history(A,seed,j,ids,models,sources)
            for domain,(x,y,h,k),_ in populations(A,B,C,hr,ids,seed,j):
                rng=np.random.default_rng(seed*1000+10*j+['cert','test','day','multi'].index(domain))
                q=models[j][1](x)
                e,_=reports(k,sources,j,rng)
                v,w=e["full"]
                s=(q+v)/(1+w)
                cost=np.where(y==1,4.5,-2*c*np.where(rng.random(len(y))<.05,3.,1.))
                effect=(action(s,c)-action(q,c))*cost
                for pol,margin in [('F1',np.inf),('F3',None),('mean_gate',0.),('strict',.5)]:
                    d=effect if margin is None else effect*(b[cell(q,s,c)]>margin)
                    blocks.setdefault((domain,pol),[]).append((draw_delta(d,rng),d.mean()*1000,
                        1000*d.var(),1000*(d!=0).mean()))
        for eps in [0,10,25,50]:
            pol=frozen.loc[(seed,eps),"policy"]
            for domain in ['cert','test','day','multi']:
                delta,gain,var,change=zip(*blocks[domain,pol])
                for n in [200,1000,2000]:
                    samples=np.array(delta)[:,:n]
                    harm=-samples.min(0)
                    k=int((harm>eps).sum())
                    lcb=samples.mean()-np.sqrt(39*sum(var)/(16*n))
                    rows.append(dict(seed=seed,domain=domain,eps=eps,n=n,policy=pol,
                        change=np.mean(change),gain=np.mean(gain),lcb=lcb,violations=k,
                        rate=k/n,upper=upper(k,n),cvar=np.sort(harm)[-n//20:].mean()))
    df=pd.DataFrame(rows)
    assert len(df)==960 and df.groupby(["seed","eps"]).policy.nunique().max()==1
    assert (df[df.policy=='F1'][["gain","change","cvar","lcb"]]==0).all().all()
    df.to_csv(OUT/"checks.csv",index=False)
    tables=[]
    for alpha in [.01,.05,.10]:
        d=df.copy()
        d["pass_both"]=(d.upper<=alpha)&(d.lcb>=0)&(d.change>0)
        cert=d[d.domain=='cert'][["seed","eps","n","pass_both"]].rename(columns={"pass_both":"enabled"})
        d=d.merge(cert)
        d["active"]=d.enabled & (d.change>0)
        d["pass_risk"]=d.active & (d.upper<=alpha)
        d["pass_joint"]=d.enabled & d.pass_both
        for col in ["gain","cvar","change","rate"]:
            d[col]*=d.enabled
        tables.append(d.groupby(["domain","eps","n"]).agg(dict(enabled="sum",active="sum",
            pass_risk="sum",pass_joint="sum",gain="mean",cvar="mean",change="mean",rate="mean")).reset_index().assign(alpha=alpha))
    tab=pd.concat(tables)
    tab.to_csv(OUT/"certification.csv",index=False)
    print(tab.query("eps==25 and alpha==.05").round(4).to_string(index=False))
    print(pd.Series(hr).value_counts())
    import sklearn,scipy,xgboost
    hashes={}
    for f in [*FILES,CIC_MULTI_PATH]:
        with f.open("rb") as fh: hashes[f.name]=hashlib.file_digest(fh,"sha256").hexdigest()
    info=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,
        sklearn=sklearn.__version__,scipy=scipy.__version__,xgboost=xgboost.__version__,files=hashes)
    (OUT/"audit.json").write_text(json.dumps(info,indent=2))
if __name__=="__main__":
    with threadpool_limits(limits=1):
        run()
