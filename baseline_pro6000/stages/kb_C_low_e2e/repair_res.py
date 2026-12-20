from pathlib import Path as P
d=next(P('.').glob('L3_9_*'))
s=(d/'compose_out/attempts/attempt_1.py').read_text().split('# BEGIN_SELF_TEST')[0]
s=s[:s.index('    mean_f32 =')]+'    out_val = acc\n'+s[s.index('    out_offsets ='):]
s=s[:s.index('@triton.jit\ndef _to_tf32')]+s[s.index('@triton.jit\ndef _maxpool_kernel'):]
s=s[:s.index('def _conv_bn_relu_tf32_stem')]+s[s.index('def _maxpool('):]
s=s[:s.index('def kernel_function(')]+'''def kernel_function(x,state):
    def conv(x, ck, nk, stride, relu):
        w = state[ck+'.weight']
        g,b=state[nk+'.weight'],state[nk+'.bias']
        k=w.shape[-1]
        z=_conv_bn_relu(x,w,g,b,g,b,k,k,stride,stride,k//2,k//2,False,block_ic=32)
        return _bn_train(z,(g,b),relu)
    x=_maxpool(conv(x,'conv1','bn1',2,True),3,3,2,2,1,1)
    for layer in range(1,5):
        for block in range(2):
            p=f'layer{layer}.{block}.'
            stride=2 if layer>1 and block==0 else 1
            y=conv(x,p+'conv1',p+'bn1',stride,True)
            y=conv(y,p+'conv2',p+'bn2',1,False)
            if stride==2:
                x=conv(x,p+'downsample.0',p+'downsample.1',stride,False)
            x=_add_relu(y,x)
    return _head_pool_linear(x,state['fc.weight'],state['fc.bias'])
'''
s=s.replace('def _bn_train(x, bn, eps','def _bn_train(x, bn, relu, eps').replace('bn.weight, bn.bias','bn[0], bn[1]').replace('H * W, eps, BLOCK=BLOCK','H * W, eps, relu, BLOCK=BLOCK').replace('HW, eps, BLOCK: tl.constexpr','HW, eps, RELU: tl.constexpr, BLOCK: tl.constexpr').replace('    tl.store(out_ptr + offs, y.', '    if RELU:\n        y=tl.maximum(y,0.0)\n    tl.store(out_ptr + offs, y.').replace('w_tile * a_k[None, :]','w_tile * a_k.to(tl.bfloat16).to(tl.float32)[None, :]')
t=d/'assisted';t.mkdir(exist_ok=True)
(t/'kernel.py').write_text(s)
for f in ['problem.py','test.py']:(t/f).write_text((d/f).read_text())
