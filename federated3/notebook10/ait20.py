from audit import *
from zipfile import ZipFile
from datetime import datetime
import json
from collections import Counter
def run():
    for name,ref in [('ait_ads.zip','43db6b1f0996e0024befd617706c50e9'),('labels.csv','60ff33796c77fd2136c4d1a4bc841bd9')]:
        with (out/name).open('rb') as f:assert hashlib.file_digest(f,'md5').hexdigest()==ref
    with ZipFile(out/'ait_ads.zip') as z:
        for filename in z.namelist():
            scenario,source=filename.split('_')
            rows=[]
            with z.open(filename) as handle:
                for i,line in enumerate(handle):
                    v=json.loads(line)
                    if source=='aminer.json':
                        kind='AMiner';host=v['AMiner']['ID'];ts=float(v['LogData']['DetectionTimestamp'][0])
                        rule=str(v['AnalysisComponent']['AnalysisComponentType'])
                    else:
                        location=v.get('location','').lower()
                        kind='fastlog' if location.endswith('/suricata/fast.log') else 'Suricata' if 'suricata' in location else 'Wazuh'
                        host=v.get('agent',{}).get('ip')
                        ts=datetime.fromisoformat(v['@timestamp']).timestamp()
                        rule=str(v['rule']['id'])
                    rows.append((ts,kind,host,rule))
            x=pd.DataFrame(rows,columns=['ts','sensor','host','rule'])
            x.to_pickle(out/(filename+'.pkl'))
            print(filename,Counter(x.sensor),x.host.isna().sum(),flush=True)
if __name__=='__main__':run()
