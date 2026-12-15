"""Controlled C5 and P20 microbenchmark. Offline counters timed separately."""
from audit import *
import psutil,sys,platform,time,heapq,subprocess,tracemalloc,json
from collections import defaultdict,Counter
def group(x):
    groups=defaultdict(list)
    for r in x:groups[r[1:4]].append(r)
    return [(g[0][0],max(g,key=lambda r:r[4]),len(g),g) for g in groups.values()]
def rank(groups,q):
    for at,r,n,g in groups:
        score=r[4]*r[5]*(1-r[6])/(1+.1*(n-1))
        heapq.heappush(q,(-score,at,r[1],r[7]))
    return [heapq.heappop(q) for _ in range(min(5,len(q)))]
def log(groups,chosen,seen):
    mixed=0;pairs=0
    for _,_,_,g in groups:
        ids=Counter(r[7] for r in g if r[7])
        mixed+=len(ids)>1
        pairs+=sum(v*(v-1)//2 for v in ids.values())
    seen.update(r[-1] for r in chosen if r[-1])
    return (mixed,pairs,len(seen))
def run(data):
    q=[];seen=set();stats=[];duration=[0.,0.,0.]
    clock=time.perf_counter
    for batch in data:
        a=clock();g=group(batch);b=clock()
        chosen=rank(g,q);c=clock()
        stats.append(log(g,chosen,seen));d=clock()
        duration[0]+=b-a;duration[1]+=c-b;duration[2]+=d-c
    assert len(q)==995*len(data)
    return duration
def worker(n,s,m):
    data=[[(t*300+i%240,i,1,2,.5+(i%40)/100,1+i%3,.05+.01*((i+j)%s),i+1 if i%2 else 0,(i+j)%s)
        for i in range(1000) for j in range(m)] for t in range(n//1000)]
    run(data)
    v=np.array([run(data) for _ in range(30)])
    peak=psutil.Process().memory_info().peak_wset
    tracemalloc.start();run(data);py=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
    print(json.dumps([n,s,m,n*m/np.median(v[:,0]),*list(np.quantile(v*1000,[.5,.95],axis=0).T.flatten()),py/2**20,peak/2**20]))
if __name__=='__main__':
    if len(sys.argv)>1:worker(*map(int,sys.argv[1:]))
    else:
        rows=[]
        for n,s,m in [(1000,3,1),(10000,3,1),(10000,3,4),(10000,5,4),(10000,10,4),(10000,20,4),(100000,3,1),(100000,3,4)]:
            rows.append(json.loads(subprocess.check_output([sys.executable,'-B',__file__,str(n),str(s),str(m)])))
            print(n,s,m,flush=True)
        pd.DataFrame(rows,columns='n sources members throughput corr50 corr95 rank50 rank95 log50 log95 pyMiB processMiB'.split()).to_csv(out/'profile24.csv',index=False)
        print(platform.python_version(),platform.platform(),psutil.virtual_memory().total)
