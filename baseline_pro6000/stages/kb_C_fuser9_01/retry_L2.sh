set -eu
source env.sh
for dir in "$D"/L2_1_* "$D"/L2_23*;do
 cd "$dir"
 mkdir retry_opt
 cd retry_opt
 cp ../{problem,test,kernel}.py .
 "$P" -u "$D/optimize.py" >opt.log 2>&1 || echo "FAILED $dir"
done
