"""Offline proxy audit. No API requests and no notebook execution."""
import ast,json
from l11_07_audit import HERE,OUT,pd,np
nb=json.loads((HERE/'l11_03.ipynb').read_text('utf8'))
code='\n'.join(''.join(c['source']) for c in nb['cells'] if c['cell_type']=='code')
refs=ast.literal_eval(ast.parse(code[code.index('VALID_MITRE_BY_CAT ='):].split('\n}')[0]+'\n}').body[0].value)
kb=json.loads((HERE/'out_l11_03/l11_03_mitre_kb.json').read_text('utf8'))
sample=pd.read_csv(HERE/'out_l11_02/l11_02_triage_sample.csv.gz').set_index('flow_idx')
def retrieve(r):
    keys={str(r.proto).lower(),str(r.service).lower(),str(r.state).upper()}
    for cond,key in [(r.rate>10000 or r.sload>1e6,'high_rate'),(r.dpkts==0,'dpkts=0'),(r.sttl>=250,'sttl=254'),(r.dttl==0,'dttl=0'),(r.sbytes<600 and r.dbytes==0,'low_bytes')]:
        if cond:keys.add(key)
    keys.update(it['feat'] for it in json.loads(r.shap_top5_json))
    return sorted(kb,key=lambda e:-len(keys.intersection(e['keywords'])))[:3]
rows=[]
for method in ['gemini','dry_run']:
    path=HERE/f'out_l11_03/l11_03_results_{method}.csv.gz'
    for d in pd.read_csv(path,keep_default_na=False).to_dict('records'):
        if d['true_label']!=1:continue
        ref=refs[d['true_attack_cat']]
        candidates=retrieve(sample.loc[d['flow_idx']])
        hits=[1/i for i,e in enumerate(candidates,1) if e['technique_id'] in ref['techniques']]
        tac=int(d['mitre_tactic_id'] in ref['tactics'])
        tech=int(d['mitre_technique_id'] in ref['techniques'])
        rows.append(dict(method=method,flow_idx=d['flow_idx'],category=d['true_attack_cat'],hit3=int(bool(hits)),rr3=max(hits,default=0),tactic=tac,technique=tech,either=max(tac,tech),in_candidates=int(d['mitre_technique_id'] in [c['technique_id'] for c in candidates])))
data=pd.DataFrame(rows)
assert len(data)==452 and not data.duplicated(['method','flow_idx']).any()
data.to_csv(OUT/'mapping.csv',index=False)
print(data.drop(columns='flow_idx').groupby('method').mean(numeric_only=True).round(4).to_string())
