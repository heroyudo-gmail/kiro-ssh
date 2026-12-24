"""Paired post-hoc decision audit. No new fitting or threshold tuning."""
import pandas as pd
import numpy as np
from p09_prepare import D

def audit():
    data=pd.read_csv(D/'runs.csv')
    keys=['day','budget','model','seed']
    wide=data.pivot(index=keys,columns='method',values='mcc0')
    d=data[data.method=='policy'].set_index(keys).join(wide)
    d['ungated']=np.select([d.action=='retain',d.action=='refit'],[d.T1,d.refit],d.O3raw)
    d['accepted']=d.gate=='pass'
    assert np.allclose(d.policy,np.where(d.accepted,d.ungated,d.T1))
    d['delta_gate']=d.policy-d.ungated
    d['delta_static']=d.policy-d.T1
    d['helped']=d.delta_gate>1e-10
    d['hurt']=d.delta_gate< -1e-10
    d['verify_normal']=d.index.get_level_values('budget')*45-d.verify_pos
    d['feasible_fpr']=d.verify_normal>=35
    d['attacks']=d.tp+d.fn
    d['gain_per_100_labels']=100*d.delta_static/d.labels
    summary=d.groupby(keys[:-1]).agg(
        attacks=('attacks','first'),accepted=('accepted','sum'),helped=('helped','sum'),
        hurt=('hurt','sum'),feasible_fpr=('feasible_fpr','sum'),static=('T1','mean'),
        ungated=('ungated','mean'),policy=('policy','mean'),gain_per_100_labels=('gain_per_100_labels','mean'))
    summary.to_csv(D/'decision_audit.csv')
    print(d.groupby(['day','budget'])[['helped','hurt','accepted','feasible_fpr']].sum())
    print(d.gate.value_counts())

if __name__=='__main__':
    audit()
