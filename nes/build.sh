#!/bin/sh
# Makes build/scene.nes. ART=1 paints assets/ again (it reads Axo Neon's, beside
# this repository), DATA=1 reads assets/ again.
set -e
cd "$(dirname "$0")"; B="/c/Program Files/SDCC/bin"; mkdir -p build
[ -n "$ART" ] && PYTHONPATH=art python art/paint.py
[ -n "$ART$DATA" ] && python gen/convert.py
"$B/sdas6500" -plosgff build/scene.rel src/scene.s
"$B/sdld" -n -i -m -w build/scene.ihx build/scene.rel
python -I pack.py
