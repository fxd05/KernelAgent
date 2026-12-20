from pathlib import Path
import os
from dotenv import dotenv_values
cfg = dotenv_values(Path(__file__).resolve().parents[1]/'KernelAgent'/'.env.deepseek.local', interpolate=False)
if not cfg.get('AI_GATEWAY_TOKEN'):
    raise SystemExit('Missing AI_GATEWAY_TOKEN')
if cfg['AI_GATEWAY_URL'] != 'https://api.deepseek.com/chat/completions':
    raise SystemExit('Unexpected API URL')
os.environ.update({k:cfg[k] for k in ('AI_GATEWAY_TOKEN','AI_GATEWAY_MODEL','AI_GATEWAY_URL')})
os.environ['LLM_RELAY_LOG']=str(Path.home()/'.config/kernelagent/official.log')
import llm_relay_adapter as relay
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'KernelAgent'))
from deepseek_official_low import call_gateway
relay.call_gateway=call_gateway
with relay.ThreadingHTTPServer(('127.0.0.1',11435),relay.Handler) as server:
    print('Official DeepSeek relay on 127.0.0.1:11435',flush=True)
    server.serve_forever()
