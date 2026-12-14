"""Wait for the local job and insert the checked table only into an unchanged draft."""
from pathlib import Path
import sys,time,json,subprocess,hashlib
import pandas as pd
here=Path(__file__).resolve().parent
folder=here/'out_l11_11'
paper=here.parent/'paper11.md'
initial=paper.read_bytes()
def table(df,valid,total):
    lines=[f'Dari {total} permintaan, {valid} respons memenuhi kontrak. Respons tidak valid menggunakan skor XGB. Angka FP, FN dan biaya merupakan rata-rata tiga pengulangan. Interval persentil 95% untuk selisih MCC memakai pembanding pada kolom acuan. Median waktu permintaan B7 mengikuti B6.','',
    '| Panel | Model | Acuan | MCC | FP | FN | Recall | Biaya | Detik | IK ΔMCC |',
    '|---|---|---|---:|---:|---:|---:|---:|---:|---|']
    def f(x,n=3):return format(x,f'.{n}f').replace('.',',')
    for r in df.itertuples():
        latency='—' if pd.isna(r.median_request_s) else f(r.median_request_s,2)
        ci='—' if r.method=='B0' else f'[{f(r.MCC_low)}; {f(r.MCC_high)}]'
        ds={'CIC':'K','UNSW_size':'U'}[r.dataset]
        lines.append(f'| {ds} | {r.method} | {r.ref} | {f(r.MCC)} | {f(r.FP,1)} | {f(r.FN,1)} | {f(r.recall)} | {f(r.J5,1)} | {latency} | {ci} |')
    return '\n'.join(lines)
if '--test' in sys.argv:
    demo=pd.read_csv(here/'out_l11_10/extractive/paired.csv')
    assert len(table(demo,150,150).splitlines())==20
    print('render test passed')
    sys.exit()
if '--wait' in sys.argv:
    raw=folder/'qwen3b.jsonl'
    while True:
        if time.time()-raw.stat().st_mtime>900:raise RuntimeError('No progress for 15 minutes')
        with raw.open() as file:
            if sum(line.endswith('\n') for line in file)>=9000:break
        time.sleep(45)
subprocess.run([sys.executable,'-B',str(here/'l11_11_report.py')],check=True)
df=pd.read_csv(folder/'paired.csv')
assert len(df)==16
results=[json.loads(s) for s in (folder/'qwen3b.jsonl').read_text().splitlines()]
assert len(results)==9000
block=table(df,sum(r['valid'] for r in results),len(results))
(folder/'results.md').write_text(block,encoding='utf8')
marker=b'<!-- L11_RESULTS_PENDING -->'
if paper.read_bytes()==initial and initial.count(marker)==1:
    paper.write_bytes(initial.replace(marker,block.encode('utf8')))
    print('Inserted verified table')
else:print('Draft changed, retained separate results.md')
