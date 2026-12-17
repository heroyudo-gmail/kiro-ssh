"""Development-only output contract. Single score, extractive evidence, no free text."""
import l11_10_local as runtime
import json
from pathlib import Path
import argparse

ROOT=runtime.OUT
DEST=ROOT/'extractive'
def main():
    DEST.mkdir(exist_ok=True)
    runtime.OUT=DEST
    (DEST/'inputs.jsonl').write_bytes((ROOT/'inputs.jsonl').read_bytes())
    def prompt(c,arm,seed):
        features=[[k,v] for k,v in c['features'].items()]
        if arm!='B4':features+=c['shap']
        data=dict(scores=c['scores'],evidence={str(i):x for i,x in enumerate(features)})
        if arm=='B6':data['candidates']=runtime.retrieve(c)
        schema={'type':'object','properties':{'attack_pct':{'type':'integer','enum':list(range(101))},
                'evidence_id':{'type':'integer','enum':list(range(len(features)))}},
                'required':['attack_pct','evidence_id'],'additionalProperties':False}
        system=('Estimate the probability of attack for one network flow. Return attack_pct (integer 0-100, 0 means certain benign, 100 certain attack), '
                'then cite one evidence_id from the provided numbered observations. XGB and RF estimate attack probabilities on a 0-1 scale. '
                'A pair is [feature,value]. A triple includes signed SHAP contribution to XGB attack log odds. Candidates are unverified hypotheses.')
        return dict(model='local',messages=[dict(role='system',content=system),dict(role='user',content=json.dumps(data,separators=(',',':')))],
                    response_format={'type':'json_object','schema':schema},max_tokens=48,temperature=.2,seed=seed,stream=False)
    runtime.payload=prompt
    if '--report' in __import__('sys').argv:
        import l11_10_report as summary
        summary.OUT=DEST
        import pandas as pd
        ref=pd.read_csv(ROOT/'predictions_25x1.csv')
        assert set(zip(ref.key,ref.arm,ref.rep))=={t[:3] for t in runtime.tasks(25,1)}
        (DEST/'evaluation.csv').write_bytes((ROOT/'evaluation.csv').read_bytes())
        summary.report(25,1,extractive=True)
    else:
        runtime.main()
if __name__=='__main__':main()

