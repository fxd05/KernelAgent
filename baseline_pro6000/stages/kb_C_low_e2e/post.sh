set -eu
source env.sh
exec 9>gpu.lock
flock 9
for dir in L3_28* L3_9*/assisted L3_9*;do
 (
 cd "$dir"
 [[ -f status.json ]] || exit 0
 names=(kernel)
 if [[ -f best_kernel.py ]]; then names+=(best_kernel);fi
 "$P" -u "$D/extra.py" "${names[@]}" >recheck.log 2>&1
 "$P" -u "$D/timing.py" "${names[@]}" >retime.log 2>&1
 tail -1 retime.log
 )
done
