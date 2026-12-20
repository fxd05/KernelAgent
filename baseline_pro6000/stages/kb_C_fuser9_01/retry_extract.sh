set -eu
source env.sh
cd "$D"/L3_28*
for n in 2 3; do
 if "$P" -u "$D/extract.py" >extract$n.log 2>&1; then break; fi
done
