set -eu
source env.sh
while read -r l c; do
 dir="$D/L${l}_${c%.py}"
 while [ ! -f "$dir/subpath" ] && ! grep -qE "FAILED $c|EXTRACTION_DONE" "$D/extract_all.log"; do sleep 5; done
 [ -f "$dir/subpath" ] || continue
 cd "$dir"
 [ ! -f dispatch.done ] || continue
 for i in 1 2 3; do
 [ ! -f "dispatch$i.log" ] || continue
 echo "$(date) DISPATCH $c $i"
 if "$P" -u "$D/dispatch.py" "kernels$i" > "dispatch$i.log" 2>&1; then touch dispatch.done; break; fi
 [ -f verified.json ] || break
 done
done < "$D/cases.txt"
echo DISPATCH_DONE
