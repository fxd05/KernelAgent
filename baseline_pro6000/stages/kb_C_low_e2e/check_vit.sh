set -eu
source env.sh
cd L3_28*/assisted
flock "$D/gpu.lock" "$P" -u test.py
