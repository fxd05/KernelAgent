import json,fcntl,time,logging,threading,traceback
from pathlib import Path as P
from triton_kernel_agent.opt_worker_component.benchmarking.benchmark import Benchmark
while True:
 wait=False
 for r in json.loads(P('manifest.json').read_text()):
  if r['stage'] not in ('opt','compose'):continue
  d=P(r['old'].replace(':','')).resolve()
  if not (d/'result').exists():
   wait=True;continue
  if (d/'result').read_text()!='PASS' or (d/'time.json').exists():continue
  with open('gpu.lock','a') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   try:
    b=Benchmark(logging.getLogger('timing'),d,threading.Lock(),warmup=3,repeat=10)
    t=b.benchmark_kernel(d/'kernel.py',d/'problem.py')
    print(d.name,t.get('time_ms'),flush=True)
    (d/'time.json').write_text(json.dumps(t,default=str))
   except Exception:
    (d/'time.json').write_text(json.dumps({'error':traceback.format_exc()}))
 if not wait:break
 time.sleep(5)
