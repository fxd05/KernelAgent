from pathlib import Path as P
d=next(P('.').glob('L3_28_*'))
s=(d/'compose_out/attempts/attempt_1.py').read_text().split('# BEGIN_SELF_TEST')[0]
s=s[:s.index('@triton.jit\ndef _split_qkv_kernel')]+'''@triton.jit
def _seq_first_attention(qkv, out):
    # PyTorch TransformerEncoderLayer defaults to [sequence=2, batch=197, d=512].
    t = tl.program_id(0)
    h = tl.program_id(1)
    p = t % 197
    offs = h * 64 + tl.arange(0, 64)
    q = tl.load(qkv + t * 1536 + offs).to(tl.float32)
    k0 = tl.load(qkv + p * 1536 + 512 + offs).to(tl.float32)
    k1 = tl.load(qkv + (p + 197) * 1536 + 512 + offs).to(tl.float32)
    v0 = tl.load(qkv + p * 1536 + 1024 + offs).to(tl.float32)
    v1 = tl.load(qkv + (p + 197) * 1536 + 1024 + offs).to(tl.float32)
    a = tl.sum(q*k0, 0) * 0.125
    b = tl.sum(q*k1, 0) * 0.125
    ma = tl.maximum(a,b)
    u = tl.exp(a-ma)
    v = tl.exp(b-ma)
    y = (u.to(tl.bfloat16).to(tl.float32)*v0 + v.to(tl.bfloat16).to(tl.float32)*v1)/(u+v)
    tl.store(out + t*512 + offs, y)


'''+s[s.index('@triton.jit\ndef _fused_cls_classifier_kernel'):]
s=s[:s.index('    q = torch.empty((B, H, L, HD)')]+'''    assert B==2 and L==197 and D==512
    o = torch.empty((B,L,D),device=device,dtype=out_dtype)
    _seq_first_attention[(M,H)](qkv,o,num_warps=1)

'''+s[s.index('    attn_out = torch.empty'): ]
s=s.replace('s = x + d','s = (x + d).to(tl.bfloat16).to(tl.float32)').replace('acc += pos.to(tl.float32)','acc = acc.to(tl.bfloat16).to(tl.float32) + pos.to(tl.float32)').replace('h_chunk += b0_vals[None, :]','h_chunk = (h_chunk + b0_vals[None, :]).to(tl.bfloat16).to(tl.float32)').replace('tl.dot(h_chunk, tl.trans(w3_chunk)','tl.dot(h_chunk.to(tl.bfloat16), tl.trans(w3_chunk)').replace('return _run_cls_classifier(cls_token, state','return _run_cls_classifier(h, state').replace('    cls_token = h[:, 0, :]\n','')
s=s.replace('INV_SQRT2: tl.constexpr = 0.7071067811865476','INV_SQRT2 = 0.7071067811865476')
t=d/'assisted';t.mkdir(exist_ok=True)
(t/'kernel.py').write_text(s)
for f in ['problem.py','test.py']:(t/f).write_text((d/f).read_text())
