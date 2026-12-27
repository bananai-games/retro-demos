#!/bin/sh
# Makes build/demo.nes. ART=1 paints assets/ again (it reads Axo Neon's, beside
# this repository), DATA=1 reads assets/ again.
set -e
cd "$(dirname "$0")"; B="/c/Program Files/SDCC/bin"; mkdir -p build
[ -n "$ART" ] && PYTHONPATH=art python art/paint.py && PYTHONPATH=art python art/paint2.py
[ -n "$ART$DATA" ] && python gen/convert.py
"$B/sdas6500" -plosgff build/demo.rel src/demo.s
"$B/sdld" -n -i -m -w build/demo.ihx build/demo.rel
python -I pack.py
