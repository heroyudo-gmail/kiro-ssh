"""Summary tables, source records and figures from completed training."""
from forecast import *
from prepare import FIG,ROOT
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def load(name):return pd.read_csv(OUT/f'{name}.csv')
def fmt(v):
    if isinstance(v,str):return v
    if pd.isna(v):return '—'
    return f'{v:.5f}'.replace('.',',') if isinstance(v,float) else str(v)
def table(f):
    x=f.reset_index()
    return '\n'.join('| '+' | '.join(map(fmt,r))+' |' for r in [x.columns,['---']*len(x.columns),*x.itertuples(index=False,name=None)])
def run():
    FIG.mkdir(exist_ok=True)
    plots=[]
    def add(name,df):
        plots.extend(['## '+name,table(df)])
    allf=load('forecast');f=allf[allf.alpha==10]
    rev=load('review')
    ci=load('paired')
    ps=read('pairs')
    ig=read('ig')
    s=read('signals')
    p=read('performance')
    assert len(f)==4500 and not f.duplicated(['sc','seed','t','c','method']).any()
    evalp=p[(p.phase>=11)&(p.model<5)]
    group=f.pivot_table(index=['sc','seed','phase','c'],columns='method',values='ae').reset_index()
    group['delta']=group.B4-group.B3
    group.to_csv(OUT/'errors.csv',index=False)
    add('Galat absolut prakiraan menurut kondisi',group.groupby('sc')[[f'B{i}' for i in range(6)]+['delta']].mean())
    add('Galat menurut klien',group.groupby('c')[[f'B{i}' for i in range(6)]+['delta']].mean())
    add('Sensitivitas penalti ridge',allf.pivot_table(index='alpha',columns='method',values='ae'))
    add('Selisih B4 terhadap acuan, blok tiga fase',ci[ci.length==3].set_index(['reference','scope']))
    add('Sensitivitas panjang blok',ci[(ci.scope=='all')&(ci.reference=='B3')].set_index('length'))
    add('Deteksi dan kalibrasi fase 11–20',evalp.groupby(['c','model'])[['brier','ece','fp','fn','recall','fpr','mcc']].mean())
    add('Konsistensi antarmodel, seluruh fase',ps[ps.pair.isin(['M1-M2','M3-M2'])].groupby(['pair','c'])[['gap','flip','distance','jaccard','sign']].mean())
    add('Atribusi antarversi, hanya kelompok berisi observasi',ps[ps.pair.isin(['same','changed'])].groupby('pair')[['valid','distance','jaccard','sign']].agg('mean'))
    add('Perubahan global antarversi, fase 2–19',s.groupby('c')[['change','flip','distance','jaccard','sign']].mean())
    sens=ps[ps.pair.isin(['k3','k10','common','steps64'])].groupby('pair')[['distance','jaccard','sign']].mean()
    sens.loc['primary42']=s[s.seed==42][['distance','jaccard','sign']].mean()
    add('Sensitivitas atribusi pada seed 42',sens)
    add('Galat kelengkapan dan detik per 256 aliran',ig.groupby('model')[['mae','p95','seconds']].mean())
    review=rev.groupby(['threshold','method'])[['hits','harm','random','oracle']].sum()
    review['capture']=review.hits/review.harm
    review['false_reviews']=250-review.hits
    add('Satu pemeriksaan per putaran, 250 slot',review)
    wide=f.pivot(index=['sc','seed','c','t','phase','train_n','actual','delta'],columns='method',values='forecast').reset_index()
    records=wide.merge(s[['sc','seed','c','t','distance','change']],on=['sc','seed','c','t'],validate='1:1')
    records['latest_label']=records.t-1
    records['valid_until']=records.phase
    records=records.merge(p[p.model==2][['sc','seed','c','phase','brier']].rename(columns={'phase':'latest_label','brier':'last_measured'}),on=['sc','seed','c','latest_label'],validate='1:1')
    records.drop(columns=['actual','delta']).to_csv(OUT/'source_records.csv',index=False)
    assert len(records)==750
    phase=group.groupby('phase')[['B3','B4','B5','delta']].mean()
    add('Per fase',phase)
    cal=[]
    for sc in SCEN:
        for seed in SEEDS:
            with np.load(OUT/f'{sc}_{seed}/predictions.npz') as preds,np.load(OUT/f'{sc}_ids.npz') as ids:
                for c in [1,2,3]:
                    with np.load(OUT/f'K{c}_test.npz') as d:
                        y=pd.Series(d['y'],index=d['ids']).loc[ids[f'{c}_test'][10:].ravel()].values
                    for j in [1,2,3]:
                        score=np.concatenate([preds[f'{c}_{t}_{j}'] for t in range(11,21)])
                        bins=np.minimum((10*score).astype(int),9)
                        for b in np.unique(bins):
                            z=bins==b;cal.append([c,j,b,z.sum(),score[z].sum(),y[z].sum()])
    cal=pd.DataFrame(cal,columns='c model bin n pred obs'.split()).groupby(['c','model','bin']).sum().reset_index()
    for k in ['pred','obs']:cal[k]/=cal.n
    cal.to_csv(OUT/'calibration.csv',index=False)
    (ROOT/'notebook10/hasil.md').write_text('# Lampiran evaluasi federatif\n\nAngka adalah rata-rata lima seed dan lima urutan simulasi kecuali dinyatakan lain. Kode klien 1, 2, 3 mewakili CIC2017, CIC2018 dan CIC2019. Model 0–4 mengikuti M0–M4. Galat dihitung pada fase 11–20. Selisih negatif berarti B4 memiliki galat lebih rendah. Kolom random menyatakan ekspektasi jumlah temuan jika pemilihan acak. Kolom oracle menyatakan jumlah putaran dengan sedikitnya satu penurunan.\n\n'+'\n\n'.join(plots)+'\n',encoding='utf8')
    plt.rcParams.update({'font.size':10,'axes.spines.right':False,'axes.spines.top':False,'axes.grid':True,'grid.alpha':.19})
    colors=['#3064a9','#14806c','#c14f26']
    def save(fig,name):
        fig.savefig(FIG/(name+'.png'),dpi=180,bbox_inches='tight');plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(11.6,3.9),layout='constrained')
    for c,ax in enumerate(axes,1):
        ax.plot([0,1],[0,1],ls='--',color='#8296a0')
        for j,col,label in zip([1,2,3],colors,['Lokal','Global','Personal']):
            sub=cal[(cal.c==c)&(cal.model==j)]
            ax.plot(sub.pred,sub.obs,'o-',label=label,color=col,ms=4)
        ax.set(xlim=(-.02,1.02),ylim=(-.02,1.02),title=f'K{c}  ·  CIC{2016+c}',xlabel='Probabilitas prediksi')
    axes[0].set_ylabel('Proporsi serangan');axes[0].legend(frameon=False)
    save(fig,'reliabilitas')
    fig,axes=plt.subplots(2,1,figsize=(9.8,6),layout='constrained',sharex=True)
    for c,col in enumerate(colors,1):
        sub=s[(s.sc=='S2K3')&(s.c==c)].groupby('t').distance.mean()
        actual=p[(p.sc=='S2K3')&(p.c==c)&(p.model==2)].groupby('phase').brier.mean()
        axes[0].plot(sub.index+1,sub,'o-',ms=4,color=col,label=f'K{c}')
        axes[1].plot(actual.index,actual,'o-',color=col,ms=4)
    axes[0].set_ylabel('Jarak atribusi t − 1 ke t')
    axes[0].legend(ncol=3,frameon=False)
    axes[1].set(ylabel='Brier fase t + 1',xlabel='Fase evaluasi (t + 1)',xticks=range(2,21))
    for ax in axes:ax.axvspan(5.5,13.5,color='#e3af51',alpha=.15)
    save(fig,'fase')
    fig,axes=plt.subplots(1,2,figsize=(11.4,4.5),layout='constrained')
    ax=axes[0]
    for k,col in zip(['B3','B4','B5'],colors):
        ax.plot(phase.index,phase[k],'o-',ms=4,color=col,label=k)
    ax.set(xlabel='Fase evaluasi',ylabel='Galat absolut rata-rata',xticks=range(11,21));ax.legend(frameon=False)
    ax=axes[1]
    sub=ci.query("reference=='B3' and length==3").iloc[:9].copy()
    for j,r in enumerate(sub.itertuples()):
        ax.plot([r.lo,r.hi],[j,j],color=colors[0],lw=2)
        ax.scatter(r.delta,j,color=colors[2],zorder=3)
    ax.set_yticks(range(len(sub)),sub.scope.replace({'all':'Gabungan'}));ax.invert_yaxis()
    ax.axvline(0,ls='--',color='gray');ax.set_xlabel('Selisih galat B4 − B3 dan IK 95%')
    save(fig,'prakiraan')
    print(group.mean(numeric_only=True).round(6))
if __name__=='__main__':run()
