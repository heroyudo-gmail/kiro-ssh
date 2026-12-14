from extend import *
meta=pd.read_csv(OUT/'metadata.csv',dtype={'id':'uint64'}).set_index('id')
rng=np.random.default_rng(311)
parts={}
for role in ['fit','test','anchor']:
    d=np.load(OUT/f'K2_{role}.npz')
    v=meta.reindex(d['ids']).reset_index(drop=True).dropna().copy()
    v['y']=d['y'][v.index]
    print(role,v.groupby(['day','family']).size(),flush=True)
    parts[role]=v
if '--audit' in sys.argv:sys.exit()
def draw(v,n):
    return rng.choice(v.index,n,replace=False)
days=sorted(set(meta.day)-{'2018-02-22','2018-02-23'})
sizes=np.array([min((v.day==d).sum()//1000 for v in [parts['fit'],parts['test']]) for d in days])
counts=np.zeros(len(days),int)
for i in range(20):
    j=np.argmax(np.where(sizes>counts,sizes/(counts+1),0))
    counts[j]+=1
assert (counts<=sizes).all()
first=days[np.flatnonzero(counts)[0]]
s3={'anchor':draw(parts['anchor'].query('day==@first'),256)}
s4={}
family='DDOS attack-HOIC'
for role,v in parts.items():
    if role=='anchor':
        s4[role]=draw(v[v.family!=family],256)
        continue
    s3[role]=np.concatenate([draw(v[v.day==d],1000*n).reshape(n,1000) for d,n in zip(days,counts) if n])
    normal=draw(v[v.y==0],15000).reshape(20,750)
    known=draw(v[(v.y==1)&(v.family!=family)],2500)
    emerging=draw(v[(v.y==1)&(v.family==family)],2500)
    positives=np.r_[known,emerging].reshape(20,250)
    s4[role]=np.stack([rng.permutation(np.r_[x,y]) for x,y in zip(normal,positives)])
print(days,counts)
with threadpool_limits(1):
    for sc,indices in [('S3',s3),('S4',s4)]:
        if len(sys.argv)>1 and sys.argv[1]!=sc:continue
        np.savez(OUT/f'{sc}_panel.npz',**indices)
        d=panel(sc)
        print(sc,d[2,'test','y'].sum(1),flush=True)
        for seed in SEEDS:
            path=OUT/f'{sc}_{seed}'
            if not (path/'performance.csv').exists():run(sc,seed,d)
            if not (path/'extended.csv').exists():extract(sc,seed,d)
