"""Validate logical arrays, feature order, metadata and external input against the local study."""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
from p03_fit import ROOT, DATA, OUT
HERE=Path(__file__).resolve().parents[2]/'notebook5'
def fingerprints():
    for p in [HERE/'p5_schema.json', ROOT/'data/UNSW_NB15_testing-set.csv']:
        yield p.name,hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    seen=set()
    for tag in ['17train','18train','17test','18test','19test','extra21','extra02']:
        d=OUT/'revision'
        p=(d if tag.startswith('extra') else DATA)/(tag+'.npz')
        with np.load(p,allow_pickle=False) as z:
            meta=pd.read_csv(d/(tag+'.csv'),dtype={'id':'uint64'})
            np.testing.assert_array_equal(z['ids'],meta.id)
            np.testing.assert_array_equal(z['y'],(meta.family!='benign').astype(int))
            if len(set(z['ids']))!=len(meta) or seen.intersection(z['ids']):
                raise ValueError('Duplicate ids: '+tag)
            seen.update(z['ids'])
            for key in ['x','y','ids']:
                a=np.ascontiguousarray(z[key])
                h=hashlib.sha256(str((a.shape,a.dtype.str)).encode())
                h.update(a.tobytes())
                yield tag+'/'+key,h.hexdigest()
        yield tag+'/metadata',hashlib.sha256((d/(tag+'.csv')).read_bytes().replace(b'\r\n',b'\n')).hexdigest()
if __name__=='__main__':
    expected=dict(line.split() for line in (HERE/'inputs.sha256').read_text().splitlines())
    found=dict(fingerprints())
    diff=[k for k in set(expected)|set(found) if expected.get(k)!=found.get(k)]
    if diff:raise ValueError('Input mismatch: '+str(diff))
    print('Verified',len(found),'fingerprints across seven CIC panels, schema and UNSW input.')
