from pathlib import Path as P
import json
out=['# KernelAgent C / BF16 forward','', 'Remote directory: '+str(P.cwd()),'', 'Models reuse the previous Fuser decompositions and verified kernels, including the low-effort replay. ResNet18 required two adapted subgraphs before composition. The assisted branch additionally replaces frozen BN with per-batch BN in the first composition. No backward pass or running-buffer update was tested.', '', '## CUDA event medians (ms)', '', 'Batch 2, RTX PRO 6000, eager train mode without gradients, same seed 42 and weights, 15 warmups, 9 rotated groups of 40 forwards. The independent check uses seeds 0-7, 42, 123 and atol=rtol=0.01.', '', '| Path | Eager | Initial | Best | Eager / best | Initial passed | Best passed | Best max abs |','|---|---:|---:|---:|---:|---:|---:|---:|']
mgr=[]
for d in [P('L3_28_VisionTransformer'),P('L3_9_ResNet18'),P('L3_9_ResNet18/assisted')]:
 r=json.loads((d/'retime.log').read_text().splitlines()[-1])['median_ms']
 t=json.loads((d/'status.json').read_text())
 print(d,t)
 checks=[line.split() for line in (d/'recheck.log').read_text().splitlines() if line.startswith(('kernel ','best_kernel '))]
 counts=[sum(int(c[-1])==0 for c in checks if c[0]==n) for n in ['kernel','best_kernel']]
 assert len(checks)==20
 out.append('| %s | %.4f | %.4f | %.4f | %.3fx | %d/10 | %d/10 | %.7f |'%(d,r['eager'],r['kernel'],r['best_kernel'],r['eager']/r['best_kernel'],*counts,max(float(c[-2]) for c in checks if c[0]=='best_kernel')))
 mgr.append('| %s | %.4f | %.4f | %.4f | %.3fx |'%(d,t['pytorch_baseline_ms'],t['initial_kernel_time_ms'],t['best_time_ms'],t['speedup_eager']))
out+=['','## OptimizationManager (ms)', '', '| Path | Eager | Initial | Best | Eager / best |','|---|---:|---:|---:|---:|']+mgr+['','## Scope and limitations','','- The original ViT uses sequence-first attention on (2,197,512) and reads only CLS. Patch outputs are weakly covered. See hidden.log for patch diagnostics. Final patch hidden states exceeded the output tolerance at 3778 and 3611 of 200704 values on seeds 42 and 123.', '- ResNet18 automatic composition passed on attempt 3. Initial verification timed out at 30 seconds in OptimizationManager. Only the experiment copy was changed to allow 240 seconds for this step. See timeout30/.','- API traffic used the official DeepSeek endpoint. The internal gpt-5 label is a routing placeholder. See relay.log for actual model, budgets and finish reasons.','- To repeat on the configured host, source env.sh, enter a case folder and run "$P" "$D/extra.py" kernel best_kernel and "$P" "$D/timing.py" kernel best_kernel. Requires the original project environment.']
P('REPORT.md').write_text('\n'.join(out)+'\n')
