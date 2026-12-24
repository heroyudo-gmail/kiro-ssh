"""Matched local contributions for the first sampled recovered attack, seed 42."""
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from p01_prepare import OUT, FIG

def plot():
    data=pd.read_csv(OUT/'local.csv',dtype={'id':str})
    fig,axes=plt.subplots(1,2,figsize=(12,4.2),layout='constrained')
    for year,ax in zip([17,18],axes):
        rows=data.query("source_year == @year and group == 'recovered' and seed == 42")
        assert rows.id.nunique()==1
        v=rows.pivot(index='feature',columns='model',values='phi')
        assert v.shape==(76,2)
        v=v.loc[v.abs().max(axis=1).nlargest(5).index[::-1]]
        v.plot.barh(ax=ax,color=['#17688a','#c45522'],width=.78)
        ax.axvline(0,color='#303030',lw=.8)
        ax.set(xlabel='SHAP contribution (log-odds)',ylabel='',title=f'20{year} to 20{35-year}')
        ax.legend(title=None,loc='lower right',fontsize=8)
    fig.savefig(FIG/'p4_local_day.png',dpi=220)
    plt.close(fig)
if __name__=='__main__':
    plot()
