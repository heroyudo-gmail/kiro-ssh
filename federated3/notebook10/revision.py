from audit import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from factor import generate,cluster,evaluate
r=pd.read_csv(out/'factor.csv')
e=pd.read_csv(out/'transfer.csv')
base=r.query('mode==5 and asset==1 and cost==.1')
assert len(base)==30*7*15 and e.hit.eq(1).all()
assert not r.duplicated(['seed','sc','asset','mode','cost','policy']).any()
for seed in range(30):
    data,truth=generate(seed,2)
    b,_=cluster(data,5)
    # Future truth changes cannot influence real policy ordering
    cutoff=30
    future={i:((0,1,1) if t[0]>cutoff*300 else t) for i,t in truth.items()}
    for p in [5,7,10,12]:
        x=evaluate(b[:cutoff],truth,p)
        y=evaluate(b[:cutoff],future,p)
        assert all(x[k]==y[k] for k in ('hit','reviews','backlog','duprate'))
s=r.query('sc==2 and mode==5 and asset==1')
wide=base.pivot(index=['sc','seed'],columns='policy',values='coverage')
rng=np.random.default_rng(1010)
ix=rng.integers(0,30,(10000,30))
ci=[]
for scenario,v in wide.groupby(level=0):
    for i,j in [(5,4),(5,6),(5,14),(5,15),(16,14),(17,15),(8,7),(10,9)]:
        d=(v[i]-v[j]).to_numpy()*100
        ci.append([scenario,f'P{i}-P{j}',d.mean(),*np.quantile(d[ix].mean(1),[.025,.975])])
ci=pd.DataFrame(ci,columns=['S','delta','mean','low','high'])
c=r.query('sc==2 and asset==1 and cost==.1 and policy==3').groupby('mode')[['pairP','pairR','f1','merge','fragment','multi','coverage']].mean()
a=r.query('sc==2 and mode==5 and cost==.1 and policy in [3,4,5]').groupby(['asset','policy'])[['coverage','weighted','critical']].mean()
p=s.groupby(['cost','policy'])[['coverage','weighted','precision','top5','ndcg','delay','miss','backlog','duprate','unit']].mean()
p['gap']=p.groupby(level=0).coverage.transform('max')-p.coverage
assert p.xs(13,level=1).gap.eq(0).all()
w=wide.groupby(level=0).mean()
for x in [w[[4,5,6,14,15,16,17]],ci.query('S==2'),c,a,p.loc[.1].loc[[7,8,9,10,11,12,13]],p.coverage.unstack()[[7,8,9,10,11,12]]]:print(x.round(4).to_string())
def table(x):
    def f(v):return '—' if pd.isna(v) else (f'{v:.5f}'.replace('.',',') if isinstance(v,float) else str(v))
    return '\n'.join('| '+' | '.join(map(f,row))+' |' for row in [x.columns,['---']*len(x.columns),*x.itertuples(index=False,name=None)])
items=['# Perluasan evaluasi triase','Angka merupakan rerata 30 seed, kecuali transfer. Selisih dan interval bootstrap dalam poin persentase. Kolom unit menunjukkan biaya per temuan tepat waktu dan delay adalah median waktu penyelesaian pertama dalam menit untuk episode yang diperiksa. P13 hanya untuk batas cakupan.']
for title,x in [('Skenario dan kebijakan',w.reset_index()),('Kontras berpasangan',ci),('Korelasi dengan P3',c.reset_index()),('Kepentingan aset',a.reset_index()),('Kebijakan pada S2 C5 A1',p.reset_index()),('Transfer CIC-DDoS2019',e),('Komposisi transfer',pd.read_csv(out/'families.csv'))]:
    items+=['## '+title,table(x)]
Path(__file__).with_name('revisi.md').write_text('\n\n'.join(items)+'\n',encoding='utf8')
f,ax=plt.subplots(1,2,figsize=(11,4),layout='constrained')
for i in [4,5,14,15]:ax[0].plot(w.index,w[i]*100,'o-',label='P'+str(i))
for i in [7,8,9,10,12]:
    v=p.xs(i,level=1).coverage
    ax[1].plot(v.index,v*100,'o-',label='P'+str(i))
ax[0].set(xticks=w.index,xticklabels=['S'+str(i) for i in w.index],xlabel='Skenario',title='Informasi sumber pada biaya 0,1')
ax[1].set(xticks=[0,.1,.5,1],xlabel='Biaya per anggota tambahan',title='Kebijakan antrean pada S2')
for h in ax:
    h.set_ylabel('Cakupan tepat waktu (%)');h.legend(ncol=3,fontsize=8);h.grid(axis='y',alpha=.25)
f.savefig(fig/'faktorial.png',dpi=200)
