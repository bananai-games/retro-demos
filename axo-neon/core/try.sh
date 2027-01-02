#!/bin/sh
# The rules on this computer (WSL, gcc): every cave played by seeds $*, all at once.
cd "$(dirname "$0")/.."; mkdir -p build; python3 caves/caves.py build/caves.c && gcc -O2 -Wall -Wextra -Icore -o build/play core/play.c build/caves.c || exit 1
cd build; for s in "$@"; do for c in 0 1 2 3 4; do timeout 55 ./play $c $s p$c-$s.bin & done; wait; done
