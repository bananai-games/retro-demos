#!/bin/sh
# Makes build/demo.sms, 512 KB. ART=1 paints assets/ again, DATA=1 reads them again
# (pictures and assets/song.txt).
set -e
cd "$(dirname "$0")"; B="/c/Program Files/SDCC/bin"; PATH="$B:$PATH"; mkdir -p build
[ -n "$ART" ] && PYTHONPATH=art python art/paint.py && PYTHONPATH=art python art/turntable.py
[ -n "$ART$DATA" ] && python gen/convert.py
"$B/sdasz80" -o build/crt0.rel src/crt0.s
pids=""; rels=""
for n in engine zoom raster main sunset logo road plasma axo finale tables; do
	rels="$rels build/$n.rel";
	[ build/$n.rel -nt src/$n.c ] && [ build/$n.rel -nt src/engine.h ] && [ build/$n.rel -nt src/data.h ] && continue
	"$B/sdcc" -mz80 --opt-code-speed --max-allocs-per-node 4000 -c src/$n.c -o build/$n.rel & pids="$pids $!"
done
for p in $pids; do wait $p; done
"$B/sdcc" -mz80 --no-std-crt0 --code-loc 0x0200 --data-loc 0xC400 -o build/demo.ihx build/crt0.rel $rels
python -I pack.py
