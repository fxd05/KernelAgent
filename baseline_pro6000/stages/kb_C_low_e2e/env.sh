export D=/home/fangwc/rsi/KernelAgent/runs/kb_C_low_e2e
export R=/home/fangwc/rsi/KernelAgent
export P=$R/.venv/bin/python
export PYTHONPATH=$D:$R PATH=/home/fangwc/rsi/tools/realncu-path:$PATH CUDA_VISIBLE_DEVICES=3 PRO6000_NCU_GPU=3 TRITON_CACHE_DIR=/home/fangwc/data_disk/cache/triton
export LLM_RELAY_URL=http://127.0.0.1:11437 LLM_RELAY_TIMEOUT_S=3600 AI_GATEWAY_TIMEOUT_S=1200 AI_GATEWAY_RETRIES=2
unset KERNELAGENT_NCU_USE_SUDO
umask 077
