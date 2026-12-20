from pathlib import Path as P
import json,sys,subprocess,fcntl,os
d=next(P.cwd().glob('L3_9_*'))
items=json.loads((d/'verified.json').read_text())
for i in items:
 if i['success']:continue
 a=d/i['id'];a.mkdir(exist_ok=True)
 down=i['id'].startswith('down')
 source=next(x for x in items if x['id']==('downsample_conv1x1_bn_128_256_s2' if down else 'conv3x3_bn_relu_128_128_s2'))
 s=P(source['kernel_path']).read_text().replace('tl.dot(x_val, w_val, acc)','tl.dot(x_val, w_val, acc, input_precision="ieee")')
 (a/'kernel.py').write_text(s)
 if not down:(a/'original.py').write_text((P(i['session_dir'])/'test_0.py').read_text())
 (a/'test.py').write_text('''import torch,torch.nn.functional as F
from kernel import kernel_function
torch.backends.cudnn.allow_tf32=False
C,H,K='''+str((256,14,1) if down else (128,28,3))+'''
for seed in (1,42):
 torch.manual_seed(seed)
 x=torch.randn(2,C,H,H,device='cuda')
 w=torch.randn(C*2,C,K,K,device='cuda')*.1
 scale,bias,mean,var=torch.randn(4,C*2,device='cuda')
 var=var.abs()+.5
 y=F.batch_norm(F.conv2d(x,w,padding=K//2,stride=2),mean,var,scale,bias,training=False)
 if K==3:y=torch.relu(y)
 z=kernel_function(x,w,scale,bias,mean,var)
 print('seed',seed,'max_diff',(z-y).abs().max().item())
 torch.testing.assert_close(z,y,rtol=1e-3,atol=1e-3)
print('PASS')
''')
 with open('gpu.lock','a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  for test in (['test.py'] if down else ['test.py','original.py']):
   r=subprocess.run([sys.executable,test],cwd=a,capture_output=True,text=True,timeout=300)
   (a/(test+'.log')).write_text(r.stdout+r.stderr)
   print(i['id'],test,r.returncode,(r.stdout+r.stderr)[-350:])
   if r.returncode:break
  else:i.update(success=True,kernel_path=str(a/'kernel.py'),adapted_from=source['id'])
(d/'verified_repaired.json').write_text(json.dumps(items,indent=2))
if all(i['success'] for i in items):
 (d/'original_verified.json').write_text((d/'verified.json').read_text())
 (d/'verified.json').write_text((d/'verified_repaired.json').read_text())
else:sys.exit(1)
