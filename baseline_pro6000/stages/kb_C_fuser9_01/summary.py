from pathlib import Path as P
import ast,json,re,collections
def read(p):return p.read_text(errors='replace') if p.is_file() else ''
def data(p,default=None):return json.loads(read(p)) if read(p) else default
a=collections.Counter()
for x in read(P('relay.log')).splitlines():
 if 'finish=' in x:
  u=ast.literal_eval(x.split('usage=')[1])
  a['tokens']+=u['total_tokens'];a['length']+=int('finish=length' in x)
 if 'OK model=' in x:
  typ='high' if 'reasoning=high' in x else 'off'
  a[typ]+=1;a[typ+'_empty']+=int('n_chars=0' in x)
 if 'RETRY' in x or 'ERROR' in x:a['HTTP issue']+=1
print('# C + Fuser | DeepSeek Flash | GPU 3')
print(dict(a))
print('\n| Case | A | Extracted | Verified | Compose + BF16 | Opt | Final test | vs eager |\n|---|---|---|---|---|---|---|---|')
for x in P('cases.txt').read_text().splitlines():
 l,c=x.split();d=P('L'+l+'_'+c[:-3])
 src=read(d/'subpath')
 n=len(data(P(src),[])) if src else '-'
 v=data(d/'verified.json')
 o=data(d/'status.json',{})
 if (d/'retry_opt/status.json').is_file(): o=data(d/'retry_opt/status.json')
 if (d/'retry_empty/status.json').is_file(): o=data(d/'retry_empty/status.json')
 comp=data(d/'compose_out/composition_summary.json',{})
 base=data(P('../kb_official9_1219_195640')/d/'status.json',{})
 print('|',d,'|',base['status'],'|',n,'|',sum(bool(i['success']) for i in v) if v else '-','|',comp.get('success','-'),'|',o.get('success','-'),'|',o.get('final_test','-'),'|',o.get('speedup_eager','-'),'|')
