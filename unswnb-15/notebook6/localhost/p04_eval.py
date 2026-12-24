"""Join test labels only after all rankings have been frozen."""
from p03_fit import SCEN,OUT,SEEDS,CACHE,DATA,np,pd
from sklearn.metrics import matthews_corrcoef

def ratio(x,n):return x/n if n else np.nan
def save(rows,file):pd.DataFrame(rows).to_csv(OUT/(file+'.csv'),index=False)
def evaluate():
    assert all((CACHE/f'{s}_{seed}.npz').exists() for s in SCEN.values() for seed in SEEDS)
    rows=[];cal=[];reli=[];nat=[];high=[];paired=[];cost=[];curves=[];audit=[]
    for (src,tgt),s in SCEN.items():
        with np.load(DATA/f'{tgt}test.npz') as t:y=t['y'].astype(bool);ids=t['ids']
        n=len(y)
        for seed in SEEDS:
            key=dict(s=s,seed=seed)
            with np.load(CACHE/f'{s}_{seed}.npz') as d:
                assert np.array_equal(ids,d['ids'])
                p,q,u,ranks,pi,ts=[d[k] for k in ['p','q','u','ranks','pi','thresholds']]
                audit.append(dict(**key,n=n,attacks=y.sum(),meta_errors=int(d['n_errors'])))
            h=p>=.5;fn=y&~h;fp=~y&h;err=h!=y
            for name,v,tau in zip(['raw','Platt','isotonic'],[p,q,u],ts):
                bins=np.minimum((v*10).astype(int),9)
                ece=0
                for b in np.unique(bins):
                    z=bins==b
                    obs=y[z].mean();avg=v[z].mean()
                    ece+=z.mean()*abs(obs-avg)
                    reli.append(dict(**key,model=name,bin=b,n=z.sum(),pred=avg,obs=obs))
                cal.append(dict(**key,model=name,brier=((v-y)**2).mean(),ece=ece,tau=tau,
                                mcc=matthews_corrcoef(y,v>=tau),tuned_risk=((v>=tau)!=y).mean(),raw_mcc=matthews_corrcoef(y,h)))
            sets=pi>.1
            size=sets.sum(1);auto=size==1
            assert np.array_equal(sets[auto,1],h[auto])
            a=ranks[1]<n//10;b=ranks[9]<n//10
            nat.append(dict(**key,coverage=sets[np.arange(n),y.astype(int)].mean(),empty=(size==0).mean(),
                            double=(size==2).mean(),automatic=auto.mean(),risk=ratio(err[auto].sum(),auto.sum()),jaccard=(a&b).sum()/(a|b).sum()))
            for j,rank in enumerate(ranks):
                if rank.min()<0:
                    assert j in range(5,9) and src==18 and seed==42
                    continue
                k='P'+str(j)
                curve=np.cumsum(err[np.argsort(rank)[::-1]])/np.arange(1,n+1)
                for pct in range(1,101):
                    curves.append(dict(**key,policy=k,pct=pct,risk=curve[round(n*pct/100)-1]))
                for budget in [0,5,10,15,20,30]:
                    defer=rank<n*budget//100
                    keep=~defer
                    fpa=(fp&keep).sum();fna=(fn&keep).sum()
                    risk=(fpa+fna)/keep.sum()
                    assert risk==curve[keep.sum()-1] and defer.sum()==n*budget//100
                    common=dict(**key,policy=k,budget=budget)
                    rows.append(dict(**common,coverage=keep.mean(),risk=risk,aurc=curve.mean(),fp=fpa,fn=fna,
                                    fnr=fna/y.sum(),fpr=fpa/(~y).sum(),capFN=ratio(fn.sum()-fna,fn.sum()),
                                    capFP=ratio(fp.sum()-fpa,fp.sum()),correct_deferred=ratio((defer&~err).sum(),defer.sum())))
                    for r in [1,5,10,20]:
                        for c in [0,.1,.5,1]:
                            cost.append(dict(**common,r=r,c=c,J=(fpa+r*fna+c*defer.sum())/n))
                    if budget!=10:continue
                    for t in [.90,.95,.99]:
                        for label,g in [('FN',fn&(p<=round(1-t,4))),('FP',fp&(p>=t))]:
                            high.append(dict(**common,t=t,error=label,total=g.sum(),captured=(g&defer).sum(),
                                            missed=(g&keep).sum(),share=ratio((g&defer).sum(),g.sum())))
            if ranks[8].min()>=0:
                a=ranks[8]<n//10;b=ranks[6]<n//10
                for label,g in [('FN',fn&(p<=.05)),('FP',fp&(p>=.95))]:
                    paired.append(dict(**key,error=label,only8=(a&~b&g).sum(),only6=(~a&b&g).sum(),
                                       both=(a&b&g).sum(),neither=(~a&~b&g).sum()))
    for data,name in [(rows,'metrics'),(cal,'calibration'),(reli,'bins'),(nat,'conformal'),(high,'high_confidence'),
                      (paired,'overlap'),(cost,'cost'),(curves,'curves'),(audit,'audit')]:save(data,name)
    df=pd.DataFrame(rows)
    print(df.query('budget==10').pivot_table(index='s',columns='policy',values='risk').round(4).to_string())
if __name__=='__main__':evaluate()
