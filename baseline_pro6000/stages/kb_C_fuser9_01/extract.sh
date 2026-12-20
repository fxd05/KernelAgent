set -eu
source env.sh
while read -r l c; do
 dir="$D/L${l}_${c%.py}"
 mkdir -p "$dir"
 cp "$R/../bench/kernelbench30/level$l/$c" "$dir/problem.py"
 cd "$dir"
 if [ ! -e subpath ]; then
 echo "$(date) EXTRACT $c"
 timeout 1800 "$P" -u "$D/extract.py" > extract.log 2>&1 || echo "FAILED $c"
 fi
done < "$D/cases.txt"
echo EXTRACTION_DONE
