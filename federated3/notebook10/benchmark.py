from factor import *
import time,platform,tracemalloc
def inputs(n,s):
    return [[(t*300+i%240,i%s,i,1,2,.6+(i%39)/100,1,.2,.5,.7,.2,1) for i in range(1000)] for t in range(n//1000)]
def run(n,s):
    data=inputs(n,s)
    tt=[];rt=[]
    for j in range(6):
        tick=time.perf_counter()
        groups,_=cluster(data,5)
        elapsed=time.perf_counter()-tick
        tick=time.perf_counter()
        evaluate(groups,{1:(0,1,1)},20)
        rank=time.perf_counter()-tick
        if j:tt.append(elapsed);rt.append(rank)
    peak=np.nan
    if s==3 or n==10000:
        tracemalloc.start()
        g,_=cluster(data,5);evaluate(g,{1:(0,1,1)},20)
        peak=tracemalloc.get_traced_memory()[1]/2**20
        tracemalloc.stop()
    return [n,s,n/np.median(tt),np.median(tt)*1000,np.quantile(tt,.95)*1000,np.median(rt)*1e6/n,peak]
if __name__=='__main__':
    rows=[]
    for n,s in [(1000,3),(10000,3),(10000,5),(10000,10),(10000,20),(100000,3)]:
        rows.append(run(n,s))
        print(rows[-1],flush=True)
    print(platform.platform(),platform.processor())
    pd.DataFrame(rows,columns='n sources alerts_sec corr_ms p95_ms rank_round_ms peak_MiB'.split()).to_csv(out/'benchmark.csv',index=False)
