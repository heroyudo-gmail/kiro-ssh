from real import *
if __name__=='__main__':
    res=[]
    for interval in [0,600]:
        args=original(interval)
        tr=[]
        for k,window,cost in [(1,300,0),(2,300,0),(5,300,0),(10,300,0),(5,60,0),(5,900,0),(5,300,.1),(5,300,.5),(5,300,1)]:
            r=replay(*args,7,k,window,cost,trace=tr if k==5 and window==300 and cost==0 else None)
            res.append(dict(interval=interval,**r))
            print(interval,k,window,cost,r['hits'],r['found'],r['duplicates'],r['mixed'],flush=True)
        pd.DataFrame(tr,columns='policy k turn gid lead size score eid'.split()).to_csv(out/f'trace7_{interval}.csv',index=False)
        del args
    pd.DataFrame(res).to_csv(out/'extra.csv',index=False)
