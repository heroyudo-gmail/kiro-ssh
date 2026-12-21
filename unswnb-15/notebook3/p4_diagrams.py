"""Rebuild Figures 1–4 of paper4.md with matplotlib (PNG and vector PDF)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

OUT = Path(__file__).resolve().parents[1] / "figure-p4-focused"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"pdf.fonttype": 42, "font.family": "DejaVu Sans"})
ink, blue, teal, rust = "#192F43", "#305B9C", "#006961", "#9F400D"
pale, mint, sand, gray = "#EDF3FA", "#E0F3EF", "#FFF1E5", "#F2F4F6"

def canvas(h):
    global fig, ax, labels
    labels = []
    fig = plt.figure(figsize=(10, h/100))
    ax = fig.add_axes([0,0,1,1], xlim=(0,1000), ylim=(h,0))
    ax.axis("off")

def text(x,y,s,size=13,c=ink,bold=False,align="center",width=980):
    obj = ax.text(x,y,s,ha=align,va="center",color=c,fontsize=size,
                  weight="bold" if bold else "normal",zorder=4)
    labels.append((obj,width))

def box(x,y,w,title,detail="",fill=pale,c=blue,h=70):
    ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle="round,pad=0,rounding_size=8",
                                fc=fill,ec=c,lw=1.2,zorder=2))
    text(x,y-13 if detail else y,title,14,"white" if fill==ink else c,True,width=w-10)
    if detail:
        text(x,y+13,detail,12.5,"white" if fill==ink else ink,width=w-10)

def path(*pts):
    ax.plot(*zip(*pts),color=ink,lw=1.3,zorder=1)
    ax.annotate("",xy=pts[-1],xytext=pts[-2],
                arrowprops=dict(arrowstyle="-|>",color=ink,lw=1.3,mutation_scale=14,
                                shrinkA=0,shrinkB=0),zorder=1.5)

def down(x,a,b):
    path((x,a),(x,b))

def save(name):
    fig.canvas.draw()
    for obj,w in labels:
        extent = obj.get_window_extent()
        if extent.width > w*fig.dpi/100:
            print(name, obj.get_text(), round(extent.width*100/fig.dpi), w)
    for ext in ("pdf","png"):
        fig.savefig(OUT/f"{name}.{ext}",dpi=300,facecolor="white")
    plt.close(fig)

# The acquisition loop leaves the active detector running even when P3 stops.
canvas(800)
box(470,53,500,"Incoming flows · active NIDS","Predict before any requested label arrives",ink,ink)
down(470,88,120)
box(470,155,500,"Drift alarm?","Wasserstein distance + CUSUM")
path((720,155),(845,155),(845,53),(720,53))
text(850,178,"No · keep monitoring",12)
text(492,207,"Yes",12,align="left")
down(470,190,226)
box(470,261,500,"Apply the session policy","P1 fixed   /   P2 adaptive   /   P3 adaptive + gate")
path((720,261),(753,261))
box(862,261,218,"P3 gate fails","Stop requests",sand,rust)
down(470,296,332)
box(470,367,500,"Request labels within budget","Wait 250 flows, then split equally")
down(470,402,438)
box(470,473,500,"Enough examples in both sets?","Check normal and attack counts")
path((220,473),(100,473),(100,155),(220,155))
box(105,316,198,"No · keep sets","Await next alarm",gray,ink)
text(490,526,"Yes",12,align="left")
path((470,508),(470,542),(255,542),(255,566))
path((470,542),(740,542),(740,566))
box(255,601,434,"Adjustment set","Diagnose and build a candidate",mint,teal)
box(740,601,434,"Verification set","Compare candidate with active predictions")
path((472,601),(523,601))
down(740,636,678)
text(759,657,"Fail",12,align="left")
path((650,636),(650,657),(255,657),(255,678))
text(449,672,"Pass",12)
box(255,713,434,"Adopt candidate","Apply only to subsequent flows",mint,teal)
box(740,713,434,"Retain active detector","Continue with the current rule",gray,ink)
text(500,775,"After either decision, clear both sets and resume monitoring.",13,ink,True)
save("method1_framework")

canvas(660)
box(500,52,660,"Class coverage in both sets?","Adjustment ≥ 10 per class   ·   Verification ≥ 35 normal and ≥ 10 attacks",ink,ink)
path((360,87),(360,116),(185,116),(185,145))
text(260,101,"No",12)
path((620,87),(620,145))
text(642,116,"Yes",12,align="left")
box(185,180,330,"F4 · Insufficient data","Wait if further labels are feasible",sand,rust)
box(664,180,596,"Compute AUC on the adjustment set","Use frozen source scores p")
for x in [173,500,827]:
    path((664,215),(664,245),(x,245),(x,277))
box(173,312,308,"AUC < 0.40","F2 · Suspected inversion")
box(500,312,308,"0.40 ≤ AUC ≤ 0.60","F1 · Weak ranking")
box(827,312,308,"AUC > 0.60","Preserve score orientation")
for x in [173,500,827]:
    down(x,347,382)
box(173,417,308,"Reverse scores (1 − p)","F3 · Tune threshold",mint,teal)
box(500,417,308,"Refit on adjustment data","Use threshold 0.5",mint,teal)
box(827,417,308,"Keep original scores","F3 · Tune threshold",mint,teal)
for x in [173,500,827]:
    down(x,452,492)
box(500,527,960,"Verify on separate data · all three conditions must hold",
    "MCC₀ improves over active predictions   •   Wilson upper FPR ≤ 10%   •   Wilson lower recall ≥ 50%",ink,ink)
text(500,592,"Pass → adopt for future flows                     Fail → retain the active rule",14,ink,True)
text(500,629,"F4 also covers insufficient precision of the verification estimates.",12.5)
save("method2_diagnosis")

canvas(625)
text(500,27,"P3 before a request  ·  Example with partially filled sets",15,ink,True)
for x,title,rows,c,fill in [(255,"Adjustment set",[(10,31),(10,9)],blue,pale),
                            (745,"Verification set",[(35,32),(10,8)],teal,mint)]:
    ax.add_patch(Rectangle((x-228,57),456,184,fc=fill,ec=c,lw=1))
    text(x,82,title,14,c,True)
    for dx,name in zip([-162,-42,67,173],["Class","Required","Available","Missing"]):
        text(x+dx,123,name,12,ink,True)
    for j,(required,available) in enumerate(rows):
        for dx,v in zip([-162,-42,67,173],[["Normal","Attack"][j],required,available,max(0, required-available)]):
            text(x+dx,165+j*44,str(v),13,c if dx==173 else ink,dx==173)
    down(x,241,268)
    box(x,296,456,"Dᵤ = 0 + 1 = 1" if x==255 else "Dᵥ = 3 + 2 = 5",fill=fill,c=c,h=56)
    path((x,324),(x,348),(500,348),(500,372))
box(500,407,690,"Minimum additional budget = 2 × max(1, 5) = 10 labels",
    "Each pair adds one example to each set.",ink,ink)
for x in [255,745]:
    path((500,442),(500,466),(x,466),(x,496))
box(255,531,456,"Fewer than 10 labels left","Stop requesting labels for this session",sand,rust)
box(745,531,456,"At least 10 labels left","Use P2 sizing, capped by remaining budget",mint,teal)
text(500,598,"Passing the gate guarantees neither class coverage nor candidate acceptance.",13,ink,True)
save("method3_gate")

canvas(575)
def band(x,y,w,s,c,fill):
    ax.add_patch(Rectangle((x,y),w,62,ec=c,fc=fill,lw=1.3))
    if s:
        text(x+w/2,y+31,s,13,c,True,width=w-8)

text(35,30,"A    Single update",16,ink,True,"left")
text(965,30,"Budget based on the first 9,000 flows",13,blue,True,"right")
band(40,83,460,"Acquire 90 or 450 labels",blue,pale)
band(500,83,460*250/9000,"",rust,sand)
band(500+460*250/9000,83,460*8750/9000,"Evaluate on 8,750 flows",teal,mint)
text(40,166,"0",12,align="left")
text(960,166,"18,000",12,align="right")
path((506,188),(506,146))
text(506,207,"250-flow delay after flow 9,000",13,rust,True)
text(500,242,"The update decision is fixed before evaluation. Evaluation labels are withheld.",12.5)
ax.axhline(272,xmin=.035,xmax=.965,c="#A4B1BD",lw=1)
text(35,304,"B    Repeated updates",16,ink,True,"left")
text(965,304,"Budget based on all 18,000 flows",13,blue,True,"right")
band(40,338,920,"Predict throughout the session   ·   180 or 900 labels available",blue,pale)
text(40,419,"0",12,align="left")
text(960,419,"18,000",12,align="right")
text(500,430,"Per alarm, while requests continue  ·  schematic",12.5,ink,True)
for x,w,t,d in [(135,220,"Alarm","Last 1,000 flows"),(375,195,"Request","Wait 250 flows"),
                (622,235,"Check evidence","Verify if sufficient"),(875,202,"Next flows","Use active rule")]:
    box(x,493,w,t,d,mint if x==622 else gray,teal if x==622 else ink)
for a,b in [(245,277),(473,504),(740,774)]:
    path((a,493),(b,493))
text(500,552,"Accepted updates take effect only after all flows with the same end time have been predicted.",12)
save("method4_protocols")
