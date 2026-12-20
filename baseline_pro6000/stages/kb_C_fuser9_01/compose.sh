set -eu
source env.sh
while read -r l c; do
 dir="$D/L${l}_${c%.py}"
 while [ ! -e "$dir/dispatch.done" ] && ! grep -q DISPATCH_DONE "$D/dispatch_all.log"; do sleep 5; done
 [ -e "$dir/dispatch.done" ] || continue
 cd "$dir"
 [ ! -f compose.done ] || continue
 echo "$(date) COMPOSE $c"
 if "$P" -u "$D/compose.py" compose_out > compose.log 2>&1; then touch compose.done; else echo "FAILED $c"; fi
done < "$D/cases.txt"
echo COMPOSE_DONE
