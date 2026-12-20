from pathlib import Path as P
import sys,logging,json,os,ast,shutil,subprocess,time,traceback,fcntl
from Fuser.code_extractor import extract_single_python_file
from Fuser.runner import run_candidate
from triton_kernel_agent.worker import VerificationWorker
from clean import clean
import strip_test
strip_test.ast=ast
w=object.__new__(VerificationWorker)
w.logger=logging.getLogger('verify')
o=P('../kb_C_fuser9_01').resolve()
def validate(r,d):
 stage=r['stage']; src=o/r['origin']; case=o/r['case']; raw=(d/'reply.txt').read_text()
 if stage in ('fuse','compose'):
  code=extract_single_python_file(raw).code
  f=d/'candidate.py';f.write_text(code)
  rr=run_candidate(artifacts_code_path=f,run_root=d/'selftest',timeout_s=360,isolated=False,deny_network=False)
  if not rr.passed:return 'SELFTEST_FAIL'
  if stage=='fuse':return 'PASS'
  code=clean(strip_test.impl(code))
 else:
  code=w._extract_code_from_response(raw,prefer_kernel_function=True)
 reason=w._validate_kernel_candidate(code)
 if not reason:reason=w._detect_pytorch_compute(code)
 if code:(d/'kernel.py').write_text(code)
 if reason:
  (d/'error.txt').write_text(reason);return 'CODE_FAIL'
 if stage=='repair':shutil.copy(src.parents[2]/'test_0.py',d/'test.py')
 else:
  for f in ('test.py','problem.py'):shutil.copy(case/f,d/f)
 p=subprocess.run([sys.executable,'test.py'],cwd=d,capture_output=True,text=True,timeout=300)
 (d/'test.log').write_text(p.stdout+p.stderr)
 return 'PASS' if not p.returncode and (stage=='repair' or 'PASS' in p.stdout.upper()) else 'TEST_FAIL'
rows=json.loads(P('manifest.json').read_text())
while True:
 wait=False
 for row in rows:
  d=P(row['old'].replace(':','')).resolve()
  if (d/'result').exists():continue
  if not (d/'reply.txt').exists():
   wait=True;continue
  with open('gpu.lock','a') as f:
   fcntl.flock(f,fcntl.LOCK_EX)
   try:status=validate(row,d)
   except Exception as e:
    (d/'error.txt').write_text(traceback.format_exc());status='TIMEOUT' if isinstance(e,subprocess.TimeoutExpired) else 'ERROR'
  print(time.strftime('%T'),d.name,row['stage'],row['case'][:8],status,flush=True)
  (d/'result').write_text(status)
 if not wait or 'END' in P('replay.log').read_text():break
 time.sleep(3)
