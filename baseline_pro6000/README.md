# PRO 6000 KernelAgent baseline

This snapshot records the code used on pro6000 under /home/fangwc/rsi/KernelAgent.
It preserves the upstream source layout at the repository root. The experiment
used stage-specific source copies on PYTHONPATH. The root GPU database and
deepseek_official_low.py are part of the baseline.

To reconstruct the code in a fresh checkout on the same host layout, run from
the repository root with an empty runs directory.

    for stage in kb_C_fuser9_01 kb_C_low41 kb_C_low_e2e; do
        mkdir -p "runs/$stage"
        cp -R Fuser triton_kernel_agent kernel_perf_agent utils "runs/$stage/"
        cp -R baseline_pro6000/common/. "runs/$stage/"
        cp -R "baseline_pro6000/stages/$stage/." "runs/$stage/"
    done
    cp -R baseline_pro6000/stages/realncu_opt runs/

The tools directory records the adapter and NCU wrapper used in ../tools.
The host needs ../tools/realncu-path/ncu linked to ../tools/pro6000_ncu_shim.sh,
the project virtual environment, KernelBench, and a private .env.deepseek.local.
Review the fixed paths, GPU IDs and ports before using another host.

The first stage covers Fuser and dispatch, the second replays empty calls,
and the third composes, tests and optimizes the two L3 models. Scripts are
historical and depend on prior stage artifacts. This is a source snapshot.
Generated model files, trace data, caches, API keys and run outputs are excluded.
ResNet18 involved manual subgraph repairs. Validate optimized results with
extra seeds because the two-seed gate missed numerical differences.
