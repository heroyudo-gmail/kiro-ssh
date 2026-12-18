"""Check local raw units, protocol mapping, and isolate D2 groups."""
import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import f1_score,matthews_corrcoef
from xgboost import XGBClassifier
from l12_10_joint import load_data,mapped,FEATURES,OUT as PREV
from l12_14_transfer import OUT

def main():
    OUT.mkdir(exist_ok=True)
    a,b,c=load_data()
    fit,cal,_=np.split(np.random.default_rng(42).permutation(len(a)),[-40000,-20000])
    train=mapped(a,"D2")
    target=mapped(c,"D2")
    assert (target.tcp+target.udp<=1).all()
    print(pd.crosstab(c.proto,c.label))
    rows=[]
    for name,extra in [("D1",[]),("protocol",["tcp","udp"]),("derived",["share","pps"]),
                       ("D2",["tcp","udp","share","pps"])]:
        features=FEATURES+extra
        model=XGBClassifier(n_estimators=100,max_depth=5,learning_rate=.1,n_jobs=2,random_state=42)
        model.fit(train.iloc[fit][features],a.label.iloc[fit])
        raw=lambda x:model.predict_proba(x[features])[:,1].astype(float)
        iso=IsotonicRegression(out_of_bounds="clip").fit(raw(train.iloc[cal]),a.label.iloc[cal])
        p=iso.predict(raw(target))
        if name in ("D1","D2"):
            np.testing.assert_allclose(p,np.load(PREV/f"{name}_arrays.npz")["CIC"][:,0])
        rows.append(dict(features=name,F1=f1_score(c.label,p>=.5),
                         MCC=matthews_corrcoef(c.label,p>=.5)))
    df=pd.DataFrame(rows)
    df.to_csv(OUT/"mapping.csv",index=False)
    print(df)

if __name__=="__main__":
    main()
