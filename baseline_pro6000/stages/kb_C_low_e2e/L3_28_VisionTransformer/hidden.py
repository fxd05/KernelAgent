import torch, best_kernel as k
from problem import Model,get_init_inputs,get_inputs
torch.set_grad_enabled(False)
for seed in (42,123):
 torch.manual_seed(seed)
 m=Model(*get_init_inputs()).cuda().bfloat16()
 x=get_inputs()[0].cuda().bfloat16()
 state=m.state_dict()
 ref=m.patch_to_embedding(x.unfold(2,16,16).unfold(3,16,16).reshape(2,-1,768))
 ref=torch.cat((m.cls_token.expand(2,-1,-1),ref),1)+m.pos_embedding
 h=k._run_patch_embedding(x,state,x.dtype)
 for i in range(7):
  if i:
   ref=m.transformer.layers[i-1](ref)
   h=k._run_transformer_block(h,state,f'transformer.layers.{i-1}',x.dtype)
  a,b=ref[:,1:].float(),h[:,1:].float()
  print(seed,i,'max',float((a-b).abs().max()),'cos',float(torch.nn.functional.cosine_similarity(a.flatten(),b.flatten(),dim=0)),'outside',int((~torch.isclose(a,b,atol=.01,rtol=.01)).sum()),'of',a.numel())
