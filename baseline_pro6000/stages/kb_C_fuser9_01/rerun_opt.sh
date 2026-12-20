set -eu
source env.sh
for dir in "$D"/L1_36* "$D"/L1_1_*;do
 cd "$dir"
 mkdir retry_opt
 cd retry_opt
 cp ../{problem,test,kernel}.py .
 if [[ "$dir" == *RMSNorm* ]];then sed -i 's/^def kernel_function(input_tensor):/def kernel_function(input_tensor, num_features=64):/' kernel.py; fi
 "$P" -u "$D/optimize.py" >opt.log 2>&1 || echo "FAILED $dir"
done
