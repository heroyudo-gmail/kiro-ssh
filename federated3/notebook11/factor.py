from ranking import *
from itertools import combinations
def generate(seed,sc,asset=1,obs=None):
    rng=np.random.default_rng(5000+seed)
    # Same random variates for paired scenarios; one event can reach two sources.
    truth={};history=[];batches=[]
    shape=(60,24)
    tier=rng.integers(1,4,shape);primary=rng.integers(0,3,shape)
    u=rng.random(shape);severity=rng.random(shape)
    paired=rng.random(shape)<.45
    noise=rng.normal(size=shape+(2,));times=rng.integers(1,255,shape)
    peer=rng.integers(0,6,shape);service=rng.integers(0,3,shape)
    count=1+rng.poisson(2,size=shape+(2,))
    perturb=rng.random(shape+(2,))<.12
    jitter=rng.normal(size=shape+(2,12))*.035
    for t in range(60):
        past=history[max(0,t-11):max(0,t-1)]
        stats=np.sum(past,axis=0) if past else np.zeros((3,5))
        hist=[((sq+.5)/(n+2),(pos+1)/(n+2),(tp+1)/(alerts+2)) for n,pos,alerts,tp,sq in stats]
        perm=np.random.default_rng([seed,t,800]).permutation(3)
        current=np.zeros((3,5));batch=[]
        varying=sc in (1,3,5,6)
        pi=[.8,.5,.2] if varying else [.5]*3
        d=[2.8,1.5,.35] if sc in (2,3,6) else [1.5]*3
        if t>=30 and sc in (5,6):pi=pi[::-1]
        if t>=30 and sc==6:d=d[::-1]
        for i in range(24):
            eid=1+t*24+i;s=primary[t,i];level=tier[t,i]
            observed=4-level if asset==2 else level
            y=int(u[t,i]<pi[s]);at=300*t+times[t,i]
            severe=severity[t,i]<([.1,.4,.7][level-1] if asset else .4)
            if y:truth[eid]=(at,3 if severe else 1,level)
            for j in range(1+int(paired[t,i])):
                sensor=(s+j)%3
                discr=d[sensor]
                logit=discr*(noise[t,i,j]+(y-.5)*discr)
                if sc==4 and t>=30:logit+=[3,0,-3][sensor]
                p=1/(1+np.exp(-logit))
                if obs is not None:obs.append((t,sensor,p,y,eid))
                current[sensor]+=[1,y,p>=.5,y*(p>=.5),(p-y)**2]
                if p<.5:continue
                b=int((service[t,i]+perturb[t,i,j])%3)
                for h in range(min(count[t,i,j],12)):
                    score=max(.5,min(1,p+jitter[t,i,j,h]))
                    entity=2*(level-1)+(i%2)
                    batch.append((int(at+h+j),sensor,int(entity),int(peer[t,i]),b,score,eid if y else 0,*hist[sensor],hist[perm[sensor]][0],int(observed)))
                    if obs is not None:batch[-1]+= (len(obs)-1,)
        batches.append(sorted(batch,key=lambda v:v[0]));history.append(current)
    return batches,truth
def cluster(data,mode,leads=None):
    rows=[];pairs=Counter();size=Counter();part=Counter();multi=0;mix=0;ng=0;linked=0
    for t,batch in enumerate(data):
        groups=defaultdict(list)
        for j,row in enumerate(batch):
            at,s,a,b,h=row[:5]
            key={0:j,1:(s,a,b,h),2:(s,at//60),3:(s,a,b),5:(a,b,h)}[mode]
            if mode==3:
                # anchor match on entity with tolerance for service differences
                key=(s,a,b,h,len(groups))
                # first-fit temporal similarity against all anchors with the same asset and peer
                key=next((k for k in groups if k[:3]==(s,a,b) and at-groups[k][0][0]<=30),key)
            groups[key].append(row)
        bucket=[]
        for g in groups.values():
            ng+=1
            lead=max(g,key=lambda x:x[5])
            if leads is not None:
                leads.append((t,lead[1],lead[-1]))
                lead=lead[:-1]
            ids=[v[6] for v in g if v[6]]
            mix+=len(set(ids))>1;multi+=len(set(v[1] for v in g))>1
            for eid in set(ids):part[eid]+=1
            for eid in ids:size[eid]+=1;pairs[ng,eid]+=1
            linked+=len(ids)*(len(ids)-1)//2
            bucket.append((g[0][0],lead[5],len(g),lead[6],lead[-1],*lead[7:-1]))
        rows.append(bucket)
    def choose(c):return sum(n*(n-1)//2 for n in c.values())
    pr=choose(pairs)/linked if linked else np.nan;re=choose(pairs)/choose(size)
    return rows,dict(pairP=pr,pairR=re,f1=2*pr*re/(pr+re) if re else 0,
        merge=mix/ng,fragment=sum(n>1 for n in part.values())/len(part),multi=multi/ng,visible=len(part))
def one(seed):
    results=[]
    for sc,asset in [(i,1) for i in range(7)]+[(2,0),(2,2)]:
        data,truth=generate(seed,sc,asset)
        for mode in ([0,1,2,3,5] if sc==2 and asset==1 else [5]):
            b,q=cluster(data,mode)
            for c in ([0,.1,.5,1] if sc==2 and asset==1 and mode==5 else [.1]):
                for p in ([3,5] if mode!=5 else [3,4,5,6,7,8,9,10,11,12,13,14,15,16,17]):
                    r=evaluate(b,truth,p,c)
                    results.append(dict(seed=seed,sc=sc,asset=asset,mode=mode,**q,**r))
    return results
if __name__=='__main__':
    allrows=[]
    for seed in range(30):
        allrows.extend(one(seed))
        if seed%5==0:print(seed,flush=True)
    pd.DataFrame(allrows).to_csv(out/'factor.csv',index=False)
