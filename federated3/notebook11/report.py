from audit import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def read(name):return pd.read_csv(out/(name+'.csv'))
s=read('synthetic');q=read('checks');a=read('real');e=read('extra');v=read('stress')
j=s.query('cost==0 and lam==1')
assert len(j)==840 and j.groupby(['k','policy']).size().eq(30).all()
assert a.alerts.eq(302871).all() and a.query('interval==0').episodes.eq(20).all()
def ci(x):
    x=np.asarray(x)*100
    d=np.random.default_rng(2026).choice(x,(10000,len(x))).mean(1)
    return [x.mean(),*np.quantile(d,[.025,.975])]
rows=[]
for (k,c),z in s[s.lam==1].groupby(['k','cost']):
    g=z.pivot(index='seed',columns='policy',values='priority')
    for u,b in [(3,1),(4,3),(5,4),(5,6)]:
        if b in g:rows.append([k,c,f'P{u}−P{b}',*ci(g[u]-g[b])])
rows.append([5,0,'Homogen P5−P4',*ci(q.hom5-q.hom4)])
t=pd.DataFrame(rows,columns=['K','biaya','kontras','selisih','bawah','atas'])
t.to_csv(out/'ci.csv',index=False)
print(t[t.K==5].round(3).to_string(index=False).replace('−','-'))
print(s.query('k==5 and policy==5 and cost==0').groupby('lam').priority.mean())
print(s.query('k==5 and lam==1').groupby(['cost','policy']).priority.mean().unstack())
def md(x):
    def fmt(v):
        if pd.isna(v):return '—'
        return f'{v:.4f}'.replace('.',',') if isinstance(v,float) else str(v)
    return '\n'.join('| '+' | '.join(map(fmt,row))+' |' for row in [x.columns,['---']*len(x.columns),*x.itertuples(index=False,name=None)])
lines=['# Hasil eksperimen triase','Kode policy 0–7 mengikuti naskah. Kolom interval bernilai 0 untuk episode berdasarkan jeda dan 600 untuk blok sepuluh menit. Waktu tunggu dalam menit dihitung hanya pada episode yang ditemukan. Kolom coverage dan priority adalah proporsi tepat waktu untuk semua episode dan episode penting. Selisih beserta batas interval pada tabel terakhir dalam poin persentase.']
for title,x in [('Validasi detektor',read('validation')),('Trafik 20 Februari',pd.concat([a,e]).drop(columns=['important','priority','lam'])),('Kapasitas tambahan',v.drop(columns=['lam','priority','important'])),('Simulasi, rerata 30 seed',s.groupby(['k','policy','lam','cost'])[['coverage','priority','duplicates','mixed','delay']].mean().reset_index()),('Kontrol dan mutu korelasi',q.drop(columns='seed').mean().to_frame().T),('Bootstrap berpasangan',t)]:
    lines+=['## '+title,md(x)]
Path(__file__).with_name('hasil.md').write_text('\n\n'.join(lines)+'\n',encoding='utf8')
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'font.size':10})
f,ax=plt.subplots(1,2,figsize=(10,4),layout='constrained')
for p,color in zip([3,4,5,6],['#64748b','#1967a5','#00846e','#ac6130']):
    r=j[j.policy==p].groupby('k').priority.mean()*100
    ax[0].plot(r.index,r,marker='o',color=color,label='P'+str(p))
    r=s.query('k==5 and lam==1 and policy==@p').groupby('cost').priority.mean()*100
    if len(r)>1:ax[1].plot(r.index,r,marker='o',color=color,label='P'+str(p))
for h,x,y in zip(ax,['Kuota per putaran','Biaya per anggota tambahan'],[[1,2,5,10],[0,.1,.5,1]]):
    h.set(xlabel=x,xticks=y,ylabel='Episode penting tepat waktu (%)',ylim=(0,None));h.legend(frameon=False);h.grid(axis='y',alpha=.2)
ax[0].set_title('Biaya per kandidat tetap');ax[1].set_title('Kuota lima unit')
f.savefig(fig/'simulasi.png',dpi=200)
f,ax=plt.subplots(1,2,figsize=(10,4),layout='constrained')
for h,x,col,xlab in [(ax[0],e.query('interval==0 and cost==0 and window==300'),'k','Kuota per putaran'),(ax[1],e.query('interval==0 and k==5 and window==300'),'cost','Biaya per anggota tambahan')]:
    h.bar(x[col].astype(str),x.hits,color='#0b7285')
    h.set(ylim=(0,11),ylabel='Episode tepat waktu dari 20',xlabel=xlab)
    h.axhline(10,ls='--',color='#ac6130',label='10 episode dengan alarm');h.legend(frameon=False,loc='lower center',bbox_to_anchor=(.5,1))
f.savefig(fig/'episode.png',dpi=200)
