#!/bin/sh
# Makes build/axo-neon.col, a MegaCart of 128 KB, and build/bios.rom, our own
# start for an emulator (Coleco's is not used). ART=1 sh build.sh: pictures too.
set -e
cd "$(dirname "$0")"; B="/c/Program Files/SDCC/bin"; PATH="$B:$PATH"; mkdir -p build
[ -n "$ART" ] && python gen/pictures.py
python gen/data.py
"$B/sdasz80" -lo build/start.rel src/start.s
O="-mz80 --opt-code-speed --max-allocs-per-node ${N:-8000} -I../core"; pids=""; rels=""
for f in src/main.c src/show.c src/video.c src/sound.c ../core/game.c build/caves.c; do n=$(basename $f .c)
	rels="$rels build/$n.rel"; new=""; for h in $f src/*.h ../core/game.h build/data.h build.sh; do [ $h -nt build/$n.rel ] && new=1; done; [ -n "$new$DEF$N" ] || continue
	case $n in show|caves) k="--codeseg BANK6 --constseg BANK6";; sound) k="--codeseg BANK3 --constseg BANK3";; *) k="";; esac   # beside what they use
	"$B/sdcc" $O $k $DEF -c $f -o build/$n.rel & pids="$pids $!";
done
for p in $pids; do wait $p; done
"$B/sdcc" -mz80 --no-std-crt0 -Wl-u --code-loc 0x8060 --data-loc 0x3800 -Wl-b_BANK6=0x6D400 -Wl-b_BANK3=0x3F400 -o build/axo-neon.ihx build/start.rel $rels
python gen/pack.py
