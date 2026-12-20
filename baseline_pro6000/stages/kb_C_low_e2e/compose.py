import fcntl,os
from pathlib import Path
import json,sys,shutil,subprocess
from Fuser import compose_end_to_end as mod
import ast
root=Path.cwd()
spec=Path(Path('subpath').read_text())
records=json.loads(Path('verified.json').read_text())
assert len(records)==len(json.loads(spec.read_text())) and all(i['success'] for i in records)
hint="""
Integration constraints for this actual benchmark:
Reuse the supplied verified Triton kernels in the launched path. Retain their JIT names when possible, and comment which subgraph each launch implements. Do not include alternative unused kernels. Support BF16 inputs as well as the original dtype. Preserve input dtype on output. Use plain positional input tensor arguments in get_inputs order. For a single conv use weight, conv_bias, add_bias as applicable. For a stack of linear layers accept *args containing x then alternating weights and biases. Avoid inspect. Put all implementation and imports FIRST. Then put a line exactly '# BEGIN_SELF_TEST' before ALL reference Model, get_inputs, test helpers and test code. Define run_tests and call it in the __main__ guard. Return one Python code fence.
"""
hint += """
Mandatory exact interface kernel_function(x, state) where state is original model.state_dict() with original key names, no extra arguments. Original PyTorch Model in TRAIN mode (default), dropout 0, BF16 inputs, weights and outputs. Use torch.no_grad() in reference test, compare original forward on same parameters at rtol=atol=1e-2 with torch.testing.assert_close. Put the self-test after # BEGIN_SELF_TEST. Only indexing, tensor views, allocation, Triton launches in the wrapper. Reuse and adapt supplied kernels. No torch math fallback or returning reference outputs. Keep source concise.
"""
if 'VisionTransformer' in root.name:
 hint += """Important: batch_first=False so attention is over length 2, independent for each of 197 positions. Preserve unfold ordering. Encoder is post-norm, ReLU FFN, six layers. Attention subgraph is inside the transformer block, not an extra layer. BF16 round at PyTorch op boundaries. No changes to model."""
else:
 hint += """Use actual training-mode batch statistics as in Model().train(), not frozen BN inference. Do not change the reference model. Correct the channel transitions 64->128->256->512 when downsampling. Reuse a generic convolution launch where feasible."""
def wrap(fn):
 def wrapped(*a,**k):return fn(*a,**k)+hint
 return wrapped
mod._build_composition_prompt=wrap(mod._build_composition_prompt)
mod._build_refinement_prompt=wrap(mod._build_refinement_prompt)
shutil.copy(Path(__file__).with_name('full_test.py'),'test.py')
def impl(src):
 src=src.split('# BEGIN_SELF_TEST')[0]
 tree=ast.parse(src)
 lines=src.splitlines(True)
 for n in tree.body:
  if (isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in ['Model','test_kernel','run_tests','get_inputs','get_init_inputs','main']) or (isinstance(n,ast.If) and '__name__' in ast.unparse(n.test)):
   for i in range(min([n.lineno]+[x.lineno for x in getattr(n,'decorator_list',[])])-1,n.end_lineno):lines[i]=''
 code=''.join(lines)
 assert 'def kernel_function' in code and '@triton.jit' in code
 return code
run=mod.run_candidate
def check(**kw):
 with open(Path(os.environ["D"])/"gpu.lock","a") as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  return check_locked(**kw)
def check_locked(**kw):
 rr=run(**kw)
 if rr.passed:
  try:
   src=impl(kw['artifacts_code_path'].read_text())
   Path('kernel.py').write_text(src)
   r=subprocess.run([sys.executable,'test.py'],capture_output=True,text=True,timeout=240)
   msg=(r.stdout+r.stderr)[-1700:]
   print('INDEPENDENT',r.returncode,msg)
   if not r.returncode and 'PASS' in r.stdout:return rr
  except Exception as e:msg=repr(e)
  with open(rr.stderr_path,'a') as f:f.write('\nExternal BF16 test failed: '+msg)
  from types import SimpleNamespace
  return SimpleNamespace(rc=1,passed=False,reason='external test failed',stdout_path=rr.stdout_path,stderr_path=rr.stderr_path,validator_used=rr.validator_used)
 return rr
mod.run_candidate=check
if __name__=='__main__':
 result=mod.compose(root/'problem.py',spec,root/'verified.json',root/sys.argv[1],'gpt-5',verify=True,max_iters=5)
 print(result)
 sys.exit(0 if result['success'] else 1)
