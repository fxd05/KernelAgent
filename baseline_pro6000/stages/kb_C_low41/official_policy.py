"""DeepSeek official relay policy. Preserve no-thinking calls and retry missing/truncated output."""
import json,re,os,time,urllib.request,urllib.error
from pathlib import Path
from dotenv import dotenv_values
root=Path(__file__).resolve().parent
config=dotenv_values(root/'.env.deepseek.local',interpolate=False)
url=config['AI_GATEWAY_URL']
assert url=='https://api.deepseek.com/chat/completions'
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def request(messages,temperature=.7,max_tokens=8192,top_p=1.,reasoning_effort=None,record=None):
    low=bool(reasoning_effort and reasoning_effort not in ('none','disabled'))
    limit=max(int(max_tokens),65536 if low else int(max_tokens))
    for i in range(3):
        data=dict(messages=messages,model=config['AI_GATEWAY_MODEL'],max_tokens=min(262144,limit),temperature=temperature,top_p=top_p,stream=False,thinking={'type':'enabled' if low else 'disabled'})
        if low:data['reasoning_effort']='low'
        req=urllib.request.Request(url,json.dumps(data).encode(),{'Content-Type':'application/json','Authorization':'Bearer '+config['AI_GATEWAY_TOKEN']})
        meta=dict(attempt=i+1,model=data['model'],effort='low' if low else 'off',limit=data['max_tokens'])
        try:
            with opener.open(req,timeout=1200) as r:res=json.load(r)
            choice=res['choices'][0]
            content=re.sub(r'<ds_safety>.*?</ds_safety>','',choice['message'].get('content') or '',flags=re.S).strip()
            meta.update(usage=res.get('usage',{}),finish=choice.get('finish_reason'),n_chars=len(content),id=res.get('id'))
            if record:record(meta)
            if content and meta['finish']=='stop':return content,res.get('id')
            if meta['finish'] not in ['length','stop']:raise RuntimeError('Unexpected finish reason: '+str(meta['finish']))
            limit*=2
        except (OSError,ValueError) as e:
            meta.update(error=type(e).__name__,status=getattr(e,'code',None))
            if record:record(meta)
            if getattr(e,'code',None) in (400,401,402,403,404,422) or i==2:raise
            time.sleep(2**i)
    raise RuntimeError('No complete nonempty output after 3 attempts')
def call_gateway(messages,temperature,max_tokens,top_p,reasoning_effort=None):
    def record(meta):
        with open(os.environ['LLM_RELAY_LOG'],'a') as log:log.write(json.dumps(meta)+'\n')
    return request(messages,temperature,max_tokens,top_p,reasoning_effort,record)
