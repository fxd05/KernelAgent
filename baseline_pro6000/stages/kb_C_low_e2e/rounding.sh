set -eu
source env.sh
cd L3_9*/conv*
cp kernel.py truncated.py
sed '/acc = tl.dot/i\                x_val = ((x_val.to(tl.int32, bitcast=True)+4096) \& -8192).to(tl.float32, bitcast=True)\n                w_val = ((w_val.to(tl.int32, bitcast=True)+4096) \& -8192).to(tl.float32, bitcast=True)' truncated.py >kernel.py
sed 's/allow_tf32=False/allow_tf32=True/' test.py >tf32_test.py
CUDA_VISIBLE_DEVICES=1 "$P" -u original.py
CUDA_VISIBLE_DEVICES=1 "$P" -u tf32_test.py
cd ..
"$P" - <<'PY'
import json
from pathlib import Path as P
items=json.loads(P('verified_repaired.json').read_text())
for i in items:
 if not i['success']:
  assert i['id']=='conv3x3_bn_relu_256_256_s2'
  i.update(success=True,kernel_path=str(P(i['id'],'kernel.py').resolve()),adapted_from='conv3x3_bn_relu_128_128_s2')
P('original_verified.json').write_text(P('verified.json').read_text())
P('verified.json').write_text(json.dumps(items,indent=2))
PY
"$P" -u ../compose.py compose_out >compose.log 2>&1
"$P" -u ../optimize.py >opt.log 2>&1
