from concurrent.futures import ThreadPoolExecutor
import json,sys,time,traceback
from pathlib import Path as P
from deepseek_official_low import request
rows=json.loads(P('manifest.json').read_text())
def go(row):
 d=P(row['old'].replace(':',''))
 if (d/'reply.txt').exists():return
 def save(meta):
  with open(d/'usage.jsonl','a') as f:f.write(json.dumps(meta)+'\n')
  print(time.strftime('%T'),d,row['case'][:9],row['stage'],meta.get('finish'),meta.get('n_chars'),meta.get('usage',{}).get('prompt_tokens'),row['prompt_tokens'],meta.get('status'),flush=True)
 try:
  msg=json.loads((d/'messages.json').read_text())
  out,_=request(msg,max_tokens=row['old_limit'],reasoning_effort='low',record=save)
  (d/'reply.tmp').write_text(out);(d/'reply.tmp').rename(d/'reply.txt')
 except Exception: (d/'failure.log').write_text(traceback.format_exc())
go(rows[0])
if P(rows[0]['old'].replace(':','')+'/reply.txt').exists():
 with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(go,rows[1:]))
print('END')
