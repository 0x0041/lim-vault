#!/bin/sh
# Load probe of the vector step: every question is started at once; exit code, time and output size of each are printed.
# Why: `qmd vsearch` expands a question into several vector queries and sends them one after another, so a call that is
# fine at rest can run out of its time window under a parallel load. The probe shows where that starts.
# The index is only read. With a remote embedding endpoint every question is a set of paid calls, and its text leaves
# the machine: keep the file short.
#
# Usage: sh vsearch-load-probe.sh <questions.txt> [<output dir>]
#   questions.txt  one question per line; the number of lines is the load
#   output dir     default: $TMPDIR/vsearch-load-probe; p<N>.out / p<N>.err / summary.txt of an earlier probe are replaced
# Environment: QMD -- the qmd command (default: qmd)
# Exit codes: 0 -- every call succeeded; 1 -- some failed; 2 -- the probe could not start.
set -u
case "${1:-}" in
  -h|--help) sed -n '2,/^set -u/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 0 ;;
  "") echo "usage: sh vsearch-load-probe.sh <questions.txt> [<output dir>]" >&2; exit 2 ;;
esac
QFILE=$1
OUT=${2:-${TMPDIR:-/tmp}/vsearch-load-probe}
QMD=${QMD:-qmd}
[ -r "$QFILE" ] || { echo "cannot read $QFILE" >&2; exit 2; }
command -v "$QMD" >/dev/null 2>&1 || { echo "no such command: $QMD" >&2; exit 2; }
mkdir -p "$OUT" || exit 2
rm -f "$OUT"/p[0-9]*.out "$OUT"/p[0-9]*.err "$OUT/summary.txt"
: > "$OUT/summary.txt"

i=0
while IFS= read -r q || [ -n "$q" ]; do
  [ -n "$q" ] || continue
  i=$((i + 1))
  (
    start=$(date +%s)
    "$QMD" vsearch "$q" -n 5 --format json > "$OUT/p$i.out" 2> "$OUT/p$i.err" < /dev/null
    rc=$?
    echo "p$i rc=$rc t=$(( $(date +%s) - start ))s out=$(wc -c < "$OUT/p$i.out" | tr -d ' ') err=$(wc -c < "$OUT/p$i.err" | tr -d ' ')" >> "$OUT/summary.txt"
  ) &
done < "$QFILE"
wait
[ "$i" -gt 0 ] || { echo "no questions in $QFILE" >&2; exit 2; }

sort -k1.2n "$OUT/summary.txt"
failed=$(grep -vc ' rc=0 ' "$OUT/summary.txt")
echo "calls: $i, failed: $failed, output: $OUT"
if [ "$failed" -gt 0 ]; then
  grep -v ' rc=0 ' "$OUT/summary.txt" | while read -r name _; do
    echo "-- $name, end of stderr"
    tail -n 12 "$OUT/$name.err"
  done
  exit 1
fi
