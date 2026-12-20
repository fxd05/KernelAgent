set -eu
source env.sh
while true; do
 busy=0
 while read -r l c; do
 dir="$D/L${l}_${c%.py}"
 [ -e "$dir/dispatch.done" ] || continue
 cd "$dir"
 if [ ! -e compose.done ] && [ ! -e compose.failed ]; then
  echo "$(date) COMPOSE $c"
  if "$P" -u "$D/compose.py" compose_out >compose.log 2>&1; then touch compose.done; else touch compose.failed; fi
  busy=1
 fi
 if [ -e compose.done ] && [ ! -e status.json ] && [ ! -e opt.failed ]; then
  echo "$(date) OPT $c"
  "$P" -u "$D/optimize.py" >opt.log 2>&1 || touch opt.failed
  busy=1
 fi
 done < "$D/cases.txt"
 if grep -q DISPATCH_DONE "$D/dispatch_all.log" && (( ! busy )); then break; fi
 sleep 5
done
echo FINISHED
