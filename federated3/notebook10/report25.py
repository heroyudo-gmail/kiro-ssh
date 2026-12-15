from audit import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def read(n):return pd.read_csv(out/(n+'.csv'))
def table(x):
    def f(v):
        if pd.isna(v):return '—'
        if isinstance(v,float):return f'{v:.6f}'.replace('.',',')
        return str(v)
    return '\n'.join('| '+' | '.join(map(f,row))+' |' for row in [x.columns,['---']*len(x.columns),*x.itertuples(index=False,name=None)])
r=read('stats22');g=read('context');x=read('accuracy23');p=read('profile24')
assert len(g)==1260 and len(r)==56 and len(x)==28 and len(p)==8
assert (r.holm>=r.raw).all() and (x.valid<=1500).all()
old=read('ablation').query('k==5 and cost==.1')
for i in [8,10,18,19,20]:
    assert np.allclose(g[(g.sc==2)&(g.policy==i)].coverage,old[old.policy==i].coverage)
rows=['# Lampiran E21–E24','A1, C5, anggaran lima unit dan biaya tambahan 0,1. Setiap sel skenario merupakan rerata 30 seed. P26 memakai 35 seed pengembangan terpisah.']
for k in ['coverage','weighted']:
    rows+=['## '+k,table(g.groupby(['sc','policy'])[k].mean().unstack().reset_index())]
rows+=['## Kontras eksploratif','Selisih p dikurangi q dalam poin persentase. lo dan hi adalah batas interval marginal 95%. raw dan holm adalah nilai p dua sisi sebelum dan setelah koreksi atas 56 kontras.',table(r),
'## Akurasi estimasi historis','MAE dan RMSE terhadap Brier sepuluh putaran dengan label lengkap. valid adalah jumlah korelasi Spearman terdefinisi. lag adalah rerata jeda adaptasi dalam putaran hanya pada pasangan yang beradaptasi.',table(x),
'## Pengukuran CPU','Median dan P95 tiap tahap dalam milidetik per rangkaian. throughput adalah jumlah laporan per detik untuk pengelompokan. pyMiB mengukur puncak alokasi terlacak dan processMiB mengukur puncak working set proses terpisah.',table(p)]
Path(__file__).with_name('akhir.md').write_text('\n\n'.join(rows)+'\n',encoding='utf8')
if (out/'ait_phase.csv').exists():
    audit=read('ait_counts');ph=read('ait_phase')
    assert len(audit)==8 and len(ph)==24
    assert audit[['AMiner','Wazuh','Suricata','fastlog']].sum().sum()==2655821
    assert ph.query("mode=='across' and policy==19").hit.sum()==24
    notes=['# Audit AIT-ADS','[Sumber dan lisensi dataset](https://zenodo.org/records/8263181). fastlog dikeluarkan dari analisis. hit menghitung fase dengan laporan utama yang waktunya beririsan dan selesai ditinjau sebelum tenggat. Kredit ini tidak membuktikan bahwa alarm disebabkan oleh serangan. Tidak ada evaluasi dampak aset nyata.','## Inventaris per skenario',table(audit),'## Evaluasi waktu per fase yang diringkas per skenario',table(ph),'## Proporsi label waktu, rerata skor dan Brier per sensor',table(read('ait_scores'))]
    Path(__file__).with_name('ait.md').write_text('\n\n'.join(notes)+'\n',encoding='utf8')
f,axes=plt.subplots(1,2,figsize=(10,4.2),layout='constrained',sharey=True)
for ax,pol,target,title in zip(axes,[19,20],['coverage','weighted'],['P19 dibanding P8 · Cakupan episode','P20 dibanding P18 · Cakupan dampak']):
    v=r[(r.p==pol)&(r.target==target)]
    ax.axvline(0,c='#71829a',ls='--')
    for z in v.itertuples():
        col='#006c65' if z.holm<.05 and z.diff>0 else '#b04728' if z.holm<.05 else '#7b8794'
        ax.plot([z.lo,z.hi],[z.sc]*2,c=col,lw=2)
        ax.scatter(z.diff,z.sc,s=42,c=col)
    ax.set(title=title,yticks=range(7),yticklabels=['S'+str(i) for i in range(7)],xlabel='Selisih (poin persentase)')
    ax.spines[['top','right']].set_visible(False)
axes[0].invert_yaxis()
f.savefig(fig/'reliability.png',dpi=190)
print(r.query("q==26")[['sc','target','diff','holm']].round(4).to_string(index=False))
