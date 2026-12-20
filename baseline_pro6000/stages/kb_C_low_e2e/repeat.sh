set -eu
source env.sh
for f in L3_9* L3_9*/assisted;do
(
cd "$f"
args=(kernel best_kernel)
if test -e round2.py;then args+=(round2);fi
for i in 1 2;do
 "$P" -u "$D/extra.py" "${args[@]}" >repeat$i.log 2>&1
done
)
done
