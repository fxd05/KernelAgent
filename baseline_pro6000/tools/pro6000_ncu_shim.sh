#!/bin/bash
# Real-NCU shim for KernelAgent on pro6000.
#
# Translates KernelAgent's plain `ncu ...` invocation into the admin-provided
# dedicated NCU entry that uses CAP_PERFMON (no general sudo required):
#   sudo -n /usr/local/sbin/pro6000-ncu-fangwc <GPU> <original ncu args...>
#
# Mounted as `ncu` on PATH so BOTH the manager baseline profiler and the
# worker profilers resolve to this shim. The wrapper emits a real NCU CSV to
# --log-file, which KernelAgent parses as-is.
set -u

GPU="${PRO6000_NCU_GPU:-0}"
WRAPPER=/usr/local/sbin/pro6000-ncu-fangwc

if [ "${1:-}" = "--version" ]; then
    exec sudo -n "$WRAPPER" "$GPU" --version
fi

exec sudo -n "$WRAPPER" "$GPU" "$@"
