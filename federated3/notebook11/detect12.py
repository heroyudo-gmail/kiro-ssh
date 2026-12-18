from detector import *
from sklearn.metrics import roc_curve
def predict(model,x):
    return np.concatenate([model.predict_proba(x.iloc[i:i+100000][features])[:,1] for i in range(0,len(x),100000)])
def develop():
    tr=pd.read_pickle(out/'DrDoS_NTP_dev.pkl')
    val=pd.concat([pd.read_pickle(out/(n+'_dev.pkl')) for n in ['UDPLag','Syn']],ignore_index=True)
    assert tr['at'].max()<val.start.min()
    train=tr.groupby('y').sample(14000,random_state=42)
    m,_=joblib.load(out/'detector.joblib')
    d=HistGradientBoostingClassifier(max_iter=80,max_leaf_nodes=15,random_state=42).fit(train[features],train.y)
    scores=[]
    for i,model in enumerate([m,d],1):
        p=predict(model,val)
        f,t,h=roc_curve(val.y,p,drop_intermediate=False)
        ix=np.flatnonzero(f<=.01)
        j=ix[np.argmax(t[ix])]
        scores.append([i,h[j],f[j],t[j]])
        print(scores[-1],flush=True)
    pd.DataFrame(scores,columns=['D','threshold','FPR','TPR']).to_csv(out/'calibration.csv',index=False)
    joblib.dump((m,d,scores),out/'models12.joblib')
if __name__=='__main__':
    with threadpool_limits(1):develop()
