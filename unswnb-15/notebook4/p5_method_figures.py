"""Paper 5, Figures 1–4. Run with Python and Matplotlib from any directory.
The experimental outputs retain their original out_p4 directory name.
"""
import csv
from decimal import Decimal, ROUND_HALF_UP
import re
from pathlib import Path
from collections import Counter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'figure-p5-method'
OUT.mkdir(exist_ok=True)
DATA = ROOT / 'out_p4'
paper = (ROOT / 'paper5.md').read_text(encoding='utf8')
setup = paper.split('## 4. Experimental Setup')[1].split('## 5. Results')[0]
tables = [[[s.strip() for s in line.strip('|').split('|')] for line in tbl.splitlines()[2:]]
          for tbl in re.findall(r'(?m)(?:^\|.*\|\n)+',setup)]
panels, policies = tables
def csv_rows(name):
    with (DATA / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

audit = csv_rows('audit.csv')
for key, row, r in zip(['17train','18train','17test','18test','19test'],panels,audit,strict=True):
    assert r['split']==key
    assert row[2:] == [r[k] for k in ('unique','overlap_removed','n','attack','missing')]
assert [r[0] for r in policies]==['B'+str(i) for i in range(6)]
assert [r[2] for r in policies]==['Tidak','n','Tidak','Tidak','Sisa 20% terpisah','Tidak']
assert '80%' in policies[4][1]
budget = 500
metrics = csv_rows('metrics.csv')
runs = Counter((r['method'],int(r['budget'])) for r in metrics)
for method in ('B1','B2','B3','B4'):
    for n in [50,250,500,2500,5000]:
        assert runs[method,n]==20   # 2 directions x 2 models x 5 seeds
assert runs['B0',0]==runs['B5',50000]==20
fit = budget*4//5
audit_b4 = [r for r in csv_rows('audit_b4.csv') if int(r['budget'])==budget]
assert {r['part'] for r in audit_b4}=={'fit','cal'}
for r in audit_b4:
    assert sum(float(v) for v in list(r.values())[8:])==(fit if r['part']=='fit' else budget-fit)

ink,blue,green,orange = '#162F47','#315B93','#006C64','#AD4617'
pale,mint,sand,light = '#EDF3FA','#E3F3F0','#FFF0E4','#F2F5F8'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'path','svg.hashsalt':'paper5'})
def start(h):
    global fig,ax,labels
    labels=[]
    fig=plt.figure(figsize=(10,h/100),dpi=100)
    ax=fig.add_axes([0,0,1,1],xlim=(0,1000),ylim=(h,0))
    ax.axis('off')

def label(x,y,s,size=12,c=ink,strong=False,align='center',space=980):
    obj=ax.text(x,y,s,va='center',ha=align,fontsize=size,color=c,
                fontweight='bold' if strong else 'normal',zorder=5)
    labels.append((obj,space))

def rect(x,y,w,h,c):
    ax.add_patch(Rectangle((x,y),w,h,fc=c,ec='none'))
def node(x,y,w,head,detail,fill=pale,c=blue,h=84):
    ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=0,rounding_size=8',
                                lw=1.15,ec=c,fc=fill,zorder=2))
    label(x,y-15,head,13.5,'white' if fill==ink else c,True,space=w-12)
    label(x,y+14,detail,12,'white' if fill==ink else ink,space=w-10)
def arrow(x,y,xx,yy):
    ax.annotate('',xy=(xx,yy),xytext=(x,y),arrowprops=dict(arrowstyle='-|>',color=ink,
        mutation_scale=15,lw=1.25,shrinkA=0,shrinkB=0))
def line(x,y,u,v,c=ink):
    ax.plot([x,u],[y,v],lw=1.15,c=c,zorder=1)
def save(name):
    fig.canvas.draw()
    for obj,w in labels:
        b=obj.get_window_extent()
        if b.width>w or b.x0<0 or b.x1>1000 or b.y0<0 or b.y1>fig.bbox.height:
            raise ValueError((name,obj.get_text(),b.width,w))
    fig.savefig(OUT/(name+'.png'),dpi=300)
    fig.savefig(OUT/(name+'.svg'),metadata={'Date':None})
    plt.close(fig)

# 1. Parallel experiments. No arrow returns from test explanations to selection.
start(610)
node(500,55,954,'Bidirectional transfer   ·   CIC-IDS2017  ↔  CSE-CIC-IDS2018',
     'Separate early data from held-out test days. Use 76 common predictors.',ink,ink)
line(500,97,500,120)
line(254,120,746,120)
for x in [254,746]:
    arrow(x,120,x,143)
