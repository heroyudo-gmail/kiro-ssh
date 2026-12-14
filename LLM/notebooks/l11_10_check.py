"""Narrow textual check. Does not measure overall explanation faithfulness."""
import re,json
from l11_10_local import OUT
import pandas as pd

def audit(n=25):
    cases={v['key']:v for v in map(json.loads,(OUT/'inputs.jsonl').read_text('utf8').splitlines())}
    rows=[]
    for v in map(json.loads,(OUT/'qwen3b.jsonl').read_text('utf8').splitlines()):
        if int(v['key'].split('-')[-1])>=n or v['rep']!=0 or not v['valid']:continue
        case=cases[v['key']]
        reason=v['output']['reason']
        fields=set(case['features'])
        if v['arm']!='B4':fields.update(f[0] for f in case['shap'])
        cited=[s for s in fields if re.search(r'(?<!\w)'+re.escape(s)+r'(?!\w)',reason,re.I)]
        matches=re.findall(r'\b(positive|negative)\s+SHAP\s+(?:value|contribution|score)\s+(?:of|is)\s*([+-]?\d+(?:\.\d+)?)',reason,re.I)
        wrong=any((sign.lower()=='positive' and float(num)<0) or (sign.lower()=='negative' and float(num)>0) for sign,num in matches)
        rows.append(dict(key=v['key'],arm=v['arm'],mention=bool(cited),explicit=bool(matches),contradiction=wrong))
    df=pd.DataFrame(rows)
    df.to_csv(OUT/f'check_{n}.csv',index=False)
    print(df.groupby('arm')[['mention','explicit','contradiction']].sum())
    print(df.loc[df.contradiction,['key','arm']].to_string(index=False))
if __name__=='__main__':audit()
