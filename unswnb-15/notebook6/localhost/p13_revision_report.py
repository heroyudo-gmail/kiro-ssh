from p09_cross import R,OUT,FIG,ROOT,pd,np
from p08_report import table,plt
def read(name):return pd.read_csv(R/(name+'.csv'))
def run():
    m=read('revision_metrics')
    order=['S'+str(k) for k in range(1,11)]
    assert set(m.s)==set(order) and not m.duplicated(['s','seed','policy']).any()
    prior=pd.read_csv(OUT/'metrics.csv').query('budget==10')
    old=prior[prior.policy.isin(['P0','P1','P2','P3','P4','P5','P6','P7','P8','P9','P10'])].copy()
    old['policy']=old.policy.apply(lambda v:'base'+v if v in ['P5','P6','P7','P8'] else v)
    check=old.merge(m,on=['s','seed','policy'],validate='1:1')
    assert len(check)==len(old)
    assert np.allclose(check.risk_x,check.risk_y)
    folds=pd.concat([pd.read_csv(f) for f in R.glob('fold_*.csv')])
    assert len(folds.seed.unique())==5
    agg=folds.groupby(['src','seed','mode'])[['held','errors']].sum().reset_index()
    assert (agg[agg['mode'].isin(['oof','day'])].held==40000).all()
    diag=read('diagnosis')
    fixed=read('fixed')
    weighted=read('weighted')
    harmonic=read('harmonized')
    assert len(harmonic)==5*2*3*17
    assert not harmonic.duplicated(['src','target','seed','policy']).any()
    assert weighted.query("policy=='P16' and r==1").shape[0]==50
    blocks=['# Lampiran revisi Paper 5','Risiko dan cakupan dilaporkan sebagai proporsi. Kolom n_seed menunjukkan banyak replikasi yang tersedia. Awalan base, oof dan day merujuk pada pembagian lama, lima fold acak dan satu hari yang disisihkan bergantian. Akhiran W sebelum P berarti pembobotan kelas seimbang. Angka 10000 atau 20000 sebelum P menunjukkan ukuran subsampel pelatihan pemilih. Langkah pemilihan kuota tetap adalah 10% kecuali pada aturan ambang tetap. Tanda — berarti tidak berlaku atau penyebut nol.']
    def add(title,d,by=None,cols=None):
        if by:
            group=d.groupby(by)
            d=group[cols].mean().join(group.size().rename('n_seed')).reset_index()
        blocks.extend(['## '+title,table(d.columns,d.values.tolist())])
    add('Jumlah kesalahan pelatihan pemilih',agg)
    add('Komposisi kesalahan per hari',folds.query("mode=='day'"),['src','day'],['held','errors'])
    add('Kebijakan, ukuran pelatihan dan pembobotan kelas',m,['s','policy'],['risk','fp','fn','hc_captured'])
    add('Selisih berpasangan antar-seed',read('seed_ci'))
    add('Bootstrap blok waktu, keputusan tetap',read('block_ci'))
    add('Distribusi skor serangan per kelas hasil',read('scores'),['s','group'],['n','p10','median','p90'])
    add('Kesalahan bersama pada prediksi normal berkeyakinan tinggi',diag,['s'],['n','attacks','fn','hcfn','shared','rf_wrong','hctn'])
    add('Deteksi kesalahan dan pemisahan FN dari TN',read('separation'),['s','policy','subset'],['auc','ap','baseline','overlap'])
    add('Keluarga serangan',read('family'),['s','family','policy'],['n','fn','hcfn','captured'])
    add('Prioritas berbobot biaya',weighted,['s','r','policy'],['J','fp','fn'])
    add('Ambang sumber, drift dalam proporsi dari kuota 0,10',fixed,['s','policy'],['tau','coverage','risk','drift'])
    add('Seleksi per jendela 30 menit',read('windows'),['s','policy'],['blocks','coverage','risk','fp','fn'])
    add('Kontrol tiga fitur, seluruh metode dilatih ulang',harmonic,['src','target','policy'],['n','attacks','risk','fp','fn','hcfn','captured'])
    (ROOT/'notebook5/revisi.md').write_text('\n\n'.join(blocks)+'\n',encoding='utf8')
    fig,axs=plt.subplots(1,2,figsize=(11,5.1),layout='constrained')
    a=axs[0];ci=read('seed_ci')
    sub=ci[(ci.left=='dayP8')&(ci.right=='dayP12')].set_index('s').loc[order]
    a.axvline(0,color='grey',ls='--')
    a.errorbar(100*sub.delta,order,xerr=100*(sub.high-sub.delta),fmt='o',color='#146778',capsize=3)
    a.invert_yaxis();a.set_xlabel('Selisih risiko P8 − P12 (poin persentase)')
    a.set_title('Atribusi absolut vs. jarak fitur',weight='bold')
    a=axs[1]
    raw=diag.groupby('s').mean(numeric_only=True).loc[order]
    a.barh(order,100*raw.shared/raw.hcfn,color='#b65423')
    a.invert_yaxis();a.set_xlim(0,100);a.set_xlabel('FN XGBoost ≥95% juga luput dari RF ≥95% (%)')
    a.set_title('Kesalahan berkeyakinan tinggi bersama',weight='bold')
    for ax in axs:ax.grid(axis='x',alpha=.2);ax.spines[['top','right']].set_visible(False)
    fig.savefig(FIG/'diagnosis.png',dpi=180)
    print('Original paired rankings matched:',len(check))
if __name__=='__main__':run()
