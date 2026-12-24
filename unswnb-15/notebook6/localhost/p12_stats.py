"""Separate interval estimates for algorithmic and temporal variability."""
from p11_diagnostic import *
from scipy.stats import t
def run():
    tab=pd.read_csv(R/'revision_metrics.csv')
    pairs=[('baseP8','baseP6'),('dayP8','dayP6'),('dayP8','dayP12'),('dayP14','dayP12'),
           ('dayP8','P4'),('oofP8','oofP12'),('P13','P11')]
    rows=[];blocks=[]
    for s,g in tab.groupby('s'):
        u=g.pivot(index='seed',columns='policy',values='risk')
        for a,b in pairs:
            if a not in u or b not in u:continue
            v=(u[a]-u[b]).dropna().to_numpy()
            if len(v)<2:continue
            se=v.std(ddof=1)/np.sqrt(len(v));half=se*t.ppf(.975,len(v)-1)
            p=2*t.sf(abs(v.mean()/se),len(v)-1) if se>0 else 1.
            rows.append([s,a,b,len(v),v.mean(),v.std(ddof=1),v.mean()-half,v.mean()+half,p])
        if panels(s)=='17test':continue
        store=[]
        for seed in SEEDS:
            z,md,y=load(s,seed)
            stamp=pd.to_datetime(md.stamp,dayfirst=panels(s)!='19test',errors='raise')
            group=pd.factorize(stamp.dt.floor('30min'))[0]
            err=(z['w'][:,1]!=y)
            tie=np.random.default_rng(2026).random(len(y))
            totals=[]
            for a in ['dayP8','dayP12','dayP6']:
                keep=~select(z[a],tie,len(y)//10)
                totals.append(np.stack([np.bincount(group,weights=keep&err),np.bincount(group,weights=keep)]))
            store.append(totals)
        values=np.array(store)
        size=values.shape[-1]
        w=np.random.default_rng(2026).multinomial(size,np.full(size,1/size),2000)
        result=values@w.T
        rate=np.divide(result[:,:,0,:],result[:,:,1,:],out=np.full_like(result[:,:,0,:],np.nan),where=result[:,:,1,:]>0)
        for j,b in [(1,'dayP12'),(2,'dayP6')]:
            diff=(rate[:,0]-rate[:,j]).mean(0)
            blocks.append([s,'dayP8',b,size,np.isfinite(diff).sum(),*np.nanquantile(diff,[.025,.975])])
    frame=pd.DataFrame(rows,columns='s left right seeds delta sd low high p'.split())
    eligible=frame.left!='baseP8'
    adjusted=frame.loc[eligible,'p'].sort_values()
    frame.loc[adjusted.index,'holm']=np.minimum(1,np.maximum.accumulate(adjusted.values*np.arange(len(adjusted),0,-1)))
    frame.to_csv(R/'seed_ci.csv',index=False)
    pd.DataFrame(blocks,columns='s left right blocks valid low high'.split()).to_csv(R/'block_ci.csv',index=False)
if __name__=='__main__':run()
