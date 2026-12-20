from pathlib import Path
import sys,os,fcntl
from triton_kernel_agent.worker import VerificationWorker
from Fuser.dispatch_kernel_agent import run
orig=VerificationWorker._run_test
def locked(self):
 with open(Path(os.environ['D'])/'gpu.lock','a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  return orig(self)
VerificationWorker._run_test=locked
if __name__=='__main__':
 d=Path(sys.argv[1])
 run(d/'input.json',d,'gpt-5',jobs=1,max_iters=5,test_timeout_s=120)
