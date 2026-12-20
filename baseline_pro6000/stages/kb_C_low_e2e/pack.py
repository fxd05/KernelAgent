from pathlib import Path as P
from dotenv import dotenv_values
import zipfile,json,shutil,collections
k=dotenv_values('../../.env.deepseek.local',interpolate=False)['AI_GATEWAY_TOKEN'].encode()
for d in P().glob('L3_*'):
 if not d.is_dir():continue
 shutil.copyfile((d/'subpath').read_text().strip(),d/'subgraphs.json')
 (d/'inputs').mkdir(exist_ok=True)
 for i in json.loads((d/'verified.json').read_text()):
  assert i['success']
  shutil.copyfile(i['kernel_path'],d/'inputs'/(i['id']+'.py'))
shutil.copyfile('../../deepseek_official_low.py','deepseek_official_low.py')
r=[json.loads(i) for i in P('relay.log').read_text().splitlines() if i.startswith('{')]
stats=dict(requests=len(r),efforts=dict(collections.Counter(i.get('effort') for i in r)),finish=dict(collections.Counter(i.get('finish') for i in r)),empty=sum(not i.get('n_chars') for i in r),tokens=sum((i.get('usage') or {}).get('total_tokens',0) for i in r))
print(stats)
P('api_stats.json').write_text(json.dumps(stats,indent=2))
with zipfile.ZipFile('e2e.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in P().rglob('*'):
  if not p.is_file() or p.is_symlink() or p.suffix in ['.zip','.pyc','.pid','.lock'] or '.env' in p.name or '__pycache__' in p.parts:continue
  if k and k in p.read_bytes():raise ValueError(p)
  z.write(p)
