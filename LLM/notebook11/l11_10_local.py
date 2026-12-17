"""Paper 11 local inference. Server lifetime is limited to this invocation."""
from pathlib import Path
import argparse, json, subprocess, time, hashlib, random, secrets, socket
import urllib.request as http
from concurrent.futures import ThreadPoolExecutor

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'local_runtime'
OUT=HERE/'out_l11_10'
MODEL=BASE/'qwen3b.gguf'
SHA='626b4a6678b86442240e33df819e00132d3ba7dddfe1cdc4fbb18e0a9615c62d'
KB=json.loads((HERE/'out_l11_03/l11_03_mitre_kb.json').read_text('utf8'))
SYSTEM=('Review a network flow for a defensive monitoring team. Estimate whether this is Attack or Benign. '
        'XGB and RF are imperfect attack scores, not ground truth. Use only recorded observations. '
        'If present, SHAP triples are [feature, value, signed contribution to XGB attack log odds]. '
        'Candidate techniques are hypotheses, not proof. '
        'Return the class, estimated probability of ATTACK in percent (0 to 100), and one brief reason citing an observed feature and value. No commands.')
SCHEMA={'type':'object','properties':{'verdict':{'type':'string','enum':['Attack','Benign']},
    'attack_pct':{'type':'integer','minimum':0,'maximum':100},'reason':{'type':'string'}},
    'required':['verdict','attack_pct','reason'],'additionalProperties':False}
def retrieve(c):
    tokens=set()
    aliases={'TotLen Fwd Pkts':'sbytes','TotLen Bwd Pkts':'dbytes','Tot Fwd Pkts':'spkts','Fwd Pkt Len Mean':'smean','Bwd Pkt Len Mean':'dmean','Flow Duration':'dur'}
    pairs=list(c['features'].items())+[(k,v) for k,v,_ in c['shap']]
    for k,v in pairs:
        if k.startswith(('proto_','service_','state_')):
            if v:tokens.add(k.split('_',1)[1])
            continue
        tokens.add(aliases.get(k,k))
        if k=='Protocol' and v in (6,17):tokens.add('tcp' if v==6 else 'udp')
        if k in ['RST Flag Cnt','FIN Flag Cnt','SYN Flag Cnt'] and v>0:tokens.add(k[:3])
        if k in ['Tot Bwd Pkts','dpkts'] and v==0:tokens.add('dpkts=0')
        if k in ['rate','Flow Pkts/s'] and v>10000:tokens.add('high_rate')
    ranked=sorted(KB,key=lambda e:-len(tokens.intersection(e['keywords'])))
    return [[e['technique_id'],e['technique']] for e in ranked[:3] if tokens.intersection(e['keywords'])]
def payload(c,arm,seed):
    data={k:c[k] for k in ('features','scores')}
    if arm!='B4':data['shap']=c['shap']
    if arm=='B6':data['candidates']=retrieve(c)
    return dict(model='local',messages=[dict(role='system',content=SYSTEM),dict(role='user',content=json.dumps(data,separators=(',',':')))],
                response_format={'type':'json_object','schema':SCHEMA},max_tokens=100,temperature=.2,seed=seed,stream=False)
OFFSET=0
def tasks(n,repeats):
    groups={'CIC':[],'UNSW_size':[]}
    for line in (OUT/'inputs.jsonl').read_text('utf8').splitlines():
        c=json.loads(line)
        groups[c['dataset']].append(c)
    assert all(len(a)==1000 for a in groups.values())
    for rep in range(repeats):
        for j in range(OFFSET,OFFSET+n):
            block=[]
            for ds in groups:
                c=groups[ds][j]
                for arm in ('B4','B5','B6'):
                    seed=2026+rep*10000+j
                    data=payload(c,arm,seed)
                    h=hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()
                    block.append((c['key'],arm,rep,h,data))
            random.Random(10000*rep+j).shuffle(block)
            yield from block

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--per-domain',type=int,default=25,choices=range(1,1001),metavar='1..1000')
    parser.add_argument('--repeats',type=int,default=1,choices=[1,2,3])
    parser.add_argument('--slots',type=int,default=3,choices=[1,2,3,4])
    args=parser.parse_args()
    with MODEL.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=SHA:raise ValueError('Wrong model hash')
    result=OUT/'qwen3b.jsonl'
    done=set()
    if result.exists():
        for line in result.read_text('utf8').splitlines():
            d=json.loads(line)
            done.add((d['key'],d['arm'],d['rep'],d['prompt_hash']))
    jobs=[t for t in tasks(args.per_domain,args.repeats) if t[:4] not in done]
    print('Pending',len(jobs),flush=True)
    if not jobs:return
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        port=sock.getsockname()[1]
    url='http://127.0.0.1:'+str(port)
    token=secrets.token_hex(24)
    opener=http.build_opener(http.ProxyHandler({}))
    def predict(t):
        key,arm,rep,h,data=t
        req=http.Request(url+'/v1/chat/completions',data=json.dumps(data).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+token})
        start=time.monotonic()
        with opener.open(req,timeout=180) as r: d=json.load(r)
        choice=d['choices'][0]
        try:
            output=json.loads(choice['message']['content'])
            if 'evidence_id' in data['response_format']['schema']['properties']:
                evidence=json.loads(data['messages'][1]['content'])['evidence']
                output['source']=evidence[str(output['evidence_id'])]
                valid=choice['finish_reason']=='stop' and 0<=output['attack_pct']<=100
            else:
                valid=choice['finish_reason']=='stop' and output['verdict'] in ('Benign','Attack') and 0<=output['attack_pct']<=100 and bool(output['reason'].strip())
        except (KeyError,ValueError,TypeError,AttributeError):
            valid=False;output={}
        return dict(key=key,arm=arm,rep=rep,prompt_hash=h,model_sha256=SHA,slots=args.slots,valid=valid,output=output,
                    latency=time.monotonic()-start,usage=d.get('usage',{}),timings=d.get('timings',{}))
    cmd=[str(BASE/'llama/llama-server.exe'),'-m',str(MODEL),'--host','127.0.0.1','--port',str(port),
         '--offline','--no-webui','--api-key',token,'-ngl','99','-np',str(args.slots),'-c',str(1536*args.slots),'-t','6','--cache-ram','0']
    with (OUT/'runtime.log').open('w',encoding='utf8') as log:
        proc=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            for _ in range(120):
                if proc.poll() is not None:raise RuntimeError('Read runtime.log')
                try:
                    with opener.open(url+'/health',timeout=3) as r:
                        if r.status==200:break
                except OSError:time.sleep(1)
            else:raise TimeoutError('Startup timeout')
            start=time.monotonic();valid=0
            with result.open('a',encoding='utf8') as out,ThreadPoolExecutor(args.slots) as pool:
                for i,row in enumerate(pool.map(predict,jobs,buffersize=args.slots*2),1):
                    out.write(json.dumps(row)+'\n');out.flush()
                    valid+=int(row['valid'])
                    if i%30==0 or i==len(jobs):print(i,'valid',valid,'seconds',round(time.monotonic()-start,2),flush=True)
            with (OUT/'runs.jsonl').open('a') as logrun:
                logrun.write(json.dumps(dict(slots=args.slots,requests=i,valid=valid,wall_s=time.monotonic()-start))+'\n')
        finally:
            if proc.poll() is None:proc.terminate();proc.wait(timeout=20)
if __name__=='__main__':main()
