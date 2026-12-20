set -eu
source env.sh
for dir in "$D"/L3_1_MLP "$D"/L2_1_*;do
 cd "$dir"
 mkdir retry_empty
 cd retry_empty
 cp ../{problem,test,kernel}.py .
 "$P" -u "$D/optimize.py" >opt.log 2>&1 || echo "FAILED $dir"
done
echo EMPTY_RETRIES_DONE
