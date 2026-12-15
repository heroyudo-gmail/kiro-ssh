from queue10 import *
def original(interval=0):
    x=pd.read_pickle(out/'events.pkl')
    y=x[x.y==1].sort_values('time').copy()
    y['episode']=y.groupby('peer').time.diff().gt(1800).groupby(y.peer).cumsum() if not interval else y.time//interval
    y['eid']=y.groupby(['peer','episode']).ngroup()+1
    x['eid']=y.eid.reindex(x.index,fill_value=0)
    truth={e:(t-28800,False) for e,t in y.groupby('eid').time.min().items()}
    v=pd.read_csv(out/'validation.csv')
    h=v.loc[v.fpr<=.002,'threshold'].min()
    b=x[x.p>=h]
    print('episodes',len(truth),'visible',b.eid.nunique()-1,'threshold',h,'last',b.arrival.max(),flush=True)
    a=[(int(t)-28800,(d,s,port,proto),p,e,1,0,0) for t,d,s,port,proto,p,e in b[['arrival','asset','peer','port','proto','p','eid']].itertuples(index=False,name=None)]
    return a,truth,int(np.ceil(a[-1][0]/300))
if __name__=='__main__':
    res=[];trace=[]
    for interval in [0,600]:
        args=original(interval)
        for k in ([5,1,2,10] if not interval else [5]):
            for policy in range(4):
                r=replay(*args,policy,k,trace=trace if interval==0 else None)
                assert r['reviewed']<=args[2]*k and r['alerts']==len(args[0])
                res.append(dict(interval=interval,**r))
                print(interval,k,policy,r['hits'],r['found'],r['candidates'],flush=True)
        if not interval:
            for window,cost in [(60,0),(900,0),(300,.1),(300,.5),(300,1)]:
                for policy in (2,3):res.append(dict(interval=0,**replay(*args,policy,5,window,cost)))
        del args
    pd.DataFrame(res).to_csv(out/'real.csv',index=False)
    pd.DataFrame(trace,columns='policy k turn gid lead size score eid'.split()).to_csv(out/'trace.csv',index=False)
