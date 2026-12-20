set -eu
source env.sh
cd "$D"/L1_97*
if "$P" -u "$D/dispatch.py" corrected >dispatch_fixed.log 2>&1; then touch dispatch.done; else touch dispatch.failed; fi
