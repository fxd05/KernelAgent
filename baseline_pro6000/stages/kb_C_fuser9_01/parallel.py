import fcntl,os
from pathlib import Path
from Fuser.dispatch_kernel_agent import run
import json,sys
if __name__=='__main__':
 p=Path(Path('subpath').read_text())
 items=json.loads(p.read_text())
 ids=[str(i.get('id',f'subgraph_{k}')) for k,i in enumerate(items)]
 assert len(ids)==len(set(ids)) and all(x and x not in {'.','..'} and '/' not in x for x in ids),ids
 d=Path(sys.argv[1]).resolve()
 d.mkdir(exist_ok=True)
 old={x['id']:x for x in json.loads(Path('verified.json').read_text()) if x['success']} if Path('verified.json').exists() else {}
 for k,item in enumerate(items):item['id']=ids[k]
 pending=[i for i in items if i['id'] not in old]
 f=d/'pending.json'
 f.write_text(json.dumps(pending))
 import concurrent.futures as cf,subprocess
 def generate(pair):
  idx,item=pair
  sub=d/f'part{idx}'
  sub.mkdir(exist_ok=True)
  (sub/'input.json').write_text(json.dumps([item]))
  try:
   with open(sub/'agent.log','w') as log:
    subprocess.run([sys.executable,'-u',str(Path(os.environ['D'])/'one.py'),str(sub)],stdout=log,stderr=subprocess.STDOUT,check=True)
   return json.loads((sub/'summary.json').read_text())[0]
  except Exception as e:return {'id':item['id'],'success':False,'error':repr(e)}
 with cf.ThreadPoolExecutor(max_workers=3) as pool:
  for f in cf.as_completed([pool.submit(generate,x) for x in enumerate(pending)]):
   result=f.result()
   old[result['id']]=result
   print('SUBGRAPH',result['id'],result['success'],flush=True)
   Path('verified.json').write_text(json.dumps([old[x] for x in ids if x in old],indent=2))
 Path('verified.json').write_text(json.dumps([old[x] for x in ids],indent=2))
 print('VERIFIED',sum(x['success'] for x in old.values()),'of',len(ids))
 sys.exit(0 if all(x['success'] for x in old.values()) else 1)
