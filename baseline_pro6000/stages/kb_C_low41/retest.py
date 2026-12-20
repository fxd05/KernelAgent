import subprocess,json,sys
from pathlib import Path as P
for name in ['213911','231027','233022','233346','233640']:
 d=P(name)
 r=subprocess.run([sys.executable,'-u','test.py'],capture_output=True,text=True,cwd=d,timeout=300)
 (d/'retest.log').write_text(f'exit={r.returncode}\n'+r.stdout+r.stderr)
 print(name,r.returncode,(r.stdout+r.stderr)[-120:],flush=True)
 if r.returncode==0:(d/'result').write_text('PASS')
