"""Score only complete local pilots. Never send evaluation labels to inference."""
from l11_10_local import OUT, SHA, retrieve, tasks
import json
import pandas as pd
import numpy as np
from sklearn.metrics import matthews_corrcoef
from pathlib import Path

def read_jsonl(file):
    return [json.loads(l) for l in (OUT/file).read_text('utf8').splitlines()]
def metrics(y,p):
    pred=np.asarray(p).astype(int)
    fp=int(((y==0)&(pred==1)).sum())
    fn=int(((y==1)&(pred==0)).sum())
    return dict(n=len(y),attacks=int(y.sum()),fp=fp,fn=fn,accuracy=float(np.mean(pred==y)),
                mcc=matthews_corrcoef(y,pred),J5=fp+5*fn)
def report(n=25,repeats=1,extractive=False):
    expected={(k,arm,rep,h) for k,arm,rep,h,_ in tasks(n,repeats)}
    data=[r for r in read_jsonl('qwen3b.jsonl') if (r['key'],r['arm'],r['rep'],r['prompt_hash']) in expected]
    assert len(data)==len(expected)==len(set((r['key'],r['arm'],r['rep']) for r in data)), 'Incomplete run'
    assert all(r['model_sha256']==SHA for r in data)
    inputs={r['key']:r for r in read_jsonl('inputs.jsonl')}
    labels=pd.read_csv(OUT/'evaluation.csv').set_index('key')
    assert labels.index.is_unique
    records=[]
    for r in data:
        k=r['key'];arm=r['arm'];c=inputs[k]
        label=labels.loc[k]
        fallback=label.xgb>=.5
        score=r['output']['attack_pct']/100 if r['valid'] else label.xgb
        if extractive:
            hard=int(score>=.5)
            if r['valid']:
                choices=list(map(list,c['features'].items()))+(c['shap'] if arm!='B4' else [])
                index=r['output']['evidence_id']
                assert 0<=index<len(choices) and choices[index]==r['output']['source']
        else:
            hard=int(r['output']['verdict']=='Attack') if r['valid'] else int(fallback)
        records.append(dict(key=k,rep=r['rep'],arm=arm,dataset=c['dataset'],valid=r['valid'],y=label.y,
            candidates=len(retrieve(c)),latency=r['latency'],tokens=r['usage']['completion_tokens'],
            input_tokens=r['usage']['prompt_tokens'],hard=hard,score=score,consistent=(score>=.5)==hard,
            B0=fallback,B2=.6*label.xgb+.4*label.rf>=.5,B3=label['stack']>=.5,B7=(label.xgb+score)/2>=.5))
    frame=pd.DataFrame(records)
    assert len(frame)==n*2*3*repeats
    result=[];perf=[]
    for (ds,rep,arm),v in frame.groupby(['dataset','rep','arm']):
        y=v.y.to_numpy()
        result.append(dict(dataset=ds,rep=rep,arm=arm,**metrics(y,v.hard)))
        if arm=='B6':
            for key in ['B0','B2','B3','B7']:
                result.append(dict(dataset=ds,rep=rep,arm=key,**metrics(y,v[key])))
        perf.append(dict(dataset=ds,rep=rep,arm=arm,valid=v.valid.sum(),inconsistent=(v.valid&~v.consistent).sum(),
            hits=(v.candidates>0).sum() if arm=='B6' else None,
            median_s=v.latency.median(),p95_s=v.latency.quantile(.95),avg_input=v.input_tokens.mean(),avg_output=v.tokens.mean()))
    res=pd.DataFrame(result).sort_values(['dataset','rep','arm'])
    speed=pd.DataFrame(perf)
    for key,d in [('metrics',res),('performance',speed),('predictions',frame)]:
        d.to_csv(OUT/f'{key}_{n}x{repeats}.csv',index=False)
    print(res.round(4).to_string(index=False))
    print(speed.round(2).to_string(index=False))
    print('Total',len(data),'valid',frame.valid.sum(),'tokens',frame.tokens.sum(),'P50/P95',frame.latency.quantile([.5,.95]).to_list())
if __name__=='__main__':
    import sys
    report(*map(int,sys.argv[1:]))
