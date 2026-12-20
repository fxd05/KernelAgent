set -eu
source env.sh
"$P" -u complete_res.py
cd L3_9_*
"$P" -u ../compose.py compose_out >compose.log 2>&1
