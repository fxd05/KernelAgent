set -e
source env.sh
until grep -q FINISHED finish_all.log; do
 if "$P" summary.py >REPORT.part; then mv REPORT.part REPORT.md; fi
 sleep 30
done
"$P" summary.py >REPORT.md
