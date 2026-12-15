from audit import *
import heapq
from collections import Counter
def simulate(seed,homogeneous=False):
    rng=np.random.default_rng(seed)
    a=[]; truth={};hist=[];ids=0
    # Delay by two rounds. Estimate quality only from historical alerts.
    for t in range(100):
        prev=hist[max(0,t-11):max(0,t-1)]
        err=np.mean(prev,axis=0) if prev else np.full(3,.25)
        perm=np.random.default_rng([seed,t,78]).permutation(err)
        actual=[]
        for s in range(3):
            q=[.85,.5,.15][s if t<50 else 2-s]
            if homogeneous:q=.5
            sq=[]
            for _ in range(5):
                ids+=1
                y=rng.random()<q
                critical=rng.integers(1,4)
                # Asset tier and independently sampled severity
                important=rng.random()<.4
                start=t*300+rng.integers(240)
                if y:truth[ids]=(start,important)
                key=(s,int(critical),int(rng.integers(4)),int(rng.integers(2)))
                base=rng.beta(5 if y else 4,2)
                for j in range(1+rng.poisson(4)):
                    score=.5+.5*np.clip(base+rng.normal(0,.05),0,1)
                    sq.append((score-y)**2)
                    a.append((start+int(rng.integers(60)),key,score,ids if y else 0,critical,err[s],perm[s]))
            actual.append(np.mean(sq))
        hist.append(actual)
    return sorted(a,key=lambda x:x[0]),truth,100
def replay(alerts,truth,rounds,policy,k=5,window=300,cost=0,lam=1,deadline=900,trace=None,fixed=False):
    heap=[];groups={};active={};seen={};index=0;dups=0;review=0;busy=None;merged=0;groupcount=0
    for turn in range(1,rounds+1):
        now=turn*300;changed=set()
        if fixed:active.clear()
        while index<len(alerts) and alerts[index][0]<=now:
            at,key,p,eid,tier,err,perm=alerts[index]
            gid=active.get(key) if policy>=2 else None
            if gid not in groups or at-groups[gid][0]>=window:
                gid=index;groupcount+=1
                if policy>=2:active[key]=gid
                groups[gid]=[at,-1,None,0,0,False,0,0]
            g=groups[gid];g[3]+=1
            if eid:
                if g[4] and g[4]!=eid:g[5]=True
                g[4]=eid
            if p>g[1]:
                g[1]=p;g[2]=eid;g[7]=index
                factor=1-lam*(perm if policy==6 else err) if policy>=5 else 1
                g[6]=-at if policy in (0,2) else p*(tier if policy>=4 else 1)*factor
                if policy in (0,2):g[6]=-g[0]
                changed.add(gid)
            if policy==7:
                g[6]=g[1]*np.log2(1+g[3])
                changed.add(gid)
            index+=1
        for gid in changed:heapq.heappush(heap,(-groups[gid][6],gid,groups[gid][7]))
        budget=k
        while budget>1e-8:
            if busy is None:
                while heap:
                    score,gid,lead=heapq.heappop(heap)
                    if gid in groups and groups[gid][7]==lead and groups[gid][6]==-score:break
                else:break
                g=groups.pop(gid);busy=(gid,g,1+cost*(g[3]-1))
            gid,g,left=busy
            if left>budget+1e-8:
                busy=(gid,g,left-budget);break
            budget-=left;busy=None;review+=1;merged+=g[5]
            e=g[2]
            if e:
                dups+=int(e in seen)
                seen.setdefault(e,now-truth[e][0])
            if trace is not None:trace.append((policy,k,turn,gid,g[7],g[3],g[6],e))
    high=[e for e in truth if truth[e][1]]
    hit=sum(v<=deadline for v in seen.values())
    return dict(policy=policy,k=k,window=window,cost=cost,lam=lam,alerts=index,candidates=groupcount,
        reviewed=review,backlog=groupcount-review,duplicates=dups,mixed=merged,found=len(seen),
        episodes=len(truth),important=len(high),hits=hit,coverage=hit/len(truth),
        priority=np.mean([seen.get(e,np.inf)<=deadline for e in high]) if high else np.nan,
        delay=np.median(list(seen.values()))/60 if seen else np.nan)
