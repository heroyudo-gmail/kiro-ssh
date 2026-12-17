"""Frozen pilot 2 prompt. Exclude first 25 IDs in both panels."""
import json,sys
import l11_10_control as ctrl
import l11_10_local as rt
import pandas as pd

DEST=ctrl.ROOT.parent/'out_l11_11'
def configure():
    ctrl.DEST=DEST
    rt.OFFSET=25
    pilots=set(pd.read_csv(ctrl.ROOT/'predictions_25x1.csv').key)
    cases=[json.loads(s) for s in (ctrl.ROOT/'inputs.jsonl').read_text().splitlines()]
    ids=[c['key'] for c in cases if 25<=int(c['key'].split('-')[-1])<525]
    assert len(pilots)==50 and len(set(ids))==1000 and not pilots.intersection(ids)
    for ds in ('CIC','UNSW_size'):
        assert [c['key'] for c in cases if c['dataset']==ds]==[f'{ds}-{i:04d}' for i in range(1000)]
    DEST.mkdir(exist_ok=True)
    (DEST/'ids.txt').write_text('\n'.join(ids))
if __name__=='__main__':
    configure()
    sys.argv=[sys.argv[0],'--per-domain','500','--repeats','3']
    ctrl.main()
