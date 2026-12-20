from pathlib import Path as P
from Fuser.worker import SYSTEM_PROMPT
from triton_kernel_agent.worker import VerificationWorker,format_test_code_for_llm
from triton_kernel_agent.prompt_manager import PromptManager
from triton_kernel_agent.platform_config import get_platform
import json,re,ast,datetime,collections
o=P('../kb_C_fuser9_01').resolve()
expected={}
def tm(s):
 h,m,s=map(int,s.split(':'));return h*3600+m*60+s
for l in (o/'relay.log').read_text().splitlines():
 if 'usage=' in l:u=ast.literal_eval(l.split('usage=')[1])
 if ' n_chars=0' in l:expected[l[12:20]]=u
out=[]
def add(p,stage,msg,t):
 k=min(expected,key=lambda a:abs(tm(t)-tm(a)))
 assert abs(tm(k)-tm(t))<3,(k,t)
 row=dict(old=k,stage=stage,origin=str(p.relative_to(o)),case=p.relative_to(o).parts[0],prompt_tokens=expected[k]['prompt_tokens'],old_limit=expected[k]['completion_tokens'])
 assert row['old_limit']==dict(opt=24576,repair=20000,compose=32000,fuse=16000)[stage],row
 dest=P(k.replace(':',''));dest.mkdir(exist_ok=True)
 (dest/'messages.json').write_text(json.dumps(msg,ensure_ascii=False))
 out.append(row)
def user(s):return dict(role='user',content=s)
for p in o.glob('L*/**/round001_opt_reply.txt'):
 if p.stat().st_size==0:add(p,'opt',[user(p.with_name('round001_opt_prompt.txt').read_text())],datetime.datetime.fromtimestamp(p.stat().st_mtime).strftime('%T'))
for p in o.glob('L*/**/worker_0.log'):
 for line in p.read_text().splitlines():
  if 'no Python kernel code was extracted' not in line:continue
  w=object.__new__(VerificationWorker);w.provider=True;w.openai_model='gpt-5';w.no_cusolver=False
  w.prompt_manager=PromptManager(target_platform=get_platform('cuda'))
  w.history=[json.loads(f.read_text()) for f in sorted(p.parent.glob('round_*.json'))]
  w.logger=__import__('logging').getLogger('map')
  session=p.parents[2]
  a=w.history[-1]
  class Captured(BaseException):pass
  def capture(messages,**kw):
   add(p,'repair',messages,line[11:19]);raise Captured
  w._call_llm=capture
  try:w._refine_kernel(a['kernel_code'],dict(stdout=a['stdout'],stderr=a['stderr'],history=w.history),(session/'problem.txt').read_text(),format_test_code_for_llm([(session/'test_0.py').read_text()]))
  except Captured:pass
for p in o.glob('L3_28*/.fuse/*/workers/*/logs/*.log'):
 for line in p.read_text().splitlines():
  m=re.search(r'iteration (\d+): extract failed',line)
  if not m or line[11:19] not in expected:continue
  f=p.parents[1]/'prompts'/('iteration_'+m[1]+'.txt')
  add(f,'fuse',[dict(role='system',content=SYSTEM_PROMPT),user(f.read_text())],line[11:19])
p=next(o.glob('L3_1_*/compose_out/attempts/attempt_3.prompt.txt'))
add(p,'compose',[user(p.read_text())],'22:52:58')
print(len(out),collections.Counter(i['stage'] for i in out),set(expected)-{i['old'] for i in out})
assert len(expected)==len(out)==len({i['old'] for i in out})==41
P('manifest.json').write_text(json.dumps(sorted(out,key=lambda i:i['old']),indent=2))
