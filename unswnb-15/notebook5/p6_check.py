"""Check the full comparison grid and save paired descriptive contrasts."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t
out=Path(__file__).resolve().parents[1]/'paper6_results'
df=pd.read_csv(out/'comparisons.csv')
assert len(df)==500 and not df.duplicated(['s','seed','policy']).any()
assert set(df.seed)=={42,1,7,123,2024}
assert set(df.s)=={'S'+str(i) for i in range(1,11)}
assert df.groupby(['s','seed']).policy.nunique().eq(10).all()
assert df.groupby(['s','seed']).hc_total.nunique().eq(1).all()
assert (df.hc_captured<=df.hc_total).all()
assert (df.review<=df.n).all()
assert (df[df.policy!='P20B'].eval('review')==df[df.policy!='P20B'].n//10).all()
auto=df.n-df.review
np.testing.assert_allclose(df.risk,(df.fn+df.fp)/auto.replace(0,np.nan),equal_nan=True)
assert df.set_coverage.notna().sum()==50
rows=[]
for s,g in df.groupby('s'):
    a=g.pivot(index='seed',columns='policy',values='risk')
    h=g.pivot(index='seed',columns='policy',values='hc_captured')
    for k in ['P1','P4','P12','P17','P18','P19','P20Q','P22']:
        d=(a.P8-a[k])*100
        span=t.ppf(.975,4)*d.sem()
        rows.append(dict(s=s,comparator=k,delta_pp=d.mean(),low=d.mean()-span,high=d.mean()+span,
                         delta_hc=(h.P8-h[k]).mean(),lower_risk_seeds=(d<0).sum()))
pd.DataFrame(rows).to_csv(out/'paired.csv',index=False)
print('Changed flows vs P1:',df.groupby('policy').changed_vs_P1.sum().to_dict())
print('No automatic decisions:',(auto==0).sum())
print('500 policy evaluations, 80 paired summaries')
