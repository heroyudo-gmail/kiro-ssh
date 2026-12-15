from factor import *
def panel(seed,sc):
    obs=[];leads=[];done=[]
    a,y=generate(seed,sc,obs=obs);b,_=cluster(a,5,leads)
    evaluate(b,y,8,completed=done)
    t,s,p,z,_=np.array(obs).T
    t=t.astype(int);s=s.astype(int)
    review=np.full(len(obs),1000)
    for index,time in done:
        i=leads[index][2];review[i]=min(review[i],time)
    assert (review>=t).all()
    r=np.random.default_rng(seed+17).random(len(t))
    tt,ss,_=np.array(leads).T
    grids={(2,1,10),(10,.1,5)}
    grids.update((lag,1,10) for lag in [0,5,10])
    grids.update((2,f,10) for f in [.1,.25,.5])
    grids.update((2,1,w) for w in [5,20])
    for mechanism,time in [('random',t),('review',review)]:
        for delay,rate,width in sorted(grids):
            for expire in [False,True]:
                # histories indexed by arrival of feedback, not incident time
                ok=(r<rate)&(time+delay<60)
                idx=(time[ok]+delay)*3+s[ok]
                def accum(x):return np.bincount(idx,weights=x,minlength=180).reshape(60,3)
                counts=accum(np.ones(len(idx)));errors=accum((p[ok]-z[ok])**2)
                def rolling(v):
                    h=np.r_[np.zeros((1,3)),v.cumsum(0)]
                    return h[1:]-h[np.maximum(0,np.arange(1,61)-width)]
                hist=(rolling(errors)+.5)/(rolling(counts)+2)
                latest=np.full((60,3),-1000)
                np.maximum.at(latest,(time[ok]+delay,s[ok]),t[ok])
                stale=np.arange(60)[:,None]-np.maximum.accumulate(latest,axis=0)>5
                if expire:hist[stale]=.25
                seq=iter(hist[tt,ss])
                x=[[(*row[:5],next(seq),*row[6:]) for row in batch] for batch in b]
                v=evaluate(x,y,20)
                yield [seed,sc,mechanism,delay,rate,width,expire,stale.mean(),ok.mean(),v['coverage'],v['weighted']]
if __name__=='__main__':
    rows=[]
    for s in range(30):
        for sc in (2,6):rows.extend(panel(s,sc))
    pd.DataFrame(rows,columns='seed sc mechanism delay rate window expiry stale received coverage weighted'.split()).to_csv(out/'feedback.csv',index=False)
