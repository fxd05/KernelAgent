import os,fcntl
from pathlib import Path
lock=open(Path(os.environ['D'])/'gpu.lock','a')
fcntl.flock(lock,fcntl.LOCK_EX)
print('stage lock acquired',os.getpid(),flush=True)
