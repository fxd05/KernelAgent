import torch,sys,importlib,os
sys.path.insert(0,os.getcwd())
from problem import Model,get_init_inputs,get_inputs
torch.set_grad_enabled(False)
for name in sys.argv[1:]:
 fn=importlib.import_module(name).kernel_function
 for seed in (0,1,2,3,4,5,6,7,42,123):
  torch.manual_seed(seed)
  m=Model(*get_init_inputs()).cuda().to(torch.bfloat16)
  x=get_inputs()[0].cuda().to(torch.bfloat16)
  state={k:v.clone() for k,v in m.state_dict().items()}
  ref=m(x);out=fn(x,state)
  diff=(out-ref).abs().float()
  print(name,seed,tuple(out.shape),out.dtype,diff.max().item(),torch.isclose(out,ref,rtol=.01,atol=.01).logical_not().sum().item(),flush=True)
