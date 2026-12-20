import torch,sys,importlib,os,statistics,json
sys.path.insert(0,os.getcwd())
from problem import Model,get_init_inputs,get_inputs
torch.set_grad_enabled(False)
torch.manual_seed(42)
m=Model(*get_init_inputs()).cuda().bfloat16()
x=get_inputs()[0].cuda().bfloat16()
state={k:v.clone() for k,v in m.state_dict().items()}
funcs={'eager':lambda:m(x)}
for name in sys.argv[1:]:
 fn=importlib.import_module(name).kernel_function
 funcs[name]=lambda fn=fn:fn(x,state)
ref=m(x)
for f in funcs.values():
 torch.testing.assert_close(f(),ref,rtol=.01,atol=.01)
 for _ in range(15):f()
torch.cuda.synchronize()
times={k:[] for k in funcs}
for i in range(9):
 keys=list(funcs)
 for k in keys[i%len(keys):]+keys[:i%len(keys)]:
  f=funcs[k]
  a,b=torch.cuda.Event(enable_timing=True),torch.cuda.Event(enable_timing=True)
  a.record()
  for _ in range(40):f()
  b.record()
  b.synchronize()
  times[k].append(a.elapsed_time(b)/40)
print(json.dumps({'gpu':torch.cuda.get_device_name(),'median_ms':{k:statistics.median(v) for k,v in times.items()},'samples_ms':times}))
