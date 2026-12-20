if __name__=="__main__": import stage_lock
from pathlib import Path
import json,time,sys,subprocess
ROOT=Path("/home/fangwc/rsi/KernelAgent")
def optimize(case_dir: Path, name: str, log) -> dict:
    from clean import clean
    source=case_dir/"kernel.py"
    source.write_text(clean(source.read_text()))
    from triton_kernel_agent.opt_manager import OptimizationManager
    import yaml
    cfg = yaml.safe_load((ROOT / "runs/realncu_opt/pro6000_realncu_2round.yaml").read_text())
    problem_file = case_dir / "problem.py"
    test_code = (case_dir / "test.py").read_text(encoding="utf-8")
    kernel_code = (case_dir / "kernel.py").read_text(encoding="utf-8")
    workdir = case_dir / "opt"
    workdir.mkdir(parents=True, exist_ok=True)
    mgr = OptimizationManager(
        strategy="greedy", num_workers=1,
        max_rounds=int(cfg.get("max_rounds", 2)),
        log_dir=workdir / "opt_manager_logs",
        strategy_config=cfg.get("strategy_config", {}),
        openai_model="gpt-5", high_reasoning_effort=True,
        gpu_name=cfg.get("gpu_name"),
        ncu_bin_path="/home/fangwc/rsi/tools/realncu-path/ncu",
    )
    t0 = time.time()
    result = mgr.run_optimization(
        initial_kernel=kernel_code, problem_file=problem_file, test_code=test_code,
    )
    init = result.get("initial_kernel_time_ms") or 0
    best = result.get("best_time_ms") or 0
    base = result.get("pytorch_baseline_ms") or 0
    summary = {
        "success": bool(result.get("success")),
        "total_rounds": result.get("total_rounds"),
        "pytorch_baseline_ms": base,
        "initial_kernel_time_ms": init,
        "best_time_ms": best,
        "speedup_init": round(init / best, 3) if best and best not in (0, float("inf")) else None,
        "speedup_eager": round(base / best, 3) if best and best not in (0, float("inf")) and base else None,
        "elapsed_s": round(time.time() - t0, 1),
    }
    (case_dir / "opt_result.json").write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    print("[OPT] " + json.dumps(summary), file=log, flush=True)
    return summary
if __name__=='__main__':
 d=Path.cwd()
 o=optimize(d,d.name,sys.stdout)
 res=json.loads(Path('opt_result.json').read_text())
 if o['success'] and res.get('kernel_code'):
  (d/'best_kernel.py').write_text(res['kernel_code'])
  r=subprocess.run([sys.executable,'-c','import best_kernel as k,sys;sys.modules["kernel"]=k;from test import test_kernel;sys.exit(0 if test_kernel() else 1)'],capture_output=True,text=True,timeout=240)
  Path('final_test.log').write_text(r.stdout+r.stderr)
  o['final_test']=r.returncode==0 and 'PASS' in r.stdout
 Path('status.json').write_text(json.dumps(o,indent=2))
