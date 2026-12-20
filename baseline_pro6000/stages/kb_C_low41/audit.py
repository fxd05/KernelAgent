from pathlib import Path as P
import json,csv,math,collections
o=P('../kb_C_fuser9_01')
stats=collections.Counter()
rows=[]
for r in json.loads(P('manifest.json').read_text()):
 d=P(r['old'].replace(':','')); f=d/'usage.jsonl'
 us=[json.loads(l) for l in f.read_text().splitlines()] if f.exists() else []
 for v in us:
  stats['calls']+=1;stats[v.get('finish','errors')]+=1
  stats['empty']+=v.get('n_chars')==0
  u=v.get('usage',{})
  for name in ['prompt_tokens','completion_tokens','total_tokens']:stats[name]+=u.get(name,0)
  stats['reasoning']+=u.get('completion_tokens_details',{}).get('reasoning_tokens',0)
  assert u.get('prompt_tokens')==r['prompt_tokens'],d
 result=(d/'result').read_text() if (d/'result').exists() else 'PENDING'
 stage=r['stage'];stats[stage+'_'+result]+=1
 sid='';already=''
 if stage=='repair':
  sid=P(r['origin']).parents[4].name
  orig=json.loads((o/r['case']/'verified.json').read_text())
  already=next((i['success'] for i in orig if i['id']==sid),None)
  if result=='PASS':print(d,sid,'previously passed',already)
 ms=json.loads((d/'time.json').read_text()).get('time_ms') if (d/'time.json').exists() else None
 rows.append(dict(**r,subgraph=sid,previous_graph_pass=already,requests=len(us),tokens=sum(i['usage']['total_tokens'] for i in us),final_chars=us[-1]['n_chars'] if us else 0,result=result,ms=ms if ms and math.isfinite(ms) else ''))
with open('results.csv','w',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(stats)
P('stats.json').write_text(json.dumps(stats,indent=2))
