from factor import *
from scipy.stats import rankdata
def compute(seed,sc):
    obs=[];leads=[];done=[]
    a,y=generate(seed,sc,obs=obs); b,_=cluster(a,5,leads);evaluate(b,y,8,completed=done)
    t,s,p,z,_=np.array(obs).T;t=t.astype(int);s=s.astype(int);sq=(p-z)**2
    review=np.full(len(t),1000)
    for i,h in done:review[leads[i][2]]=min(review[leads[i][2]],h)
    rnd=np.random.default_rng(seed+17).random(len(t))
    def accum(time,rate):
        ok=(time<60)&(rnd<rate)
        def bins(w):return np.bincount(time[ok]*3+s[ok],weights=w,minlength=180).reshape(60,3)
        n=bins(np.ones(sum(ok)));e=bins(sq[ok])
        def roll(x):
            h=np.vstack([np.zeros(3),x.cumsum(0)])
            return h[1:]-h[np.maximum(0,np.arange(1,61)-10)]
        return roll(n),roll(e)
    n,v=accum(t,1)
    ref=v/n
    for lab,ts in [('random',t),('review',review)]:
        for delay,rate in [(0,1),(2,1),(5,1),(10,1),(2,.5),(2,.25),(2,.1)]:
            count,err=accum(ts+delay,rate)
            hist=(err+.5)/(count+2)
            delta=hist[10:]-ref[10:]
            def ranks(x):return rankdata(x[10:],axis=1)-2
            h=ranks(hist);r=ranks(ref)
            divisor=np.linalg.norm(h,axis=1)*np.linalg.norm(r,axis=1)
            ok=divisor>0
            rho=((r*h).sum(1)[ok]/divisor[ok])
            lags=[];eligible=0
            for c in [0,2]:
                before=ref[20:30,c].mean();after=ref[40:,c].mean()
                if abs(after-before)<.03:continue
                eligible+=1
                good=(hist[30:,c]-(before+after)/2)*np.sign(after-before)>=0
                # Already on target side before the shift is not an observed adaptation
                if (hist[29,c]-(before+after)/2)*np.sign(after-before)>=0:continue
                run=np.flatnonzero(good[:-2]&good[1:-1]&good[2:])
                if len(run):lags.append(run[0])
            yield [seed,sc,lab,delay,rate,np.abs(delta).mean(),np.mean(delta**2),rho.sum(),len(rho),eligible,len(lags),sum(lags)]
if __name__=='__main__':
    x=pd.DataFrame([v for sc in [4,6] for seed in range(30) for v in compute(seed,sc)],columns='seed sc lab delay rate mae mse rho valid eligible adapted lag'.split())
    x.to_csv(out/'accuracy23raw.csv',index=False)
    v=x.groupby(['sc','lab','delay','rate']).agg(dict(mae='mean',mse='mean',rho='sum',valid='sum',eligible='sum',adapted='sum',lag='sum')).reset_index()
    v['rmse']=np.sqrt(v.pop('mse'));v.rho/=v.valid;v.lag/=v.adapted.replace(0,np.nan)
    v.to_csv(out/'accuracy23.csv',index=False)
    print(v.query('delay==2 and rate in [1,.1]').round(4).to_string(index=False))
