"""Trace 2018 test panel construction and verify every retained ID in order."""
from p04_audit import panel, names, OUT, ROOT, HERE, ast, json, np, pd

def trace():
    code=next(''.join(c['source']) for c in json.loads((HERE.parent/'notebook_xai/01_preprocessing.ipynb').read_text('utf8'))['cells'] if 'ALIAS =' in ''.join(c['source']))
    aliases=ast.literal_eval(code.split('ALIAS =',1)[1].split('def norm_colname')[0].strip())
    def norm(s):
        s=' '.join(s.replace('\ufeff','').lower().split())
        return aliases.get(s,s)
    rng=np.random.default_rng(2404)
    for r in pd.read_csv(OUT/'files.csv').itertuples():
        if r.split=='18test':break
        rng.random(r.raw)
    pieces=[]
    for a in pd.read_csv(ROOT/'CICDDoS2018/data'/r.file,chunksize=40000,encoding='latin1',low_memory=False):
        a.columns=[norm(c) for c in a.columns]
        lab=a.label.str.strip().str.lower()
        valid=lab.notna() & ~lab.isin(['label',''])
        if not valid.all():print('Excluded:',lab[~valid].value_counts(dropna=False))
        a=a.loc[valid]
        lab=lab.loc[valid]
        x=a[names].apply(pd.to_numeric,errors='coerce').astype('float32').replace([np.inf,-np.inf],np.nan)
        pieces.append(pd.DataFrame(dict(family=lab,id=pd.util.hash_pandas_object(x,index=False),priority=rng.random(len(x)))))
    raw=pd.concat(pieces,ignore_index=True)
    sampled=raw.nsmallest(60000,'priority')
    unique=sampled.drop_duplicates('id')
    previous=np.concatenate([panel(s)[2] for s in ('17train','18train','17test')])
    filtered=unique[~unique.id.isin(previous)]
    meta=pd.read_csv(OUT/'audit_metadata.csv',dtype={'id':'uint64'}).set_index('id')
    overlaps=[]
    for key in ('17train','18train','17test'):
        _,labels,other=panel(key)
        for j in np.flatnonzero(np.isin(other,unique.id)):
            h=other[j]
            overlaps.append(dict(panel=key,previous_binary=int(labels[j]),previous_family=meta.loc[h,'family'] if key=='18train' else 'not tracked',test_family=unique.loc[unique.id.eq(h),'family'].iloc[0]))
    cross=pd.DataFrame(overlaps).value_counts().reset_index(name='n')
    print(cross.to_string(index=False))
    cross.to_csv(OUT/'audit_overlap.csv',index=False)
    final=filtered.head(20000)
    _,y,ids=panel('18test')
    assert np.array_equal(ids,final.id.to_numpy())
    assert np.array_equal(y,final.family.ne('benign').to_numpy())
    stats=[]
    for stage,d in [('raw',raw),('sample',sampled),('unique',unique),('disjoint',filtered),('cap',final)]:
        stats.append(dict(stage=stage,total=len(d),**d.family.value_counts().to_dict()))
    report=pd.DataFrame(stats)
    print(report.to_string(index=False))
    report.to_csv(OUT/'audit_attrition.csv',index=False)
    g=sampled.groupby('id').family.nunique()
    print('Mixed-label hashes:',(g>1).sum())
    print('SlowHTTPTest sampled unique hashes:',sampled.loc[sampled.family.str.contains('slowhttptest'),'id'].nunique())
if __name__=='__main__':trace()
