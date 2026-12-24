"""Render figures and tabular supplement from the saved aggregate CSV files."""
from p03_fit import OUT,FIG,pd,np,ROOT
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
def read(k):return pd.read_csv(OUT/f'{k}.csv')
def table(header,rows):
    def fmt(x):
        if pd.isna(x):return '—'
        if isinstance(x,(float,np.floating)):return f'{x:.4f}'.replace('.',',')
        return str(x)
    return '\n'.join('| '+' | '.join(map(fmt,r))+' |' for r in [header,['---']*len(header),*rows])
def render():
    FIG.mkdir(exist_ok=True)
    plt.rcParams.update({'font.size':10,'axes.spines.right':False,'axes.spines.top':False,'axes.grid':True,'grid.alpha':.2,'axes.axisbelow':True})
    color=['#657686','#225db0','#008370','#9b4287','#d45412','#654618']
    policies=['P0','P1','P4','P6','P8','P10']
    data=read('metrics')
    assert len(data)==(30*11-12)*6
    assert data.groupby(['s','seed','budget']).coverage.nunique().max()==1
    assert data.query('budget==0').groupby(['s','seed']).risk.nunique().max()==1
    m=data.query('budget==10')
    def chart(title,xlab,ylab):
        fig,axs=plt.subplots(2,3,figsize=(12,7))
        fig.subplots_adjust(top=.85,bottom=.14,left=.085,right=.97,wspace=.33,hspace=.42)
        fig.suptitle(title,fontsize=16,weight='bold',color='#16354a',y=.98)
        fig.supxlabel(xlab,y=.035,fontsize=11)
        fig.supylabel(ylab,x=.008,fontsize=11)
        for i,(ax,t) in enumerate(zip(axs.flat,['2017 → 2017','2018 → 2018','2017 → 2018','2018 → 2017','2017 → 2019','2018 → 2019'])):
            ax.set_title(f'S{i+1}   {t}',loc='left',weight='bold',fontsize=11)
        return fig,axs.flat
    def save(fig,name,ax):
        fig.legend(*ax.get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.5,.947),ncol=6,frameon=False)
        fig.savefig(FIG/(name+'.png'),dpi=190)
        plt.close(fig)
    bins=read('bins')
    fig,axes=chart('Kalibrasi probabilitas serangan','Rerata probabilitas prediksi','Proporsi serangan teramati')
    for i,ax in enumerate(axes,1):
        ax.plot([0,1],[0,1],ls='--',color='#919ca4')
        for model,c in zip(['raw','Platt','isotonic'],[color[1],color[2],color[4]]):
            sub=bins[(bins.s==f'S{i}')&(bins.model==model)]
            x,y,w=np.array([[np.average(v.pred,weights=v.n),np.average(v.obs,weights=v.n),v.n.sum()] for _,v in sub.groupby('bin')]).T
            ax.plot(x,y,color=c,lw=1,label={'raw':'Mentah','Platt':'Platt','isotonic':'Isotonik'}[model])
            ax.scatter(x,y,s=10+80*w/w.sum(),color=c,alpha=.7)
        ax.set(xlim=(-.03,1.03),ylim=(-.03,1.03))
    save(fig,'kalibrasi',ax)
    curves=read('curves').groupby(['s','policy','pct']).risk.mean()
    fig,axes=chart('Risiko pada keputusan otomatis','Cakupan otomatis (%)','Kesalahan di antara keputusan otomatis (%)')
    for i,ax in enumerate(axes,1):
        for k,c in zip(policies,color):
            v=curves.loc[f'S{i}',k]
            ax.plot(v.index,100*v.values,color=c,label=k,ls='--' if k in ['P0','P6'] else '-',lw=1.7)
        ax.axvline(90,ls=':',color='black',lw=.9)
        ax.set(xlim=(0,100),ylim=(0,103))
    save(fig,'risiko',ax)
    fig,axes=chart('Kesalahan awal yang masuk daftar tinjauan','Kebijakan pada kuota 10%','Proporsi kesalahan awal (%)')
    for i,ax in enumerate(axes,1):
        z=m[m.s==f'S{i}'].groupby('policy')[['capFP','capFN']].mean().loc[policies]
        for col,dx,c in [('capFP',-.18,color[1]),('capFN',.18,color[4])]:
            ax.bar(np.arange(len(z))+dx,100*z[col],.36,label=col[-2:],color=c)
            for j,v in enumerate(z[col]):
                if np.isnan(v):ax.text(j+dx,3,'–',ha='center')
        ax.set_xticks(range(len(z)),policies);ax.set_ylim(0,105)
    save(fig,'tinjauan',ax)
    blocks=['# Lampiran hasil Paper 5','P5–P8 pada S2, S4 dan S6 memakai empat seed. Kebijakan lainnya memakai lima seed. Tanda — menunjukkan penyebut nol. Biaya J adalah biaya parsial per aliran.']
    for k,title,group,cols in [
        ('calibration','Kalibrasi dan ambang sumber',['s','model'],['brier','ece','tau','mcc','tuned_risk','raw_mcc']),
        ('metrics','Kuota 10%',['s','policy'],['risk','aurc','fp','fn','fpr','fnr','capFP','capFN','correct_deferred']),
        ('high_confidence','Kesalahan berkeyakinan tinggi',['s','policy','t','error'],['total','captured','missed','share']),
        ('overlap','Kesalahan berkeyakinan tinggi pada ambang 0,95',['s','error'],['only8','only6','both','neither']),
        ('conformal','Aturan konformal alami dan Jaccard P9 dengan P1',['s'],['coverage','automatic','risk','empty','double','jaccard'])]:
        df=m if k=='metrics' else read(k)
        agg=df.groupby(group)[cols].mean().reset_index()
        blocks.extend(['## '+title,table(agg.columns,agg.values.tolist())])
    for k in ['bootstrap','bench']:
        df=read(k);blocks.extend(['## '+k,table(df.columns,df.values.tolist())])
    cost=read('cost')
    z=cost.query('budget==10 and c==0.1').pivot_table(index=['s','policy'],columns='r',values='J').reset_index()
    blocks.extend(['## Sensitivitas biaya pada kuota 10% dan c = 0,1',table(['Skenario','Kebijakan','r=1','r=5','r=10','r=20'],z.values.tolist())])
    (ROOT/'notebook5/hasil.md').write_text('\n\n'.join(blocks)+'\n',encoding='utf8')
    print(z.query("s in ['S3','S4'] and policy in ['P0','P1','P4','P6','P8']").round(4))
if __name__=='__main__':render()
