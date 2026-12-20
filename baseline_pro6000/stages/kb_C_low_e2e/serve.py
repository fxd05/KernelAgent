import sys,os
sys.path.insert(0,os.environ["R"]+"/../tools")
from pathlib import Path
import os
from dotenv import dotenv_values
cfg = dotenv_values(Path(os.environ['R'])/'.env.deepseek.local', interpolate=False)
if not cfg.get('AI_GATEWAY_TOKEN'):
    raise SystemExit('Missing AI_GATEWAY_TOKEN')
if cfg['AI_GATEWAY_URL'] != 'https://api.deepseek.com/chat/completions':
    raise SystemExit('Unexpected API URL')
os.environ.update({k:cfg[k] for k in ('AI_GATEWAY_TOKEN','AI_GATEWAY_MODEL','AI_GATEWAY_URL')})
os.environ['LLM_RELAY_LOG']=str(Path(os.environ['D'])/'relay.log')
import llm_relay_adapter as relay
import sys
sys.path.insert(0,str(Path(os.environ['R'])))
from deepseek_official_low import call_gateway
relay.call_gateway=call_gateway
with relay.ThreadingHTTPServer(('127.0.0.1',11437),relay.Handler) as server:
    print('Official DeepSeek relay on 127.0.0.1:11437',flush=True)
    server.serve_forever()
