from forecast import *
from prepare import ROOT
df=pd.read_csv(OUT/'new_summary.csv')
review=pd.read_csv(OUT/'review2.csv')
p=pd.read_csv(OUT/'new_predictions.csv')
assert set(df.group)=={'initial','S3','S4','S5'}
assert not p.isna().any().any()
s=df.query("tag=='main' and mode=='separate' and target!='delta'")
assert len(s)==48
main=s.query("group=='initial' and m==2 and target=='brier'").iloc[0]
assert abs(main.B4-.008172)<1e-6 and abs(main.B3-.008127)<1e-6
assert list(review.query("threshold==0 and k==1").hits[:4].round())[:1]==[103]
assert review.query("threshold==0 and k==1 and method=='B4'").hits.item()==136
assert review.query("threshold==0 and k==1 and method=='B3'").hits.item()==148
def table(d):
    def fmt(x):
        if pd.isna(x):return '—'
        return f'{x:.6f}'.replace('.',',') if isinstance(x,float) else str(x)
    return '\n'.join(['| '+' | '.join(map(fmt,r))+' |' for r in [d.columns,['---']*len(d.columns),*d.itertuples(index=False,name=None)]])
rows=['# Evaluasi tambahan','initial menggabungkan lima urutan awal. Nilai B0–B5 adalah MAE. Kolom diff, lo dan hi menyatakan selisih B4 − B3 dan batas interval bootstrap blok 95%. Untuk pemeriksaan, lo dan hi memakai satuan jumlah temuan. Tanda garis menunjukkan nilai yang tidak diestimasi.']
for title,d in [('Empat target',s[['group','m','target','B0','B1','B2','B3','B4','B5','diff','lo','hi']]),
    ('Kontrol diagnostik',s[['group','m','target','B3','B4','IG','Noise','Lag1','Lag2','Feat','Geo']]),
    ('Pelatihan pemantau dan sensitivitas IG',df.query("target=='brier' and (mode!='separate' or tag!='main')")[['group','m','tag','mode','B3','B4','diff','lo','hi']]),
    ('Kelengkapan M2 pada seed 42',pd.read_csv(OUT/'ig2.csv')),
    ('Pemeriksaan M2',review)]:
    rows.extend(['## '+title,table(d)])
q=p.query("mode=='separate' and tag=='main' and c==2 and method in ['B3','B4'] and sc in ['S3','S4','S5'] and target=='brier' and m==2").copy()
q['window']=np.where(q.t==10,'11','12–20')
w=q.pivot_table(index=['sc','window'],columns='method',values='ae').reset_index()
rows.extend(['## K2 pada fase transisi dan sesudahnya, MAE Brier M2',table(w)])
(ROOT/'notebook10'/'tambahan.md').write_text('\n\n'.join(rows)+'\n',encoding='utf8')
print(s.query("group=='initial' or (m==2 and target=='brier')")[['group','m','target','B3','B4','diff','lo','hi']].to_string(index=False))
print(df.query("group=='initial' and m==2 and tag=='main' and target=='brier'").round(6).to_string(index=False))
print(review.query("threshold==0").round(4).to_string(index=False))
print(w)
