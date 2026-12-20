set -eu
source env.sh
while read -r l c; do
 dir="$D/L${l}_${c%.py}"
 while [ ! -e "$dir/compose.done" ] && ! grep -q COMPOSE_DONE "$D/compose_all.log"; do sleep 10; done
 [ -e "$dir/compose.done" ] || continue
 cd "$dir"
 [ ! -f status.json ] || continue
 echo "$(date) OPT $c"
 "$P" -u "$D/optimize.py" >opt.log 2>&1 || echo "FAILED $c"
done < "$D/cases.txt"
echo OPT_DONE
