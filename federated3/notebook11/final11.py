from audit import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def read(n):return pd.read_csv(out/(n+'.csv'))
def table(x):
    def f(v):return '—' if pd.isna(v) else (f'{v:.6f}'.replace('.',',') if isinstance(v,float) else str(v))
    return '\n'.join('| '+' | '.join(map(f,row))+' |' for row in [x.columns,['---']*len(x.columns),*x.itertuples(index=False,name=None)])
d=read('detection12');a=read('ablation');v=read('feedback');t=read('context');f=read('front')
assert len(d)==9 and len(a)==30*(12*8+4*4) and len(v)==30*2*2*2*10
t=t[t.sc.isin([2,6]) & (t.policy!=18)]
assert len(t)==300 and d.query("panel=='sample' and D==0").P13.item()==1
assert (d.visible>=d.leaders).all() and (d.leaders>=d.P13).all()
assert not a.duplicated(['seed','policy','k','cost']).any()
assert (a.w1-a.coverage).abs().max()<1e-10
r=a.query('k==5 and cost==.1')
for pol in [8,10,19,20]:
    assert np.allclose(r[r.policy==pol].coverage,t[(t.policy==pol)&(t.sc==2)].coverage)
assert np.allclose(r[r.policy==20].coverage,v.query("sc==2 and mechanism=='random' and rate==1 and delay==2 and window==10 and expiry==False").coverage)
rows=['# Analisis tambahan Paper 11','Cakupan dalam proporsi, selisih pada tabel Holm dalam poin persentase. P13 adalah batas atas retrospektif. Kolom received menggunakan seluruh observasi sensor sebagai penyebut. Kolom stale juga menghitung keadaan awal tanpa label. Nilai peak_MiB hanya mencakup alokasi terlacak saat pengukuran.']
for name,x in [('Kalibrasi ambang',read('calibration')),('Dekomposisi deteksi dan triase',d),('Ablasi dan tenggat',a[a.k==5].groupby(['cost','policy'])[['coverage','weighted','w5','w10','delay','archived','backlog']].mean().reset_index()),('Kontras berpasangan',read('holm')),('Kebijakan tak terdominasi',f[f.front]),('Riwayat label',v.groupby(['sc','mechanism','delay','rate','window','expiry'])[['stale','received','coverage','weighted']].mean().reset_index()),('Konteks',t.groupby(['sc','policy'])[['coverage','weighted']].mean().reset_index()),('Komputasi',read('benchmark'))]:
    rows.extend(['## '+name,table(x)])
Path(__file__).with_name('lanjutan.md').write_text('\n\n'.join(rows)+'\n',encoding='utf8')
fig1,axes=plt.subplots(1,2,figsize=(11,4.7),layout='constrained')
x=f.query('k==5 and cost==.1')
for z in x.itertuples():
    axes[0].scatter(z.coverage*100,z.weighted*100,color='#087f69' if z.front else '#71829a',s=48)
    axes[0].annotate('P'+str(z.policy),(z.coverage*100,z.weighted*100),xytext=(5,3),textcoords='offset points')
axes[0].set(xlabel='Cakupan episode (%)',ylabel='Cakupan dampak (%)',title='Ablasi pada S2, K = 5 dan c = 0,1',xlim=(22,30.5),ylim=(22,34))
x=d[d.panel=='sample']
for i,z in enumerate(x.itertuples()):
    axes[1].bar(np.arange(4)+.24*(i-1),[z.episodes,z.visible,z.P13,z.P8],width=.23,label='D'+str(i),color=['#71829a','#c78422','#087f69'][i])
axes[1].set(xticks=range(4),xticklabels=['Acuan','Ada alarm','Batas P13','Temuan P8'],ylabel='Jumlah episode',title='CIC-DDoS2019, panel 700.000 aliran',ylim=(0,21))
axes[1].legend(ncol=3,frameon=False)
for ax in axes:ax.grid(axis='y',alpha=.2);ax.spines[['top','right']].set_visible(False)
fig1.savefig(fig/'pareto-transfer.png',dpi=180)
