"""Descriptive comparisons. Seeds are not independent capture sessions."""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from p01_data import OUT,FIG
from p02_stream import KEY,W,metrics
def report():
    FIG.mkdir(exist_ok=True)
    read=lambda name:pd.read_csv(OUT/(name+'.csv'))
    runs=read('runs'); refit=read('refit_runs')
    assert len(runs)==480 and len(refit)==80
    for prefix,d in [('',runs),('refit_',refit)]:
        req=read(prefix+'queries')
        assert not req.duplicated(KEY+['index']).any()
        assert (req['index']<req.request).all() and (req.request+req.delay<=req.available).all()
        assert (d.labels<=180*d.pct).all() and (d.labels%40==0).all()
        assert (d[['tp','tn','fp','fn']].sum(axis=1)==18000).all()
        assert (d.set_index(KEY).labels.sub(req.groupby(KEY).size(),fill_value=0)==0).all()
        dec=read(prefix+'decisions')
        dec.groupby(['stream','method','pct','delay','status']).size().to_csv(OUT/(prefix+'status.csv'))
        g=d.groupby(['stream','delay','pct','method'])
        sm=g.agg(mcc=('mcc','mean'),sd=('mcc','std'),valid=('mcc','count'),recall=('recall','mean'),
                 fpr=('fpr','mean'),labels=('labels','mean'),accepted=('accepted','sum'))
        sm.to_csv(OUT/(prefix+'summary.csv'))
        paired=d.pivot(index=KEY[:-1],columns='method',values='mcc')
        paired['M5_minus_M2']=paired.M5-paired.M2
        paired.to_csv(OUT/(prefix+'paired.csv'))
        print(prefix,sm.query("delay==250 and pct==1 and method in ['M2','M5']").round(4))
    wins=read('windows')
    delayrows=[]
    for (seed,delay,monitor),a in wins.groupby(['seed','delay','monitor']):
        times=a.query("stream=='mixed' and signal").end
        for t in [6000,12000]:
            post=times[(times>t)&(times<=t+6000)]
            delayrows.append([seed,delay,monitor,t,post.min()-t,len(a.query("stream=='stable' and signal"))/1.8])
    dt=pd.DataFrame(delayrows,columns=['seed','delay','monitor','boundary','lag','stable_per_10k'])
    dt.to_csv(OUT/'transitions.csv',index=False)
    print(dt.query('delay==250').groupby(['monitor','boundary']).lag.agg(['count','median']))
    sh=read('shadow').pivot(index=KEY[:-1]+['start','status'],columns='method',values='mcc')
    sh['M6_minus_M5']=sh.M6-sh.M5
    sh.to_csv(OUT/'shadow_pairs.csv')
    b=read('blocks')
    base=read('baseline').set_index('seed')
    episodes=[]
    for (stream,seed,delay,pct),a in b.groupby(KEY[:-1]):
        mat=a.pivot(index='start',columns='method',values='mcc').sort_index()
        cut=base.loc[seed,'cal_mcc']-.05
        low=mat.M0<cut
        signals=wins[(wins.stream==stream)&(wins.seed==seed)&(wins.delay==delay)&(wins.monitor=='CUSUM')&wins.signal].end
        used=set(); starts=[]
        for i in range(len(mat)-1):
            if low.iloc[i] and low.iloc[i+1] and (i==0 or not low.iloc[i-1]):
                starts.append(i)
        for i in starts:
            hits=signals[(signals>(i-1)*W)&(signals<=(i+1)*W)]
            used.update(hits)
            for m in mat:
                ok=(mat[m]>=cut).to_numpy()
                j=next((j for j in range(i,len(ok)-1) if ok[j] and ok[j+1]),None)
                episodes.append([stream,seed,delay,pct,i*W,m,len(hits),None if j is None else (j-i)*W])
        episodes.append([stream,seed,delay,pct,-1,'unmatched_signals',len(signals)-len(used),None])
    pd.DataFrame(episodes,columns=KEY[:-1]+['onset','method','signals','recovery_flows']).to_csv(OUT/'episodes.csv',index=False)
    # Domain metrics use summed confusion counts, not an average of block MCCs.
    sums=b.query("stream=='mixed'").groupby(KEY+['segment'])[['tp','tn','fp','fn']].sum()
    den=np.sqrt((sums.tp+sums.fp)*(sums.tp+sums.fn)*(sums.tn+sums.fp)*(sums.tn+sums.fn))
    sums['mcc']=(sums.tp*sums.tn-sums.fp*sums.fn)/den.replace(0,np.nan)
    sums.to_csv(OUT/'per_domain.csv')
    # Monitor and outcomes share the same row axis.
    fig,axes=plt.subplots(2,1,figsize=(10,6),sharex=True,layout='constrained')
    for ax in axes:
        for k,(title,c) in enumerate(zip(['CIC','UNSW','AWS'],['#dbeafe','#fef3c7','#d1fae5'])):
            ax.axvspan(k*6000,(k+1)*6000,color=c,alpha=.55)
            if ax==axes[0]:ax.text((k+.5)*6000,.92,title,transform=ax.get_xaxis_transform(),ha='center',weight='bold')
        ax.grid(axis='y',alpha=.25)
    for seed,g in wins.query("stream=='mixed' and delay==250 and monitor=='CUSUM'").groupby('seed'):
        axes[0].plot(g.end,g.score,lw=1.4,label=str(seed))
    axes[0].set_yscale('log'); axes[0].set_ylabel('Mean Wasserstein distance')
    axes[0].legend(ncol=5,loc='lower center',fontsize=8)
    for seed,g in b.query("stream=='mixed' and pct==1 and delay==250 and method=='M5'").groupby('seed'):
        axes[1].plot(g.start+500,g.mcc,marker='o',ms=3,lw=1.2)
    axes[1].set(xlim=(0,18000),ylim=(-1.05,1.05),ylabel='MCC (M5, 1,000 flows)',xlabel='Flow index in simulated domain sequence')
    fig.savefig(FIG/'p3_domains.png',dpi=190);plt.close(fig)
    d=read('decisions').query("stream=='mixed' and pct==1 and delay==250")
    ax=pd.crosstab(d.method,d.status).reindex(columns=['accept','reject','single_class','undefined'],fill_value=0).plot.barh(stacked=True,color=['#00876c','#294866','#edae49','#a04b70'],figsize=(8,3.8))
    ax.set(xlabel='Decisions across five seeds',ylabel='',title='Threshold updates | Mixed stream, 1% label budget')
    ax.legend(loc='upper center',bbox_to_anchor=(.5,-.19),ncol=4,frameon=False)
    plt.tight_layout();plt.savefig(FIG/'p3_decisions.png',dpi=190,bbox_inches='tight');plt.close()
if __name__=='__main__':
    report()
