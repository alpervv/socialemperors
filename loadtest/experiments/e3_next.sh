# e3_next.sh K: waits for block K, collects it, starts block K+1 (if there is one)
cd "$(dirname "$0")"
D=$(sed -n "${1}p" results/e3/order.txt | tr -d '\r')
bash block.sh wait 400 | tail -1
bash block.sh collect "$D" 2>&1 | grep -c restarts
python analyze.py "$D" | tail -1 | cut -c1-200
[ "$1" -lt 16 ] && bash e3_step.sh $(( $1 + 1 ))