node(254,185,460,'Label allocation   ·   B0–B5','XGBoost and Random Forest')
node(746,185,460,'Feature selection   ·   F0–F5','XGBoost with source and shift rankings',mint,green)
label(254,251,'Train, tune the threshold, or do both',12)
label(746,251,'Test equal-sized subsets and feature removal',12)
for x in [254,746]:
    arrow(x,271,x,302)
node(500,344,954,'Evaluate on the same held-out target flows',
     'Compare ranking (ROC-AUC) with decisions (MCC, recall and false positive rate).',ink,ink)
for x in [254,746]:
    arrow(x,386,x,424)
node(254,466,460,'Compare predictive performance','Across directions, budgets and feature sets')
node(746,466,460,'Explain matched XGBoost predictions','TreeSHAP: B0 vs. B3 (500 target labels)',mint,green)
rect(23,535,954,57,light)
label(500,563,'Test labels and test-set explanations are used only after prediction.',13,ink,True)
save('fig1_method')

# 2. Transition categories are conceptual, not measured frequencies.
start(545)
node(500,55,954,'Same attack flow ID   ·   Two XGBoost predictions',
     'B0: source model     |     B3: source data plus 500 labeled target flows',ink,ink)
label(604,134,'After adaptation (B3)',14,ink,True)
for x,t in [(417,'Missed (FN)'),(790,'Detected (TP)')]:
    label(x,172,t,13,blue,True)
label(118,185,'Before (B0)',13,ink,True)
for y,t in [(248,'Missed (FN)'),(371,'Detected (TP)')]:
    label(117,y,t,13,blue,True)
for x,y,code,t,fill,c in [(417,248,'FN → FN','Still missed',light,ink),
                          (790,248,'FN → TP','Detection recovered',mint,green),
                          (417,371,'TP → FN','Detection lost',sand,orange),
                          (790,371,'TP → TP','Still detected',light,ink)]:
    rect(x-180,y-54,360,108,fill)
    label(x,y-14,code,16,c,True)
    label(x,y+18,t,13,c)
label(500,464,'FN = false negative     ·     TP = true positive',12)
label(500,507,'For recovered attacks, compare signed TreeSHAP values on the same flows.',12.5,ink,True)
save('fig2_transitions')

# 3. Composition is normalized per panel. Retained counts use Table 1.
start(536)
label(28,29,'Attack prevalence by panel',15,ink,True,'left')
for x,c,t in [(585,blue,'Benign'),(735,orange,'Attack')]:
    rect(x,19,24,19,c)
    label(x+33,29,t,12,ink,False,'left')
for x,t in [(26,'Dataset and split'),(711,'Attack share'),(841,'Attacks'),(946,'Total')]:
    label(x,82,t,11.5,ink,True,'left' if x==26 else 'center')
names=[('2017  ·  Initial pool','Mon–Thu'),('2018  ·  Initial pool','14–15 Feb'),
       ('2017  ·  Test','Fri'),('2018  ·  Test','16 Feb'),('2019  ·  External','Portmap and UDPLag')]
for i,((title,days),r) in enumerate(zip(names,audit)):
    y=132+i*73
    n,a=int(r['n']),int(r['attack'])
    frac=a/n
    if i%2==0:rect(12,y-34,976,68,light)
    label(26,y-11,title,12,ink,True,'left',205)
    label(26,y+12,days,11,ink,False,'left',205)
    rect(239,y-13,395,26,blue)
    rect(239+395*(1-frac),y-13,395*frac,26,orange)
    pct=(Decimal(100*a)/n).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP)
    label(711,y,f'{pct}%',13,orange,True)
    label(841,y,f'{a:,}',12)
    label(946,y,f'{n:,}',12)
label(500,495,'Each bar represents 100% of the retained flows in one panel.',12)
save('fig3_panels')

# 4. Equal target-label budget. Source labels do not count toward this total.
start(510)
label(500,30,'How B1–B4 allocate 500 target labels',15,ink,True)
for x,c,t in [(270,blue,'Model training'),(513,orange,'Threshold calibration')]:
    rect(x,63,25,19,c)
    label(x+36,73,t,12,ink,False,'left')
for i,(model,n) in enumerate([('Frozen source',0),('Target only',budget),
                              ('Source + target',budget),('Source + target',fit)]):
    y=139+i*66
    label(25,y,'B'+str(i+1),13,ink,True,'left')
    label(80,y,model,12,ink,False,'left',180)
    left=270
    for count,color in [(n,blue),(budget-n,orange)]:
        if count:
            width=685*count/budget
            rect(left,y-21,width,42,color)
            label(left+width/2,y,str(count),13,'white',True)
            left+=width
for i in range(6):
    x=270+137*i
    label(x,384,str(i*100),11.5)
node(253,451,461,'B0   ·   No target labels','Source model with a fixed threshold',light,ink)
node(747,451,461,'B5   ·   50,000 target labels','Full target training pool',light,ink)
save('fig4_budget')
