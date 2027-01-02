#!/bin/sh
# The rules on this computer (WSL, gcc): every cave, 1 to 105, played with seed
# $1, twelve at a time; only what went wrong, and how long they took.
cd "$(dirname "$0")/.."; mkdir -p build/try; python3 caves/caves.py build/caves.c && gcc -O2 -Wall -Wextra -Icore -o build/play core/play.c build/caves.c || exit 1
S=${1:-1}; cd build; seq ${2:-0} ${3:-104} | xargs -P 12 -I% sh -c "timeout 50 ./play % $S try/%.bin 7200 30 || echo 'cave % seed $S: no end'" > try/log$S
grep -c "phase 2\|phase 4\|phase 0" try/log$S; grep -v "phase 2\|phase 4\|phase 0" try/log$S
awk '{t+=$5; if ($5>m) m=$5} END {print "ticks, mean and most:", t/NR, m}' try/log$S
