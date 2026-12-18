from detector import *
if __name__=='__main__':
    if not all((out/f).exists() for f in ['count.txt','detector.joblib']):
        raise FileNotFoundError('Run audit.py and detector.py before scoring')
    m,h=joblib.load(out/'detector.joblib')
    rows=[];logs=[]
    with threadpool_limits(1):
        for i in range(int((out/'count.txt').read_text())):
            a=pd.read_pickle(out/f'part{i:03}.pkl')
            assert a.Timestamp.dt.strftime('%Y%m%d').eq('20180220').all()
            t=a.Timestamp.dt.hour*3600+a.Timestamp.dt.minute*60+a.Timestamp.dt.second
            t=t+43200*(t<8*3600)
            p=m.predict_proba(a[features])[:,1]
            b=pd.DataFrame(dict(time=t,arrival=t+np.ceil(a['Flow Duration'].clip(lower=0)/1e6),
                asset=a['Dst IP'],peer=a['Src IP'],port=a['Dst Port'],proto=a.Protocol,
                p=p,y=a.Label.ne('Benign').astype(int),family=a.Label))
            b['minute']=b.time//60
            logs.append(b.assign(sq=(b.p-b.y)**2,alarm=b.p>=h).groupby(['minute','family']).agg(n=('p','size'),sq=('sq','sum'),alerts=('alarm','sum')).reset_index())
            rows.append(b[(p>=min(.5,h))|(b.y==1)].copy())
    x=pd.concat(rows).sort_values('arrival',kind='stable').reset_index(drop=True)
    x.to_pickle(out/'events.pkl')
    l=pd.concat(logs).groupby(['minute','family']).sum().reset_index()
    l.to_csv(out/'traffic.csv',index=False)
    print(l.groupby('family').sum(),x.groupby('family').agg({'time':['min','max'],'asset':'nunique','peer':'nunique','p':['min','max']}))
    print(x[x.y==1].groupby(x.time//300).agg(n=('p','size'),p=('p','mean'),alerts=('p',lambda s:(s>=h).sum())))
