from audit import *
from math import log2,ceil
from collections import defaultdict,Counter
import heapq as hp
# candidate = first arrival, maximum score, count, lead episode, tier, error, prevalence, precision, permuted error
def evaluate(batches,truth,pol,c=.1,k=5,completed=None):
    seen=set();on={};lag=[];used=0;reviews=0;dups=0;opened=0;busy=None;urgency={}
    queues=defaultdict(list);best={};ndcg=[];top=[];archived=0
    for t,batch in enumerate(batches,1):
        # order references using release time, never the incident label except oracle
        now=t*300
        fresh=[]
        for at,p,n,e,a,err,prev,prec,perm in batch:
            if pol==13:
                if not e or e in best:continue
                best[e]=1
            opened+=1
            cost=10 if pol==13 else 10+round(10*c)*(n-1)
            intensity=p*log2(1+n);r=intensity*a*(1-err)*10/cost
            score={0:-at,1:p,2:-at,3:p,4:a*p,5:a*p*(1-err),6:a*p*(1-perm),7:intensity,
                8:p*10/cost,9:intensity*10/cost,10:r,11:r-.1*t,12:r,14:a*p*prev,15:a*p*prec,
                16:a*p*prev*(1-err),17:a*p*prec*(1-err),
                18:a*p*10/cost,19:p*(1-err)*10/cost,20:a*p*(1-err)*10/cost,
                21:intensity*a*10/cost,22:intensity*(1-err)*10/cost,
                23:-(at+900),24:p*10/cost,25:p*10/cost}.get(pol,0)
            if pol==13:
                score=-truth[e][0]
                if now>truth[e][0]+900:opened-=1;continue
            if pol in [24,25]:urgency[opened]=score
            if pol!=13:fresh.append((-score,at,opened,e))
            if pol==12 and cost>10*k:continue
            hp.heappush(queues[cost if pol==12 else 0],(-score,at,opened,cost,e))
        if fresh:
            top.append(len({e for _,_,_,e in sorted(fresh)[:k] if e})/k)
            values={e:truth[e][1] for _,_,_,e in fresh if e}
            ideal=sum(v/log2(i+2) for i,v in enumerate(sorted(values.values(),reverse=True)[:k]))
            if ideal:
                ndcg.append(sum(values.pop(e,0)/log2(i+2) for i,(_,_,_,e) in enumerate(sorted(fresh)[:k]))/ideal)
        if pol in [24,25]:
            updated=[]
            for _,at,index,left,e in queues[0]:
                deadline=at+900
                if pol==25 and now>deadline:
                    archived+=1;continue
                priority=urgency[index]*(1+min(1,(now-at)/900)) if now<=deadline else 0
                updated.append((-priority,at,index,left,e))
            queues[0]=updated;hp.heapify(queues[0])
        budget=k*10;rank=0
        while budget:
            if busy is None:
                if pol==12:
                    feasible=[d for d,q in queues.items() if d<=budget and q]
                    if not feasible:break
                    q=queues[min(feasible,key=lambda d:queues[d][0])]
                else:q=queues[0]
                if not q:break
                _,at,selected,left,e=hp.heappop(q)
                if pol==13 and now>truth[e][0]+900:opened-=1;continue
            else:left,e=busy
            spend=min(left,budget);used+=spend;budget-=spend
            left-=spend;busy=(left,e) if left else None
            if left:break
            reviews+=1;rank+=1
            if completed is not None:completed.append((selected-1,t-1))
            if not e:continue
            if e in seen:dups+=1;continue
            seen.add(e);wait=now-truth[e][0];lag.append(wait)
            assert wait>=0
            if wait<=900:on[e]=truth[e][1]
    nt=len(truth);w=sum(v[1] for v in truth.values());crit=sum(v[2]==3 for v in truth.values())
    return dict(policy=pol,cost=c,episodes=nt,hit=len(on),coverage=len(on)/nt,miss=1-len(on)/nt,
        weighted=sum(on.values())/w,critical=sum(truth[e][2]==3 for e in on)/crit if crit else np.nan,
        archived=archived,precision=len(on)/reviews if reviews else 0,backlog=opened-reviews-archived,duprate=dups/reviews if reviews else 0,
        top5=np.mean(top) if top else np.nan,ndcg=np.mean(ndcg) if ndcg else np.nan,delay=np.median(lag)/60 if lag else np.nan,unit=used/10/len(on) if on else np.nan,reviews=reviews)
def transfer():
    z=pd.read_pickle(out/'external.pkl').sort_values('start')
    key=['peer','asset','family']
    y=z[z.y].copy()
    y['cut']=y.groupby(key).start.diff().gt(1800)
    y['segment']=y.groupby(key).cut.cumsum()
    y['eid']=y.groupby(key+['segment']).ngroup()+1
    z['eid']=y.eid.reindex(z.index,fill_value=0)
    origin=z.start.min()//300*300
    truth={e:(at-origin,1,1) for e,at in y.groupby('eid').start.min().items()}
    a=z[z.p>=.7].sort_values('at',kind='stable').copy()
    a['t']=np.maximum(1,np.ceil((a['at']-origin)/300)).astype(int)
    N=int(np.ceil((z['at'].max()-origin)/300))
    def pack(df):
        rows=[[] for _ in range(N)]
        for t,at,p,n,e in df[['t','at','p','n','eid']].itertuples(index=False,name=None):
            rows[t-1].append((at-origin,p,n,e,1,0,.5,.5,0))
        return rows
    a['n']=1
    raw=pack(a)
    g=a.groupby(['t','asset','peer','port','Protocol'],sort=False)
    b=a.loc[g.p.idxmax()].copy()
    b['n']=g.size().values;b['at']=g['at'].min().values
    grouped=pack(b)
    print(len(z),z.y.sum(),len(a),a.y.sum(),len(b),len(truth),a.loc[a.y,'eid'].nunique(),N)
    res=[]
    for c in [0,.1,.5,1]:
        for p in range(14):
            res.append(evaluate(raw if p<2 else grouped,truth,p,c))
    df=pd.DataFrame(res)
    df['gap']=df.groupby('cost').coverage.transform('max')-df.coverage
    assert (df[df.policy==13].gap==0).all()
    df.to_csv(out/'transfer.csv',index=False)
    print(df.pivot(index='policy',columns='cost',values='hit'))
    z.assign(alarm=z.p>=.7).groupby(['file','family']).agg(rows=('p','size'),alerts=('alarm','sum')).to_csv(out/'families.csv')
if __name__=='__main__':transfer()
