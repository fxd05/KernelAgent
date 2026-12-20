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
 if pending:
  for idx,item in enumerate(pending):
   with open(Path(os.environ['D'])/'gpu.lock','a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    print('SUBGRAPH',item['id'],flush=True)
    sub=d/f'part{idx}'
    sub.mkdir(exist_ok=True)
    inp=sub/'input.json'
    inp.write_text(json.dumps([item]))
    try:
     results=run(inp,sub,'gpt-5',jobs=1,max_iters=5,test_timeout_s=120)
     old.update({x['id']:x for x in json.loads(results.read_text())})
    except Exception as e:
     old[item['id']]={'id':item['id'],'success':False,'error':repr(e)}
    Path('verified.json').write_text(json.dumps([old[x] for x in ids if x in old],indent=2))
 Path('verified.json').write_text(json.dumps([old[x] for x in ids],indent=2))
 print('VERIFIED',sum(x['success'] for x in old.values()),'of',len(ids))
 sys.exit(0 if all(x['success'] for x in old.values()) else 1)
